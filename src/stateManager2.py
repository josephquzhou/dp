import sys
import state2 as State
import stateUnit2 as StateUnit

class StateManager():
    def __init__(self,elapse,curConnIdx,curStage, conns):
        print("\nStateManager.__init__() ...\n")
        self.states = []        # all states
        self.parentStates = []  # parent states to gen newStates
        self.newStates = []     # new states
        self.elapse = elapse    # elapsed time since the start of cur stage
        self.cCIdx = -1     #cCIdx: current connection 'internal' idx
        self.numJob = []    # all num_of_jobs in each conn (e.g. [2,2,3])
        self.numJobBounds = []
        self.conns = conns
        self.connObjs = []  # 
        for conn in sorted(conns):
            jobLen = len(conns[conn].jobs)
            self.numJob.append(jobLen)
            self.numJobBounds.append(jobLen+1)
            self.connObjs.append(conns[conn])
            if conn == curConnIdx:
                self.cCIdx = len(self.connObjs) - 1
        self.nJobs = sum(self.numJob)   # total num of jobs
        self.nRoutes = len(self.numJob) # total num of routes (conns/phases/stages)
        self.jobIdx = 0
        self.stateIdx = 0
        self.pruneOn = True
        print('curStageId: {}'.format(curStage.id))
        # Joe: it seems that curConnIdx is unnecessary
        print('curConnIdx: {}'.format(curConnIdx))
        print('elapse: {}'.format(elapse))
        print('numJob: ', self.numJob)
        self.initStates(curStage)

    def initStates(self, curStage):
        self.states[:] = []
        # initial state (e.g. [0,0,0])
        initState = State.State(0,[0]*self.nRoutes, self.connObjs)
        # print ("JJJJ initState: stateList: {} statematrix: {}".format(initState.stateList, initState.stateMatrix))
        # initState.stateStages = [curStage]*self.nRoutes
        # self.newStates.append(initState)
        curStageId = curStage.id
        for idx in range(len(self.connObjs)):
            conn = self.connObjs[idx]
            if curStageId in conn.stages.keys():
                # init unit has only one stage (curStage)
                # connStages = {curStageId: curStage}
                unit = StateUnit.StateUnit(initState,None,conn)
                unit.stages[curStageId] = curStage
                # unit.stageStarts[curStageId] = 0
                unit.stageStarts[curStageId] = -1*self.elapse
                for conn in curStage.cycleConns:
                    if not curStageId in unit.ends:
                        unit.ends[curStageId] = {}
                    unit.ends[curStageId][conn.idx] = 0
                unit.values[curStageId] = 0
                initState.units[idx] = unit

        # for conn in curStage.conns:
        #     # init unit has only one stage (curStage)
        #     connStages = {curStage.id: curStage}
        #     unit = State.StateUnit(initState,None,conn,connStages=connStages)

        self.states.append(initState)
        self.parentStates = list(self.states)
        self.jobIdx = 0
        self.stateIdx = 0

    def hasNewStates(self):
        if len(self.newStates) > 0:
            return True
        elif self.jobIdx >= self.nJobs:
            # reach max depth of the search tree
            return False
        else:
            self.genNewStates()
            self.parentStates = list(self.newStates)
            # print "{} new states are generated.".format(len(self.newStates))
            return True

    def genNewStates(self):
        print('')
        stateSet = set()    #use set() to speed up finding existing state
        stateDict = {}      #use dict to speed up grabbing a state
        startIdx = self.stateIdx
        endIdx = len(self.states)
        for parentState in self.parentStates:
        # for sIdx in range(startIdx,endIdx):
            # parentState = self.states[sIdx]
            for j in range(self.nRoutes):
                # create a newstate from parentstate
                stateList = list(parentState.stateList)
                if stateList[j] == self.numJob[j]:
                    continue
                stateList[j] += 1
                connection = self.connObjs[j]
                jobIdx = stateList[j] - 1
                job = connection.jobs[jobIdx]
                stateId = self.genStateId(stateList)
                if stateId in stateSet:
                    stateDict[stateId].addParentState(j,parentState,job)
                else:
                    newState= State.State(stateId, stateList, self.connObjs, job)
                    newState.addParentState(j,parentState,job)
                    self.states.append(newState)
                    self.newStates.append(newState)
                    stateSet.add(stateId)
                    stateDict[stateId] = newState       
        self.stateIdx= endIdx
        self.jobIdx += 1    


    def exploreNewStates(self):
        total_states = 0
        total_links = 0
        for state in self.newStates:
            nLinks = state.updateVals(self.cCIdx, self.connObjs)
            print(state.toString())
            total_states += 1
            total_links += nLinks
            # self.printState(state)
        self.newStates = []
        return total_states, total_links

    def printState(self, state):
        retval = 'state: '+str(state.totalVal())+' '+str(state)
        if len(state.parentStates) > 0:
            retval += " parent_states:"
            for connIdx in state.parentStates.keys():
                retval += ' {'+ str(connIdx) + ': ' + str(state.parentStates[connIdx])+'}'
        retval += ' pconns:'+str(state.pConnIdxs)
        retval += ' vals:'+str(state.values)
        retval += ' ends:'+str(state.ends)
        print(retval)

    #################################
    # generate stateId from stateList
    # e.g. [0,0,1] -> 1, [1,0,1] -> 13
    #      numJobBounds=[2+1,2+1,3+1]
    def genStateId(self, stateList):
        id = 0
        for i in range(len(stateList)):
            id = id*self.numJobBounds[i]+stateList[i]
        return id

    def getSolution(self, conns):
        finalState = self.states[-1]
        print ("finalState: {}".format(finalState.toString()))
        minVal = sys.maxsize
        idx = sys.maxsize
        finalSchedElement = []
        # get best val and its pConnIdx and pStageId
        for cIdx, unit in finalState.units.items():
            for idx, val in unit.values.items():
                if val < minVal:
                    minVal = val
                    pcIdx = unit.pcIdx # idx to get pState
                    pConnIdx = unit.pConnIdxs[idx]
                    pStageId = unit.pStageIds[idx]
                    finalSchedElement = [finalState, cIdx, idx]
        sched = self.getBestSchedule(finalState, pcIdx, pConnIdx, pStageId)
        sched.insert(0,finalSchedElement)

        # for k in finalState.parentStates.keys():
        #     pState = finalState.parentStates[k]
        #     for cIdx, unit in pState.units.items():
        #         for val in unit.values:
        #             if val < minVal:
        #                 minVal = val
        #                 idx = k

        #     # val = finalState.values[k]
        #     # if val < minVal:
        #     #     minVal = val
        #     #     idx = k
        # sched = self.getBestSchedule(finalState, idx)
        print('\nbest_schedule:{} best_val:{}'.format(sched, minVal))

        # sched = list(reversed(finalState.schedules[idx]))
        state = finalState
        # cIdx = idx
        for pState, pConnIdx, pStageId in sched:
            # pState = state.parentStates[pcIdx]
            # print('JJJJ pState: {}'.format(pState.toString()))
            pUnit = pState.units[pConnIdx]
            job = pUnit.job
            jobEnd = pUnit.ends[pStageId][job.conn.idx]
            jobDur = job.end - job.start
            jobStart = jobEnd - jobDur
            job.setSchedule(jobStart, jobEnd, pStageId)
            print('{} - (conn={},stage={}): \t{}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
                sum(pState.stateList), pUnit.conn.idx, pStageId,
                pState.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, pUnit.values[pStageId]))

        # for cIdx in sched:
        #     pState = state.parentStates[cIdx]
        #     # set scheduled value to jobs
        #     job =  state.jobs[cIdx]
        #     jobEnd =  state.ends[cIdx][cIdx]
        #     jobDur = job.end - job.start
        #     jobStart = jobEnd - jobDur
        #     job.setSchedule(jobStart, jobEnd,  state.stateStages[cIdx].id)
        #     print('{} - (conn={},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
        #         sum(state.stateList), cIdx,
        #         state.stateStages[cIdx].id,
        #         state.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, state.values[cIdx]))
        #     state = pState

        total_delay = 0
        total_value = 0.0
        for conn in sorted(conns):
            jobStr = 'conn:{}'.format(conn)
            for job in conns[conn].jobs: 
                delay = job.schedEnd - job.end
                total_delay += delay
                total_value += delay*job.weight*job.pressureWeight
                jobStr += '({} {} {} {} {}) '.format(job.schedStart,
                    job.schedEnd, job.schedEnd-job.schedStart, job.schedEnd,
                    job.schedStage)
            print(jobStr)
        print('total_delay: {}   total_value: {}'.format(total_delay, total_value))


    def getBestSchedule(self,finalState, ppcIdx, ppConnIdx, ppStageId):
        sched = []
        # get pState
        # print("JJJJ type(finalState): {} {}".format(type(finalState), [pcIdx, pConnIdx, pStageId]))
        pcIdx = ppcIdx
        pConnIdx = ppConnIdx
        pStageId = ppStageId
        pState = finalState.parentStates[pcIdx]
        while pState.id != 0:
            sched.append([pState, pConnIdx, pStageId])
            # print("OOOO pState: {} {}".format(pState.toString(), [pcIdx, pConnIdx, pStageId]))
            # get pUnit
            pUnit = pState.units[pConnIdx]
            pcIdx = pUnit.pcIdx
            # get pStage
            pConnIdx = pUnit.pConnIdxs[pStageId]
            pStageId = pUnit.pStageIds[pStageId]
            pState = pState.parentStates[pcIdx]
        # sched.append([pcIdx, pConnIdx, pStageId])
        return sched
        # psIdx = finalState.pConnIdxs[connIdx]
        # while pState.id != 0: #psIdx != -1:
        #     sched.append(psIdx)
        #     idx = psIdx
        #     psIdx = pState.pConnIdxs[idx]
        #     pState = pState.parentStates[idx]
        # return sched