import sys
import state as State
# import copy

class StateManager():
	def __init__(self,elapse,curConnIdx,curStage,conns):
		self.newStates = []
		self.states = []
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
		# create pUnits of initState for connections in curStage
		# for connection in self.conns.values():
		# 	if connection in curStage.conns:
		# 		initState.pUnits[connection.idx] = State.ParentUnit(None,curStage,connection,None)
		idx = self.stageList.index(curStage)
		initState.pUnits[curStage.id] = State.ParentUnit(
			None,curStage, self.stageConnList[idx],None)

		self.newStates.append(initState)
		self.states.append(initState)
		self.jobIdx = 0
		self.stateIdx = 0

	def hasNewStates(self):
		if len(self.newStates) > 0:
			return True
		elif self.jobIdx >= self.nJobs:
			return False
		else:
			self.genNewStates()
			# print "{} new states are generated.".format(len(self.newStates))
			return True

	def genNewStates(self):
		print ''
		startIdx = self.stateIdx
		endIdx = len(self.states)
		for sIdx in range(startIdx,endIdx):
			parentState = self.states[sIdx]
			for j in range(len(self.numJob)):
				# create a newstate from parentstate
				stateList = list(parentState.stateList)
				if stateList[j] == self.numJob[j]:
					continue
				stateList[j] += 1
				newState= State.State(self.genStateId(stateList), stateList, parentState.jobs.copy())

				stage = self.stageList[j]
				connList = self.stageConnList[j]
				jobIdx = newState.getVal(j) - 1 
				job = stage.jobs[jobIdx]
				# key to stage-base opt
				if job in newState.jobs:
					continue
				try:
					idx = self.newStates.index(newState)
				except ValueError:
					newState.addParentState(stage,connList,parentState,job)
					newState.jobs.add(job)
					# newState.addParentState(connection.idx,parentState,connection,job)
					self.states.append(newState)
					self.newStates.append(newState)
				else:
					self.newStates[idx].addParentState(stage,connList, parentState,job)
					# self.newStates[idx].addParentState(connection.idx,parentState,connection,job)
		self.stateIdx= endIdx
		self.jobIdx += 1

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
					# saveList = []
					for stageId, pUnit in state.pUnits.iteritems():
						pState = pUnit.pState
						if pState == None:
							continue
						pruneSelf, numLinks = state.updateVal(
							self.elapse, self.curConnIdx, self.curStageId, stageId, pState)
						if pruneSelf:
							removeList.append([pState, stageId])
							# pState.removeLinks(stageId, True)
						# elif pruneAllSibs:
							# saveList.append([pState, stageId])
							# pState.removeLinks(stageId, False)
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
					self.states.remove(state)
		return total_states, total_links	

	def genStateId(self, stateList):
		id = 0
		for i in range(len(stateList)):
			id = id*self.numJobBounds[i]+stateList[i]
		return id


    # int value = 0;
    # for(int i=0; i<coodinates.length; i++) {
    #   value = value*bounds[i]+coodinates[i];
    # }
    # return value;value = (value-coodinates[i])/bounds[i];
    # }

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state.id)+' '+str(state)
		if len(state.pUnits) > 0:
			retval += " parent_states:"
			for connIdx in sorted(state.pUnits.keys()):
				retval += ' {'+ str(connIdx) + ': ' + str(state.pUnits[connIdx].pState)+'}'
		sched = []
		sched2 = []
		vals = []
		ends = []
		stages = []
		jobs = []
		for connIdx in sorted(state.pUnits):
			pUnit = state.pUnits[connIdx]
			sched.append(pUnit.schedule)
			sched2.append(pUnit.schedule2)
			vals.append(pUnit.value)
			ends.append(pUnit.ends[pUnit.job.conn.idx])   #?
			if pUnit.job:
				jobs.append(pUnit.job.id)
				stages.append(pUnit.stage.id)
			else:
				jobs.append(-1)
				stages.append(-1)
		retval += ' sched:'+str(sched)
		retval += ' sched2:'+str(sched2)
		retval += ' vals:'+str(vals)
		retval += ' ends:'+str(ends)
		retval += ' stages:'+str(stages)
		retval += ' jobs:'+str(jobs)
		print retval

