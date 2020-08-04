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
			initState.pUnits[i] = State.ParentUnit(i,None, curStage)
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
				if not newState in self.states:
					newState.addParentState(j,parentState)
					self.states.append(newState)
					self.newStates.append(newState)
				else:
					idx = self.states.index(newState)
					self.states[idx].addParentState(j,parentState)
		self.stateIdx= endIdx
		self.jobIdx += 1

	# def exploreNewState(self, state):
	# 	for connIdx, pState in state.parentStates.iteritems():
	# 		pruneSibs = state.updateVal(self.curConnIdx, self.connOjbs, connIdx, pState)
	# 		self.printState(state)
	# 		print 'prunSibs: ', pruneSibs
	# 		if pruneSibs:
	# 			pState.removeSiblings(connIdx)


	def exploreNewStates(self):
		total_states = 0
		total_links = 0
		s = self.newStates[0]
		if sum(s.stateList) == 0:
			self.newStates = []
		else:
			for state in self.newStates:
				if len(state.pUnits) > 0:
					selfRemoveList = []
					for connIdx, pUnit in state.pUnits.iteritems():
						pState = pUnit.pState
						if pState == None:
							continue
						pruneSelf, pruneSibs, numLinks = state.updateVal(
							self.elapse, self.curConnIdx, self.connOjbs, connIdx, pState)
						if pruneSelf:
							selfRemoveList.append([pState, connIdx])
							# pState.removeLinks(connIdx, True)
						elif pruneSibs:
							pState.removeLinks(connIdx, False)
						# raw_input("Press Enter to continue...")
						total_links += numLinks
						# print ' jjjjj: {}'.format(pState.stateList)
					total_states += 1
					for pState, connIdx in selfRemoveList:
						pState.removeLinks(connIdx, True)
					self.printState(state)
			while self.newStates:
				state = self.newStates.pop()
				if len(state.pUnits) == 0:
					print '   prune ... {}'.format(state.stateList)
					# self.printState(state)
					self.states.remove(state)
		return total_states, total_links	


	def exploreNewStatesOld(self):
		total_states = 0
		total_links = 0
		for state in self.newStates:
			nLinks = state.updateVals(self.elapse, self.curConnIdx, self.connOjbs)
			total_states += 1
			total_links += nLinks
			self.printState(state)
		self.newStates = []
		return total_states, total_links

	# def chooseState(self):
	# 	for state in self.newStates:
	# 		for connIdx, pState in state.parentStates.iteritems():
	# 			# print 'pState.schedules[connIdx] {} {} '.format(connIdx,pState.schedules)
	# 			if pState.schedules[connIdx] and connIdx == pState.schedules[connIdx][-1]:
	# 				self.newStates.remove(state)
	# 				self.exploreNewState(state)
	# 				return
	# 	state = self.newStates.pop()
	# 	self.exploreNewState(state)


	# generate all states and put them in a sequence (self.states)
	# for future exploration
	# note: each state's parents are also generated here
	# alg complexity = searchSpace
	# def genAllStates(self):
	# 	self.initStates()
	# 	startIdx = 0
	# 	endIdx = 1
	# 	for i in range(self.nJobs):
	# 		for sIdx in range(startIdx,endIdx):
	# 			parentState = self.states[sIdx]
	# 			for j in range(self.nRoutes):
	# 				newState = State.State(list(parentState.stateList))
	# 				if newState.getVal(j) == self.numJob[j]:
	# 					continue
	# 				newState.addVal(j, 1)
	# 				if not newState in self.states:
	# 					newState.addParentState(j,parentState)
	# 					self.states.append(newState)
	# 				else:
	# 					idx = self.states.index(newState)
	# 					self.states[idx].addParentState(j,parentState)
	# 		startIdx = endIdx
	# 		endIdx = len(self.states)

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state)
		if len(state.pUnits) > 0:
			retval += " parent_states:"
			for connIdx in state.pUnits.keys():
				retval += ' {'+ str(connIdx) + ': ' + str(state.pUnits[connIdx].pState)+'}'
		sched = []
		vals = []
		ends = []
		for i in range(len(state.stateList)):
			if i in state.pUnits.keys():
				pUnit = state.pUnits[i]
				sched.append(pUnit.schedule)
				vals.append(pUnit.value)
				ends.append(pUnit.end)
		retval += ' sched:'+str(sched)
		retval += ' vals:'+str(vals)
		retval += ' ends:'+str(ends)
		print retval

	def printStates(self):
		for state in self.states:
			self.printState(state)
		print 'total states: ', len(self.states)
