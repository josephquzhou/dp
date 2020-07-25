

class Job():
	def __init__(self,id,start,end,conn):
		self.id = id
		self.start = start
		self.end = end
		self.conn = conn

	def toString(self):
		return 'job - connId:{} id:{} start:{} end:{} dur:{}'. \
			format(self.conn.idx, self.id, self.start, \
			self.end, self.end-self.start)
