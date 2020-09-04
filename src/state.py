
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
			# self.maxout[conn.idx] = False
			# self.maxoutVal[conn.idx] = 0

		self.maxout = False
		self.maxoutVal = 0

		# 4 values for min-green and stage-seq prune
		self.lock = False
		self.childUnits = {}	# {cStageId: childUnit}
		self.childMinGreens = []	# [cStageId1, cStageId2..]
		self.myState = None	# set after the unit added to a state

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
			permitT, stage, stageStart, value, start, end = pStage.getJobTime(
				elapse, pUnit,
				stageId, connection, newJob, True)
			# print '   JOE - state:{}->{} permitT:{}, stage:{}->{}'.format(pState.stateList,
			# 	self.stateList, permitT, pState.stateStages[curConnIdx].id, stage.id)
			self.stageStart = stageStart
			if curStageId == stageId:
				self.ends = pState.units[curStageId].ends.copy()
			self.ends[connIdx] = end
			self.value = value
			self.pStageId = curStageId
			pUnit.childUnits[stage.id] = self
			# max-green heuristic
			if end > stageStart + stage.max and start < stageStart + stage.max:
				self.maxout = True
				self.maxoutVal = end - (stageStart + stage.max)
			# if end > stageStart + stage.max:
				# print '   max-green - {}-({})>{} stage={} job_end:{} > stage_start:{} + stage_max:{}'.format(
				# 	pState.stateList,stageId,self.stateList,stage.id,end,
				# 	stageStart,stage.max)

			# min-green heuristic
			elif end < stageStart + stage.min:
				if stageId == pStage.id:
					pUnit.lock = True
				else:
					pUnit.childMinGreens.append(stage.id)
			nLinks += 1
		# normal case
		else:
			minVal = sys.maxint
			minIdx = sys.maxint
			minEnd = 0
			minPermitT = 0
			minStageStart = 0
			minMaxout = False
			for psIdx in pState.units: 
				pUnit = pState.units[psIdx]

			# for pUnit in self.pUnits: 
			# 	psIdx = pUnit.stage.id
				if pUnit.lock: 
					continue
				pStage = pUnit.stage
				permitT, stage, stageStart, value, start, end = pStage.getJobTime(
					0, pUnit,
					stageId,
					connection, newJob)
				# print '   JOE - state:{}-({})>{} permitT:{}, stageStart:{} stage:{}->{}'.format(pState.stateList,
				# 	psIdx, 'xxx', permitT, stageStart, pStage.id, stage.id)

				# max-green heuristic
				if end > stageStart + stage.max and start < stageStart + stage.max:
					self.maxout = True
					self.maxoutVal = end - (stageStart + stage.max)
					# print '   max-green - {}-({})>{} stage={} job_start:{} > stage_start:{} + stage_max:{}'.format(
					# 	pState.stateList,stageId,'xxx',stage.id,start,
					# 	stageStart,stage.max)

				if (pUnit.value + value) < minVal:
					minVal = pUnit.value + value
					minIdx =  psIdx
					minEnd = end
					minPermitT = permitT
					minStageStart = stageStart
				nLinks += 1
			if minVal < sys.maxint:
				self.stageStart = minStageStart
				if minIdx == self.stage.id:
					self.ends = pState.units[minIdx].ends.copy()
				self.ends[connIdx] = minEnd
				self.value = minVal
				self.pStageId = minIdx

				pUnit = pState.units[minIdx]
				pUnit.childUnits[self.stage.id] = self
				# min-green heuristic: necessary to be here. 
				# because the same stage cannot gurantee minVal
				# if not pState.units[minIdx].maxout and stageId == minIdx and end < minStageStart + self.stage.min:
				# if not pState.units[minIdx].maxout and stageId == minIdx and end < minStageStart + self.stage.min:
				if end < minStageStart + self.stage.min:
					if not pUnit.maxout and stageId == minIdx:
						pUnit.lock = True
					elif stageId != minIdx:
						pUnit.childMinGreens.append(self.stage.id)
			else:
				pruneSelf = True
		return pruneSelf, nLinks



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
		unit.myState = self
		self.units[unit.stage.id] = unit

	def delUnit(self,unit):
		del self.units[unit.stage.id]

	def addParentState(self, stage, connList, pState,job=None):
		stageId = stage.id
		if not stageId in self.units:
			self.units[stageId] = StateUnit(pState,
				stage,connList,job)
			pState.childStates[stageId] = self






