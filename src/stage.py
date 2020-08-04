import connection as Connection

class Stage():
	def __init__(self,id,min,max,sfr,startup,setup,connObjList,skip):
		self.id = id
		self.min = min
		self.max = max
		self.sfr = sfr
		self.startup = startup
		self.conns = connObjList
		for conn in self.conns:
			conn.addStage(self)
		self.skippable = skip
		self.clearance = setup
		self.nextStage = None

	def setNextStage(self, next):
		self.nextStage = next

	def isSkipable(self):
		return self.skippable

# class BetweenStage():
# 	def __init__(self, id, fromStage, toStage, clearanceTime):
# 		self.id = id
# 		self.fromStage = fromStage
# 		self.toStage = toStage
# 		self.clearanceTime = clearanceTime

class StageManager():
	def __init__(self, data):
		self.conns = self.createConnections(len(data['job']['NumJob']))
		connsList = data['phase']['connsList']
		mins = data['phase']['mins']
		maxs = data['phase']['maxs']
		sfrs = data['phase']['sfrs']
		startups = data['phase']['startups']
		setups = data['phase']['setups']
		skips = data['phase']['skips']
		stageOrder = data['phase']['stageOrder']

		# # connsList = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
		# connsList = [[9,12],[10,11,12],[7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
		# # mins = [23, 0, 0, 100, 0, 120]
		# mins = [23, 0, 0, 100, 0, 50]
		# maxs = [43,10,10,600,10,300]
		# # mins = [2, 2, 2, 2, 2, 2]
		# # maxs = [4, 4, 4, 4, 4, 4]
		# sfrs = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
		# startups = [20, 20, 20, 20, 20, 20]
		# setups = [60, 0, 0, 60, 0, 60]
		# # setups = [30, 30, 30, 30, 30, 30]
		# skips = [True, True, True, False, True, False]
		# stageOrder = [1,2,3,4,5,0]
		self.stages = self.createStages(self.conns, connsList, mins, maxs, sfrs, startups, setups,skips, stageOrder)

		# self.BetweenStage = self.createBetweenStages(self.stages)

		# self.startStage = self.stages[5]
		# self.startConn = self.conns[3]

	def createConnections(self, nConn):
		conns = {}
		for i in range(nConn):
			conn = Connection.Connection(i)
			conns[i] = conn
		return conns

	def createStages(self, conns, connList, mins, maxs, sfrs, startups, setups, skips, stageOrder):
		stages = {}
		for i in range(len(connList)):
		# for i in stageOrder:
			stage = self.createStage(conns, stageOrder[i], connList[i], mins[i],
				maxs[i], sfrs[i], startups[i], setups[i], skips[i])
			stages[stageOrder[i]] = stage
			print 'stage - id:{}\tmin:{}\tmax:{}\tstartup:{}\tclearance:{}\tskip:{}\tconnIdxs:{}'.format(
				stage.id, stage.min, stage.max, stage.startup, stage.clearance,
				stage.skippable, [conn.idx for conn in stage.conns])

		for idx in range(len(stageOrder)):
			nextIdx = idx + 1
			if nextIdx == len(stageOrder):
				nextIdx = 0
			s = stageOrder[idx]
			s1 = stageOrder[nextIdx]
			print 'stageSeq: {}->{}'.format(s,s1)
			stages[s].setNextStage(stages[s1])
		return stages

	def createStage(self, conns, stageId, connIds, min,max,sfr,startup,setup,skip):
		stageConns = []
		for id in connIds:
			stageConns.append(conns[id])
		return Stage(stageId,min,max,sfr,startup,setup,stageConns,skip)
		



