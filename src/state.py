
import sys
import random

random.seed(30)

class State(object):
	def __init__(self,stateList):
		self.stateList = stateList
		self.parentStates = {}	#{connIdx: pState}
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

	def getJobIdx(self,connIdx,numJob):
		jobIdx = 0
		for i in range(connIdx):
			jobIdx += numJob[i]
		jobIdx += self.stateList[connIdx]
		return jobIdx

	# key function in dp
	# update vals of 'this' state according to parent states
	# algorithm complexity = searchSpace * nConn^2 
	# the alg complexity is the same as in xiao-feng's paper
	def updateVals(self):
		for connIdx, pState in self.parentStates.iteritems():
			# jIdx = self.getJobIdx(connIdx,numJob)
			# jStart = jobStart[jIdx]
			# jEnd = jobEnd[jIdx]

			# special case for init state (e.g. [0,0,0])
			if sum(pState.stateList) == 0:
				self.values[connIdx] = 10
				self.schedules[connIdx] = list(pState.schedules[connIdx])
				self.schedules[connIdx].append(connIdx)
			# normal case
			else:
				minVal = sys.maxint
				minIdx = sys.maxint
				for cIdx in range(len(self.stateList)):
					# check whether pState is valid
					if pState.values[cIdx] != -1:
						# case 1: use the same conn - no phase-switch
						if connIdx == cIdx:
							if (pState.schedules[cIdx][-1] == cIdx and 
								len(pState.schedules[cIdx]) == 1):
								newVal = pState.values[cIdx] + 0
							elif (pState.schedules[cIdx][-1] == cIdx and 
								len(pState.schedules[cIdx]) > 1 and
								pState.schedules[cIdx][-2] != cIdx):
								newVal = pState.values[cIdx] + 0
							else:
								newVal = pState.values[cIdx] + 10
							# newVal = pState.values[cIdx] + random.randint(5,10)
							if newVal < minVal:
								minVal = newVal
								minIdx = cIdx
						# case 2: use a different conn - with phase-switch
						else:
							newVal = pState.values[cIdx] + 50
							if newVal < minVal:
								minVal = newVal
								minIdx = cIdx
				if minVal != sys.maxint:
					self.values[connIdx] = minVal
					self.schedules[connIdx] = list(pState.schedules[minIdx])
					self.schedules[connIdx].append(connIdx)




