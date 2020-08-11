import sys
import state as State
# import copy

class StateManager():
	def __init__(self,elapse,curConn,curStage, conns):
		self.newStates = []
		self.states = []
		self.elapse = elapse
		self.curConnIdx = 0
		self.numJob = []	# all num_of_jobs in each conn (e.g. [2,2,3])
		# connOjbs: parameter passed to state.updateVals to calc phase-switch time
		self.connOjbs = []	# pass as a parameter to state.updateVals to calc phase-switch time
		for conn in sorted(conns):
			self.numJob.append(len(conns[conn].jobs))
			self.connOjbs.append(conns[conn])
			if conn == curConn:
				self.curConnIdx = len(self.connOjbs) - 1
		self.nJobs = sum(self.numJob)	# total num of jobs
		self.nRoutes = len(self.numJob)	# total num of routes (conns/phases/stages)
		self.jobIdx = 0
		self.stateIdx = 0
		self.pruneOn = True
		# self.pruneOn = False
		print 'numJob: ', self.numJob
		self.initStates(curStage)

	def initStates(self, curStage):
		self.states[:] = []
		# create initial state (e.g. [0,0,0])
		initState = State.State([0]*self.nRoutes)
		# Joe: create all PUnits. however I believe we only need one
		# try to figure it out later
		for i in range(self.nRoutes):
			initState.pUnits[i] = State.ParentUnit(i,None,curStage)
		# initState.stateStages = [curStage]*self.nRoutes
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
			for j in range(self.nRoutes):
				# create a newstate from parentstate
				newState = State.State(list(parentState.stateList))
				if newState.getVal(j) == self.numJob[j]:
					continue
				newState.addVal(j, 1)	#modify newState
				try:
					idx = self.newStates.index(newState)
				except ValueError:
					newState.addParentState(j,parentState)
					self.states.append(newState)
					self.newStates.append(newState)
				else:
					self.newStates[idx].addParentState(j,parentState)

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
						pruneSelf, pruneAllSibs, numLinks = state.updateVal(
							self.elapse, self.curConnIdx, self.connOjbs, connIdx, pState)
						if pruneSelf:
							removeList.append([pState, connIdx])
							# pState.removeLinks(connIdx, True)
						elif pruneAllSibs:
							# saveList.append([pState, connIdx])
							pState.removeLinks(connIdx, False)
						# elif pruneYoungSibs:
						# 	pState.removeYoung(connIdx, False)
						# raw_input("Press Enter to continue...")
						total_links += numLinks
						# print ' jjjjj: {}'.format(pState.stateList)
					total_states += 1
					for pState, connIdx in removeList:
						pState.removeLinks(connIdx, True)
					self.printState(state)
			while self.newStates:
				state = self.newStates.pop()
				if len(state.pUnits) == 0:
					# print '   prune ... {}'.format(state.stateList)
					self.states.remove(state)
		return total_states, total_links	


	def exploreNewStatesOld(self):
		total_states = 0
		total_links = 0
		for state in self.newStates:
			if sum(state.stateList) == 0:
				continue
			nLinks = state.updateVals(self.elapse, self.curConnIdx, self.connOjbs)
			total_states += 1
			total_links += nLinks
			self.printState(state)
		self.newStates = []
		return total_states, total_links

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state)
		if len(state.pUnits) > 0:
			retval += " parent_states:"
			for connIdx in state.pUnits.keys():
				retval += ' {'+ str(connIdx) + ': ' + str(state.pUnits[connIdx].pState)+'}'
		sched = []
		vals = []
		ends = []
		stages = []
		jobs = []
		for i in range(len(state.stateList)):
			if i in state.pUnits.keys():
				pUnit = state.pUnits[i]
				sched.append(pUnit.schedule)
				vals.append(pUnit.value)
				ends.append(pUnit.end)
				if pUnit.job:
					jobs.append(pUnit.job.id)
					stages.append(pUnit.stage.id)
				else:
					jobs.append(-1)
					stages.append(-1)
		retval += ' sched:'+str(sched)
		retval += ' vals:'+str(vals)
		retval += ' ends:'+str(ends)
		retval += ' stages:'+str(stages)
		retval += ' jobs:'+str(jobs)
		print retval

	# def printStates(self):
	# 	for state in self.states:
	# 		self.printState(state)
	# 	print 'total states: ', len(self.states)
