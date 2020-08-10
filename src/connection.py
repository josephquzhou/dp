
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

	# def phaseSwitchTime(self, prevConnIdx):
	# 	# print 'connection - idx:{} to nexIdx:{}'.format(self.idx, nextConnIdx)
	# 	t = 0
	# 	if not self.idx == prevConnIdx:
	# 		t += 50
	# 	else:
	# 		return t
	# 	prev = self.prev
	# 	# find prevConn andadd50 along the way 
	# 	while not prev.idx == prevConnIdx:
	# 		t += 50
	# 		prev = prev.prev
	# 	return t

	def getPermitTime(self, elapse, pState, pConnIdx, cConnIdx, cConn, firstPhase=False):
		pUnit = pState.pUnits[pConnIdx]
		pConnEnd = pUnit.end
		pStage = pUnit.stage
		stage = pStage
		if cConn in pStage.conns:
			if cConnIdx == pConnIdx:
				t = pUnit.end
			else:
				# different conns belong to the same stage
				if cConnIdx in pState.pUnits.keys():
					t = pState.pUnits[cConnIdx].end
				else:
					t = pUnit.stageStart + pStage.startup
			stageStart = pUnit.stageStart
		else:
			if firstPhase:
				t = max(0, pStage.min - elapse) + pStage.clearance
			else:
				jobEnd = 0
				for pcIdx in pState.pUnits.keys():
					if pState.pUnits[pcIdx].stage == stage and pState.pUnits[pcIdx].end > jobEnd:
						jobEnd = pState.pUnits[pcIdx].end
				t = max(jobEnd, pUnit.stageStart + pStage.min) + pStage.clearance
			stage = pStage.nextStage
			while stage.isSkipable():
				stage = stage.nextStage
			while not cConn in stage.conns:
				t += stage.min + stage.clearance
				# Joe: the following code if-check should be activated
				# if not stage.isSkipable():
				# 	t +=  stage.min + stage.clearance
				stage = stage.nextStage
				while stage.isSkipable():
					stage = stage.nextStage
			stageStart = t
			t += stage.startup
		return t, stage, stageStart

	def getPermitTime1(self, elapse, pState, pConnIdx, cConnIdx, cConn, firstPhase=False):
		pConnEnd = pState.ends[pConnIdx]
		pStage = pState.stateStages[pConnIdx]
		stage = pStage
		if cConn in pStage.conns:
			if cConnIdx == pConnIdx:
				t = pState.ends[cConnIdx]
			else:
				# different conns belong to the same stage
				if cConnIdx in pState.parentStates.keys():
					t = pState.ends[cConnIdx]
				else:
					t = pState.stateStageStarts[pConnIdx] + pStage.startup
			stageStart = pState.stateStageStarts[pConnIdx]
				# t = max(pState.ends[cConnIdx], pState.stateStageStarts[pConnIdx])
				# print '   JJJ1: pState.ends[{}]={} pState.stateStageStarts[{}]={}'.format(
				# 	cConnIdx,
				# 	pState.ends[cConnIdx], pConnIdx, pState.stateStageStarts[pConnIdx])
		else:
			if firstPhase:
				t = max(0, pStage.min - elapse) + pStage.clearance
			else:
				jobEnd = 0
				for pcIdx in pState.parentStates.keys():
					if pState.stateStages[pcIdx] == stage and pState.ends[pcIdx] > jobEnd:
						jobEnd = pState.ends[pcIdx]
				t = max(jobEnd, pState.stateStageStarts[pConnIdx] + pStage.min) + pStage.clearance
			stage = pStage.nextStage
			while stage.isSkipable():
				stage = stage.nextStage
			while not cConn in stage.conns:
				t += stage.min + stage.clearance
				# Joe: the following code if-check should be activated
				# if not stage.isSkipable():
				# 	t +=  stage.min + stage.clearance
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
