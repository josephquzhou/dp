import sys
import json
import job as Job
import state as State
import stage as Stage
import stageManager as StageManager
import connection as Connection
import stateManager as StateManager
import stateManager2 as StateManager2
import random
import time

random.seed(30)

class DyProg():
    def __init__(self, data, old=False):
        # jobs
        self.NumJob = data['job']['NumJob']
        self.JobStart = data['job']['JobStart']
        self.JobEnd = data['job']['JobEnd']
        if 'Weight' in data['job']:
            self.JobWeight = data['job']['Weight']
        else:
            self.JobWeight = [2]*len(data['job']['JobStart'])
        if 'PressureWeight' in data['job']:
            self.JobPressureWeight = data['job']['PressureWeight']
        else:
            self.JobPressureWeight= [0.5]*len(data['job']['JobStart'])
        self.curConnIdx = data['job']['curConn']
        self.curStageId = data['job']['curStage']
        self.elapse = data['job']['elapse']

        # jobIdx: 0, 1, 2, ...
        self.jobs = dict()      # {jobIdx: jobObj}
        # connIdx: 0, 1, 2, ... (change sequence of conns)
        self.conns = dict()     # {connIdx: connObj}
        self.stageManager = StageManager.StageManager(data)
        self.init()
        if old:
            self.stateManager2 = StateManager2.StateManager(self.elapse,self.curConnIdx,
                self.stageManager.stages[self.curStageId], self.conns)
        else:
            self.stateManager = StateManager.StateManager(self.elapse,self.curConnIdx,
                self.stageManager.stages[self.curStageId], self.conns)
        self.solution = []

    # init self.jobs and self.conns
    def init(self):
        print("\ndp.init() ...\n")
        # note: only connections with jobs are added to self.conns
        jobIdx = 0
        for idx in range(len(self.NumJob)):
            nJobs = self.NumJob[idx]
            if nJobs > 0:
                jobs = []
                connection = self.stageManager.conns[idx] 
                jStart = 0
                prevEnd = 0
                for i in range(nJobs):
                    jobStart = prevEnd
                    jobEnd = jobStart + 1
                    job = Job.Job(jobIdx,self.JobStart[jobIdx], 
                        self.JobEnd[jobIdx],self.JobWeight[jobIdx],
                        self.JobPressureWeight[jobIdx],connection)
                    print(job.toString())
                    self.jobs[jobIdx] = job
                    jobs.append(job)
                    jStart = jobEnd + 1
                    prevEnd = jobEnd
                    jobIdx += 1
                # create all valid connections with jobs
                connection.addJobs(jobs)
                self.conns[idx] = connection
        # debug print conns
        for k in self.conns.keys():
            print(self.conns[k].toString())
            # print('idx:',k, self.conns[k].toString())
            

    def run(self, old=False):
        total_states = 0
        total_links = 0
        runStart = time.time()
        if old:
            runDur = 0
            while self.stateManager2.hasNewStates():
                runS = time.time()
                subtotal, nLinks = self.stateManager2.exploreNewStates()
                total_states += subtotal
                total_links += nLinks
                runDur += time.time() - runS
        else:
            runStart = time.time()
            total_states, total_links = self.stateManager.exploreStates()
            runDur = time.time() - runStart
            print('NumJob({}): {} connList:{}'.format(
                sum(self.NumJob),self.NumJob, 
                self.conns.keys()))
            print('numJob({}):{} stageList:{}'.format(
                sum(self.stateManager.numJob),self.stateManager.numJob,
                [x.id for x in self.stateManager.stageList]))

        print('total jobs: {}  total conns: {}'.format(sum(self.NumJob), len(self.conns)))
        print('total_explored_states: {}     total_links: {}'.format(total_states, total_links))
        print('total_run_duration: {:.3f} milliseconds'.format(runDur*1000))

    def getSolution(self,old=False):
        if old:
            self.stateManager2.getSolution(self.conns)
            return

        finalState, idx, sched = self.getFinalState()
        # sched = self.getBestSchedule(finalState, idx)
        # sched = list(reversed(finalState.pUnits[idx].schedule2))
        state = finalState
        # sIdx = idx
        for sIdx in sched:
            pState = state.units[sIdx].pState
            # set scheduled value to jobs
            job =  state.units[sIdx].job
            connIdx = job.conn.idx
            jobEnd =  state.units[sIdx].ends[connIdx]
            jobDur = job.end - job.start
            jobStart = jobEnd - jobDur
            job.setSchedule(jobStart, jobEnd,  state.units[sIdx].stage.id) #.stateStages[sIdx].id)
            print('{} - (conn={:2d},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
                sum(state.stateList), connIdx,
                state.units[sIdx].stage.id,
                state.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, state.units[sIdx].value))
            state = pState

        total_delay = 0
        total_value = 0.0
        for conn in sorted(self.conns):
            jobStr = 'conn:{}'.format(conn)
            for job in self.conns[conn].jobs: 
                delay = job.schedEnd - job.end
                total_delay += delay
                total_value += delay*job.weight*job.pressureWeight
                jobStr += '({} {} {} {} {}) '.format(job.schedStart,
                    job.schedEnd, job.schedEnd-job.schedStart, job.schedEnd,
                    job.schedStage)
            print(jobStr)
        print('total_delay: {}   total_value: {}'.format(total_delay, total_value))

    # due to stage-opt, it's possible to have more than one bottom level states 
    def getFinalState(self):
        fStates = []
        for state in reversed(self.stateManager.states):
            if sum(state.stateList) == self.stateManager.nJobs:
                fStates.append(state)
            else:
                break
        if len(fStates) > 1:
            print("There are {} final states!!!".format(len(fStates)))

        minVal = sys.maxsize
        minIdx = sys.maxsize
        minState = None
        for state in fStates:
            for k in state.units.keys():
                val = state.units[k].value
                if val < minVal:
                    minVal = val
                    minIdx = k
                    minState = state
        sched = self.getBestSchedule(minState,minIdx)
        print('\nbest_schedule:{} best_val:{}'.format(
            sched, minVal))
        return minState, minIdx, sched
        
    def getBestSchedule(self,finalState, stageId):
        sched = [stageId]
        pState = finalState.units[stageId].pState
        psIdx = finalState.units[stageId].pStageId
        while pState.id != 0: #psIdx != -1:
            sched.append(psIdx)
            idx = psIdx
            psIdx = pState.units[idx].pStageId
            pState = pState.units[idx].pState
        return sched

    def dpPrint(self):
        connDict = {}
        jobDict = {}
        for connIdx in sorted(self.conns):
            jobIds = [x.id for x in self.conns[connIdx].jobs]
            for job in self.conns[connIdx].jobs:
                jobDict[job.id] = {"start": job.start, "end":job.end, "connId":job.connId}
            connDict[connIdx] = {"jobs": jobIds, "min":self.conns[connIdx].min, 
                "max": self.conns[conn].max}
        print(json.dumps(connDict, indent=4))
        print(json.dumps(jobDict, indent=4))

