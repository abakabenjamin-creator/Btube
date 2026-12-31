# Turn per-frame scene scores into a shot list (source timecodes), skipping ad breaks.
import re, json, sys
ADS = [(317.7, 421.9), (667.8, 674.95), (1265.0, 1e9)]
thr = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12
t = s = None; pts = []
for line in open("work/scene_scores.txt"):
    m = re.search(r"pts_time:([\d.]+)", line)
    if m: t = float(m.group(1)); continue
    m = re.search(r"scene_score=([\d.]+)", line)
    if m and t is not None: pts.append((t, float(m.group(1))))
cuts = []
for t, s in pts:
    if s < thr or any(a <= t <= b for a, b in ADS): continue
    if cuts and t - cuts[-1][0] < 0.25:
        if s > cuts[-1][1]: cuts[-1] = (t, s)
        continue
    cuts.append((t, s))
bounds = [0.0] + [c[0] for c in cuts]
shots = []
for i, st in enumerate(bounds):
    en = bounds[i + 1] if i + 1 < len(bounds) else 1265.0
    for a, b in ADS:              # clip shots at ad edges
        if st < a < en: en = a
    if any(a <= st < b for a, b in ADS) or en - st < 0.05: continue
    shots.append({"n": len(shots) + 1, "start": round(st, 2), "end": round(en, 2), "dur": round(en - st, 2)})
json.dump(shots, open("work/shots.json", "w"), indent=0)
d = sorted(x["dur"] for x in shots); tot = sum(d)
print(f"thr {thr}: {len(shots)} shots, content {tot:.0f}s, mean {tot/len(d):.2f}s, median {d[len(d)//2]:.2f}s, cuts/min {len(d)/tot*60:.1f}")
