
class Connection():
	def __init__(self, id, min, max):
		self.id = id
		self.jobs = []
		self.min = min
		self.max = max
		self.next = None
		self.prev = None

	def toString(self):
		if self.next:
			nxt = self.next.id
		else:
			nxt = None
		if self.prev:
			prev = self.prev.id
		else:
			prev = None
		return 'conn - connId:{} min:{} max:{} jobs:{} prev:{} next:{}'. \
			format(self.id, self.min, self.max, len(self.jobs), \
			prev, nxt)
