"""B-roll for the voiceover shots, cut on the spoken word: Mixkit stock (free licence) + Monk 2 illustrations for the owner's
own childhood stories (assets/illus/*.png, HeyGen image, 1 credit each). -> build/broll.json"""
import json, sys
sys.path.insert(0, '/home/user/Btube/penny/build')
from scenes import S, W, a0, a1
PLAN = {   # shot: ([clip ids or illustration files], [cut words between them])
    1: (['kerosene_boy.png'], []),            # door to door in Ghana, "the kerosene seller is here"
    2: ([7024], []),                          # landing in America at 27: window view of a plane landing
    3: ([38501], []),                         # rent due every single month: days crossed off a calendar
    4: ([14850, 5319], ['after']),            # one paycheck job -> after another (alarm clock, then cleaning work)
    7: ([46972, 47011, 9607, 47490], ['stop', 'worry', 'give']),   # start with less / stop feeding the bank / the market / family
    13: ([31137], []),                        # another bill came: envelopes delivered at the door
    19: ([13259], []),                        # there's always one somewhere: hands in coins
    20: ([24580], []),                        # a piece of paper and a pen
    52: ([18297], []),                        # hold your wallet
    62: ([35223, 28896], ['watch']),          # nice car -> nice watch
    85: ([6093], []),                         # go and get a credit card: card payment
    87: ([23476], []),                        # went to look at cars: dealership
    110: ([31961, 5319], ['janitor']),        # gas station 25 years -> janitor 17 more
    111: (['ronald_xmas.png', 15110], ['held']),   # the real man, everyday jacket, 2011 -> coat held together with pins
    116: ([4779, 21595], ['library']),        # local hospital -> the library
    151: ([1086], []),                        # quote card over a slow sunrise
    154: (['mom_shop.png'], []),              # mom's shop: buttons, fabric, sewing supplies
    155: (['mom_ledger.png'], []),            # writing things down on paper
    158: (['kids_sewing.png'], []),           # my sisters and I helping, learned to sew
    160: (['kerosene_boy.png'], []),          # selling kerosene
    161: (['kerosene_boy.png'], []),          # walking the neighbourhood shouting (callback to the hook)
    170: (['child_pen.png'], []),             # let them hold the pen
}
SS = {161: 0.3, 7024: 6.0, 1086: 2.0}
out = []
for n, (ids, cuts) in PLAN.items():
    a, b = a0(n), a1(n)
    pts = [a] + [W(n, c) - 0.05 for c in cuts] + [b]
    for k, cid in enumerate(ids): out.append(dict(t0=round(pts[k], 2), t1=round(pts[k + 1], 2), id=cid, shot=n, ss=SS.get(cid, 0.3)))
bad = [o for o in out if o['t1'] - o['t0'] < 0.6]
json.dump(out, open('/home/user/Btube/penny/build/broll.json', 'w'), indent=1)
print(len(out), 'clips', len({o['id'] for o in out}), 'unique; short:', bad)
