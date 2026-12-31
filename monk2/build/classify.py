# Hand labels for every shot in work/shots_008.json (from the contact sheets) + stats.
# AF = A-roll frontal/medium-wide, AS = A-roll 3/4 side or close, BR = stock/filmed B-roll,
# MG = motion graphic / composite / chapter card, DOC = document or screen capture,
# ARCH = archival film or photo, AD = YouTube ad (excluded).
import json
R = {}
def lab(spec, c):
    for part in spec.split(","):
        a, _, b = part.partition("-")
        for n in range(int(a), int(b or a) + 1): R[n] = c
lab("1,9,19,23,29,30,37,39,43,47,49,51,53,55,59,61,73,80,81,83,88,89,92,93,96,97,100,101,104,105,112,113,115,121,123,140,144,146,152,165,166,169,175,181,186,194,196,199,211,213,215,225,233,235,245,252,256,262,266,268,279,282,284,286,294-296,299,336,339,341,358,369,402,404", "AF")
lab("28,50,54,60,62,63,74,75,82,90,98,99,110,111,114,122,136-139,141,143,145,147,149,151,162,164,167,206-208,226,234,263,283,285,302,304-307,309,312,314,315,318-321,324-327,329-331,334,340,359,370,403", "AS")
lab("2-8,10-18,64-68,76-79,84-87,91,94,102,106,117-120,130-135,172-174,176-180,182-185,187-193,209,210,212,214,216-224,227-232,236,243,244,246-251,253-255,257-261,264,280,281,308,310,311,316,317,322,323,332,333,347,348,353,354,364-368,371-373,379,382-388,395-401", "BR")
lab("20-22,24-27,31-36,38,40-42,44-46,48,52,56-58,95,107,109,116,124-129,142,148,150,153-161,163,168,170,171,195,197,198,200-205,265,267,269-278,297,298,300,301,303,313,328,335,337,338", "MG")
lab("69-72,103,237-242", "DOC")
lab("108,342-346,349-352,355-357,360-363,374-378,380,381,389-394", "ARCH")
lab("287-293", "AD")
S = json.load(open("work/shots_008.json"))
miss = [s["n"] for s in S if s["n"] not in R]; assert not miss, miss
for s in S: s["type"] = R[s["n"]]
SEG = [("Hook", 0, 38.6), ("L1 Two scoreboards", 38.6, 135.5), ("L2 Fluency illusion", 135.5, 317.7),
       ("L3 Make the call", 422.1, 552.2), ("L4 Enough", 552.2, 631.5), ("L5 Skills", 631.5, 798.0),
       ("L6 Forgiveness", 798.0, 961.1), ("L7 Identity", 961.1, 1103.3), ("L8 Relationships", 1103.3, 1207.8),
       ("Close", 1207.8, 1265.0)]
for s in S: s["seg"] = next(n for n, a, b in SEG if a <= s["start"] < b)
json.dump(S, open("work/shots_labelled.json", "w"), indent=0)
C = [s for s in S if s["type"] != "AD"]; tot = sum(s["dur"] for s in C)
med = lambda xs: sorted(xs)[len(xs)//2] if xs else 0
print(f"content {tot:.0f}s = {tot/60:.2f} min, shots {len(C)}, mean {tot/len(C):.2f}s, median {med([s['dur'] for s in C]):.2f}s, cuts/min {len(C)/tot*60:.1f}")
for t in ["AF", "AS", "BR", "MG", "DOC", "ARCH"]:
    xs = [s["dur"] for s in C if s["type"] == t]
    print(f"{t:5} shots {len(xs):3}  time {sum(xs):6.1f}s  {sum(xs)/tot*100:5.1f}%  mean {sum(xs)/len(xs):5.2f}  median {med(xs):5.2f}  max {max(xs):5.1f}")
A = [s["dur"] for s in C if s["type"] in ("AF", "AS")]; X = [s["dur"] for s in C if s["type"] not in ("AF", "AS")]
print(f"A-roll {sum(A)/tot*100:.0f}% median {med(A):.2f}; cutaways {sum(X)/tot*100:.0f}% median {med(X):.2f}; AF:AS shots {sum(1 for s in C if s['type']=='AF')}:{sum(1 for s in C if s['type']=='AS')}")
print("\nsegment | len | shots | avg | cuts/min | A-roll% | longest A-roll")
for n, a, b in SEG:
    xs = [s for s in C if s["seg"] == n]; L = sum(s["dur"] for s in xs)
    ar = [s["dur"] for s in xs if s["type"] in ("AF", "AS")]
    print(f"{n:22} {L:6.1f} {len(xs):4} {L/len(xs):5.2f} {len(xs)/L*60:5.1f} {sum(ar)/L*100:5.0f}% {max(ar) if ar else 0:5.1f}")
