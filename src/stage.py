import connection as Connection

class Stage():
    def __init__(self,id,min,max,sfr,startup,setup,connObjList,skip):
        self.id = id
        self.min = min
        self.max = max
        self.sfr = sfr
        self.startup = startup
        self.skippable = skip
        self.conns = connObjList
        self.cycleConns = []
        for conn in connObjList:
            if conn.hasJob:
                self.cycleConns.append(conn)
        # print("JJJJ stageId: {} conns: {}".format(id, connObjList))
        for conn in self.conns:
            conn.addStage(self)

        self.clearance = setup
        self.nextStage = None
        self.jobs = []
        # self.initJobs()

    def initJobs(self):
        for conn in self.conns:
            for job in conn.jobs:
                self.jobs.append(job)
        self.jobs.sort(key=lambda x: x.start)
        # print self.printJobs()


    def getPermitTimeSameStage(self, elapse, pUnit, stageId, conn, job, firstPhase):
        # print 'in getPermitTimeSameStage'
        pStage = pUnit.stage
        connIdx = conn.idx
        if firstPhase:
            t = 0
            stageStart = -elapse
        # elif connIdx == pConnIdx:
        #   t = pUnit.ends[pConnIdx]
        else:
            # different conns belong to the same stage
            # if connIdx in pState.pUnits.keys():
            #   t = pState.pUnits[stageId].end
            # else:
            #   t = pUnit.stageStart + pStage.startup
            if pUnit.ends[connIdx] == 0:
                t = pUnit.stageStart + pStage.startup
            else:
                t = pUnit.ends[connIdx]
            stageStart = pUnit.stageStart
        unitEnds = pUnit.ends.copy()
        value, start, end = job.calcValue(t)
        if start > stageStart + pStage.max:
            return self.getPermitTimeDiffStage(elapse, pUnit, conn, job, firstPhase)
        return t, pStage, stageStart, value, start, end, unitEnds

    def getPermitTimeDiffStage(self, elapse, pUnit, stageId, conn, job, cUnit, firstPhase):
        # print 'in getPermitTimeDiffStage'
        # init unitEnds
        unitEnds = cUnit.ends.copy()    # get the default
        for conn in cUnit.conns.values():
            if conn.idx in pUnit.ends: 
                unitEnds[conn.idx] = pUnit.ends[conn.idx]
        cStage = pUnit.stage
        nStage = cStage.getNextStage()
        if conn in cStage.conns and conn in nStage.conns:
            # overlap connection. 
            # note: it's ok even conn's stage is not nStage ?? 
            #       I think I will update cUnit's stage
            print(' pUnit.maxouts[{}]: {}'.format(conn.idx, pUnit.maxouts[conn.idx]))
            print(' cStage - ends:{} stageStart:{}'.format(pUnit.ends, pUnit.stageStart))
            t = pUnit.ends[conn.idx]
            stageStart = t
            stage = nStage

            # for conn in cUnit.conns.values():
            #   if conn in cStage.conns:
            #       connIdx = conn.idx
            #       unitEnds[connIdx] = pUnit.ends[connIdx]
            #   else:
            #       unitEnds[connIdx] = 0

            # debug
            if t == 0:
                print(' surprise surprise surprise!!!')
                print('cStageId:{} nStageId:{} connIdx:{}'.format(cStage.id,nStage.id,conn.idx))
                exit()
        else:
            if firstPhase:
                t = max(0, cStage.min - elapse) + cStage.clearance
            else:
                jobEnd = 0
                for connIdx, end in pUnit.ends.items():
                    # if end > jobEnd and not pUnit.conns[connIdx] in nStage.conns:
                    if end > jobEnd:
                        jobEnd = end
                t = max(jobEnd, pUnit.stageStart + cStage.min) + cStage.clearance
                print('   t:{} jobEnd:{} pUnit.stageStart:{} pUnit.ends:{} cStage.min:{}'.format(t, jobEnd, pUnit.stageStart, pUnit.ends, cStage.min))
                # t = min(pUnit.stageStart+cStage.max, max(jobEnd, pUnit.stageStart + cStage.min)) + cStage.clearance
            # print 'stage {} --> stage {}'.format(cStage.id, cUnit.stage.id)
            # for conn in cUnit.conns.values():
            #   if conn in cStage.conns and conn in pUnit.conns.values():
            #       unitEnds[conn.idx] = max(pUnit.ends[conn.idx], t+cStage.startup)
            #       print '11 unitEnds[{}]={}'.format(conn.idx, unitEnds[conn.idx])
            #   else:
            #       unitEnds[conn.idx] = 0
            #       print '22 unitEnds[{}]={}'.format(conn.idx, unitEnds[conn.idx])

            while not stageId == nStage.id: 
            # while not conn in nStage.conns:
                print('   stage {} --> stage {}'.format(cStage.id, nStage.id))
                for conn in cUnit.conns.values():
                    if conn in nStage.conns:
                        if unitEnds[conn.idx] == 0:
                            unitEnds[conn.idx] = t+nStage.startup
                        print('   33 unitEnds[{}]={}'.format(conn.idx, unitEnds[conn.idx]))
                    else:
                        unitEnds[conn.idx] = 0
                        print('   44 unitEnds[{}]={}'.format(conn.idx, unitEnds[conn.idx]))
                t += nStage.min + nStage.clearance
                nStage = nStage.getNextStage()

            print('   stage {} --> stage {}'.format(cStage.id, nStage.id))
            for conn in cUnit.conns.values():
                # if conn in nStage.conns and conn in pUnit.conns.values():
                if conn in nStage.conns:
                    if unitEnds[conn.idx] == 0:
                        unitEnds[conn.idx] = t+nStage.startup
                    print('   55 unitEnds[{}]={}'.format(conn.idx, unitEnds[conn.idx]))
                else:
                    unitEnds[conn.idx] = 0
                    print('   66 unitEnds[{}]={}'.format(conn.idx, unitEnds[conn.idx]))
            stage = nStage
            # temp hack to match surtrac
            # if pUnit.maxout:
            #   t += pUnit.maxoutVal
            stageStart = t
            t += stage.startup
        value, start, end = job.calcValue(t)
        return t, stage, stageStart, value, start, end, unitEnds

    def getJobTime(self, elapse, pUnit, stageId, conn, job, cUnit, firstPhase=False):
        pStage = pUnit.stage
        pStageId = pStage.id
        stage = None
        connIdx = conn.idx
        # same stage: 
        if stageId == pUnit.stage.id and not pUnit.maxouts[connIdx]:
        # if conn in pUnit.stage.conns and not pUnit.maxouts[connIdx]:
            return self.getPermitTimeSameStage(elapse, pUnit, stageId, conn, job, firstPhase)
        else:
            return self.getPermitTimeDiffStage(elapse, pUnit, stageId, conn, job, cUnit, firstPhase)

    # def getPermitTimeOld(self, elapse, pUnit, stageId, conn, firstPhase=False):
    #   # print '    JJJJJ: cIdx:{} pState.ends:{}'.format(connIdx,pState.pUnits[pStageId].ends)
    #   # pUnit = pState.units[pStageId]
    #   pStage = pUnit.stage
    #   pStageId = pStage.id
    #   stage = None
    #   connIdx = conn.idx
    #   # same stage: 
    #   if stageId == pStageId and not pUnit.maxout:
    #       if firstPhase:
    #           t = 0
    #           stageStart = -elapse
    #       # elif connIdx == pConnIdx:
    #       #   t = pUnit.ends[pConnIdx]
    #       else:
    #           # different conns belong to the same stage
    #           # if connIdx in pState.pUnits.keys():
    #           #   t = pState.pUnits[stageId].end
    #           # else:
    #           #   t = pUnit.stageStart + pStage.startup
    #           if pUnit.ends[connIdx] == 0:
    #               t = pUnit.stageStart + pStage.startup
    #           else:
    #               t = pUnit.ends[connIdx]
    #           stageStart = pUnit.stageStart
    #       stage = pStage
    #   # diff stages: 1) connIdx in cStage and nStage (no clearance time) 2) others
    #   else:
    #       cStage = pStage
    #       nStage = cStage.getNextStage()
    #       if conn in cStage.conns and conn in nStage.conns:
    #           ###### to-do
    #           print ' surprise surprise surprise!!!'
    #           print 'pStageId:{} stageId:{} connIdx:{}'.format(pStageId,stageId,connIdx)
    #           exit()
    #       else:
    #           if firstPhase:
    #               t = max(0, cStage.min - elapse) + cStage.clearance
    #           else:
    #               jobEnd = 0
    #               for end in pUnit.ends.values():
    #                   if end > jobEnd:
    #                       jobEnd = end
    #               t = max(jobEnd, pUnit.stageStart + cStage.min) + cStage.clearance
    #               # t = min(pUnit.stageStart+cStage.max, max(jobEnd, pUnit.stageStart + cStage.min)) + cStage.clearance
    #           while not stageId == nStage.id: 
    #           # while not conn in stage.conns:
    #               t += nStage.min + nStage.clearance
    #               nStage = nStage.getNextStage()
    #           stage = nStage
    #           # temp hack to match surtrac
    #           # if pUnit.maxout:
    #           #   t += pUnit.maxoutVal
    #           stageStart = t
    #           t += stage.startup
    #   # print 't:{} stage:{} stageStart:{}'.format(t,stage.id,stageStart)
    #   return t, stage, stageStart

    def getNextStage(self):
        nStage = self.nextStage
        while nStage.isSkipable():
            nStage = nStage.nextStage
        return nStage

    def setNextStage(self, next):
        self.nextStage = next

    def isSkipable(self):
        return self.skippable

    def printJobs(self):
        retval = 'stage:{}'.format(self.id)
        for job in self.jobs:
            retval += ' (job: {}, st:{}, conn:{})'.format(
                job.id, job.start,job.conn.idx)
        return retval

    def toString(self):
        return 'stage - id:{}\tmin:{}\tmax:{}\tstartup:{}\tclearance:{}\tskip:{}\tconnIdxs:{}\tcycleConnIdxs:{}'.format(
                self.id, self.min, self.max, self.startup, self.clearance,
                self.skippable, [conn.idx for conn in self.conns],
                [conn.idx for conn in self.cycleConns])

# class BetweenStage():
#   def __init__(self, id, fromStage, toStage, clearanceTime):
#       self.id = id
#       self.fromStage = fromStage
#       self.toStage = toStage
#       self.clearanceTime = clearanceTime

class StageManager():
    def __init__(self, data):
        # create conns before stages
        self.conns = self.createConnections(data['job']['NumJob'])
        connsList = data['phase']['connsList']
        mins = data['phase']['mins']
        maxs = data['phase']['maxs']
        sfrs = data['phase']['sfrs']
        startups = data['phase']['startups']
        setups = data['phase']['setups']
        skips = data['phase']['skips']
        stageOrder = data['phase']['stageOrder']

        self.stages = self.createStages(self.conns, connsList, mins, maxs, sfrs, startups, setups,skips, stageOrder)

        # self.BetweenStage = self.createBetweenStages(self.stages)

        # self.startStage = self.stages[5]
        # self.startConn = self.conns[3]

    def createConnections(self, NumJob):
        nConn = len(NumJob)
        conns = {}
        for i in range(nConn):
            hasJob = NumJob[i] > 0
            conn = Connection.Connection(i,hasJob)
            conns[i] = conn
        return conns

    def createStages(self, conns, connList, mins, maxs, sfrs, startups, setups, skips, stageOrder):
        stages = {}
        for i in range(len(connList)):
        # for i in stageOrder:
            stage = self.createStage(conns, stageOrder[i], connList[i], mins[i],
                maxs[i], sfrs[i], startups[i], setups[i], skips[i])
            stages[stageOrder[i]] = stage
            print (stage.toString())

        for idx in range(len(stageOrder)):
            nextIdx = idx + 1
            if nextIdx == len(stageOrder):
                nextIdx = 0
            s = stageOrder[idx]
            s1 = stageOrder[nextIdx]
            print('stageSeq: {}->{}'.format(s,s1))
            stages[s].setNextStage(stages[s1])
        return stages

    def createStage(self, conns, stageId, connIds, min,max,sfr,startup,setup,skip):
        stageConns = []
        for id in connIds:
            stageConns.append(conns[id])
        return Stage(stageId,min,max,sfr,startup,setup,stageConns,skip)
        



