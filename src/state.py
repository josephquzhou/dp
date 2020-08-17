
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
		self.schedule = []
		self.schedule2 = []
		self.lock = False

		self.conns = {}		# {connIdx: connObj}
		self.ends = {}		# {connIdx: end}
		# print 'stage:{} stageConnsList:{}'.format(stage.id, stageConnsList)
		for conn in stageConnsList:
			self.conns[conn.idx] = conn
			self.ends[conn.idx] = 0

class State(object):
	def __init__(self,id,stateList,jobs=set()):
		self.id = id
		self.stateList = stateList
		self.jobs = jobs

		self.childStates = {}	#{connIdx, cState}
		self.pUnits = {} 		# {connIdx: ParentUnit object}

	def __eq__(self, other): 
		if not isinstance(other, State):
			return False
		return self.id == other.id
		# return self.stateList == other.stateList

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

	def addParentState(self, stage, connList, pState,job=None):
		stageId = stage.id
		if not stageId in self.pUnits.keys():
			self.pUnits[stageId] = ParentUnit(pState,
				stage,connList,job)
			pState.childStates[stageId] = self
	# def addParentState(self, connIdx, pState, connection=None,job=None):
	# 	if not connIdx in self.pUnits.keys():
	# 		self.pUnits[connIdx] = ParentUnit(pState,None,connection,job)
	# 		pState.childStates[connIdx] = self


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

	def updateVal(self, elapse, curConnIdx, curStageId, stageId, pState):
		pruneSelf = False
		# pruneYoungSibs = False
		newJob = self.pUnits[stageId].job 
		connIdx = newJob.conn.idx
		connection = self.pUnits[stageId].conns[connIdx]
		nLinks = 0
		# special case for init state (e.g. [0,0,0])
		if sum(pState.stateList) == 0:
			pStage = pState.pUnits[curStageId].stage
			# pConnection = pState.pUnits[curStageId].conns[curConnIdx]
			permitT, stage, stageStart = pStage.getPermitTime(
				elapse, pState, curStageId,
				stageId,connection.idx, connection, True)
			# permitT, stage, stageStart = pConnection.getPermitTime(elapse, pState,
			# 	0, stageId, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			delay, end = newJob.calcDelay(permitT)
			pUnit = self.pUnits[stageId]
			pUnit.stage = stage
			pUnit.stageStart = stageStart
			if curStageId == stageId:
				pUnit.ends = pState.pUnits[curStageId].ends.copy()
			pUnit.ends[connIdx] = end
			pUnit.value = delay
			pUnit.schedule.append(stageId)
			pUnit.schedule.append(connection.idx)
			pUnit.schedule2.append(stage.id)
			# if end < stage.min - elapse:
			# 	pState.pUnit[stageId].lock = True

			# if curConnIdx == stageId and end < stage.min - elapse:
			# 	print '   min-green - {}-({})>{} job_end:{} < stage_start:{} + stage_min:{}'.format(
			# 		pState.stateList,stageId,self.stateList,end,
			# 		pUnit.stageStart,stage.min)
			# 	pruneAllSibs = True
			# elif curConnIdx == stageId and end > pUnit.stageStart + stage.max - elapse:

			if stageId == curStageId:
				if end > stageStart + stage.max - elapse:
					# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
					# 	pState.stateList,stageId,self.stateList,stage.id,end,
					# 	stageStart,stage.max)
					pruneSelf = True
			else:
				if end > stageStart + stage.max:
					# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
					# 	pState.stateList,stageId,self.stateList,stage.id,end,
					# 	stageStart,stage.max)
					pruneSelf = True

			# elif end > pUnit.stageStart + stage.max - elapse:
				# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
				# 	pState.stateList,stageId,self.stateList,stage.id,end,
				# 	pState.pUnits[ pcIdx].stageStart,stage.max)
				# pruneSelf = True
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
			for pcIdx in sorted(pState.pUnits.keys()): 
				ppUnit = pState.pUnits[pcIdx]
				if ppUnit.lock:
					continue
				# parentConn = ppUnit.connection
				parentStage = ppUnit.stage
				permitT, stage, stageStart = parentStage.getPermitTime(0, pState, pcIdx, 
					stageId,connection.idx,
					connection)
				# print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
					# pcIdx, self.stateList, permitT, stageStart, parentStage.id, stage.id)
				delay, end = newJob.calcDelay(permitT)

				# max-green heuristic
				if end > stageStart + stage.max:
					# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
						# pState.stateList,stageId,self.stateList,stage.id,end,
						# stageStart,stage.max)
					nLinks += 1
					continue

				# if stage is ppUnit.stage and end < stageStart + stage.min:
				if stageId ==  pcIdx and end < stageStart + stage.min:
					# print '   min-green - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
					# 	pState.stateList,stageId,self.stateList,stage.id, end,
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
				# if stageId ==  pcIdx and end < stageStart + stage.min:
				# 	pruneAllSibs = True
				# 	break

				# if stageId ==  pcIdx and end < stageStart + stage.min:
				# # if stageId ==  pcIdx and end < pState.pUnits[ pcIdx].stageStart + stage.min:
				# 	# print '   min-green - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
				# 	# 	pState.stateList,stageId,self.stateList,stage.id, end,
				# 	# 	pState.pUnits[ pcIdx].stageStart,stage.min)
				# 	pruneAllSibs = True
				# 	break
				# elif stageId !=  pcIdx and end < pState.pUnits[ pcIdx].stageStart + stage.min:
				# 	print '   stage-seq - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
				# 		pState.stateList,stageId,self.stateList,stage.id, end,
				# 		pState.pUnits[ pcIdx].stageStart,stage.min)
				# 	pruneYoungSibs = True
				# 	break

			if minVal < sys.maxint:
				pUnit = self.pUnits[stageId]
				pUnit.stage = minStage
				pUnit.stageStart = minStageStart
				if minIdx == minStage.id:
					pUnit.ends = pState.pUnits[minIdx].ends.copy()
				pUnit.ends[connIdx] = minEnd
				pUnit.value = minVal
				pUnit.schedule = list(pState.pUnits[minIdx].schedule)
				pUnit.schedule.append(connection.idx)
				pUnit.schedule2 = list(pState.pUnits[minIdx].schedule2)
				pUnit.schedule2.append(minStage.id)
				# if stageId == minIdx and end < minStageStart + minStage.min:
				# 	pruneAllSibs = True
			else:
				pruneSelf = True
		# return pruneSelf, pruneAllSibs, pruneYoungSibs, nLinks
		return pruneSelf, nLinks





