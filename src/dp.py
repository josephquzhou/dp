import sys
import json
import job as Job
import state as State
import stage as Stage
import connection as Connection
import stateManager as StateManager
import random

random.seed(30)

class DyProg():
	def __init__(self, data):
		# jobs
		self.NumJob = data['job']['NumJob']
		self.JobStart = data['job']['JobStart']
		self.JobEnd = data['job']['JobEnd']
		self.curConn = data['job']['curConn']
		self.curStage = data['job']['curStage']
		self.elapse = data['job']['elapse']
		# self.NumJob = [0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 3, 0, 0]
		# self.JobStart = [0, 168, 15, 55, 0, 111, 161]
		# self.JobEnd = [67, 198, 25, 65, 83, 121, 191]
		# self.JobStart = [0, 168, 15, 55, 0, 111, 161]
		# self.JobEnd = [67, 198, 25, 65, 83, 121, 191]

		# connections
		# self.connMin = [0,0,0,40,0,0,40,0,0,0,40,0,0] 
		# self.connMax = [0,0,0,310,0,0,120,0,0,0,280,0,0] 
		# self.connSequence = [3,6,10]	#seq changing seq
		# self.curConn = 3				#current conn
		# self.curStage = 5
		# self.curStage = 0
		# self.elapse = 0
		# self.elapse = 50

		# jobIdx: 0, 1, 2, ...
		self.jobs = dict() 		# {jobIdx: jobObj}
		# connIdx: 0, 1, 2, ... (change sequence of conns)
		self.conns = dict()		# {connIdx: connObj}

		self.stageManager = Stage.StageManager(data)
		self.init()
		self.stateManager = StateManager.StateManager(self.elapse,self.curConn,
			self.stageManager.stages[self.curStage], self.conns)

		self.solution = []

	def init(self):
		# init jobs and self.conns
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
			print self.conns[k].toString()

	def run(self, old=False):
		total_states = 0
		total_links = 0
		while self.stateManager.hasNewStates():
			if old:
				subtotal, nLinks = self.stateManager.exploreNewStatesOld()
			else:
				subtotal, nLinks = self.stateManager.exploreNewStates()
			total_states += subtotal
			total_links += nLinks
		print 'total explored states: {}     links: {}'.format(total_states, total_links)

	def getSolution(self):
		finalState = self.stateManager.states[-1]
		minVal = sys.maxint
		idx = sys.maxint
		for k in finalState.pUnits.keys():
			val = finalState.pUnits[k].value
			if val < minVal:
				minVal = val
				idx = k
		print '\nbest_schedule:{} best_val:{}'.format(finalState.pUnits[idx].schedule, minVal)

		# for i in range(len(finalState.values)):
		# 	val = finalState.values[i]
		# 	if val == -1:
		# 		continue
		# 	elif val < minVal:
		# 		minVal = val
		# 		idx = i
		# print '\nbest_schedule:{} best_val:{}'.format(finalState.schedules[idx], minVal)

		# state = finalState
		# cIdx = idx
		# # cIdx = finalState.schedules[idx]
		# while state:
		# 	pState = state.parentStates[cIdx]
		# 	# set scheduled value to jobs
		# 	job = state.jobs[cIdx]
		# 	jobEnd = state.ends[cIdx]
		# 	jobDur = job.end - job.start
		# 	jobStart = jobEnd - jobDur
		# 	job.setSchedule(jobStart, jobEnd, state.stateStages[cIdx].id)
		# 	print '{} - (conn={},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
		# 		sum(state.stateList), cIdx,
		# 		state.stateStages[cIdx].id,
		# 		state.stateList, jobStart, jobEnd, jobDur, jobEnd-job.end, state.values[cIdx])
		# 	state = pState
		# 	print pState.schedules[cIdx]
		# 	cIdx = pState.schedules[cIdx]




		sched = list(reversed(finalState.pUnits[idx].schedule))
		state = finalState
		cIdx = idx
		for cIdx in sched:
			pState = state.pUnits[cIdx].pState
			# set scheduled value to jobs
			job =  state.pUnits[cIdx].job #.jobs[cIdx]
			jobEnd =  state.pUnits[cIdx].end #.ends[cIdx]
			jobDur = job.end - job.start
			jobStart = jobEnd - jobDur
			job.setSchedule(jobStart, jobEnd,  state.pUnits[cIdx].stage.id) #.stateStages[cIdx].id)
			print '{} - (conn={},stage={}): {}\tst={}\tend={}\tdur={}\tdelay={}\tval={}'.format(
				sum(state.stateList), cIdx,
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

