import sys
import json
import job as Job
import state as State
import stage as Stage
import connection as Connection
import stateManager as StateManager
import stateManager2 as StateManager2
import random
import time

random.seed(30)

class DyProg():
	def __init__(self, data, old=False):
		# jobs
		self.NumJob = data['job']['NumJob']
		self.JobStart = data['job']['JobStart']
		self.JobEnd = data['job']['JobEnd']
		self.curConn = data['job']['curConn']
		self.curStage = data['job']['curStage']
		self.elapse = data['job']['elapse']

		# jobIdx: 0, 1, 2, ...
		self.jobs = dict() 		# {jobIdx: jobObj}
		# connIdx: 0, 1, 2, ... (change sequence of conns)
		self.conns = dict()		# {connIdx: connObj}
		self.stageManager = Stage.StageManager(data)
		self.init()
		if old:
			self.stateManager2 = StateManager2.StateManager(self.elapse,self.curConn,
				self.stageManager.stages[self.curStage], self.conns)
		else:
			self.stateManager = StateManager.StateManager(self.elapse,self.curConn,
				self.stageManager.stages[self.curStage], self.conns)
		self.solution = []

	# init self.jobs and self.conns
	def init(self):
		# note: only connections with jobs are added to self.conns
		jobIdx = 0
		for idx in range(len(self.NumJob)):
			nJobs = self.NumJob[idx]
			if nJobs > 0:
				jobs = []
				connection = self.stageManager.conns[idx] 
				jStart = 0
				prevEnd = 0
				for i in range(nJobs):
					jobStart = prevEnd
					jobEnd = jobStart + 1
					job = Job.Job(jobIdx,
						self.JobStart[jobIdx], self.JobEnd[jobIdx],connection)
					print job.toString()
					self.jobs[jobIdx] = job
					jobs.append(job)
					jStart = jobEnd + 1
					prevEnd = jobEnd
					jobIdx += 1
				# create all valid connections with jobs
				connection.addJobs(jobs)
				self.conns[idx] = connection
		# debug print
		for k in self.conns.keys():
			print 'idx:',k, self.conns[k].toString()
			

	def run(self, old=False):
		total_states = 0
		total_links = 0
		runStart = time.time()
		if old:
			while self.stateManager2.hasNewStates():
				subtotal, nLinks = self.stateManager2.exploreNewStatesOld()
				total_states += subtotal
				total_links += nLinks
		else:
			while self.stateManager.hasNewStates():
				subtotal, nLinks = self.stateManager.exploreNewStates()
				total_states += subtotal
				total_links += nLinks	
		runDur = time.time() - runStart
		print 'total jobs: {}   total conns: {}'.format(sum(self.NumJob), len(self.conns))
		print 'total explored states: {}     links: {}'.format(total_states, total_links)
		print 'total run duration: {:.3f} milliseconds'.format(runDur*1000)

	# def getSolutionSummary(self):
	# 	finalState = self.stateManager.states[-1]
	# 	minVal = sys.maxint
	# 	idx = sys.maxint
	# 	for k in finalState.pUnits.keys():
	# 		val = finalState.pUnits[k].value
	# 		if val < minVal:
	# 			minVal = val
	# 			idx = k
	# 	print '\nbest_schedule:{} best_val:{}'.format(finalState.pUnits[idx].schedule, minVal)

	def getSolution(self,old=False):
		if old:
			self.stateManager2.getSolution(self.conns)
			return

		# finalState = self.stateManager.states[-1]
		# minVal = sys.maxint
		# idx = sys.maxint
		# for k in finalState.pUnits.keys():
		# 	val = finalState.pUnits[k].value
		# 	# if val > minVal:
		# 	if val < minVal:
		# 		minVal = val
		# 		idx = k
		# print '\nbest_schedule:{} best_schedule2:{} best_val:{}'.format(
		# 	finalState.pUnits[idx].schedule, finalState.pUnits[idx].schedule2, minVal)
		finalState, idx = self.getFinalState()
		sched = list(reversed(finalState.pUnits[idx].schedule2))
		state = finalState
		cIdx = idx
		for cIdx in sched:
			pState = state.pUnits[cIdx].pState
			# set scheduled value to jobs
			job =  state.pUnits[cIdx].job
			connIdx = job.conn.idx
			jobEnd =  state.pUnits[cIdx].ends[connIdx]
			jobDur = job.end - job.start
			jobStart = jobEnd - jobDur
			job.setSchedule(jobStart, jobEnd,  state.pUnits[cIdx].stage.id) #.stateStages[cIdx].id)
			print '{} - (conn={:2d},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
				sum(state.stateList), connIdx,
				state.pUnits[cIdx].stage.id,
				state.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, state.pUnits[cIdx].value)
			state = pState

		total_delay = 0
		for conn in sorted(self.conns):
			jobStr = 'conn:{}'.format(conn)
			for job in self.conns[conn].jobs: 
				total_delay += job.schedEnd - job.end
				jobStr += '({} {} {} {} {}) '.format(job.schedStart,
					job.schedEnd, job.schedEnd-job.schedStart, job.schedEnd,
					job.schedStage)
			print jobStr
		print 'total_delay: {}'.format(total_delay)

	# due to stage-opt, it's possible to have more than one bottom level states	
	def getFinalState(self):
		fStates = []
		for state in reversed(self.stateManager.states):
			if sum(state.stateList) == self.stateManager.nJobs:
				fStates.append(state)
			else:
				break
		if len(fStates) > 1:
			print "There are {} final states!!!".format(len(fStates))

		minVal = sys.maxint
		minIdx = sys.maxint
		minState = None
		for state in fStates:
			for k in state.pUnits.keys():
				val = state.pUnits[k].value
				if val < minVal:
					minVal = val
					minIdx = k
					minState = state
		print '\nbest_schedule:{} best_schedule2:{} best_val:{}'.format(
			minState.pUnits[minIdx].schedule, minState.pUnits[minIdx].schedule2, minVal)
		return minState, minIdx
	 	
	def dpPrint(self):
		connDict = {}
		jobDict = {}
		for connIdx in sorted(self.conns):
			jobIds = [x.id for x in self.conns[connIdx].jobs]
			for job in self.conns[connIdx].jobs:
				jobDict[job.id] = {"start": job.start, "end":job.end, "connId":job.connId}
			connDict[connIdx] = {"jobs": jobIds, "min":self.conns[connIdx].min, 
				"max": self.conns[conn].max}
		print json.dumps(connDict, indent=4)
		print json.dumps(jobDict, indent=4)

