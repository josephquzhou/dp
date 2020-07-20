
import sys
import random

random.seed(30)

class State(object):
	def __init__(self,stateList):
		self.stateList = stateList
		self.parentStates = {}	#{connIdx: pState}
		self.childStates = {}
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

	def addParentState(self, connIdx, pState):
		if not pState in self.parentStates:
			self.parentStates[connIdx] = pState
			pState.childStates[connIdx] = self

	def removeSiblings(self, connIdx):
		conns = []
		for idx, state in self.childStates.iteritems():
			if not idx == connIdx:
				conns.append(idx)
		for idx in conns:
			state = self.childStates[idx]
			del self.childStates[idx]
			del state.parentStates[idx]

	def getSiblings(self,state):
		states = []
		for s in self.childStates:
			if not s == state:
				states.append(s)
		return states

	def getJobIdx(self,connIdx,numJob):
		jobIdx = 0
		for i in range(connIdx):
			jobIdx += numJob[i]
		jobIdx += self.stateList[connIdx]
		return jobIdx

	def updateVal(self, curConnIdx, connObjList, connIdx, pState):
		pruneSiblings = False
		# special case for init state (e.g. [0,0,0])
		if sum(pState.stateList) == 0:
			phaseSwitchTime = connObjList[connIdx].phaseSwitchTime(connObjList[curConnIdx].idx)
			if phaseSwitchTime == 0: 
				pruneSiblings = True
			# print 'phaseSwitchTime({}->{}): {}'.format(connObjList[curConnIdx].idx, \
			# 	connObjList[connIdx].idx,phaseSwitchTime)
			self.values[connIdx] = phaseSwitchTime + 40
			self.schedules[connIdx] = list(pState.schedules[connIdx])
			self.schedules[connIdx].append(connIdx)
			# normal case
		else:
			minVal = sys.maxint
			minIdx = sys.maxint
			cIdxSeq = self.genExploreSeq(connIdx)
			for cIdx in cIdxSeq:
			# for cIdx in range(len(self.stateList)):
				# check whether pState is valid
				if pState.values[cIdx] != -1:
					# case 1: use the same conn - no phase-switch
					if connIdx == cIdx:
						# newVal = pState.values[cIdx] + 20

						# only one connIdx before which is the same, add zero
						if (pState.schedules[cIdx][-1] == cIdx and 
							len(pState.schedules[cIdx]) == 1):
							newVal = pState.values[cIdx] + 0
							pruneSiblings = True
						# prev connIdx is the same, but the 2nd prev is different
						elif (pState.schedules[cIdx][-1] == cIdx and 
							len(pState.schedules[cIdx]) > 1 and
							pState.schedules[cIdx][-2] != cIdx):
							newVal = pState.values[cIdx] + 0
							pruneSiblings = True
						else:
							newVal = pState.values[cIdx] + 20
						# newVal = pState.values[cIdx] + random.randint(5,10)
						if newVal < minVal:
							minVal = newVal
							minIdx = cIdx
					# case 2: use a different conn - with phase-switch
					else:
						phaseSwitchTime = connObjList[connIdx].phaseSwitchTime(connObjList[cIdx].idx)
						newVal = pState.values[cIdx] + phaseSwitchTime + 40 # phaseMinDur = 40
						if newVal < minVal:
							minVal = newVal
							minIdx = cIdx
			if minVal != sys.maxint:
				self.values[connIdx] = minVal
				self.schedules[connIdx] = list(pState.schedules[minIdx])
				self.schedules[connIdx].append(connIdx)
		return pruneSiblings

	# key function in dp
	# update vals of 'this' state according to parent states
	# algorithm complexity = searchSpace * nConn^2 
	# the alg complexity is the same as in xiao-feng's paper
	def updateVals(self, curConnIdx, connObjList):
		willPrune = False
		for connIdx, pState in self.parentStates.iteritems():
			# special case for init state (e.g. [0,0,0])
			if sum(pState.stateList) == 0:
				phaseSwitchTime = connObjList[connIdx].phaseSwitchTime(connObjList[curConnIdx].idx)
				# if phaseSwitchTime == 0: 
				# 	willPrune = True
				# print 'phaseSwitchTime({}->{}): {}'.format(connObjList[curConnIdx].idx, \
				# 	connObjList[connIdx].idx,phaseSwitchTime)
				self.values[connIdx] = phaseSwitchTime + 40
				self.schedules[connIdx] = list(pState.schedules[connIdx])
				self.schedules[connIdx].append(connIdx)
			# normal case
			else:
				minVal = sys.maxint
				minIdx = sys.maxint
				cIdxSeq = self.genExploreSeq(connIdx)
				for cIdx in cIdxSeq:
				# for cIdx in range(len(self.stateList)):
					# check whether pState is valid
					if pState.values[cIdx] != -1:
						# case 1: use the same conn - no phase-switch
						if connIdx == cIdx:
							# newVal = pState.values[cIdx] + 20

							# only one connIdx before which is the same, add zero
							if (pState.schedules[cIdx][-1] == cIdx and 
								len(pState.schedules[cIdx]) == 1):
								newVal = pState.values[cIdx] + 0
								willPrune = True
							# prev connIdx is the same, but the 2nd prev is different
							elif (pState.schedules[cIdx][-1] == cIdx and 
								len(pState.schedules[cIdx]) > 1 and
								pState.schedules[cIdx][-2] != cIdx):
								newVal = pState.values[cIdx] + 0
								willPrune = True
							else:
								newVal = pState.values[cIdx] + 20
							# newVal = pState.values[cIdx] + random.randint(5,10)
							if newVal < minVal:
								minVal = newVal
								minIdx = cIdx
						# case 2: use a different conn - with phase-switch
						else:
							phaseSwitchTime = connObjList[connIdx].phaseSwitchTime(connObjList[cIdx].idx)
							newVal = pState.values[cIdx] + phaseSwitchTime + 40 # phaseMinDur = 40
							if newVal < minVal:
								minVal = newVal
								minIdx = cIdx
				if minVal != sys.maxint:
					self.values[connIdx] = minVal
					self.schedules[connIdx] = list(pState.schedules[minIdx])
					self.schedules[connIdx].append(connIdx)
		return willPrune

	def genExploreSeq(self,curConnIdx):
		orig = range(len(self.stateList))
		idx = orig.index(curConnIdx)
		retvl = orig[idx:]
		for i in range(idx):
			retvl.append(i)
		return retvl




