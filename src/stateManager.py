import sys
import state as State
# import copy

class StateManager():
    def __init__(self,elapse,curConnIdx,curStage,conns):
        self.states = []        # all states
        self.parentStates = []  # parent states to gen newStates
        self.newStates = []     # new states
        self.elapse = elapse    # elapsed time since the start of curStage
        self.curConnIdx = curConnIdx
        self.curConn = conns[curConnIdx]
        self.curStageId = curStage.id
        # self.conns = conns  # {connIdx: connObj}
        # for stage-based opt
        self.nJobs = 0      # total number of unique jobs
        self.stages = {}    # {id, stageObj}
        self.numJob = []    # num_of_jobs of non-empty stages in scheduling sequence (e.g. [2,2,3])
        self.numJobBounds = []  # numJob+[1], used to gen state-id
        self.stageConnList = [] # [[connObj1, connObj2, ...],[..],..] with numJob, it's used to gen newState
        self.stageList = []
        # init self.nJobs, self.stages
        for connIdx in sorted(conns):
            conn = conns[connIdx]
            self.nJobs += len(conn.jobs)
            for stage in conn.stages.values():
                if not stage.skippable and not stage.id in self.stages.keys():
                    self.stages[stage.id] = stage
                    stage.initJobs()
        # init self.numJob, numJobBounds, stageList, stageConnList  
        stage = curStage
        for i in range(len(self.stages)):
            while not stage.id in self.stages:
                stage = stage.nextStage
            jobLen = len(stage.jobs)
            self.numJob.append(jobLen)
            self.numJobBounds.append(jobLen+1)
            self.stageList.append(stage)
            stageConns = []
            for conn in conns.values():
                if stage.id in conn.stages:
                     stageConns.append(conn)
            self.stageConnList.append(stageConns)
            stage = stage.nextStage
        # self.jobIdx = 0
        self.stateIdx = 0
        print('numJob: ', self.numJob)
        self.initStates(self.curConn,curStage)

    def initStates(self, curConn, curStage):
        self.states[:] = []
        # create initial state (e.g. [0,0,0])
        initState = State.State(0, [0]*len(self.numJob))
        idx = self.stageList.index(curStage) #??
        initState.units[curStage.id] = State.StateUnit(
            None,curStage, self.stageConnList[idx],None)
        initState.units[curStage.id].myState= initState
        self.states.append(initState)
        # self.parentStates = self.states[:]
        self.newStates = self.states[:]
        # self.jobIdx = 0
        self.stateIdx = 0

    def exploreStates(self):
        total_states = 0
        total_links = 0
        while len(self.newStates) > 0:
            nStates, nLinks = self.exploreChildStates(self.newStates[:])
            total_states += nStates
            total_links += nLinks
        return total_states, total_links

    def exploreChildStates(self,parentStates):
        print('')
        nStateExplored = 0
        nLinkExplored = 0
        self.newStates=[]
        stateSet = set()    #use set() to speed up finding existing state
        stateDict = {}      #use dict to speed up grabbing a state
        for pState in parentStates:
            # skip states with no unit
            if len(pState.units) == 0:
                # print 'skip {} which has no units.'.format(pState.stateList)
                continue
            for j in range(len(self.numJob)):
                stateList = pState.stateList[:]
                if stateList[j] == self.numJob[j]:
                    continue
                stateList[j] += 1
                stage = self.stageList[j]
                connList = self.stageConnList[j]
                jobIdx = stateList[j] - 1 
                job = stage.jobs[jobIdx]
                # invalid state: important to stage-base opt
                if job in pState.jobs:
                    continue

                unit = State.StateUnit(pState,stage,connList,job)
                # print '  new unit: {} -({})> {}'.format(pState.stateList, unit.stage.id, stateList)
                pruneSelf,nLinks = unit.updateVal(self.elapse, self.curStageId, 
                    stage, pState)
                if pruneSelf:
                    # print '   maxout:{}'.format(unit.maxout)
                    continue
                nLinkExplored += nLinks
                stateId = self.genStateId(stateList)
                if stateId in stateSet:
                    newState = stateDict[stateId]
                    newState.addUnit(unit)
                else:
                    newStateJobs = pState.jobs.copy()
                    newStateJobs.add(job)
                    newState= State.State(stateId, stateList, newStateJobs)
                    newState.addUnit(unit)

                    nStateExplored += 1
                    self.states.append(newState)
                    self.newStates.append(newState)
                    stateSet.add(stateId)
                    stateDict[stateId] = newState

                self.printState(newState)
            #debug
            # for pUnit in pState.units.values():
            #   for cStageId in pUnit.childUnits:
            #       cUnit = pUnit.childUnits[cStageId]
            #       print '    cUnit: {}-({})->{}'.format(pState.stateList, 
            #           cStageId, cUnit.myState.stateList)

        # prune child units
        # print '\nStart to prune child units'
        # for pState in parentStates:
        #   for pUnit in pState.units.values():
        #       if pUnit.lock:
        #           # print ' pUnit.lock == True {}_{}'.format(pUnit.myState.stateList,pUnit.stage.id)
        #           del pUnit.childUnits[pUnit.stage.id]
        #           for cUnit in pUnit.childUnits.values():
        #               # print '  prune ... min-green ... {} {}'.format(cUnit.myState.stateList, cUnit.stage.id)
        #               cUnit.myState.delUnit(cUnit)
        #       elif len(pUnit.childMinGreens) > 0:
        #           # print ' pUnit.childMinGreens = {} {}_{}'.format(pUnit.childMinGreens, pUnit.myState.stateList,pUnit.stage.id)
        #           nStage = pUnit.stage
        #           while not nStage.id in pUnit.childMinGreens:
        #               pUnit.childUnits.pop(nStage.id, None)
        #               nStage = nStage.getNextStage()
        #           del pUnit.childUnits[nStage.id]
        #           # prune all downstream siblings
        #           for cUnit in pUnit.childUnits.values():
        #               # print '  prune ... stage-seq ... {} {}'.format(cUnit.myState.stateList, cUnit.stage.id)
        #               cUnit.myState.delUnit(cUnit)
        #       # debug
        #       if len(pUnit.childUnits) > 0:
        #           print 'surprise - pUnit.childUnits(len={}) has units!!!'.format(len(pUnit.childUnits))
        #           # pUnit.childUnits = []

        # self.jobIdx += 1
        return nStateExplored, nLinkExplored
    

    def genStateId(self, stateList):
        id = 0
        for i in range(len(stateList)):
            id = id*self.numJobBounds[i]+stateList[i]
        return id

    def printState(self, state):
        # retval = 'state: '+str(state.totalVal())+' '+str(state.id)+' '+str(state)
        retval = 'state: {} ({:05d}) {}'.format(state.totalVal(),state.id, state)
        if len(state.units) > 0:
            retval += " pStates:"
            for stageId in sorted(state.units.keys()):
                retval += ' {'+ str(stageId) + ': ' + str(state.units[stageId].pState)+'}'
        pstages = []
        vals = []
        ends = []
        allEnds = []
        stages = []
        jobs = []
        conns = []
        for stageId in sorted(state.units):
            unit = state.units[stageId]
            pstages.append(unit.pStageId)
            vals.append(unit.value)
            ends.append(unit.ends[unit.job.conn.idx])   #?
            allEnds.append(unit.ends.values())
            if unit.job:
                jobs.append(unit.job.id)
                stages.append(unit.stage.id)
                conns.append(unit.job.conn.idx)
            else:
                jobs.append(-1)
                stages.append(-1)
                conns.append(-1)

        retval += ' pstages:'+str(pstages)
        retval += ' stages:'+str(stages)
        retval += ' vals:'+str(vals)
        retval += ' ends:'+str(ends)
        retval += ' allEnds:'+str(allEnds)
        retval += ' jobs:'+str(jobs)
        retval += ' conns:'+str(conns)
        print(retval)

