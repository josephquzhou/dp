import connection as Connection
import stage as Stage

class StageManager():
    def __init__(self, data):
        print("\nStageManager.__init__() ...\n")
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
        return Stage.Stage(stageId,min,max,sfr,startup,setup,stageConns,skip)
        



