import json
import job as Job
import state as State
import connection as Connection
import stateManager as StateManager

class DyProg():
	def __init__(self):
		# jobs
		self.NumJob = [0, 0, 0, 2, 0, 0, 1, 0, 0, 0, 2, 0, 0]
		self.JobStart = [0, 168, 15, 55, 0, 111, 161]
		self.JobEnd = [67, 198, 25, 65, 83, 121, 191]

		# connections
		self.connMin = [0,0,0,50,0,0,50,0,0,0,50,0,0] 
		self.connMax = [0,0,0,310,0,0,120,0,0,0,280,0,0] 
		self.connSequence = [3,6,10]	#seq changing seq
		self.curConn = 3				#current conn

		# jobIdx: 0, 1, 2, ...
		self.jobs = dict() 		# {jobIdx: jobObj}
		# connIdx: 0, 1, 2, ... (change sequence of conns)
		self.conns = dict()		# {connIdx: connObj}

		self.initConns()
		self.stateManager = StateManager.StateManager(self.conns)
		# self.stateManager.genAllStates()

		self.solution = []

	def initConns(self):
		jobIdx = 0
		for idx in range(len(self.NumJob)):
			connJob = self.NumJob[idx]
			if connJob > 0:
				jobs = []
				for i in range(connJob):
					job = Job.Job(jobIdx, self.JobStart[jobIdx],
						self.JobEnd[jobIdx],connJob)
					self.jobs[jobIdx] = job
					jobs.append(job)
					jobIdx += 1
				# create all valid connections with jobs
				self.conns[idx] = Connection.Connection(idx,jobs,
					self.connMin[idx],self.connMax[idx])

	def run(self):
		while self.stateManager.hasNewStates():
			self.stateManager.exploreNewStates()
		# count = 0
		# for state in self.stateManager.states:
		# 	count += 1
		# 	state.updateVals(self.NumJob,self.JobStart,self.JobEnd)
		# 	self.stateManager.printState(state)
		# print 'Total states explored: {}'.format(count)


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

