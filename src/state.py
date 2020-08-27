
import sys
import random

random.seed(30)

class StateUnit():
	def __init__(self, pState, stage=None, stageConnsList=[], job=None):
		self.pState = pState
		self.stage = stage
		self.job = job

		self.stageStart = 0
		self.value = -1
		self.pStageId = -1

		self.conns = {}		# {connIdx: connObj}
		self.ends = {}		# {connIdx: end}
		# print 'stage:{} stageConnsList:{}'.format(stage.id, stageConnsList)
		for conn in stageConnsList:
			self.conns[conn.idx] = conn
			self.ends[conn.idx] = 0

class State():
# class State(object):
	def __init__(self,id,stateList,jobs=set()):
		self.id = id
		self.stateList = stateList
		self.jobs = jobs

		self.childStates = {}	# {stageId: cState}
		self.units = {} 		# {stageId: StateUnit object}

	# def __eq__(self, other): 
		# return self.id == other.id

	def __repr__(self):
		retvl = str(self.stateList)
		return retvl

	# def __hash__(self):
	# 	return hash(self.stateList)

	def totalVal(self):
		return sum(self.stateList)

	def addParentState(self, stage, connList, pState,job=None):
		stageId = stage.id
		if not stageId in self.units:
			self.units[stageId] = StateUnit(pState,
				stage,connList,job)
			pState.childStates[stageId] = self

	def removeLinks(self, stageId, linkSelf = False):
		removeList = []
		if linkSelf:
			removeList.append(stageId)
		else:
			for idx in self.childStates:
				if not idx == stageId:
					removeList.append(idx)
		for idx in removeList:
			state = self.childStates[idx]
			# print '      prune link: {}-({})>{}'.format(self.stateList,idx,state.stateList)
			del state.units[idx]
			del self.childStates[idx]

	def updateVal(self, elapse, curConnIdx, curStageId, stageId, pState):
		pruneSelf = False
		pruneAllSibs= False
		# pruneYoungSibs = False
		unit = self.units[stageId]
		newJob = unit.job 
		connIdx = newJob.conn.idx
		connection = unit.conns[connIdx]
		nLinks = 0
		# special case for init state (e.g. [0,0,0])
		if pState.id == 0:
			pStage = pState.units[curStageId].stage
			permitT, stage, stageStart = pStage.getPermitTime(
				elapse, pState, curStageId,
				stageId, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			delay, end = newJob.calcDelay(permitT)
			unit.stage = stage
			unit.stageStart = stageStart
			if curStageId == stageId:
				unit.ends = pState.units[curStageId].ends.copy()
			unit.ends[connIdx] = end
			unit.value = delay
			unit.pStageId = curStageId
			# max-green heuristic
			if end > stageStart + stage.max:
				# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
				# 	pState.stateList,stageId,self.stateList,stage.id,end,
				# 	stageStart,stage.max)
				pruneSelf = True
			# min-green heuristic
			elif stageId == curStageId and end < stageStart + stage.min:
				pruneAllSibs = True

			# elif curConnIdx != stageId and end < stage.min - elapse:
			# 	print '   stage-seq - {}-({})>{} job_end:{} < stage_start:{} + stage_min:{}'.format(
			# 		pState.stateList,stageId,self.stateList,end,
			# 		unit.stageStart,stage.min)
			# 	pruneYoungSibs = True
			nLinks += 1

		# normal case
		else:
			minVal = sys.maxint
			minIdx = sys.maxint
			minEnd = 0
			minPermitT = 0
			minStage = None
			minStageStart = 0
			# for psIdx in sorted(pState.pUnits.keys()): 
			for psIdx in pState.units: 
				pUnit = pState.units[psIdx]
				pStage = pUnit.stage
				permitT, stage, stageStart = pStage.getPermitTime(0, pState, psIdx, 
					stageId,
					connection)
				# print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
					# psIdx, self.stateList, permitT, stageStart, pStage.id, stage.id)
				delay, end = newJob.calcDelay(permitT)

				# max-green heuristic
				if end > stageStart + stage.max:
					# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
						# pState.stateList,stageId,self.stateList,stage.id,end,
						# stageStart,stage.max)
					nLinks += 1
					continue

				if (pUnit.value + delay) < minVal:
					minVal = pUnit.value + delay
					minIdx =  psIdx
					minEnd = end
					minPermitT = permitT
					minStage = stage
					minStageStart = stageStart
					# min-green: having problem!
					# if stageId == minIdx and end < minStageStart + minStage.min:
					# 	pruneAllSibs = True
					# 	break
				nLinks += 1
			if minVal < sys.maxint:
				unit.stage = minStage
				unit.stageStart = minStageStart
				if minIdx == minStage.id:
					unit.ends = pState.units[minIdx].ends.copy()
				unit.ends[connIdx] = minEnd
				unit.value = minVal
				unit.pStageId = minIdx
				# min-green heuristic
				if stageId == minIdx and end < minStageStart + minStage.min:
					pruneAllSibs = True
			else:
				pruneSelf = True
		# return pruneSelf, pruneAllSibs, pruneYoungSibs, nLinks
		return pruneSelf, pruneAllSibs, nLinks





