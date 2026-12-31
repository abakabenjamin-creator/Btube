import sys; sys.path.insert(0,'/home/user/Btube/million'); from shots import SH
WPS=155/60; NAME={'F':'FRONT','FC':'FRONT close-up','S':'SIDE','VO':'VOICEOVER'}
g=lambda a:'FRONT' if a in('F','FC') else a
d=[len(s[2].split())/WPS for s in SH]; T=sum(d)
ts=lambda x:'%d:%02d'%(x//60,x%60)
tot={k:sum(x for s,x in zip(SH,d) if g(s[1])==k) for k in ('FRONT','S','VO')}
ch=sum(1 for i in range(1,len(SH)) if g(SH[i][1])!=g(SH[i-1][1]))
L=['# Stop Chasing $1 Million: shot list, Monk 1 template','',
'Every line of the script is placed on one angle, following the measured Monk 1 pattern (`monk1/angles/angle_pattern.md`, `monk1/MAIN_MONK_DNA.md` §2). Times are estimates at 155 words per minute; the real audio will set the final timing.','',
'**Angles:** FRONT = facing camera, wide. FRONT close-up = same camera, tighter, used for takeaways. SIDE = the angle view, short breaks. VOICEOVER = presenter off screen: b-roll, archive, real source screens or graphic cards.','',
'**Colours on cards:** the key number or word in gold (black text on gold), losses and debt in red, growth in green.','',
'## Mix compared with Monk 1','',
'| | This script | Monk 1 | Target |','|---|---|---|---|',
'| FRONT (wide + close-up) | %.0f %% | 44 %% | 40–50 %% |'%(100*tot['FRONT']/T),
'| SIDE | %.0f %% | 16 %% | 12–20 %% |'%(100*tot['S']/T),
'| VOICEOVER | %.0f %% | 40 %% | 35–45 %% |'%(100*tot['VO']/T),
'| Angle changes per minute | %.1f | 14 | 10–15 |'%(ch/(T/60)),
'| Shots | %d | 331 (18 min) | |'%len(SH),
'| Length (estimate) | %s | 18:01 | |'%ts(T),'',
'Voiceover lines longer than about 4 s are cut into 2–4 quick b-roll clips inside the line (Monk 1 b-roll clips average 1.9 s), so the cut rate on screen is faster than the angle-change rate above.','']
t=0; sec=None
for i,((s,a,txt,v),x) in enumerate(zip(SH,d)):
    if s!=sec:
        sec=s; L+=['','## '+s,'','| # | Time | Angle | Line | On screen |','|---|---|---|---|---|']
    L.append('| %d | %s | **%s** | %s | %s |'%(i+1,ts(t),NAME[a],txt.replace('|','/'),v.replace('|','/') if v else ('Close-up on presenter' if a=='FC' else 'Presenter')))
    t+=x
L+=['','## Making the avatar parts','',
'1. Generate the whole script once as audio (Real Acent#1, expressiveness 0.5, no tags) and add the pauses in the edit, as in `VOICE_DEFAULTS.md`.',
'2. Cut that audio per angle: the FRONT render gets only the FRONT and FRONT close-up lines (`build/angle_cut.py front`), the SIDE render gets only the SIDE lines (`build/angle_cut.py side`). Never the full script on either angle; VOICEOVER lines are not rendered at all.',
'3. Put each short render back on the timeline (`build/angle_expand.py`) and cut between them by this list: FRONT and FRONT close-up come from the front render (close-up = a tighter crop), SIDE from the side render, and VOICEOVER covers the presenter with b-roll and cards while his voice keeps running.']
open('/home/user/Btube/million/SHOT_LIST.md','w').write('\n'.join(L)+'\n'); print(len(L),'lines')
