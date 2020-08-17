
import sys
import random

random.seed(30)

class State(object):
	def __init__(self,stateList):
		self.stateList = stateList
		self.parentStates = {}	#{connIdx: pState}
		self.childStates = {}	#{connIdx, cState}
		nConn = len(stateList)
		self.stateStages = [None]*nConn
		self.stateStageStarts = [0]*nConn		# for parallel routes
		self.jobs = [None]*nConn				# newly added
		self.ends = []
		for i in range(nConn):
			self.ends.append([0]*nConn)
		# self.ends = [[0]*nConn]*nConn					# newly added
		self.values = [-1]*nConn	# values for partial schedules
		self.schedules = [[]]*nConn	# partial schedules in []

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
		if not pState in self.parentStates:
			self.parentStates[connIdx] = pState
			pState.childStates[connIdx] = self


	# key function in dp
	# update vals of 'this' state according to parent states
	# algorithm complexity = searchSpace * nConn^2 
	# the alg complexity is the same as in xiao-feng's paper
	def updateVals(self, elapse, curConnIdx, connObjList):
		total_links = 0
		for connIdx, pState in self.parentStates.iteritems():
			connection = connObjList[connIdx]
			jobIdx = self.stateList[connIdx] - 1
			newJob = connection.jobs[jobIdx]
			# special case for init state (e.g. [0,0,0])
			if sum(pState.stateList) == 0:
				curConnection = connObjList[curConnIdx]
				permitT, stage, stageStart = curConnection.getPermitTime1(elapse,pState,
					0,connIdx, connection, True)
				# print '   JOE - state:{}->{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
				# 	self.stateList, permitT, stageStart, pState.stateStages[connIdx].id, stage.id)
				# jobIdx = self.stateList[connIdx] - 1
				# newJob = connection.jobs[jobIdx]
				delay, end = newJob.calcDelay(permitT)

				# max-green heuristic
				if connIdx == curConnIdx:
					if end > stageStart + stage.max - elapse:
						# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{} - elapse:{}'.format(
						# 	pState.stateList,connIdx,self.stateList,stage.id,end,
						# 	stageStart,stage.max,elapse)
						total_links += 1
						continue
				else:
					if end > stageStart + stage.max:
						# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
						# 	pState.stateList,connIdx,self.stateList,stage.id,end,
						# 	stageStart,stage.max)
						total_links += 1
						continue

				self.stateStages[connIdx] = stage
				self.stateStageStarts[connIdx] = stageStart
				self.jobs[connIdx] = newJob
				if stage is pState.stateStages[curConnIdx]:
					self.ends[connIdx] = list(pState.ends[curConnIdx])
				self.ends[connIdx][connIdx] = end
				# self.ends[connIdx] = end
				self.values[connIdx] = delay
				# self.schedules[connIdx] = list(pState.schedules[connIdx])
				self.schedules[connIdx].append(connIdx)
				total_links += 1
			# normal case
			else:
 				minVal = sys.maxint
				minIdx = sys.maxint
				minEnd = 0
				minStage = None
				minJob = None
				minStageStart = 0
				for cIdx in range(len(self.stateList)):
					# check whether pState is valid
					if pState.values[cIdx] != -1:
						parentConn = connObjList[cIdx]
						parentStage = pState.stateStages[cIdx]
						permitT, stage, stageStart = parentConn.getPermitTime1(0, pState, cIdx, connIdx,
							connection)
						# print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
							# cIdx, self.stateList, permitT, stageStart, pState.stateStages[cIdx].id, stage.id)
						delay, end = newJob.calcDelay(permitT)

						# max-green heuristic
						if end > stageStart + stage.max:
							# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
								# pState.stateList,connIdx,self.stateList,stage.id,end,
								# stageStart,stage.max)
							total_links += 1
							continue
						# print '       ddddddd connIdx:{} cIx:{} ends:{}'.format(connIdx, cIdx, self.ends)
						if (pState.values[cIdx] + delay) < minVal:
							minVal = pState.values[cIdx] + delay
							minIdx = cIdx
							minEnd = end
							minStage = stage
							minJob = newJob
							minStageStart = stageStart
						total_links += 1
				if minVal < sys.maxint:
					self.stateStages[connIdx] = minStage
					self.stateStageStarts[connIdx] = minStageStart
					self.jobs[connIdx] = minJob
					if minStage is pState.stateStages[minIdx]:
						# print '    oooo: ends:{}'.format(pState.ends[minIdx])
						self.ends[connIdx] = list(pState.ends[minIdx])
					self.ends[connIdx][connIdx] = minEnd
					# print '       DDDDDDD connIdx:{} cIx:{} ends:{}'.format(connIdx, cIdx, self.ends)

					# self.ends[connIdx] = minEnd
					self.values[connIdx] = minVal
					self.schedules[connIdx] = list(pState.schedules[minIdx])
					self.schedules[connIdx].append(connIdx)
		return total_links

	# def genExploreSeq(self,curConnIdx):
	# 	orig = range(len(self.stateList))
	# 	idx = orig.index(curConnIdx)
	# 	retvl = orig[idx:]
	# 	for i in range(idx):
	# 		retvl.append(i)
	# 	return retvl




