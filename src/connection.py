
class Connection():
	def __init__(self, idx, min, max):
		self.idx = idx
		self.jobs = []
		self.min = min
		self.max = max
		self.next = None
		self.prev = None

	def phaseSwitchTime(self, prevConnIdx):
		# print 'connection - idx:{} to nexIdx:{}'.format(self.idx, nextConnIdx)
		t = 0
		if not self.idx == prevConnIdx:
			t += 50
		else:
			return t
		prev = self.prev
		while not prev.idx == prevConnIdx:
			t += 50
			prev = prev.prev
		return t

	# required to use connObj as dict key
	# def __hash__(self):
	# 	return hash(self.idx)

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
