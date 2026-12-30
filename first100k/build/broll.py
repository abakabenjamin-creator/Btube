"""Stock b-roll for the voiceover footage shots, cut on the spoken word (Mixkit, free licence). -> build/broll.json"""
import json, sys
sys.path.insert(0, '/home/user/Btube/first100k/build')
from scenes import S, wt, a0, a1
PLAN = {   # shot: ([clip ids], [cut words between them])
    8:   ([3527, 33324], ['same']),                       # parked side by side -> hood up, car dead
    11:  ([24409, 47832, 23048], ['leather', 'big']),     # dealership -> leather seats -> big screen
    12:  ([22916], []),                                   # the clean used car
    14:  ([44554, 23476], ['everybody']),                 # pulls in at work -> everybody photographing it
    25:  ([38492, 17416], ['seven']),                     # paper across the table -> pen on the contract
    40:  ([14850, 24907, 42039, 42367], ['pack', 'sit', 'doing']),   # alarm, lunch, traffic, for the car
    85:  ([11195, 24970], ['behind']),                    # same traffic -> school bus
    87:  ([32408, 13270], ['needed']),                    # hood up -> mechanic underneath
    106: ([45706, 9607], ['moving']),                     # checking the app -> line barely moving
    111: ([35223, 44541], ['nobody']),                    # new car arrives -> second new car
    114: ([15831, 24064], ['trying']),                    # couple and the bills -> laptop at night
    116: ([35244, 47833], ['very']),                      # shiny cars, very clean
    118: ([17051, 241], ['another']),                     # one signature -> another signature
    124: ([49817, 47832], ['you']),                       # parked far away -> spotless back seat
    125: ([47159, 49064], []),                            # a French fry -> under the seat
    131: ([2675, 52455], ['when']),                      # dashboard miles -> keeps driving, loan paid
    137: ([4716, 15056], ["you'll"]),                     # own mechanic -> checks what the seller forgot
    143: ([11697, 50635, 47588], ['camera', 'pressure']),  # sewing machine / camera / pressure washer
    144: ([48714, 46755, 4533], ['good', 'more']),        # first customer, handshake, busier
    148: ([38501, 24456], ['gives']),                      # the years go by -> keys handed over
    150: ([49817], []),                                   # an empty spot
    152: ([33969], []),                                   # both sixty-five
    165: ([4832, 10451], ['your']),                      # leaving work early -> daughter calling
}
out = []
for n, (ids, cuts) in PLAN.items():
    a, b = a0(n), a1(n)
    pts = [a] + ([wt(n, c) - 0.05 for c in cuts] if cuts else [a + (b - a) * k / len(ids) for k in range(1, len(ids))]) + [b]
    for k, cid in enumerate(ids): out.append(dict(t0=round(pts[k], 2), t1=round(pts[k + 1], 2), id=cid, shot=n))
bad = [o for o in out if o['t1'] - o['t0'] < 0.6]
json.dump(out, open('/home/user/Btube/first100k/build/broll.json', 'w'), indent=1)
print(len(out), 'clips', len({o['id'] for o in out}), 'unique; short:', bad)
