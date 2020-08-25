
import sys
import random

random.seed(30)

class ParentUnit():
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
		self.pUnits = {} 		# {stageId: ParentUnit object}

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
		if not stageId in self.pUnits:
			self.pUnits[stageId] = ParentUnit(pState,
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
			del state.pUnits[idx]
			del self.childStates[idx]

	def updateVal(self, elapse, curConnIdx, curStageId, stageId, pState):
		pruneSelf = False
		pruneAllSibs= False
		# pruneYoungSibs = False
		pUnit = self.pUnits[stageId]
		newJob = pUnit.job 
		connIdx = newJob.conn.idx
		connection = pUnit.conns[connIdx]
		nLinks = 0
		# special case for init state (e.g. [0,0,0])
		if pState.id == 0:
			pStage = pState.pUnits[curStageId].stage
			permitT, stage, stageStart = pStage.getPermitTime(
				elapse, pState, curStageId,
				stageId, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			delay, end = newJob.calcDelay(permitT)
			pUnit.stage = stage
			pUnit.stageStart = stageStart
			if curStageId == stageId:
				pUnit.ends = pState.pUnits[curStageId].ends.copy()
			pUnit.ends[connIdx] = end
			pUnit.value = delay
			pUnit.pStageId = curStageId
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
			# 		pUnit.stageStart,stage.min)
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
			for psIdx in pState.pUnits: 
				ppUnit = pState.pUnits[psIdx]
				pStage = ppUnit.stage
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

				if (ppUnit.value + delay) < minVal:
					minVal = ppUnit.value + delay
					minIdx =  psIdx
					minEnd = end
					minPermitT = permitT
					minStage = stage
					minStageStart = stageStart
				nLinks += 1

			if minVal < sys.maxint:
				pUnit.stage = minStage
				pUnit.stageStart = minStageStart
				if minIdx == minStage.id:
					pUnit.ends = pState.pUnits[minIdx].ends.copy()
				pUnit.ends[connIdx] = minEnd
				pUnit.value = minVal
				pUnit.pStageId = minIdx
				# min-green heuristic
				if stageId == minIdx and end < minStageStart + minStage.min:
					pruneAllSibs = True
			else:
				pruneSelf = True
		# return pruneSelf, pruneAllSibs, pruneYoungSibs, nLinks
		return pruneSelf, pruneAllSibs, nLinks





