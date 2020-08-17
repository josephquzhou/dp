import sys
import state2 as State
# import copy

class StateManager():
	def __init__(self,elapse,curConn,curStage, conns):
		self.newStates = []
		self.states = []
		self.elapse = elapse
		self.curConnIdx = -1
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
		initState.stateStages = [curStage]*self.nRoutes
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

				
				# if not newState in self.states:
				# 	newState.addParentState(j,parentState)
				# 	self.states.append(newState)
				# 	self.newStates.append(newState)
				# else:
				# 	idx = self.states.index(newState)
				# 	self.states[idx].addParentState(j,parentState)
		self.stateIdx= endIdx
		self.jobIdx += 1

	# def exploreNewState(self, state):
	# 	for connIdx, pState in state.parentStates.iteritems():
	# 		pruneSibs = state.updateVal(self.curConnIdx, self.connOjbs, connIdx, pState)
	# 		self.printState(state)
	# 		print 'prunSibs: ', pruneSibs
	# 		if pruneSibs:
	# 			pState.removeSiblings(connIdx)


	# def exploreNewStates(self):
	# 	total_states = 0
	# 	total_links = 0
	# 	s = self.newStates[0]
	# 	if sum(s.stateList) == 0:
	# 		self.newStates = []
	# 	else:
	# 		for state in self.newStates:
	# 			if len(state.parentStates) > 0:
	# 				selfRemoveList = []
	# 				for connIdx, pState in state.parentStates.iteritems():
	# 					pruneSelf, pruneSibs, numLinks = state.updateVal(
	# 						self.elapse, self.curConnIdx, self.connOjbs, connIdx, pState)
	# 					if pruneSelf:
	# 						selfRemoveList.append([pState, connIdx])
	# 						# pState.removeLinks(connIdx, True)
	# 					elif pruneSibs:
	# 						pState.removeLinks(connIdx, False)
	# 					# raw_input("Press Enter to continue...")
	# 					total_links += numLinks
	# 					# print ' jjjjj: {}'.format(pState.stateList)
	# 				total_states += 1
	# 				for pState, connIdx in selfRemoveList:
	# 					pState.removeLinks(connIdx, True)
	# 				self.printState(state)
	# 		while self.newStates:
	# 			state = self.newStates.pop()
	# 			if len(state.parentStates) == 0:
	# 				print '   prune ... {}'.format(state.stateList)
	# 				# self.printState(state)
	# 				self.states.remove(state)
	# 	return total_states, total_links	


	def exploreNewStatesOld(self):
		total_states = 0
		total_links = 0
		for state in self.newStates:
			nLinks = state.updateVals(self.elapse, self.curConnIdx, self.connOjbs)
			total_states += 1
			total_links += nLinks
			# self.printState(state)
		self.newStates = []
		return total_states, total_links

	def printState(self, state):
		retval = 'state: '+str(state.totalVal())+' '+str(state)
		if len(state.parentStates) > 0:
			retval += " parent_states:"
			for connIdx in state.parentStates.keys():
				retval += ' {'+ str(connIdx) + ': ' + str(state.parentStates[connIdx])+'}'
		retval += ' sched:'+str(state.schedules)
		retval += ' vals:'+str(state.values)
		retval += ' ends:'+str(state.ends)
		print retval

	# def printStates(self):
	# 	for state in self.states:
	# 		self.printState(state)
	# 	print 'total states: ', len(self.states)

	def getSolution(self, conns):
		finalState = self.states[-1]
		# minVal = 0
		minVal = sys.maxint
		idx = sys.maxint
		for k in finalState.parentStates.keys():
			val = finalState.values[k]
			# if val > minVal:
			if val < minVal:
				minVal = val
				idx = k
		print '\nbest_schedule:{} best_val:{}'.format(finalState.schedules[idx], minVal)

		sched = list(reversed(finalState.schedules[idx]))
		state = finalState
		cIdx = idx
		for cIdx in sched:
			pState = state.parentStates[cIdx]
			# set scheduled value to jobs
			job =  state.jobs[cIdx]
			jobEnd =  state.ends[cIdx][cIdx]
			jobDur = job.end - job.start
			jobStart = jobEnd - jobDur
			job.setSchedule(jobStart, jobEnd,  state.stateStages[cIdx].id)
			print '{} - (conn={},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
				sum(state.stateList), cIdx,
				state.stateStages[cIdx].id,
				state.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, state.values[cIdx])
			state = pState

		total_delay = 0
		for conn in sorted(conns):
			jobStr = 'conn:{}'.format(conn)
			for job in conns[conn].jobs: 
				total_delay += job.schedEnd - job.end
				jobStr += '({} {} {} {} {}) '.format(job.schedStart,
					job.schedEnd, job.schedEnd-job.schedStart, job.schedEnd,
					job.schedStage)
			print jobStr
		print 'total_delay: {}'.format(total_delay)

