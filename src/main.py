import sys
import json
import dp
import stateManager as StateManger

filename = sys.argv[1]
with open(filename, 'r') as input:
	data = json.load(input)
# print json.dumps(data)
dp = dp.DyProg(data)

dp.run()
dp.getSolution()

# for state in sManager.states:
# 	if state.parent