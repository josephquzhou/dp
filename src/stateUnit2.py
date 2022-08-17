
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

    ##################
    # get the stage's earliest end time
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

    ############################
    # getPermitTime: to get permitTime from my unit's stage to pUnit's stage
    def getPermitTime(self, pUnit, pStage, stage,firstPhase=False):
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
                stageStart = pUnit.stageStarts[pStageId]
                t = max(stageStart, pUnit.ends[pStageId][pConnIdx])
            else:
                # Joe: unnecessary to consider conn overlap
                # if self.conn in stage.conns:
                #     # if conn overlaps, use prev stage's conn end
                #     t = pUnit.ends[pStageId]
                # else:
                t = pUnit.getStageEnd(pStageId)
                t = self.getNextStageStart(t, self.conn, pStage)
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
                t = self.getNextStageStart(t, self.conn, pStage)
                stageStart = t
                t += stage.startup
        return t, stageStart

    # def scheduleJob(self, pUnit, pStage, stage,firstPhase=False):
    #     pStageId = pStage.id
    #     stageId = stage.id
    #     minVal = sys.maxsize
    #     minEnd = sys.maxsize
    #     pConnIdx = pUnit.conn.idx
    #     connIdx = self.conn.idx

    #     if connIdx == pConnIdx:
    #         # same conn
    #         if stageId == pStageId: 
    #             # same stage
    #             stageStart = pUnit.stageStarts[pStageId]
    #             stageMaxEnd = stageStart + stage.max
    #             t = max(stageStart, pUnit.ends[pStageId][pConnIdx])
    #             value, start, end = self.job.calcValue(t)
    #             if end > stageMaxEnd:
    #                 # not enough time
    #                 if self.conn in 
    #                 pass???????????????? same stage even conn in the following stage??
    #             elif start > stageMaxEnd:
    #                 #split
    #                 pass
                
    #                 self.getNextStageStart(t, self.conn, stage)

    #         else:
    #             t = pUnit.getStageEnd(pStageId)
    #             t = self.getNextStageStart(t, self.conn, pStage)
    #             stageStart = t
    #             t += stage.startup
    #     else: 
    #         # different conn
    #         if stageId == pStageId:
    #             # same stage
    #             t = pUnit.ends[pStageId][connIdx]
    #             stageStart = pUnit.stageStarts[pStageId]
    #             if stageStart > t:
    #                 # first for this stage
    #                 t = stageStart + stage.startup
    #         else:
    #             # different stage
    #             t = pUnit.getStageEnd(pStageId) + pUnit.stages[pStageId].clearance
    #             t = self.getNextStageStart(t, self.conn, stage)
    #             stageStart = t
    #             t += stage.startup
    #     return stageStart, jobStart, jobEnd, value

    def getNextStageStart(self, t, conn, pStage):
        stage = pStage.getNextStage()
        while not conn in stage.conns:
            t += stage.min + stage.clearance
            stage = stage.getNextStage()
        return t

    def updateVal(self, pState):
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
                    permitT,stageStart = self.getPermitTime(pUnit, pStage, stage)
                    value, start, end = self.job.calcValue(permitT)
                    # max-green constraint
                    # if start > stageStart + stage.max:
                    # # if end > stageStart + stage.max:
                    #     print('   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
                    #         pState.stateList,cIdx,self.stateList,stage.id,end,
                    #         stageStart,stage.max))
                    #     total_links += 1
                    #     continue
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
