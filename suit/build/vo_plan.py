"""Voiceover shot plan (Main Monk / Monk 1 style). One entry per voiceover line.
type: S stock footage | A real person / archive | G graphic card | C phone calculator | R real source scroll
Writes vo_plan.md + build/vo_plan.json"""
import json
B='/home/user/Btube/suit/'
L=json.load(open(B+'build/vo_lines.json'))
P={
0:('S',"Hook: man walking fast through a night city (chasing), slow motion. Words over darkened footage: 'stop chasing the **$1,000,000**'"),
1:('S',"Tailor's hands sewing, close-up (mixkit 12524)"),
2:('S',"Tailor marks fabric along a measuring tape (11812)"),
3:('G',"Two suit silhouettes side by side, the tall one tagged 6′4″ in red; the fitted one gold outline"),
4:('S',"Person scrolling advice videos on a phone at night"),
5:('S',"Warm family dinner, real moment (life you have right now)"),
6:('G',"Big glass pill '$1,000,000', a red strike line draws through it"),
7:('G',"Counter runs $1,000,000 → **$478,000** (gold). Small note: 25 years at 3 % inflation"),
8:('S',"Price tags being changed upward in a store; grocery receipt getting longer (2 clips)"),
9:('S',"Phone screen of finance influencer clips; 2 quick clips"),
10:('R',"Federal Reserve Survey of Consumer Finances page scrolls, the 55–64 line highlighted gold"),
11:('G',"100 dots, half dim; label 'less than **$45,000** in retirement accounts' + source line (Fed SCF 2022)"),
12:('S',"Time clock punch → worker leaving warehouse at dusk (2 clips)"),
13:('G',"Character cards: SIMON (red edge) and SOLOMON (green edge), frosted black glass"),
14:('S',"Warehouse workers; the two cards slide back in with '33' on each"),
15:('G',"Both cards: '**$1,200** / month' (gold)"),
16:('S',"Warehouse night shift, worker tired (Simon, red tag)"),
17:('S',"Hand-washing a car, foam, slow motion (Solomon, green tag)"),
18:('C',"Calculator: 3 × 100 × 4 = 1,200"),
19:('G',"Simon's $1,200 bar loses a red 'taxes' slice → **$900**"),
20:('S',"Packing a lunch box; thumb cancels a subscription on a phone (2 clips)"),
21:('G',"Simon timeline 33 → 58, counter to $1,000,000; the 25-year bar is red (overtime)"),
22:('G',"Solomon timeline 33 → 40, a short green block, then it stops"),
23:('G',"Solomon's money keeps growing alone to 67: curve to **$375,000** (today's dollars), green"),
24:('S',"Tired worker, alarm clock at 4 a.m., night shift (2 clips)"),
25:('S',"Tailor unrolls a bolt of fabric on the table (shelf of fabric rolls 35884)"),
26:('G',"Notebook card fills three lines: Saved · Add each month · Owe"),
27:('G',"Framework intro: three glass cards MEASURE · STITCH · WEAR light up in turn; 3 marks at top"),
28:('G',"Framework card **1 / 3 MEASURE**"),
29:('S',"Older couple at the grocery till / looking over bills"),
30:('G',"Bar: one year's cost; a green 'Social Security' block slides off it, leaving the GAP"),
31:('C',"Calculator: GAP × 25"),
32:('C',"Calculator: 15,000 × 25 = **375,000**"),
33:('G',"Age ladder card: 30 → ¼ (fills a quarter of the suit outline)"),
34:('G',"Same card: 40 → ⅓"),
35:('G',"Same card: 50 → ½"),
36:('G',"Framework card **2 / 3 STITCH**"),
37:('A',"Ronald Read story: Vermont small-town street + gas pump nozzle (31961) + mechanic (4716); name pill 'Ronald Read · Brattleboro, Vermont'"),
38:('S',"Janitor mopping a store floor at night"),
39:('A',"Warren Buffett photo with name pill 'Warren Buffett · Investor'; old stock certificate"),
40:('A',"Buffett, later photo, slow Ken Burns"),
41:('G',"Two bars: $1,200/mo → 7 yrs, $600/mo → **12 yrs**"),
42:('S',"Scissors cut a credit card; then someone working a side job (2 clips)"),
43:('S',"Three quick clips: car wash, cooking, sewing machine (12520)"),
44:('G',"Card: 'index fund' with a slow, steady green line; the word 'boring' in gold"),
45:('G',"Ticker card: first stock, **$38** a share (young Buffett photo small in the corner)"),
46:('G',"Line drops below 38, climbs back to 40: SOLD marker, '+$2'"),
47:('G',"Same line keeps climbing to **$200**; the area after SOLD fills red"),
48:('S',"Person trading on a phone app at night"),
49:('R',"Barber & Odean, 'Trading Is Hazardous to Your Wealth' (Journal of Finance, 2000), title page scroll, 66,465 households highlighted"),
50:('G',"Two bars: most active traders 11.4 % (red) vs market 17.9 % (green)"),
51:('S',"Close-up: a loose thread is pulled and a seam opens"),
52:('S',"Stock screen turning red, a market falling (mixkit 9607 / 47016)"),
53:('S',"Tailor wraps a measuring tape around a client's shoulders"),
54:('G',"Framework card **3 / 3 WEAR**"),
55:('A',"Stefan Sagmeister photo, name pill 'Stefan Sagmeister · Designer, New York'; NYC studio"),
56:('G',"Timeline: a gold 'year off' block every 7 years"),
57:('G',"Life bar: 25 learning · 40 working · 15 retired"),
58:('S',"Designer sketching in a bright studio"),
59:('S',"Slow travel moment: train window / coast road"),
60:('S',"Parent and kids at a summer lake"),
61:('G',"Solomon card: '$1,200 / month' arrow comes back to him at 40 (green)"),
62:('S',"Cash going into a separate envelope / jar, close-up"),
63:('S',"Couple with a newborn; empty-nest couple at a quiet table (2 clips)"),
64:('G',"Three-part card: MEASURE · STITCH · WEAR, each lights as asked"),
65:('S',"Person reads a thick retirement packet, switches the lamp off"),
66:('S',"Three quick clips: flat tyre, school field trip bus, light bill"),
67:('G',"List card item 1 'Cut one'"),
68:('S',"Empty gym, machines unused"),
69:('G',"List card item 2 'Count once'"),
70:('G',"Three columns: Came in · Went out · Enjoyed (gold)"),
71:('G',"List card item 3 'Put it down for the night'"),
72:('S',"Seam ripper taking stitches out, close-up"),
73:('G',"Counter: 25 × 52 = **1,300 Saturdays**; a calendar grid of 1,300 small squares fills"),
}
assert len(P)==len(L)
out=[];tot={}
for l in L:
    t,d=P[l['i']]; dur=l['end']-l['start']; tot[t]=tot.get(t,0)+dur
    out.append(dict(l,type=t,visual=d))
json.dump(out,open(B+'build/vo_plan.json','w'),indent=1)
T=sum(tot.values()); name={'S':'Stock footage','A':'Real people / archive','G':'Graphic cards','C':'Phone calculator','R':'Real source scroll'}
with open(B+'vo_plan.md','w') as f:
    f.write('# Suit video: voiceover shot plan (Main Monk / Monk 1 style)\n\n')
    f.write('Voiceover audio: `src/voiceover.wav` (4:34). Times are in that file.\n\n| Type | Time | Share |\n|---|---|---|\n')
    for k in 'SAGCR': f.write(f'| {name[k]} | {tot.get(k,0):.0f} s | {100*tot.get(k,0)/T:.0f} % |\n')
    fo=tot.get('S',0)+tot.get('A',0); f.write(f'\nFootage (stock + real people): **{100*fo/T:.0f} %**, designed visuals: **{100-100*fo/T:.0f} %** (Main Monk target 50–60 / 40–50).\n\n')
    f.write('| # | Time | Line | Type | Visual |\n|---|---|---|---|---|\n')
    for o in out: f.write(f"| {o['i']} | {o['start']:.1f}–{o['end']:.1f} | {o['text']} | {o['type']} | {o['visual']} |\n")
for k in 'SAGCR': print(name[k], round(tot.get(k,0)), f"{100*tot.get(k,0)/T:.0f}%")
