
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
		self.ends = [0]*nConn					# newly added
		self.values = [-1]*len(stateList)	# values for partial schedules
		self.schedules = [[]]*len(stateList)	# partial schedules in []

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

	def getMinVal(self):
		result = False
		v = sys.maxint
		i = 0
		for idx in ranges(len(self.values)):
			val = self.values[idx]
			if val < 0:
				continue
			if val <= v:
				if val < v:
					result = True
				else:
					result = False
				v = val
				i = idx 
		return result, v, i


	def addParentState(self, connIdx, pState):
		if not pState in self.parentStates:
			self.parentStates[connIdx] = pState
			pState.childStates[connIdx] = self

	def removeChildren(self, connIdx):
		removeList = []
		for idx, state in self.childStates.iteritems():
			if not idx == connIdx:
				removeList.append(idx)
		for idx in removeList:
			state = self.childStates[idx]
			print '   possible prune state: {}:{}'.format(idx,state.stateList)
			del self.childStates[idx]
			del state.parentStates[idx]

	# def getSiblings(self,state):
	# 	states = []
	# 	for s in self.childStates:
	# 		if not s == state:
	# 			states.append(s)
	# 	return states

	# def getJobIdx(self,connIdx,numJob):
	# 	jobIdx = 0
	# 	for i in range(connIdx):
	# 		jobIdx += numJob[i]
	# 	jobIdx += self.stateList[connIdx]
	# 	return jobIdx

	def updateVal(self, elapse, curConnIdx, connObjList, connIdx, pState):
		pruneSiblings = False
		# special case for init state (e.g. [0,0,0])
		if sum(pState.stateList) == 0:
			curConnection = connObjList[curConnIdx]
			connection = connObjList[connIdx]
			permitT, stage = curConnection.getPermitTime(elapse, pState,
				0, connIdx, connection, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			jobIdx = self.stateList[connIdx] - 1
			newJob = connection.jobs[jobIdx]
			delay, end = newJob.calcDelay(permitT)
			self.stateStages[connIdx] = stage
			if not stage == pState.stateStages[0]:
				self.stateStageStarts[connIdx] = permitT
			self.jobs[connIdx] = newJob
			self.ends[connIdx] = end
			self.values[connIdx] = delay
			self.schedules[connIdx] = list(pState.schedules[connIdx])
			self.schedules[connIdx].append(connIdx)

			if curConnIdx == connIdx and end < stage.min - elapse:
				print '   job.end:{} stage_min:{}, elapse:{}'.format(end,stage,min,elapse)
				pruneSiblings = True


			# phaseSwitchTime = connObjList[connIdx].phaseSwitchTime(connObjList[curConnIdx].idx)
			# if phaseSwitchTime == 0: 
			# 	pruneSiblings = True
			# # print 'phaseSwitchTime({}->{}): {}'.format(connObjList[curConnIdx].idx, \
			# # 	connObjList[connIdx].idx,phaseSwitchTime)
			# self.values[connIdx] = phaseSwitchTime + 40
			# self.schedules[connIdx] = list(pState.schedules[connIdx])
			# self.schedules[connIdx].append(connIdx)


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
			for cIdx in range(len(self.stateList)):
				# check whether pState is valid
				if pState.values[cIdx] != -1:
					parentConn = connObjList[cIdx]
					parentStage = pState.stateStages[cIdx]
					permitT, stage = parentConn.getPermitTime(0, pState, cIdx, connIdx,
						connection)

					delay, end = newJob.calcDelay(permitT)

					#debug
					# if sum(self.stateList == 3):
						#
						#

					if connIdx == cIdx and end < pState.stateStageStarts[cIdx] + stage.min:
						print '   job_end:{} stage_start:{} stage_min:{}'.format(
							end,pState.stateStageStarts[cIdx],stage.min)
						pruneSiblings = True
					if (pState.values[cIdx] + delay) < minVal:
						minVal = pState.values[cIdx] + delay
						minIdx = cIdx
						minEnd = end
						minPermitT = permitT
						minStage = stage
						minJob = newJob

			if minVal != sys.maxint:
				self.stateStages[connIdx] = minStage
				if not minStage == pState.stateStages[minIdx]:
					self.stateStageStarts[connIdx] = minPermitT
				else:
					self.stateStageStarts[connIdx] = pState.stateStageStarts[minIdx]
				self.jobs[connIdx] = minJob
				self.ends[connIdx] = minEnd
				self.values[connIdx] = minVal
				self.schedules[connIdx] = list(pState.schedules[minIdx])
				self.schedules[connIdx].append(connIdx)
		return pruneSiblings


		# 	cIdxSeq = self.genExploreSeq(connIdx)
		# 	for cIdx in cIdxSeq:
		# 	# for cIdx in range(len(self.stateList)):
		# 		# check whether pState is valid
		# 		if pState.values[cIdx] != -1:
		# 			# case 1: use the same conn - no phase-switch
		# 			if connIdx == cIdx:
		# 				# newVal = pState.values[cIdx] + 20

		# 				# only one connIdx before which is the same, add zero
		# 				if (pState.schedules[cIdx][-1] == cIdx and 
		# 					len(pState.schedules[cIdx]) == 1):
		# 					newVal = pState.values[cIdx] + 0
		# 					pruneSiblings = True
		# 				# prev connIdx is the same, but the 2nd prev is different
		# 				elif (pState.schedules[cIdx][-1] == cIdx and 
		# 					len(pState.schedules[cIdx]) > 1 and
		# 					pState.schedules[cIdx][-2] != cIdx):
		# 					newVal = pState.values[cIdx] + 0
		# 					pruneSiblings = True
		# 				else:
		# 					newVal = pState.values[cIdx] + 20
		# 				# newVal = pState.values[cIdx] + random.randint(5,10)
		# 				if newVal < minVal:
		# 					minVal = newVal
		# 					minIdx = cIdx
		# 			# case 2: use a different conn - with phase-switch
		# 			else:
		# 				phaseSwitchTime = connObjList[connIdx].phaseSwitchTime(connObjList[cIdx].idx)
		# 				newVal = pState.values[cIdx] + phaseSwitchTime + 40 # phaseMinDur = 40
		# 				if newVal < minVal:
		# 					minVal = newVal
		# 					minIdx = cIdx
		# 	if minVal != sys.maxint:
		# 		self.values[connIdx] = minVal
		# 		self.schedules[connIdx] = list(pState.schedules[minIdx])
		# 		self.schedules[connIdx].append(connIdx)
		# return pruneSiblings

	# key function in dp
	# update vals of 'this' state according to parent states
	# algorithm complexity = searchSpace * nConn^2 
	# the alg complexity is the same as in xiao-feng's paper
	def updateVals(self, elapse, curConnIdx, connObjList):
		for connIdx, pState in self.parentStates.iteritems():
			# print
			# special case for init state (e.g. [0,0,0])
			if sum(pState.stateList) == 0:
				curConnection = connObjList[curConnIdx]
				connection = connObjList[connIdx]
				permitT, stage = curConnection.getPermitTime(elapse,pState,
					0,connIdx, connection, True)
				print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
					self.stateList, permitT, pState.stateStages[connIdx].id, stage.id)
				jobIdx = self.stateList[connIdx] - 1
				newJob = connection.jobs[jobIdx]
				delay, end = newJob.calcDelay(permitT)
				self.stateStages[connIdx] = stage
				if not stage == pState.stateStages[0]:
					self.stateStageStarts[connIdx] = permitT
				self.jobs[connIdx] = newJob
				self.ends[connIdx] = end
				self.values[connIdx] = delay
				self.schedules[connIdx] = list(pState.schedules[connIdx])
				self.schedules[connIdx].append(connIdx)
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
				for cIdx in range(len(self.stateList)):
					# check whether pState is valid
					if pState.values[cIdx] != -1:
						parentConn = connObjList[cIdx]
						parentStage = pState.stateStages[cIdx]
						permitT, stage = parentConn.getPermitTime(0, pState, cIdx, connIdx,
							connection)
						print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
							self.stateList, permitT, pState.stateStages[cIdx].id, stage.id)
						delay, end = newJob.calcDelay(permitT)
						if (pState.values[cIdx] + delay) < minVal:
							minVal = pState.values[cIdx] + delay
							minIdx = cIdx
							minEnd = end
							minPermitT = permitT
							minStage = stage
							minJob = newJob
				if minVal != sys.maxint:
					self.stateStages[connIdx] = minStage
					if not minStage == pState.stateStages[minIdx]:
						self.stateStageStarts[connIdx] = minPermitT
					else:
						self.stateStageStarts[connIdx] = pState.stateStageStarts[minIdx]
					self.jobs[connIdx] = minJob
					self.ends[connIdx] = minEnd
					self.values[connIdx] = minVal
					self.schedules[connIdx] = list(pState.schedules[minIdx])
					self.schedules[connIdx].append(connIdx)

	def genExploreSeq(self,curConnIdx):
		orig = range(len(self.stateList))
		idx = orig.index(curConnIdx)
		retvl = orig[idx:]
		for i in range(idx):
			retvl.append(i)
		return retvl




