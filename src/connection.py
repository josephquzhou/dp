
import sys

class Connection():
	def __init__(self, idx):
		self.idx = idx
		self.jobs = []
		self.stages = {}

	def addJobs(self, jobs):
		self.jobs = jobs

	def addStage(self, stage):
		self.stages[stage.id] = stage

	def getStage(self, id):
		return self.stages[id]

	def getPermitTime(self, elapse, pState, pCIdx, cIdx, conn, firstPhase=False):
		# pConnEnd = pState.ends[pCIdx]
		# print '    JJJJJ: pCIdx:{} cIdx:{} pState.ends:{}'.format(pCIdx,cIdx,pState.ends[pCIdx])
		pStage = pState.stateStages[pCIdx]
		stage = pStage # as return val
		# same stage
		if conn in pStage.conns:
			if firstPhase:
				t = 0
			# elif cIdx == pCIdx:
			# 	t = pState.ends[pCIdx][cIdx]
			else:
				# different conns belong to the same stage
				if pState.ends[pCIdx][cIdx] == 0:
					t = pState.stateStageStarts[pCIdx] + pStage.startup
				else:
					t = pState.ends[pCIdx][cIdx]
				# else:
					# t = pState.stateStageStarts[pCIdx] + pStage.startup
			stageStart = pState.stateStageStarts[pCIdx]
		else:
			if firstPhase:
				t = max(0, pStage.min - elapse) + pStage.clearance
			else:
				jobEnd = 0
				# get max jobEnd in case siblings are in the same stage
				# for pcIdx in pState.parentStates.keys():
				# 	if pState.values[pcIdx] != -1 and pState.stateStages[pcIdx] == pStage and \
				# 		pState.ends[pcIdx] > jobEnd:
				# 		jobEnd = pState.ends[pcIdx]
				for idx in range(len(pState.ends[pCIdx])):
					if pState.ends[pCIdx][idx] > jobEnd:
						jobEnd = pState.ends[pCIdx][idx]
				t = max(jobEnd, pState.stateStageStarts[pCIdx] + pStage.min) + pStage.clearance
			stage = pStage.nextStage
			while stage.isSkipable():  # probably unnecessary
				stage = stage.nextStage
			while not conn in stage.conns:
				t += stage.min + stage.clearance
				stage = stage.nextStage
				while stage.isSkipable():
					stage = stage.nextStage
			stageStart = t
			t += stage.startup
		return t, stage, stageStart

	# required to use connObj as dict key
	# def __hash__(self):
	# 	return hash(self.idx)

	def toString(self):
		return 'conn - idx:{} #jobs:{} jobIdxs:{} stageIds:{}'. \
			format(self.idx, len(self.jobs), 
				[job.id for job in self.jobs],
				[self.stages[k].id for k in self.stages])
