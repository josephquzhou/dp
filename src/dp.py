import json
import job as Job
import state as State
import connection as Connection
import stateManager as StateManager
import random

random.seed(30)

class DyProg():
	def __init__(self):
		# jobs
		self.NumJob = [0, 0, 0, 2, 0, 0, 1, 0, 0, 0, 2, 0, 0]
		self.jobDurMax = 3
		self.jobGapMax = 3
		# self.JobStart = [0, 168, 15, 55, 0, 111, 161]
		# self.JobEnd = [67, 198, 25, 65, 83, 121, 191]

		# connections
		self.connMin = [0,0,0,40,0,0,40,0,0,0,40,0,0] 
		self.connMax = [0,0,0,310,0,0,120,0,0,0,280,0,0] 
		self.connSequence = [3,6,10]	#seq changing seq
		self.curConn = 3				#current conn

		# jobIdx: 0, 1, 2, ...
		self.jobs = dict() 		# {jobIdx: jobObj}
		# connIdx: 0, 1, 2, ... (change sequence of conns)
		self.conns = dict()		# {connIdx: connObj}

		self.init()
		self.stateManager = StateManager.StateManager(self.curConn,self.conns)

		self.solution = []

	def init(self):
		# init jobs and conns
		jobIdx = 0
		for idx in range(len(self.NumJob)):
			nJobs = self.NumJob[idx]
			if nJobs > 0:
				jobs = []
				connection = Connection.Connection(idx,
					self.connMin[idx],self.connMax[idx])
				jStart = 0
				prevEnd = 0
				for i in range(nJobs):
					jobStart = prevEnd + random.randint(jStart,jStart+self.jobGapMax)
					jobEnd = jobStart + random.randint(1,self.jobDurMax)
					job = Job.Job(jobIdx,
						jobStart, jobEnd,connection)
					print job.toString()
					self.jobs[jobIdx] = job
					jobs.append(job)
					jStart = jobEnd + 1
					prevEnd = jobEnd
					jobIdx += 1
				# create all valid connections with jobs
				connection.jobs = jobs
				self.conns[idx] = connection
		for k in self.conns.keys():
			connIdx = self.connSequence.index(k)
			if connIdx == len(self.connSequence)-1:
				k2 = self.connSequence[0]
			else:
				k2 = self.connSequence[connIdx + 1]
			self.conns[k].next = self.conns[k2]
			self.conns[k2].prev = self.conns[k]
		# debug print
		for k in self.conns.keys():
			print self.conns[k].toString()

	def run(self):
		total = 0
		while self.stateManager.hasNewStates():
			subtotal = self.stateManager.exploreNewStates()
			# subtotal = self.stateManager.exploreNewStatesOld()
			total += subtotal
		print 'total explored space: {}'.format(total)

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

