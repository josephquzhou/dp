import sys
import json
import dp
import cProfile
import stateManager as StateManger

# usage:
#        python3 src/main.py data/data1.json
#        python3 src/main.py true data/data1.json
# note: 'true' to switch using old dp 

old = False
if len(sys.argv) == 3:
    old = sys.argv[1]
    filename = sys.argv[2]
elif len(sys.argv) == 2:
    filename = sys.argv[1]
else:
    print('wrong arguments.')
    exit()

with open(filename, 'r') as input:
    data = json.load(input)
dp = dp.DyProg(data,old)

dp.run(old)
# cProfile.run("dp.run(old)")

dp.getSolution(old)

# x = h.heap()
# print('memory size: {}'.format(x.size))
