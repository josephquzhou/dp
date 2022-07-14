import sys
import state2 as State

class StateManager():
    def __init__(self,elapse,curConn,curStage, conns):
        self.newStates = []
        self.states = []
        self.parentStates = []
        self.elapse = elapse
        self.cCIdx = -1     #cCIdx: current connection 'internal' idx
        self.numJob = []    # all num_of_jobs in each conn (e.g. [2,2,3])
        self.numJobBounds = []
        self.connObjs = []  # 
        for conn in sorted(conns):
            jobLen = len(conns[conn].jobs)
            self.numJob.append(jobLen)
            self.numJobBounds.append(jobLen+1)
            self.connObjs.append(conns[conn])
            if conn == curConn:
                self.cCIdx = len(self.connObjs) - 1
        self.nJobs = sum(self.numJob)   # total num of jobs
        self.nRoutes = len(self.numJob) # total num of routes (conns/phases/stages)
        self.jobIdx = 0
        self.stateIdx = 0
        self.pruneOn = True
        print('numJob: ', self.numJob)
        self.initStates(curStage)

    def initStates(self, curStage):
        self.states[:] = []
        # create initial state (e.g. [0,0,0])
        initState = State.State(0,[0]*self.nRoutes)
        initState.stateStages = [curStage]*self.nRoutes
        # self.newStates.append(initState)
        self.states.append(initState)
        self.parentStates = list(self.states)
        self.jobIdx = 0
        self.stateIdx = 0

    def hasNewStates(self):
        if len(self.newStates) > 0:
            return True
        elif self.jobIdx >= self.nJobs:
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
                stateId = self.genStateId(stateList)
                if stateId in stateSet:
                    stateDict[stateId].addParentState(j,parentState)
                else:
                    newState= State.State(stateId, stateList)
                    newState.addParentState(j,parentState)
                    self.states.append(newState)
                    self.newStates.append(newState)
                    stateSet.add(stateId)
                    stateDict[stateId] = newState       
        self.stateIdx= endIdx
        self.jobIdx += 1    


    def exploreNewStatesOld(self):
        total_states = 0
        total_links = 0
        for state in self.newStates:
            nLinks = state.updateVals(self.elapse, self.cCIdx, self.connObjs)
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

    def genStateId(self, stateList):
        id = 0
        for i in range(len(stateList)):
            id = id*self.numJobBounds[i]+stateList[i]
        return id

    def getSolution(self, conns):
        finalState = self.states[-1]
        minVal = sys.maxsize
        idx = sys.maxsize
        for k in finalState.parentStates.keys():
            val = finalState.values[k]
            if val < minVal:
                minVal = val
                idx = k
        sched = self.getBestSchedule(finalState, idx)
        print('\nbest_schedule:{} best_val:{}'.format(sched, minVal))

        # sched = list(reversed(finalState.schedules[idx]))
        state = finalState
        cIdx = idx
        for cIdx in sched:
            pState = state.parentStates[cIdx]
            # set scheduled value to jobs
            job =  state.jobs[cIdx]
            jobEnd =  state.ends[cIdx][cIdx]
            jobDur = job.end - job.start
            jobStart = jobEnd - jobDur
            job.setSchedule(jobStart, jobEnd,  state.stateStages[cIdx].id)
            print('{} - (conn={},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
                sum(state.stateList), cIdx,
                state.stateStages[cIdx].id,
                state.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, state.values[cIdx]))
            state = pState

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


    def getBestSchedule(self,finalState, connIdx):
        sched = [connIdx]
        pState = finalState.parentStates[connIdx]
        psIdx = finalState.pConnIdxs[connIdx]
        while pState.id != 0: #psIdx != -1:
            sched.append(psIdx)
            idx = psIdx
            psIdx = pState.pConnIdxs[idx]
            pState = pState.parentStates[idx]
        return sched