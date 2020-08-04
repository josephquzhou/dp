import sys
import json
import dp
import stateManager as StateManger

old = False
if len(sys.argv) == 3:
	old = sys.argv[1]
	filename = sys.argv[2]
elif len(sys.argv) == 2:
	filename = sys.argv[1]
else:
	print 'wrong argments.'
	exit()

with open(filename, 'r') as input:
	data = json.load(input)
# print json.dumps(data)
dp = dp.DyProg(data)

dp.run(old)
dp.getSolution()

# for state in sManager.states:
# 	if state.parent