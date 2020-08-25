import sys
import state as State
# import copy

class StateManager():
	def __init__(self,elapse,curConnIdx,curStage,conns):
		self.states = []		# all states
		self.parentStates = []	# parent states to gen newStates
		self.newStates = []		# new states
		self.elapse = elapse
		self.curConnIdx = curConnIdx
		self.curConn = conns[curConnIdx]
		self.curStageId = curStage.id
		# self.conns = conns  # {connIdx: connObj}
		# for stage-based opt
		self.stages = {}    # {id, stageObj}
		self.numJob = []	# num_of_jobs in non-empty each conn (e.g. [2,2,3])
		self.numJobBounds = []	# numJob+[1], used to gen state-id
		self.stageConnList = []	# [connObj1, connObj2, ...] with numJob, it's used to gen newState
		self.stageList = []
		for connIdx in sorted(conns):
			conn = conns[connIdx]
			for stage in conn.stages.values():
				if not stage.skippable and not stage.id in self.stages.keys():
					self.stages[stage.id] = stage
					stage.initJobs()
		for stageId in sorted(self.stages):
			stage = self.stages[stageId]
			jobLen = len(stage.jobs)
			self.numJob.append(jobLen)
			self.numJobBounds.append(jobLen+1)
			self.stageList.append(stage)
			stageConns = []
			for conn in conns.values():
				if stageId in conn.stages:
					 stageConns.append(conn)
			self.stageConnList.append(stageConns)
		self.nJobs = sum(self.numJob)	# total num of jobs
		self.jobIdx = 0
		self.stateIdx = 0
		print 'numJob: ', self.numJob
		self.initStates(self.curConn,curStage)

	def initStates(self, curConn, curStage):
		self.states[:] = []
		# create initial state (e.g. [0,0,0])
		initState = State.State(0, [0]*len(self.numJob))
		idx = self.stageList.index(curStage)
		initState.pUnits[curStage.id] = State.ParentUnit(
			None,curStage, self.stageConnList[idx],None)

		self.newStates.append(initState)
		self.states.append(initState)
		self.parentStates = self.states[:]
		# self.parentStates = list(self.states)
		self.jobIdx = 0
		self.stateIdx = 0

	def hasNewStates(self):
		if len(self.newStates) > 0:
			return True
		elif self.jobIdx >= self.nJobs:
			return False
		else:
			self.genNewStates()
			self.parentStates = self.newStates[:]
			# self.parentStates = list(self.newStates)
			return True

	def genNewStates(self):
		print ''
		stateSet = set()	#use set() to speed up finding existing state
		stateDict = {}		#use dict to speed up grabbing a state
		for parentState in self.parentStates:
			for j in range(len(self.numJob)):
				# create a newstate from parentstate
				stateList = parentState.stateList[:]
				# stateList = list(parentState.stateList)
				if stateList[j] == self.numJob[j]:
					continue
				stateList[j] += 1
				stage = self.stageList[j]
				connList = self.stageConnList[j]
				jobIdx = stateList[j] - 1 
				job = stage.jobs[jobIdx]
				# key to stage-base opt
				if job in parentState.jobs:
					continue
				stateId = self.genStateId(stateList)
				if stateId in stateSet:
					stateDict[stateId].addParentState(stage,connList,parentState,job)
				else:
					newState= State.State(stateId, stateList, parentState.jobs.copy())
					newState.addParentState(stage,connList,parentState,job)
					newState.jobs.add(job)
					self.states.append(newState)
					self.newStates.append(newState)
					stateSet.add(stateId)
					stateDict[stateId] = newState
		self.jobIdx += 1

	# def genNewStates(self):
	# 	print ''
	# 	stateSet = set()	#use set() to speed up finding existing state
	# 	stateDict = {}		#use dict to speed up grabbing a state
	# 	for parentState in self.parentStates:
	# 		for j in range(len(self.numJob)):
	# 			# create a newstate from parentstate
	# 			stateList = list(parentState.stateList)
	# 			if stateList[j] == self.numJob[j]:
	# 				continue
	# 			stateList[j] += 1
	# 			stage = self.stageList[j]
	# 			connList = self.stageConnList[j]
	# 			jobIdx = stateList[j] - 1 
	# 			job = stage.jobs[jobIdx]
	# 			# key to stage-base opt
	# 			if job in parentState.jobs:
	# 				continue
	# 			stateId = self.genStateId(stateList)
	# 			if stateId in stateSet:
	# 				stateDict[stateId].addParentState(stage,connList, parentState,job)
	# 			else:
	# 				newState= State.State(stateId, stateList, parentState.jobs.copy())
	# 				newState.addParentState(stage,connList,parentState,job)
	# 				newState.jobs.add(job)
	# 				self.states.append(newState)
	# 				self.newStates.append(newState)
	# 				stateSet.add(stateId)
	# 				stateDict[stateId] = newState
	# 	self.jobIdx += 1		

	def exploreNewStates(self):
		total_states = 0
		total_links = 0
		s = self.newStates[0]
		if sum(s.stateList) == 0:
			self.newStates = []
		else:
			for state in self.newStates:
				if len(state.pUnits) > 0:
					removeList = []
					for stageId, pUnit in state.pUnits.iteritems():
						pState = pUnit.pState
						pruneSelf, pruneAllSibs,numLinks = state.updateVal(
							self.elapse, self.curConnIdx, self.curStageId, stageId, pState)
						if pruneSelf:
							removeList.append([pState, stageId])
						elif pruneAllSibs:
							pState.removeLinks(stageId, False)
						# elif pruneYoungSibs:
						# 	pState.removeYoung(stageId, False)
						# raw_input("Press Enter to continue...")
						total_links += numLinks
					total_states += 1
					for pState, stageId in removeList:
						pState.removeLinks(stageId, True)
					# self.printState(state)
			while self.newStates:
				state = self.newStates.pop()
				if len(state.pUnits) == 0:
					# print '   prune ... {}'.format(state.stateList)
					self.parentStates.remove(state)
					# self.states.remove(state)
		return total_states, total_links	

	def genStateId(self, stateList):
		id = 0
		for i in range(len(stateList)):
			id = id*self.numJobBounds[i]+stateList[i]
		return id

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state.id)+' '+str(state)
		if len(state.pUnits) > 0:
			retval += " parent_states:"
			for connIdx in sorted(state.pUnits.keys()):
				retval += ' {'+ str(connIdx) + ': ' + str(state.pUnits[connIdx].pState)+'}'
		# sched = []
		pstages = []
		vals = []
		ends = []
		stages = []
		jobs = []
		for connIdx in sorted(state.pUnits):
			pUnit = state.pUnits[connIdx]
			# sched.append(pUnit.schedule)
			# sched2.append(pUnit.schedule2)
			pstages.append(pUnit.pStageId)
			vals.append(pUnit.value)
			ends.append(pUnit.ends[pUnit.job.conn.idx])   #?
			if pUnit.job:
				jobs.append(pUnit.job.id)
				stages.append(pUnit.stage.id)
			else:
				jobs.append(-1)
				stages.append(-1)
		# retval += ' sched:'+str(sched)
		retval += ' pstages:'+str(pstages)
		# retval += ' sched2:'+str(sched2)
		retval += ' vals:'+str(vals)
		retval += ' ends:'+str(ends)
		retval += ' stages:'+str(stages)
		retval += ' jobs:'+str(jobs)
		print retval

