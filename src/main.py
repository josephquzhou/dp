import sys
import json
import dp
import cProfile
import stateManager as StateManger
# from guppy import hpy
# h = hpy()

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
