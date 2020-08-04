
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
		# pConnEnd = pState.ends[pConnIdx]
		# pStage = pState.stateStages[pConnIdx]
		stage = pStage
		if cConn in pStage.conns:
			if cConnIdx == pConnIdx:
				# t = pState.ends[cConnIdx]
				t = pUnit.end
			else:
				# t = max(pState.ends[cConnIdx], pState.stateStageStarts[pConnIdx])
				# different conns belong to the same stage
				if cConnIdx in pState.pUnits.keys():
					t = pState.pUnits[cConnIdx].end
				else:
					t = pUnit.stageStart
				# print '   JJJ1: pState.ends[{}]={} pState.stateStageStarts[{}]={}'.format(
				# 	cConnIdx,
				# 	pState.ends[cConnIdx], pConnIdx, pState.stateStageStarts[pConnIdx])
		else:
			if firstPhase:
				t = max(0, pStage.min - elapse) + pStage.clearance
			else:
				t = max(pState.pUnits[pConnIdx].end, pStage.min) + pStage.clearance
			stage = pStage.nextStage
			while not cConn in stage.conns:
				t += stage.min + stage.clearance
				# Joe: the following code if-check should be activated
				# if not stage.isSkipable():
				# 	t +=  stage.min + stage.clearance
				stage = stage.nextStage
			t += stage.startup
		# print '   JJJ3: {}'.format(t)
		return t, stage


	# required to use connObj as dict key
	# def __hash__(self):
	# 	return hash(self.idx)

	def toString(self):
		return 'conn - idx:{} #jobs:{} jobIdxs:{} stageIds:{}'. \
			format(self.idx, len(self.jobs), 
				[job.id for job in self.jobs],
				[self.stages[k].id for k in self.stages])
