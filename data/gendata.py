
import sys
import json
import random

random.seed(30)
data = {}

def gendata(filename):
	global data
	# data['job'] = genjob1()			# data00.json (orig)

	# data['job'] = genjob1()		# data01.json: jobs (connIdx=10) shows in two stages
	# data['phase'] = genphase3()

	# data['job'] = genjob1()			# data1.json
	# data['phase'] = genphase1()

	# data['job'] = genjobE1()				# error1.json
	# data['job'] = genjobE2()				# error2.json

	# data['job'] = genjob2()
	# data['phase'] = genphase2()

	# data['job'] = genjob6(30) # data61.json
	# data['job'] = genjob6(33) # data62.json
	# data['job'] = genjob6(50) # data63.json

	# data['job'] = genjob7(23) # data71.json
	# data['job'] = genjob7(27) # data72.json

	data['job'] = genjob4(6)		# data41.json
	data['phase'] = genphase4()		# data41.json

	# data['job'] = genjob5(6)		# data51.json
	# data['phase'] = genphase5()	# data51.json

	# data['phase'] = genphaseOrig()

 	with open(filename,"w") as outfile:
		json.dump(data, outfile, sort_keys=True)
		# json.dump(data, outfile, sort_keys=True, indent=4)


def genjob1():
	job = {}
	job['NumJob'] = [0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 3, 0, 0]
	job['JobStart'] = [0, 168, 15, 55, 0, 111, 161]
	job['JobEnd'] = [67, 198, 25, 65, 83, 121, 191]
	job['Weight'] = [4.0, 2.0, 1.0, 1.0, 5.0, 1.0, 2.0]
	job['PressureWeight'] = [0.4290534031165337, 0.4290534031165337, 0.5709465968834663, 0.5709465968834663, 0.5709465968834663, 0.5709465968834663, 0.5709465968834663]
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjobE1():
	# test max-green
	job = {}
	njob3 = 10
	job['NumJob'] = [0, 0, 0, njob3, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	job['JobStart'] = []
	job['JobEnd'] = []
	job['Count'] = []
	job['Weight'] = []
	job['PressureWeight'] = []
	for n in [njob3]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + 40
			# et = st + random.randint(10, 30)
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			job['Count'].append(1.0)
			job['Weight'].append(1.0)
			job['PressureWeight'].append(0.5)
			sst = et
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjobE2():
	# test max-green
	job = {}
	job['NumJob'] = [0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0]
	job['JobStart'] = [0, 100, 300, 400]
	job['JobEnd'] = [100, 200, 400, 500]
	job['Count'] = [1.0, 1.0, 1.0, 1.0]
	job['Weight'] = [1.0, 1.0, 1.0, 1.0]
	job['PressureWeight'] = [0.5, 0.5, 0.5, 0.5]
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjob9(n):
	job = {}
	njob3 = random.randint(n/2,n)
	njob6 = random.randint(n/2,n)
	njob10 = random.randint(n/2,n)

	job['NumJob'] = [0, 0, 0, njob3, 0, 0, njob6, 0, 0, 0, njob10, 0, 0]
	job['JobStart'] = []
	job['JobEnd'] = []
	job['Count'] = []
	job['Weight'] = []
	job['PressureWeight'] = []
	for n in [njob3,njob6,njob10]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + random.randint(10, 23) # stage 1's max = 43
			# et = st + random.randint(10, 30)
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			job['Count'].append(1.0)
			job['Weight'].append(1.0)
			job['PressureWeight'].append(0.5)
			sst = et
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjob7(n):
	job = {}
	njob3 = random.randint(2,n)
	njob5 = random.randint(2,n)
	njob6 = random.randint(2,n)
	njob7 = random.randint(2,n)
	njob9 = random.randint(2,n/3)
	njob10 = random.randint(2,n)
	njob12 = random.randint(2,n/3)

	job['NumJob'] = [0, 0, 0, njob3, 0, njob5, njob6, njob7, 0, njob9, njob10, 0, njob12]
	job['JobStart'] = []
	job['JobEnd'] = []
	job['Count'] = []
	job['Weight'] = []
	job['PressureWeight'] = []
	for n in [njob3,njob5,njob6,njob7,njob9,njob10,njob12]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + random.randint(10, 23) # stage 1's max = 43
			# et = st + random.randint(10, 30)
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			job['Count'].append(2.0)
			job['Weight'].append(2.0)
			job['PressureWeight'].append(0.5)
			sst = et
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjob6(n):
	job = {}
	njob3 = random.randint(2,n)
	njob5 = random.randint(2,n)
	njob6 = random.randint(2,n)
	njob9 = random.randint(2,n/3)
	njob10 = random.randint(2,n)
	njob12 = random.randint(2,n/3)

	job['NumJob'] = [0, 0, 0, njob3, 0, njob5, njob6, 0, 0, njob9, njob10, 0, njob12]
	job['JobStart'] = []
	job['JobEnd'] = []
	job['Count'] = []
	job['Weight'] = []
	job['PressureWeight'] = []
	for n in [njob3,njob5,njob6,njob9,njob10,njob12]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + random.randint(10, 23) # stage 1's max = 43
			# et = st + random.randint(10, 30)
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			job['Count'].append(2.0)
			job['Weight'].append(2.0)
			job['PressureWeight'].append(0.5)
			sst = et
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

def genjob4(n):
	job = {}
	njob3 = random.randint(2,n)
	njob5 = random.randint(2,n)
	njob6 = random.randint(2,n/3)
	njob9 = random.randint(2,n/3)
	njob10 = random.randint(2,n)

	job['NumJob'] = [0, 0, 0, njob3, 0, njob5, njob6, 0, 0, njob9, njob10, 0, 0]
	job['JobStart'] = []
	job['JobEnd'] = []
	job['Count'] = []
	job['Weight'] = []
	job['PressureWeight'] = []
	for n in [njob3,njob5,njob6,njob9,njob10]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + random.randint(10, 23) # stage 1's max = 43
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			job['Count'].append(2.0)
			job['Weight'].append(2.0)
			job['PressureWeight'].append(0.5)
			sst = et
	job['curConn'] = 3				#current conn
	job['curStage'] = 0
	job['elapse'] = 50
	return job


def genjob5(n):
	job = {}
	njob2 = random.randint(2,n/3)
	njob3 = random.randint(2,n)
	njob5 = random.randint(2,n)
	njob6 = random.randint(2,n/3)
	njob9 = random.randint(2,n/3)
	njob10 = random.randint(2,n)

	job['NumJob'] = [0, 0, njob2, njob3, 0, njob5, njob6, 0, 0, njob9, njob10, 0, 0]
	job['JobStart'] = []
	job['JobEnd'] = []
	job['Count'] = []
	job['Weight'] = []
	job['PressureWeight'] = []
	for n in [njob2,njob3,njob5,njob6,njob9,njob10]:
		sst = 0
		for i in range(n):
			st = random.randint(sst,sst+3)
			et = st + random.randint(10, 23) # stage 1's max = 43
			job['JobStart'].append(st)
			job['JobEnd'].append(et)
			job['Count'].append(2.0)
			job['Weight'].append(2.0)
			job['PressureWeight'].append(0.5)
			sst = et
	job['curConn'] = 3				#current conn
		# self.curStage = 5
	job['curStage'] = 0
		# self.elapse = 0
	job['elapse'] = 50
	return job

#######################################################

def genphase0():
	# change 1: increase stage 0's min from 50 to 120
	phase = {}
	phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 120]
	# phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,600,10,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [False, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase1():
	# change 1: decrease stage 4's max from 600 to 122
	phase = {}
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
	# change 1: decrease stage 0's max from 300 to 110
	phase = {}
	phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,600,10,110] 
	# phase['maxs'] = [43,10,10,600,10,300] 
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [False, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase3():
	# change 1: add conn-10 to stage 1
	phase = {}
	# phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['connsList'] = [[9,12,10],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 0, 0, 100, 0, 50]
	phase['maxs'] = [43,10,10,600,10,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 0, 0, 60, 0, 60]
	phase['skips'] = [False, True, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase4():
	# 4 stages: 0,1,2,4
	phase = {}
	phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 23, 0, 100, 23, 50]
	phase['maxs'] = [43,43,10,600,43,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 60, 0, 60, 60, 60]
	phase['skips'] = [False, False, True, False, True, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphase5():
	# 5 stages: 0,1,2,4,5
	phase = {}
	phase['connsList'] = [[9,12],[10,11,12],[6,7,8,9],[6,7,8,10,11],[0,1,2],[3,4,5]]
	phase['mins'] = [23, 23, 0, 100, 23, 50]
	phase['maxs'] = [43,43,10,600,43,300]
	phase['sfrs'] = [0.14, 0.06, 0.08, 0.14, 0.06, 0.06]
	phase['startups'] = [20, 20, 20, 20, 20, 20]
	phase['setups'] = [60, 60, 0, 60, 60, 60]
	phase['skips'] = [False, False, True, False, False, False]
	phase['stageOrder'] = [1,2,3,4,5,0]
	return phase

def genphaseOrig():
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

if __name__ == "__main__":
	if len(sys.argv) < 2:
		print('a data file name has to be specified.')
		exit()
	filename = sys.argv[1]
	gendata(filename)
