
import sys

class Connection():
    def __init__(self, idx, hasJob):
        self.idx = idx
        self.hasJob = hasJob
        self.jobs = []
        self.stages = {}    # {stage.id: stage_obj}
        # cycleStages: excluding kippable stages for this cycle
        self.cycleStages = {}   # {stage.id: stage_obj}

    def addJobs(self, jobs):
        self.jobs = jobs
        assert self.hasJob == True

    def addStage(self, stage):
        self.stages[stage.id] = stage
        if not stage.skippable:
            self.cycleStages[stage.id] = stage
        # print("OOOO conn:{} stage:{}".format(self.idx, stage.id))

    def getStage(self, id):
        return self.stages[id]

    def getPermitTime(self, elapse, pState, pCIdx, cIdx, conn, firstPhase=False):
        # print '    JJJJJ: pCIdx:{} cIdx:{} pState.ends:{}'.format(pCIdx,cIdx,pState.ends[pCIdx])
        pStage = pState.stateStages[pCIdx]
        stage = pStage # as return val
        # same stage
        if conn in pStage.conns:
            if firstPhase:
                t = 0
                stageStart = -elapse

            # elif cIdx == pCIdx:
            #   t = pState.ends[pCIdx][cIdx]
            else:
                # different conns belong to the same stage
                if pState.ends[pCIdx][cIdx] == 0:
                    # for curStage, stageStart can be negative
                    # t = pState.stateStageStarts[pCIdx] + pStage.startup
                    t = max(0, pState.stateStageStarts[pCIdx] + pStage.startup)
                else:
                    t = pState.ends[pCIdx][cIdx]
                # else:
                    # t = pState.stateStageStarts[pCIdx] + pStage.startup
                stageStart = pState.stateStageStarts[pCIdx]
        else:
            if firstPhase:
                t = max(0, pStage.min - elapse) + pStage.clearance
            else:
                jobEnd = 0
                for idx in range(len(pState.ends[pCIdx])):
                    if pState.ends[pCIdx][idx] > jobEnd:
                        jobEnd = pState.ends[pCIdx][idx]
                t = max(jobEnd, pState.stateStageStarts[pCIdx] + pStage.min) + pStage.clearance
            stage = pStage.getNextStage()
            while not conn in stage.conns:
                t += stage.min + stage.clearance
                stage = stage.getNextStage()
            stageStart = t
            t += stage.startup
        return t, stage, stageStart


    def getPermitTime2(self, elapse, pState, pCIdx, cIdx, conn, firstPhase=False):
        # print('    JJJJJ: pCIdx:{} cIdx:{} pState.ends:{}'.format(pCIdx,cIdx,pState.ends[pCIdx]))
        for pIdx, pUnit in pState.units:

            pUnit = pSate.units[pCIdx]
        for pStageId, pStage in pUnit.stages:
            # pStage = pState.stateStages[pCIdx]
            stage = pStage # as return val
            # same stage
            if conn in pStage.conns:
                if firstPhase:
                    t = 0
                    stageStart = -elapse

                # elif cIdx == pCIdx:
                #   t = pState.ends[pCIdx][cIdx]
                else:
                    # different conns belong to the same stage
                    if pState.ends[pCIdx][cIdx] == 0:
                        # for curStage, stageStart can be negative
                        # t = pState.stateStageStarts[pCIdx] + pStage.startup
                        t = max(0, pState.stateStageStarts[pCIdx] + pStage.startup)
                    else:
                        t = pState.ends[pCIdx][cIdx]
                    # else:
                        # t = pState.stateStageStarts[pCIdx] + pStage.startup
                    stageStart = pState.stateStageStarts[pCIdx]
            else:
                if firstPhase:
                    t = max(0, pStage.min - elapse) + pStage.clearance
                else:
                    jobEnd = 0
                    for idx in range(len(pState.ends[pCIdx])):
                        if pState.ends[pCIdx][idx] > jobEnd:
                            jobEnd = pState.ends[pCIdx][idx]
                    t = max(jobEnd, pState.stateStageStarts[pCIdx] + pStage.min) + pStage.clearance
                stage = pStage.getNextStage()
                while not conn in stage.conns:
                    t += stage.min + stage.clearance
                    stage = stage.getNextStage()
                stageStart = t
                t += stage.startup
            return t, stage, stageStart
    # required to use connObj as dict key
    # def __hash__(self):
    #   return hash(self.idx)

    def toString(self):
        return 'conn - idx:{} #jobs:{} jobIdxs:{} stageIds:{} cycleStageIds:{}'. \
            format(self.idx, len(self.jobs), 
                [job.id for job in self.jobs],
                list(self.stages), list(self.cycleStages))
