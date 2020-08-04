
import sys
import json

data = {}

def gendata(filename):
	global data
	# data['job'] = genjob1()
	# data['phase'] = genphase1()
	data['job'] = genjob2()
	data['phase'] = genphase2()
 	with open(filename,"w") as outfile:
		json.dump(data, outfile, sort_keys=True, indent=4)

def genjob1():
	job = {}
	job['NumJob'] = [0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 3, 0, 0]
	job['JobStart'] = [0, 168, 15, 55, 0, 111, 161]
	job['JobEnd'] = [67, 198, 25, 65, 83, 121, 191]
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjob2():
	job = {}
	job['NumJob'] = [0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 3, 0, 0]
	job['JobStart'] = [0, 168, 15, 55, 0, 111, 161]
	job['JobEnd'] = [67, 198, 25, 65, 83, 121, 191]
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genphase1():
	phase = {}
			# connsList = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['connsList'] = [[9,12],[10,11,12],[7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
		# mins = [23, 0, 0, 100, 0, 120]
	phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,600,10,300]
		# mins = [2, 2, 2, 2, 2, 2]
		# maxs = [4, 4, 4, 4, 4, 4]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
		# setups = [30, 30, 30, 30, 30, 30]
	phase['skips'] = [True, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase2():
	phase = {}
			# connsList = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['connsList'] = [[9,12],[10,11,12],[7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 120]
	# phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,600,10,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [True, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

if __name__ == "__main__":
	if len(sys.argv) < 2:
		print 'a data file name has to be specified.'
		exit()
	filename = sys.argv[1]
	gendata(filename)
