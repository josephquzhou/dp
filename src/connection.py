
class Connection():
	def __init__(self, idx, min, max):
		self.idx = idx
		self.jobs = []
		self.min = min
		self.max = max
		self.next = None
		self.prev = None

	def toString(self):
		if self.next:
			nxt = self.next.idx
		else:
			nxt = None
		if self.prev:
			prev = self.prev.idx
		else:
			prev = None
		return 'conn - connIdx:{} min:{} max:{} jobs:{} prev:{} next:{}'. \
			format(self.idx, self.min, self.max, len(self.jobs), \
			prev, nxt)
