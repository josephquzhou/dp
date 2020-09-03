
import sys
import random

random.seed(30)

class StateUnit():
	def __init__(self, pState, stage, stageConnsList=[], job=None):
		self.pState = pState
		self.stage = stage
		self.job = job

		# 4 values after updateVal(): 
		#   self.stageStart, pStageId, value, ends
		self.stageStart = 0
		self.value = -1
		self.pStageId = -1
		self.ends = {}		# {connIdx: end}
		for conn in stageConnsList:
			self.ends[conn.idx] = 0

		self.maxout = False
		self.maxoutVal = 0
		self.lock = False
		self.childUnits = []
		self.myState = None	# set after the unit added to a state



	def setLockFor(self, childUnit):
		# del siblings of childUnit
		for cUnit in self.childUnits:
			if not cUnit == childUnit:
				print '  deleting {} {}'.format(cUnit.myState.stateList,cUnit.pStageId)
				cUnit.myState.delUnit(cUnit)
		# set lock to true
		self.lock = True

	def updateVal(self, elapse, curStageId, stageId, pState):
		pruneSelf = False
		pruneAllSibs= False
		# pruneYoungSibs = False
		newJob = self.job 
		connection = newJob.conn
		connIdx = connection.idx
		nLinks = 0
		# special case for init state (e.g. [0,0,0])
		if pState.id == 0:
			pUnit = pState.units[curStageId]
			pStage = pUnit.stage
			permitT, stage, stageStart = pStage.getPermitTime(
				elapse, pUnit,
				stageId, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			value, start, end = newJob.calcValue(permitT)
			self.stageStart = stageStart
			if curStageId == stageId:
				self.ends = pState.units[curStageId].ends.copy()
			self.ends[connIdx] = end
			self.value = value
			self.pStageId = curStageId
			# max-green heuristic
			# if end > stageStart + stage.max:
			if start > stageStart + stage.max:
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
			# 		self.stageStart,stage.min)
			# 	pruneYoungSibs = True
			nLinks += 1
		# normal case
		else:
			minVal = sys.maxint
			minIdx = sys.maxint
			minEnd = 0
			minPermitT = 0
			minStageStart = 0
			minMaxout = False
			# for psIdx in sorted(pState.pUnits.keys()): 
			print '    OOOOOO: {}'.format(len(pState.units))
			for psIdx in pState.units: 
				pUnit = pState.units[psIdx]
				print '    OOOOO: local:{}'.format(pUnit.lock)
				if pUnit.lock: 
					continue
				pStage = pUnit.stage
				permitT, stage, stageStart = pStage.getPermitTime(
					0, pUnit,
					stageId,
					connection)
				print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
					psIdx, 'xxx', permitT, stageStart, pStage.id, stage.id)
				value, start, end = newJob.calcValue(permitT)

				# max-green heuristic
				if end > stageStart + stage.max and start < stageStart + stage.max:
					self.maxout = True
					self.maxoutVal = end - (stageStart + stage.max)
					print '   max-green - {}-({})>{} stage={} job_start:{} > stage_start:{} + stage_max:{}'.format(
						pState.stateList,stageId,'xxx',stage.id,start,
						stageStart,stage.max)

				# elif start > stageStart + stage.max:
				# 	print '   max-green - {}-({})>{} stage={} job_start:{} > stage_start:{} + stage_max:{}'.format(
				# 		pState.stateList,stageId,'xxx',stage.id,start,
				# 		stageStart,stage.max)
				# 	nLinks += 1
				# 	continue

				if (pUnit.value + value) < minVal:
					minVal = pUnit.value + value
					minIdx =  psIdx
					minEnd = end
					minPermitT = permitT
					# minStage = stage
					minStageStart = stageStart
				nLinks += 1
			if minVal < sys.maxint:
				self.stageStart = minStageStart
				if minIdx == self.stage.id:
					self.ends = pState.units[minIdx].ends.copy()
				self.ends[connIdx] = minEnd
				self.value = minVal
				self.pStageId = minIdx
				# min-green heuristic: necessary to be here. 
				# because the same stage cannot gurantee minVal
				if not pState.units[minIdx].maxout and stageId == minIdx and end < minStageStart + self.stage.min:
					pruneAllSibs = True
			else:
				pruneSelf = True
		# return pruneSelf, pruneAllSibs, pruneYoungSibs, nLinks
		return pruneSelf, pruneAllSibs, nLinks



class State():
# class State(object):
	def __init__(self,id,stateList,jobs=set()):
		self.id = id
		self.stateList = stateList
		self.jobs = jobs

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

	def addUnit(self,unit):
		stageId = unit.stage.id
		pState = unit.pState
		pStageId = unit.pStageId

		unit.myState = self
		self.units[stageId] = unit
		pState.units[pStageId].childUnits.append(unit)
		#debug
		# if len(pState.units[pStageId].childUnits) > 1:
		# 	print 'Unit of {} has {} children'.format(pState.stateList, 
		# 		len(pState.units[pStageId].childUnits))

	def delUnit(self,unit):
		stageId = unit.stage.id
		del self.units[stageId]

	def addParentState(self, stage, connList, pState,job=None):
		stageId = stage.id
		if not stageId in self.units:
			self.units[stageId] = StateUnit(pState,
				stage,connList,job)
			pState.childStates[stageId] = self

	# def removeLinks(self, stageId, linkSelf = False):
	# 	removeList = []
	# 	if linkSelf:
	# 		removeList.append(stageId)
	# 	else:
	# 		for idx in self.childStates:
	# 			if not idx == stageId:
	# 				removeList.append(idx)
	# 	for idx in removeList:
	# 		state = self.childStates[idx]
	# 		# print '      prune link: {}-({})>{}'.format(self.stateList,idx,state.stateList)
	# 		del state.units[idx]
	# 		del self.childStates[idx]

	# def updateVal(self, elapse, curStageId, stageId, pState):
	# 	pruneSelf = False
	# 	pruneAllSibs= False
	# 	# pruneYoungSibs = False
	# 	unit = self.units[stageId]
	# 	newJob = unit.job 
	# 	connIdx = newJob.conn.idx
	# 	connection = unit.conns[connIdx]
	# 	nLinks = 0
	# 	# special case for init state (e.g. [0,0,0])
	# 	if pState.id == 0:
	# 		pStage = pState.units[curStageId].stage
	# 		permitT, stage, stageStart = pStage.getPermitTime(
	# 			elapse, pState, curStageId,
	# 			stageId, connection, True)
	# 		# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
	# 		# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
	# 		value, end = newJob.calcValue(permitT)
	# 		unit.stage = stage
	# 		unit.stageStart = stageStart
	# 		if curStageId == stageId:
	# 			unit.ends = pState.units[curStageId].ends.copy()
	# 		unit.ends[connIdx] = end
	# 		unit.value = value
	# 		unit.pStageId = curStageId
	# 		# max-green heuristic
	# 		if end > stageStart + stage.max:
	# 			# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
	# 			# 	pState.stateList,stageId,self.stateList,stage.id,end,
	# 			# 	stageStart,stage.max)
	# 			pruneSelf = True
	# 		# min-green heuristic
	# 		elif stageId == curStageId and end < stageStart + stage.min:
	# 			pruneAllSibs = True

	# 		# elif curConnIdx != stageId and end < stage.min - elapse:
	# 		# 	print '   stage-seq - {}-({})>{} job_end:{} < stage_start:{} + stage_min:{}'.format(
	# 		# 		pState.stateList,stageId,self.stateList,end,
	# 		# 		unit.stageStart,stage.min)
	# 		# 	pruneYoungSibs = True
	# 		nLinks += 1

	# 	# normal case
	# 	else:
	# 		minVal = sys.maxint
	# 		minIdx = sys.maxint
	# 		minEnd = 0
	# 		minPermitT = 0
	# 		minStage = None
	# 		minStageStart = 0
	# 		# for psIdx in sorted(pState.pUnits.keys()): 
	# 		for psIdx in pState.units: 
	# 			pUnit = pState.units[psIdx]
	# 			pStage = pUnit.stage
	# 			permitT, stage, stageStart = pStage.getPermitTime(0, pState, psIdx, 
	# 				stageId,
	# 				connection)
	# 			# print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
	# 				# psIdx, self.stateList, permitT, stageStart, pStage.id, stage.id)
	# 			value, end = newJob.calcValue(permitT)

	# 			# max-green heuristic
	# 			if end > stageStart + stage.max:
	# 				# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
	# 					# pState.stateList,stageId,self.stateList,stage.id,end,
	# 					# stageStart,stage.max)
	# 				nLinks += 1
	# 				continue

	# 			if (pUnit.value + value) < minVal:
	# 				minVal = pUnit.value + value
	# 				minIdx =  psIdx
	# 				minEnd = end
	# 				minPermitT = permitT
	# 				minStage = stage
	# 				minStageStart = stageStart
	# 			nLinks += 1
	# 		if minVal < sys.maxint:
	# 			unit.stage = minStage
	# 			unit.stageStart = minStageStart
	# 			if minIdx == minStage.id:
	# 				unit.ends = pState.units[minIdx].ends.copy()
	# 			unit.ends[connIdx] = minEnd
	# 			unit.value = minVal
	# 			unit.pStageId = minIdx
	# 			# min-green heuristic: necessary to be here. 
	# 			# because the same stage cannot gurantee minVal
	# 			if stageId == minIdx and end < minStageStart + minStage.min:
	# 				pruneAllSibs = True
	# 		else:
	# 			pruneSelf = True
	# 	# return pruneSelf, pruneAllSibs, pruneYoungSibs, nLinks
	# 	return pruneSelf, pruneAllSibs, nLinks





