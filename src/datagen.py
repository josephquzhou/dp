
import sys
import json
import random

random.seed(30)
data = {}

def gendata(filename):
	global data
	data['job'] = genjob1()
	data['phase'] = genphase1()
	# data['job'] = genjob3()
	# data['phase'] = genphase2()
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

def genjob3():
	job = {}
	njob3 = random.randint(2,20)
	njob6 = random.randint(2,20)
	njob9 = random.randint(2,20)
	njob10 = random.randint(2,20)
	njob12 = random.randint(2,20)

	job['NumJob'] = [0, 0, 0, njob3, 0, 0, njob6, 0, 0, njob9, njob10, 0, njob12]
	job['JobStart'] = []
	job['JobEnd'] = []
	for n in [njob3,njob6,njob9,njob10,njob12]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + random.randint(1, 30)
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			sst = et
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genphase1():
	phase = {}
	# phase['connsList'] = [[9,12],[11,12],[7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,122,10,300]
	# phase['maxs'] = [43,10,10,600,10,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [False, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase2():
	phase = {}
	phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,600,10,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [False, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase3():
	phase = {}
	phase['connsList'] = [[9,12],[10,11,12],[7,8],[6,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 120]
	phase['maxs'] = [43,10,10,600,10,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [False, True, False, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

if __name__ == "__main__":
	if len(sys.argv) < 2:
		print 'a data file name has to be specified.'
		exit()
	filename = sys.argv[1]
	gendata(filename)
