"""Stock b-roll for the voiceover footage shots, cut on the spoken word (Mixkit, free licence). -> build/broll.json"""
import json, sys
sys.path.insert(0, '/home/user/Btube/house/build')
from scenes import S, wt, a0, a1
PLAN = {   # shot: ([clip ids], [cut words between them])
    7: ([15628, 15579], ['start']),          # you buy land -> you start building on it (block walls)
    8: ([20941, 1459], ['or']),              # maybe in a decade you're done -> or building it the rest of your life
    10: ([48394, 17050], ['mortgage']),      # where you grew up -> a mortgage (signing)
    14: ([37051], []),                       # trade the house for a different life: family unpacking boxes
    28: ([21330], []),                       # buying things in my twenties: shopping bags
    63: ([21748, 21750], ['take']),          # go international -> Portugal (Lisbon cable cars, Vasco da Gama bridge)
    83: ([9219, 21254], ['similar']),        # keeps his income, working remotely
    107: ([42119], []),                      # start a small business on the side: packing orders in a small shop
    112: ([42337, 41885], ['better']),       # a new city, cheaper house -> better weather
    113: ([39808, 4725], ['neighbor']),      # friend on the phone at night -> the neighbor at the door
    126: ([23419], []),                      # make one or two real friends there: dinner with friends
    136: ([35163], []),                      # thousands of balloons
    137: ([6794], []),                       # carries the house across the world: balloon in the sky
    139: ([35163], []),                      # floating away (later part of the balloon clip)
    142: ([15800, 36780], ['raised']),       # your house kept you warm -> raised your children
}
SS = {139: 8.0}
out = []
for n, (ids, cuts) in PLAN.items():
    a, b = a0(n), a1(n)
    pts = [a] + ([wt(n, c) - 0.05 for c in cuts] if cuts else [a + (b - a) * k / len(ids) for k in range(1, len(ids))]) + [b]
    for k, cid in enumerate(ids): out.append(dict(t0=round(pts[k], 2), t1=round(pts[k + 1], 2), id=cid, shot=n, ss=SS.get(n, 0.3)))
bad = [o for o in out if o['t1'] - o['t0'] < 0.6]
json.dump(out, open('/home/user/Btube/house/build/broll.json', 'w'), indent=1)
print(len(out), 'clips', len({o['id'] for o in out}), 'unique; short:', bad)
