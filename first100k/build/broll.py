"""Stock b-roll for the voiceover footage shots, cut on the spoken word (Mixkit, free licence). -> build/broll.json"""
import json, sys
sys.path.insert(0, '/home/user/Btube/first100k/build')
from scenes import S, wt, a0, a1
PLAN = {   # shot: ([clip ids], [cut words between them])
    10: ([29959], []),                       # whatever you've put away so far: man checking his phone
    17: ([46755], []),                       # they even shake hands on it
    49: ([3110, 26091], ['couch']),          # a good basement, little lights -> the couch
    50: ([24339], []),                       # Freedom came over to watch the game
    55: ([47363, 33464], ['behind']),        # a car won't start (key) -> you're behind it
    57: ([28777], []),                       # then it starts to roll
    70: ([12141], []),                       # probably at the dentist
    93: ([50112, 47254], ['fridge']),        # write it on a paper -> put it on the fridge
    100: ([49137], []),                      # buy all your food with coupons: looking for discounts
    131: ([357, 21380, 29994], ['clean', 'fix']),   # cut hair -> clean houses -> fix phones (repair bench, loose)
    132: ([34239], []),                      # I sew
}
out = []
for n, (ids, cuts) in PLAN.items():
    a, b = a0(n), a1(n)
    pts = [a] + ([wt(n, c) - 0.05 for c in cuts] if cuts else [a + (b - a) * k / len(ids) for k in range(1, len(ids))]) + [b]
    for k, cid in enumerate(ids): out.append(dict(t0=round(pts[k], 2), t1=round(pts[k + 1], 2), id=cid, shot=n))
bad = [o for o in out if o['t1'] - o['t0'] < 0.6]
json.dump(out, open('/home/user/Btube/first100k/build/broll.json', 'w'), indent=1)
print(len(out), 'clips', len({o['id'] for o in out}), 'unique; short:', bad)
