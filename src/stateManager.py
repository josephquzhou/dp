
import state as State
# import copy

class StateManager():
	def __init__(self,conns):
		self.curState = []
		self.states = []
		self.numJob = []	# all num_of_jobs in each conn (e.g. [2,2,3])
		for conn in sorted(conns):
			self.numJob.append(len(conns[conn].jobs))
		self.nRoutes = len(self.numJob)
		# append initial state (e.g. [0,0,0])
		# self.states.append(State.State([0]*self.nRoutes))
		self.stateIdx = 0
		self.routeIdx = 0
		print 'numJob: ', self.numJob

	def initStates(self):
		self.states[:] = []
		# create initial state (e.g. [0,0,0])
		initState = State.State([0]*self.nRoutes)
		self.states.append(initState)
		self.stateIdx = 0

	# generate all states and put them in a sequence (self.states)
	# for future exploration
	# note: each state's parents are also generated here
	def genAllStates(self):
		self.initStates()
		startIdx = 0
		endIdx = 1
		for i in range(sum(self.numJob)):
			for sIdx in range(startIdx,endIdx):
				parentState = self.states[sIdx]
				for j in range(self.nRoutes):
					newState = State.State(list(parentState.stateList))
					if newState.getVal(j) == self.numJob[j]:
						continue
					newState.addVal(j, 1)
					if not newState in self.states:
						newState.addParentState(j,parentState)
						self.states.append(newState)
					else:
						idx = self.states.index(newState)
						self.states[idx].addParentState(j,parentState)
			startIdx = endIdx
			endIdx = len(self.states)

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state)
		if len(state.parentStates) > 0:
			retval += " parent_states:"
			for connIdx in state.parentStates.keys():
				retval += ' {'+ str(connIdx) + ': ' + str(state.parentStates[connIdx])+'}'
		retval += ' sched:'+str(state.schedules)
		retval += ' vals:'+str(state.values)
		print retval

	def printStates(self):
		for state in self.states:
			self.printState(state)
		print 'total states: ', len(self.states)

	# old code for dynamically state generation
	# def getNextState(self):
	# 	parentState = self.states[self.stateIdx]
	# 	newState = State.State(list(parentState.stateList))
	# 	while newState.getVal(self.routeIdx) == self.numJob[self.routeIdx]:
	# 		self.moveToNextIdx()
	# 	newState.addVal(self.routeIdx, 1)
	# 	newState.addParentState(parentState)
	# 	self.moveToNextIdx()
	# 	for state in self.states:
	# 		if newState == state:
	# 			state.addParentState(parentState)
	# 			return self.getNextState()
	# 	else:
	# 		self.states.append(newState)
	# 		if newState.totalVal() == sum(self.numJob):
	# 			return False
	# 		return True

	# def moveToNextIdx(self):
	# 	if self.routeIdx == (self.nRoutes - 1):
	# 		self.routeIdx = 0
	# 		self.stateIdx += 1
	# 		# print '\n'
	# 	else:
	# 		self.routeIdx += 1