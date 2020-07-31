

class Job():
	def __init__(self,id,start,end,conn):
		self.id = id
		self.start = start
		self.end = end
		self.conn = conn
		self.schedStart = 0
		self.schedEnd = 0
		self.schedStage = 0

	def calcDelay(self, permitT):
		delay = 0
		if self.start < permitT:
			delay = permitT - self.start
		return delay, delay+self.end

	def setSchedule(self, start, end, stageIdx):
		self.schedStart = start
		self.schedEnd = end
		self.schedStage = stageIdx
		
	def toString(self):
		return 'job - connId:{} id:{} start:{} end:{} dur:{}'. \
			format(self.conn.idx, self.id, self.start, \
			self.end, self.end-self.start)
