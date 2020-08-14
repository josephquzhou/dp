
import sys
import random

random.seed(30)

class ParentUnit():
	def __init__(self, pState, stage=None, connection=None, job=None):
		self.pState = pState
		self.stage = stage
		self.connection = connection
		self.job = job

		self.stageStart = 0
		self.end = 0
		self.value = -1
		self.schedule = []
		self.schedule2 = []
		self.lock = False

class State(object):
	def __init__(self,stateList):
		self.stateList = stateList

		self.childStates = {}	#{connIdx, cState}
		self.pUnits = {} 		# {connIdx: ParentUnit object}

	def __eq__(self, other): 
		if not isinstance(other, State):
			return False
		return self.stateList == other.stateList

	def __repr__(self):
		retvl = str(self.stateList)
		return retvl

	# def __hash__(self):
	# 	return hash(self.stateList)

	def getVal(self, idx):
		return self.stateList[idx]

	def addVal(self,idx,x):
		self.stateList[idx] += x

	def totalVal(self):
		return sum(self.stateList)

	def addParentState(self, connIdx, pState, connection=None,job=None):
		if not connIdx in self.pUnits.keys():
			self.pUnits[connIdx] = ParentUnit(pState,None,connection,job)
			pState.childStates[connIdx] = self

	# def removePUnit(self, connIdx, linkSelf = False):
	def removeLinks(self, connIdx, linkSelf = False):
		removeList = []
		if linkSelf:
			removeList.append(connIdx)
		else:
			for idx, state in self.childStates.iteritems():
				if not idx == connIdx:
					removeList.append(idx)
		for idx in removeList:
			state = self.childStates[idx]
			# print '      prune link: {}-({})>{}'.format(self.stateList,idx,state.stateList)
			del state.pUnits[idx]
			del self.childStates[idx]

	def updateVal(self, elapse, curConnIdx, connIdx, pState):
		pruneSelf = False
		# pruneYoungSibs = False
		connection = self.pUnits[connIdx].connection
		newJob = self.pUnits[connIdx].job 
		nLinks = 0
		# special case for init state (e.g. [0,0,0])
		if sum(pState.stateList) == 0:
			pConnection = pState.pUnits[curConnIdx].connection
			permitT, stage, stageStart = pConnection.getPermitTime(elapse, pState,
				pConnection.idx, connIdx, connection, True)
			# permitT, stage, stageStart = pConnection.getPermitTime(elapse, pState,
			# 	0, connIdx, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			delay, end = newJob.calcDelay(permitT)
			pUnit = self.pUnits[connIdx]
			pUnit.stage = stage
			pUnit.stageStart = stageStart
			pUnit.end = end
			pUnit.value = delay
			# pUnit.schedule = list(pState.pUnits[connIdx].schedule)
			pUnit.schedule.append(connIdx)
			pUnit.schedule2.append(stage.id)
			if end < stage.min - elapse:
				pState.pUnit[connIdx].lock = True
			# if curConnIdx == connIdx and end < stage.min - elapse:
				# print '   min-green - {}-({})>{} job_end:{} < stage_start:{} + stage_min:{}'.format(
					# pState.stateList,connIdx,self.stateList,end,
					# pUnit.stageStart,stage.min)
				# pruneAllSibs = True
			# elif curConnIdx == connIdx and end > pUnit.stageStart + stage.max - elapse:
			if connIdx == curConnIdx:
				if end > stageStart + stage.max - elapse:
					# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
					# 	pState.stateList,connIdx,self.stateList,stage.id,end,
					# 	stageStart,stage.max)
					pruneSelf = True
			else:
				if end > stageStart + stage.max:
					print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
						pState.stateList,connIdx,self.stateList,stage.id,end,
						stageStart,stage.max)
					pruneSelf = True
			# elif end > pUnit.stageStart + stage.max - elapse:
				# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
				# 	pState.stateList,connIdx,self.stateList,stage.id,end,
				# 	pState.pUnits[ pcIdx].stageStart,stage.max)
				# pruneSelf = True
			# elif curConnIdx != connIdx and end < stage.min - elapse:
			# 	print '   stage-seq - {}-({})>{} job_end:{} < stage_start:{} + stage_min:{}'.format(
			# 		pState.stateList,connIdx,self.stateList,end,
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
			for  pcIdx in sorted(pState.pUnits.keys()): 
				ppUnit = pState.pUnits[ pcIdx]
				if ppUnit.lock:
					continue
				parentConn = ppUnit.connection
				parentStage = ppUnit.stage
				permitT, stage, stageStart = parentConn.getPermitTime(0, pState,  pcIdx, connIdx,
					connection)
				delay, end = newJob.calcDelay(permitT)

				# max-green heuristic
				if end > stageStart + stage.max:
					# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
					# 	pState.stateList,connIdx,self.stateList,stage.id,end,
					# 	pState.pUnits[ pcIdx].stageStart,stage.max)
					nLinks += 1
					continue

				# if stage is ppUnit.stage and end < stageStart + stage.min:
				if connIdx ==  pcIdx and end < stageStart + stage.min:
					# print '   min-green - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
					# 	pState.stateList,connIdx,self.stateList,stage.id, end,
					# 	ppUnit.stageStart,stage.min)
					ppUnit.lock = True

				if (ppUnit.value + delay) < minVal:
					minVal = ppUnit.value + delay
					minIdx =  pcIdx
					minEnd = end
					minPermitT = permitT
					minStage = stage
					minStageStart = stageStart
				nLinks += 1
				# min-green heuristic
				# if connIdx ==  pcIdx and end < stageStart + stage.min:
				# 	pruneAllSibs = True
				# 	break

				# if connIdx ==  pcIdx and end < stageStart + stage.min:
				# # if connIdx ==  pcIdx and end < pState.pUnits[ pcIdx].stageStart + stage.min:
				# 	# print '   min-green - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
				# 	# 	pState.stateList,connIdx,self.stateList,stage.id, end,
				# 	# 	pState.pUnits[ pcIdx].stageStart,stage.min)
				# 	pruneAllSibs = True
				# 	break
				# elif connIdx !=  pcIdx and end < pState.pUnits[ pcIdx].stageStart + stage.min:
				# 	print '   stage-seq - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
				# 		pState.stateList,connIdx,self.stateList,stage.id, end,
				# 		pState.pUnits[ pcIdx].stageStart,stage.min)
				# 	pruneYoungSibs = True
				# 	break

			if minVal < sys.maxint:
				pUnit = self.pUnits[connIdx]
				pUnit.stage = minStage
				pUnit.stageStart = minStageStart
				pUnit.end = minEnd
				pUnit.value = minVal
				pUnit.schedule = list(pState.pUnits[minIdx].schedule)
				pUnit.schedule.append(connIdx)
				pUnit.schedule2 = list(pState.pUnits[minIdx].schedule2)
				pUnit.schedule2.append(minStage.id)
				# if connIdx == minIdx and end < minStageStart + minStage.min:
				# 	pruneAllSibs = True
			else:
				pruneSelf = True
		# return pruneSelf, pruneAllSibs, pruneYoungSibs, nLinks
		return pruneSelf, nLinks





