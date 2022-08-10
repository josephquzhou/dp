
import sys
import json

class StateUnit():
    # Each unit must have a job object, except the units of the initState
    def __init__(self, state, pcIdx, conn, job=None):
        self.state = state
        self.pcIdx = pcIdx # idx to its parent
        self.conn = conn
        self.job = job
        # unit values to remember unit state
        self.stages = {}    #{stageId, stage}
        self.stageStarts = {}
        self.ends = {}
        self.values = {}
        # pConnIdxs and pStageIds: to remember best parent unit
        # the values of a unit depends on only one parent
        # so no need to remember the cIdx of its parent state
        # the unit and parent state share the same cIdx in the state obj
        self.pConnIdxs = {}
        self.pStageIds = {}

        # self.initValues(connStages)
        # for stageId in conn.cycleStages:
        #     stage = conn.cycleStages[stageId]
        #     for conn in stage.cycleConns:
        #         if not stageId in self.ends:
        #             self.ends[stageId] = {}
        #         self.ends[stageId][conn.idx] = 0 
        #     self.stages[stageId] = stage
        #     self.ends[stageId] = 0
        #     self.values[stageId] = -1
        #     self.pConnIdxs[stageId] = -1
        #     self.pStageIds[stageId] = -1
        # assert len(self.stages) > 0, "ERROR - StateUnit for conn {} has NO stage".format(conn.id)

    def initValues(self, connStages):
        for stageId, stage in connStages.items():
            for conn in stage.cycleConns:
                if not stageId in self.ends:
                    self.ends[stageId] = {}
                self.ends[stageId][conn.idx] = 0 
            self.stages[stageId] = stage
            self.stageStarts[stageId] = 0
            self.values[stageId] = -1
            self.pConnIdxs[stageId] = -1
            self.pStageIds[stageId] = -1
        assert len(self.stages) > 0, "ERROR - StateUnit for conn {} has NO stage".format(conn.id)

    def getStageEnd(self,stageId):
        assert stageId in self.ends
        maxEnd = self.stageStarts[stageId] + self.stages[stageId].min
        # end = self.ends[stageId]
        for end in self.ends[stageId].values():
            if end > maxEnd:
                maxEnd = end
        return maxEnd

    def toString(self):
        # return list(self.stages)
        s = "unit - connIdx: {}".format(self.conn.idx)
        s += " stages: {}".format(list(self.stages)) 
        s += " stageStarts: {}".format(json.dumps(self.stageStarts)) 
        s += " ends: {}".format(json.dumps(self.ends))
        s += " values: {}".format(json.dumps(self.values))
        s += " pConnIdxs: {}".format(json.dumps(self.pConnIdxs))
        s += " pStageIds: {}".format(json.dumps(self.pStageIds))
        return s

    # pStageId to StageId
    # getPermitTime: to get permitTime from my unit's stage to pUnit's stage
    def getPermitTime(self, elapse, pUnit, pStage, stage,firstPhase=False):
        pStageId = pStage.id
        stageId = stage.id
        minVal = sys.maxsize
        minEnd = sys.maxsize
        pConnIdx = pUnit.conn.idx
        connIdx = self.conn.idx

        if connIdx == pConnIdx:
            # same conn
            if stageId == pStageId: 
                # same stage
                # print("JJJJ {}".format(pUnit.toString()))
                # print("JJJJ {}".format(pUnit.state.toString()))
                # t = pUnit.ends[pStageId][pConnIdx]
                stageStart = pUnit.stageStarts[pStageId]
                t = max(stageStart, pUnit.ends[pStageId][pConnIdx])
            else:
                # Joe: unnecessary to consider conn overlap
                # if self.conn in stage.conns:
                #     # if conn overlaps, use prev stage's conn end
                #     t = pUnit.ends[pStageId]
                # else:
                t = pUnit.getStageEnd(pStageId)
                stage = pStage.getNextStage()
                while not self.conn in stage.conns:
                    t += stage.min + stage.clearance
                    stage = stage.getNextStage()
                stageStart = t
                t += stage.startup
        else: 
            # different conn
            if stageId == pStageId:
                # same stage
                t = pUnit.ends[pStageId][connIdx]
                stageStart = pUnit.stageStarts[pStageId]
                if stageStart > t:
                    # first for this stage
                    t = stageStart + stage.startup
            else:
                # different stage
                t = pUnit.getStageEnd(pStageId) + pUnit.stages[pStageId].clearance
                stage = pStage.getNextStage()
                # if self.conn in stage.conns:
                #     # if conn overlaps, use prev stage's conn end
                #     t = pUnit.ends[pStageId]
                # else:
                #     t = pUnit.ends[pStageId]
                while not self.conn in stage.conns:
                    t += stage.min + stage.clearance
                    stage = stage.getNextStage()
                stageStart = t
                t += stage.startup
        return t, stageStart

    def updateVal(self, elapse, pState):
        total_links = 0
        minVal = sys.maxsize
        minPConnIdx = sys.maxsize
        minPStageId = sys.maxsize
        minEnd = 0
        minStageStart = 0
        minPUnit = None
        for stageId, stage in self.stages.items(): 
            # iter all pState units
            for pIdx, pUnit in pState.units.items():
                # iter all pUnit pStageId
                for pStageId, pStage in pUnit.stages.items():
                    permitT,stageStart = self.getPermitTime(elapse, pUnit, pStage, stage)
                    # print("JJJJ permitT: {}".format(permitT))
                    value, start, end = self.job.calcValue(permitT)
                    pVal = pUnit.values[pStageId]
                    if (pVal + value) < minVal:
                        minPUnit = pUnit
                        minVal = pVal + value 
                        minPConnIdx = pIdx
                        minPStageId = pStageId
                        minEnd = end
                        minStageStart = stageStart
                    total_links += 1
            self.values[stageId] = minVal
            self.pStageIds[stageId] = minPStageId
            self.pConnIdxs[stageId] = minPConnIdx
            self.stageStarts[stageId] = minStageStart
            # copy ends from pUnit to remember current state of the stage
            if minPStageId == stageId:
                for connIdx in minPUnit.ends[minPStageId]:
                    self.ends[stageId][connIdx] = minPUnit.ends[minPStageId][connIdx]
            self.ends[stageId][self.conn.idx] = minEnd
        return total_links

class State(object):
    def __init__(self,id,stateList,connObjList,job=None):
        self.id = id
        self.stateList = stateList  # [2,2,3]
        self.stateMatrix = []
        # cIdx: connIdx of stateList on which a new job was added 
        self.parentStates = {}  #{cIdx: pState}
        self.childStates = {}   #{cIdx: cState}
        self.connObjList = connObjList

        self.units = {}     # {cIdx: StateUnit}
        nConn = len(stateList)
        # for idx in range(len(connObjList)):
        #     conn = connObjList[idx]
        #     self.units[idx] = StateUnit(self,idx,conn,job) # idx is the same as cIdx of its pState

        self.stateMatrix = []
        for idx in self.units:
            jobN = stateList[idx]
            n = len(self.units[idx].stages)
            self.stateMatrix.append([jobN]*n)

        # self.stateStages = [None]*nConn
        # self.stateStageStarts = [0]*nConn       # for parallel routes
        # self.jobs = [None]*nConn                # newly added
        # self.ends = []                          # sublists in list to record 'end' of each connection
        # for i in range(nConn):
        #     self.ends.append([0]*nConn)
        # self.values = [-1]*nConn    # values for partial schedules
        # # self.schedules = [[]]*nConn   # partial schedules in []
        # self.pConnIdxs = [-1]*nConn

    def __eq__(self, other): 
        if not isinstance(other, State):
            return False
        return self.id == other.id

    def __repr__(self):
        retvl = str(self.stateList)
        return retvl

    # def __hash__(self):
    #   return hash(self.stateList)

    def getVal(self, idx):
        return self.stateList[idx]

    def addVal(self,idx,x):
        self.stateList[idx] += x

    def totalVal(self):
        return sum(self.stateList)

    # def toString(self):
    #     return 'stage'
    def toString(self):
        s = "state - id:{} stateList:{} parentStates:{}\n".format(self.id, self.stateList, list(self.parentStates.keys()))
        stateMatrix = []
        for idx, unit in self.units.items():
            s += "  {} {}\n".format(idx,unit.toString())
            # s += " "
        # for idx in self.units:
        #     jobN = self.stateList[idx]
        #     n = len(self.units[idx].stages)
        #     stateMatrix.append([jobN]*n)
        # for unitIdx in self.units:
            # s += " [unitIdx: {} stages: {}".format(unitIdx, self.units[unitIdx].toString())
        return s

    # def addUnit(self,unit):
    #     unit.myState = self
    #     self.units[]

    def addParentState(self, cIdx, pState, job):
        if not pState.id in self.parentStates:
            self.parentStates[cIdx] = pState
            pState.childStates[cIdx] = self
            # each pState should have a corresponding unit
            conn = self.connObjList[cIdx]
            self.units[cIdx] = StateUnit(self,cIdx,conn,job)
            self.units[cIdx].initValues(conn.cycleStages)

    # key function in dp
    # update vals of 'this' state according to parent states
    # algorithm complexity = searchSpace * nConn^2 
    # the alg complexity is the same as in xiao-feng's paper
    def updateVals(self, elapse, curConnIdx, connObjList):
        total_links = 0
        # One parentState determines one unit's values
        for cIdx, pState in self.parentStates.items():
            # assert len(pState.units) > 0
            # get the unit whose values will be updated by the pState
            unit = self.units[cIdx]
            total_links += unit.updateVal(elapse, pState)
        return total_links


    # key function in dp
    # update vals of 'this' state according to parent states
    # algorithm complexity = searchSpace * nConn^2 
    # the alg complexity is the same as in xiao-feng's paper
    # def updateVals(self, elapse, curConnIdx, connObjList):
    #     total_links = 0
    #     for cIdx, pState in self.parentStates.items():
    #         connection = connObjList[cIdx]
    #         jobIdx = self.stateList[cIdx] - 1
    #         newJob = connection.jobs[jobIdx]
    #         # special case for init state (e.g. [0,0,0])
    #         if pState.id == 0:
    #             curConnection = connObjList[curConnIdx]
    #             permitT, stage, stageStart = curConnection.getPermitTime(elapse,pState,
    #                 0,cIdx, connection, True)
    #             print ("   JOE - state:{}->{} permitT:{}, stageStart:{} stage:{}->{}".format(pState.stateMatrix, 
    #                 self.stateMatrix, permitT, stageStart, pState.stateStages[cIdx].id, stage.id))
    #             value, start,end = newJob.calcValue(permitT)

    #             # max-green constraint
    #             if start > stageStart + stage.max:
    #             # if end > stageStart + stage.max:
    #                 print('   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
    #                     pState.stateList,cIdx,self.stateList,stage.id,end,
    #                     stageStart,stage.max))
    #                 total_links += 1
    #                 continue

    #             self.stateStages[cIdx] = stage
    #             self.stateStageStarts[cIdx] = stageStart
    #             self.jobs[cIdx] = newJob
    #             if stage is pState.stateStages[curConnIdx]:
    #                 self.ends[cIdx] = list(pState.ends[curConnIdx])
    #             self.ends[cIdx][cIdx] = end
    #             self.values[cIdx] = value
    #             # self.schedules[cIdx] = list(pState.schedules[cIdx])
    #             # self.schedules[cIdx].append(cIdx)
    #             self.pConnIdxs[cIdx] = curConnIdx
    #             total_links += 1
    #         # normal case
    #         else:
    #             minVal = sys.maxsize
    #             minIdx = sys.maxsize
    #             minEnd = 0
    #             minStage = None
    #             minJob = None
    #             minStageStart = 0
    #             for pcIdx in range(len(self.stateList)):
    #                 # check whether pState is valid
    #                 if pState.values[pcIdx] != -1:
    #                     parentConn = connObjList[pcIdx]
    #                     parentStage = pState.stateStages[pcIdx]
    #                     permitT, stage, stageStart = parentConn.getPermitTime(0, pState, pcIdx, cIdx,
    #                         connection)
    #                     # print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
    #                         # pcIdx, self.stateList, permitT, stageStart, pState.stateStages[pcIdx].id, stage.id)
    #                     value, start, end = newJob.calcValue(permitT)

    #                     # max-green constraint
    #                     # if end > stageStart + stage.max:
    #                     if start > stageStart + stage.max:
    #                         # print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
    #                             # pState.stateList,cIdx,self.stateList,stage.id,end,
    #                             # stageStart,stage.max)
    #                         total_links += 1
    #                         continue
    #                     if (pState.values[pcIdx] + value) < minVal:
    #                         minVal = pState.values[pcIdx] + value
    #                         minIdx = pcIdx
    #                         minEnd = end
    #                         minStage = stage
    #                         minJob = newJob
    #                         minStageStart = stageStart
    #                     total_links += 1
    #             if minVal < sys.maxsize:
    #                 self.stateStages[cIdx] = minStage
    #                 self.stateStageStarts[cIdx] = minStageStart
    #                 self.jobs[cIdx] = minJob
    #                 if minStage is pState.stateStages[minIdx]:
    #                     self.ends[cIdx] = list(pState.ends[minIdx])
    #                 self.ends[cIdx][cIdx] = minEnd
    #                 self.values[cIdx] = minVal
    #                 # self.schedules[cIdx] = list(pState.schedules[minIdx])
    #                 # self.schedules[cIdx].append(cIdx)
    #                 self.pConnIdxs[cIdx] = minIdx
    #     return total_links




