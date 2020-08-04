
import sys
import random

random.seed(30)

class ParentUnit():
	def __init__(self, connIdx, pState, stage = None):
		self.connIdx = connIdx
		self.pState = pState

		self.stage = stage

		self.stageStart = 0
		self.job = None
		self.end = 0
		self.value = -1
		self.schedule = []

class State(object):
	def __init__(self,stateList):
		self.stateList = stateList
		# self.parentStates = {}	#{connIdx: pState}
		self.childStates = {}	#{connIdx, cState}
		# nConn = len(stateList)
		# self.stateStages = [None]*nConn
		# self.stateStageStarts = [0]*nConn		# for parallel routes
		# self.jobs = [None]*nConn				# newly added
		# self.ends = [0]*nConn					# newly added
		# self.values = [-1]*nConn	# values for partial schedules
		# self.schedules = [[]]*nConn	# partial schedules in []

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

	# def getMinVal(self):
	# 	result = False
	# 	v = sys.maxint
	# 	i = 0
	# 	for idx in ranges(len(self.values)):
	# 		val = self.values[idx]
	# 		if val < 0:
	# 			continue
	# 		if val <= v:
	# 			if val < v:
	# 				result = True
	# 			else:
	# 				result = False
	# 			v = val
	# 			i = idx 
	# 	return result, v, i


	def addParentState(self, connIdx, pState):
		# if not pState in self.parentStates:
		# 	self.parentStates[connIdx] = pState
		# 	pState.childStates[connIdx] = self
		if not connIdx in self.pUnits.keys():
			self.pUnits[connIdx] = ParentUnit(connIdx, pState)
			pState.childStates[connIdx] = self

	# def removeLinks(self, connIdx, linkSelf = False):
	# 	removeList = []
	# 	if linkSelf:
	# 		removeList.append(connIdx)
	# 	else:
	# 		for idx, state in self.childStates.iteritems():
	# 			if not idx == connIdx:
	# 				removeList.append(idx)
	# 	for idx in removeList:
	# 		state = self.childStates[idx]
	# 		# important:  void child state's value, so it won't be used grandchild states.
	# 		state.values[idx] = -1
	# 		print '      prune link: {}-({})>{}'.format(self.stateList,idx,state.stateList)
	# 		del self.childStates[idx]
	# 		del state.parentStates[idx]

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
			print '      prune link: {}-({})>{}'.format(self.stateList,idx,state.stateList)
			del state.pUnits[idx]
			del self.childStates[idx]

	def updateVal(self, elapse, curConnIdx, connObjList, connIdx, pState):
		pruneSelf = False
		pruneSibs = False
		nLinks = 0
		# special case for init state (e.g. [0,0,0])
		if sum(pState.stateList) == 0:
			pConnection = connObjList[curConnIdx]
			connection = connObjList[connIdx]
			permitT, stage = pConnection.getPermitTime(elapse, pState,
				0, connIdx, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			jobIdx = self.stateList[connIdx] - 1
			newJob = connection.jobs[jobIdx]
			delay, end = newJob.calcDelay(permitT)
			pUnit = self.pUnits[connIdx]
			pUnit.stage = stage
			if stage != pState.pUnits[0].stage:
				pUnit.stageStart = permitT
			pUnit.job = newJob
			pUnit.end = end
			pUnit.value = delay
			pUnit.schedule = list(pState.pUnits[connIdx].schedule)
			pUnit.schedule.append(connIdx)
			# self.stateStages[connIdx] = stage
			# if stage != pState.stateStages[0]:
			# 	self.stateStageStarts[connIdx] = permitT
			# self.jobs[connIdx] = newJob
			# self.ends[connIdx] = end
			# self.values[connIdx] = delay
			# self.schedules[connIdx] = list(pState.schedules[connIdx])
			# self.schedules[connIdx].append(connIdx)
			# self.schedules[connIdx] = connIdx

			if curConnIdx == connIdx and end < stage.min - elapse:
				print '   min-green - {}-({})>{} job_end:{} < stage_start:{} + stage_min:{}'.format(
					pState.stateList,connIdx,self.stateList,end,
					pUnit.stageStart,stage.min)
				pruneSibs = True
			elif curConnIdx == connIdx and end > pUnit.stageStart + stage.max:
				print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
					pState.stateList,connIdx,self.stateList,stage.id,end,
					pState.pUnits[cIdx].stageStart,stage.max)
				pruneSelf = True
			nLinks += 1
			# normal case
		else:
			connection = connObjList[connIdx]
			jobIdx = self.stateList[connIdx] - 1
			newJob = connection.jobs[jobIdx]

			minVal = sys.maxint
			minIdx = sys.maxint

			minEnd = 0
			minPermitT = 0
			minStage = None
			minJob = None
			for cIdx in pState.pUnits.keys(): #range(len(self.stateList)):
				# check whether pState is valid
				# if pState.values[cIdx] != -1:
				parentConn = connObjList[cIdx]
				parentStage = pState.pUnits[cIdx].stage
				permitT, stage = parentConn.getPermitTime(0, pState, cIdx, connIdx,
					connection)

				delay, end = newJob.calcDelay(permitT)
				# min-green
				if connIdx == cIdx and end < pState.pUnits[cIdx].stageStart + stage.min:
					print '   min-green - {}-({})>{} stage={} job_end:{} < stage_start:{} + stage_min:{}'.format(
						pState.stateList,connIdx,self.stateList,stage.id, end,
						pState.pUnits[cIdx].stageStart,stage.min)
					pruneSibs = True
				elif connIdx == cIdx and end > pState.pUnits[cIdx].stageStart + stage.max:
					print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
						pState.stateList,connIdx,self.stateList,stage.id,end,
						pState.pUnits[cIdx].stageStart,stage.max)
					nLinks += 1
					continue
				if (pState.pUnits[cIdx].value + delay) < minVal:
					minVal = pState.pUnits[cIdx].value + delay
					minIdx = cIdx
					minEnd = end
					minPermitT = permitT
					minStage = stage
					minJob = newJob
				nLinks += 1
				if pruneSibs:
					break

			if minVal != sys.maxint:
				pUnit = self.pUnits[connIdx]
				pUnit.stage = minStage
				if minStage != pState.pUnits[minIdx].stage:
					pUnit.stageStart = minPermitT
				else:
					pUnit.stageStart = pState.pUnits[minIdx].stageStart
				pUnit.job = minJob
				pUnit.end = minEnd
				pUnit.value = minVal
				pUnit.schedule = list(pState.pUnits[minIdx].schedule)
				pUnit.schedule.append(connIdx)

				# self.stateStages[connIdx] = minStage
				# if minStage != pState.stateStages[minIdx]:
				# 	self.stateStageStarts[connIdx] = minPermitT
				# else:
				# 	self.stateStageStarts[connIdx] = pState.stateStageStarts[minIdx]
				# self.jobs[connIdx] = minJob
				# self.ends[connIdx] = minEnd
				# self.values[connIdx] = minVal
				# self.schedules[connIdx] = list(pState.schedules[minIdx])
				# self.schedules[connIdx].append(connIdx)
			else:
				pruneSelf = True
		return pruneSelf, pruneSibs, nLinks

	# key function in dp
	# update vals of 'this' state according to parent states
	# algorithm complexity = searchSpace * nConn^2 
	# the alg complexity is the same as in xiao-feng's paper
	def updateVals(self, elapse, curConnIdx, connObjList):
		total_links = 0
		for connIdx, pUnit in self.pUnits.iteritems():
			# print
			# special case for init state (e.g. [0,0,0])
			pState = pUnit.pState
			if sum(pState.stateList) == 0:
				curConnection = connObjList[curConnIdx]
				connection = connObjList[connIdx]
				permitT, stage = curConnection.getPermitTime(elapse,pState,
					0,connIdx, connection, True)
				# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
				# 	self.stateList, permitT, pState.stateStages[connIdx].id, stage.id)
				jobIdx = self.stateList[connIdx] - 1
				newJob = connection.jobs[jobIdx]
				delay, end = newJob.calcDelay(permitT)
				pUnit.stage = stage
				# self.stateStages[connIdx] = stage
				# if stage != pState.stateStages[0]:
				if stage != pState.pUnits[0].stage:
					pUnit.stageStart = permitT
					# self.stateStageStarts[connIdx] = permitT
				pUnit.job = newJob
				pUnit.end = end
				pUnit.value = delay
				pUnit.schedule = list(pState.pUnits[connIdx].schedule)
				pUnit.schedule.append(connIdx)
				# self.jobs[connIdx] = newJob
				# self.ends[connIdx] = end
				# self.values[connIdx] = delay
				# self.schedules[connIdx] = list(pState.schedules[connIdx])
				# self.schedules[connIdx].append(connIdx)
				total_links += 1
			# normal case
			else:
				connection = connObjList[connIdx]
				jobIdx = self.stateList[connIdx] - 1
				newJob = connection.jobs[jobIdx]
				minVal = sys.maxint
				minIdx = sys.maxint
				minEnd = 0
				minPermitT = 0
				minStage = None
				minJob = None
				for cIdx in pState.pUnits.keys():
				# for cIdx in range(len(self.stateList)):
					# check whether pState is valid
					# if pState.values[cIdx] != -1:
					parentConn = connObjList[cIdx]
					parentStage = pState.pUnits[cIdx].stage #stateStages[cIdx]
					permitT, stage = parentConn.getPermitTime(0, pState, cIdx, connIdx,
						connection)
					# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
					# 	self.stateList, permitT, pState.stateStages[cIdx].id, stage.id)
					delay, end = newJob.calcDelay(permitT)

					if (pState.pUnits[cIdx].value + delay) < minVal:
						minVal = pState.pUnits[cIdx].value + delay
						minIdx = cIdx
						minEnd = end
						minPermitT = permitT
						minStage = stage
						minJob = newJob
					total_links += 1

				# if minVal != sys.maxint:
				# 	pUnit = self.pUnits[connIdx]
				# 	pUnit.stage = minStage
				# 	if not minStage == pState.stateStages[minIdx]:
				# 		self.stateStageStarts[connIdx] = minPermitT
				# 	else:
				# 		self.stateStageStarts[connIdx] = pState.stateStageStarts[minIdx]
				# 	self.jobs[connIdx] = minJob
				# 	self.ends[connIdx] = minEnd
				# 	self.values[connIdx] = minVal
				# 	self.schedules[connIdx] = list(pState.schedules[minIdx])
				# 	self.schedules[connIdx].append(connIdx)

				if minVal != sys.maxint:
					pUnit = self.pUnits[connIdx]
					pUnit.stage = minStage
					if minStage != pState.pUnits[minIdx].stage:
						pUnit.stageStart =  minPermitT
					else:
						pUnit.stageStart = pState.pUnits[minIdx].stageStart
					pUnit.job = minJob
					pUnit.end = minEnd
					pUnit.value = minVal
					pUnit.schedule = list(pState.pUnits[minIdx].schedule)
					pUnit.schedule.append(connIdx)

		return total_links

	def genExploreSeq(self,curConnIdx):
		orig = range(len(self.stateList))
		idx = orig.index(curConnIdx)
		retvl = orig[idx:]
		for i in range(idx):
			retvl.append(i)
		return retvl




