import sys
import state as State
# import copy

class StateManager():
	def __init__(self,elapse,curConnIdx,curStage, conns):
		self.newStates = []
		self.states = []
		self.elapse = elapse
		self.curConnIdx = curConnIdx
		self.conns = conns
		self.numJob = []	# all num_of_jobs in each conn (e.g. [2,2,3]), no zero in this list
		self.connList = []	# [connObj1, connObj2, ...] with numJob, it's used to gen newState
		for connIdx in sorted(conns):
			self.numJob.append(len(conns[connIdx].jobs))
			self.connList.append(conns[connIdx])
		self.nJobs = sum(self.numJob)	# total num of jobs
		self.jobIdx = 0
		self.stateIdx = 0
		print 'numJob: ', self.numJob
		self.initStates(curStage)

	def initStates(self, curStage):
		self.states[:] = []
		# create initial state (e.g. [0,0,0])
		initState = State.State([0]*len(self.numJob))
		# create pUnits of initState for connections in curStage
		for connection in self.conns.values():
			if connection in curStage.conns:
				initState.pUnits[connection.idx] = State.ParentUnit(None,curStage,connection,None)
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
				newState = State.State(list(parentState.stateList))
				if newState.getVal(j) == self.numJob[j]:
					continue
				newState.addVal(j, 1)	#modify newState

				connection = self.connList[j]
				jobIdx = newState.getVal(j) - 1 
				job = connection.jobs[jobIdx]
				try:
					idx = self.newStates.index(newState)
				except ValueError:
					newState.addParentState(connection.idx,parentState,connection,job)
					self.states.append(newState)
					self.newStates.append(newState)
				else:
					self.newStates[idx].addParentState(connection.idx,parentState,connection,job)

				# if not newState in self.newStates:
				# 	newState.addParentState(j,parentState)
				# 	self.states.append(newState)
				# 	self.newStates.append(newState)
				# else:
				# 	idx = self.newStates.index(newState)
				# 	self.newStates[idx].addParentState(j,parentState)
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
					for connIdx, pUnit in state.pUnits.iteritems():
						pState = pUnit.pState
						if pState == None:
							continue
						pruneSelf, numLinks = state.updateVal(
							self.elapse, self.curConnIdx, connIdx, pState)
						if pruneSelf:
							removeList.append([pState, connIdx])
							# pState.removeLinks(connIdx, True)
						# elif pruneAllSibs:
							# saveList.append([pState, connIdx])
							# pState.removeLinks(connIdx, False)
						# elif pruneYoungSibs:
						# 	pState.removeYoung(connIdx, False)
						# raw_input("Press Enter to continue...")
						total_links += numLinks
					total_states += 1
					for pState, connIdx in removeList:
						pState.removeLinks(connIdx, True)
					# self.printState(state)
			while self.newStates:
				state = self.newStates.pop()
				if len(state.pUnits) == 0:
					# print '   prune ... {}'.format(state.stateList)
					self.states.remove(state)
		return total_states, total_links	

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state)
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
			ends.append(pUnit.end)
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

