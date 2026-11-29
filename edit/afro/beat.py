"""Original Afropop groove: 108 BPM, Ab major, Fm7-Dbmaj7-Abmaj7-Eb (vi-IV-I-V)."""
import numpy as np, sys, wave
SR=48000; BPM=108; ST=60/BPM/4; BARS=6
N=int(SR*ST*16*BARS)+SR*2
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(x,t,g=1.0,pan=0.0):
    i=int(t*SR); x=x[:max(0,N-i)]
    L[i:i+len(x)]+=x*g*np.sqrt(0.5*(1-pan)); R[i:i+len(x)]+=x*g*np.sqrt(0.5*(1+pan))
def env(n,a,d):
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def hz(m): return 440*2**((m-69)/12)
def kick():
    n=int(.45*SR); t=np.arange(n)/SR; f=48+120*np.exp(-t/.03)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.16)
def rim():
    n=int(.08*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*1700*t)*.6+rng.standard_normal(n)*.4)*np.exp(-t/.012)
def clap():
    n=int(.25*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    e=sum(np.exp(-np.clip(t-o,0,None)/.008)*(t>=o) for o in (0,.011,.022))*.5+np.exp(-t/.07)*(t>=.022)
    from numpy.fft import rfft,irfft
    X=rfft(x); fr=np.fft.rfftfreq(n,1/SR); X*=np.exp(-((fr-1500)/1400)**2); return irfft(X,n)*e*4
def shaker(acc):
    n=int(.06*SR); t=np.arange(n)/SR; x=np.diff(rng.standard_normal(n+1))
    return x*env(n,.008,.02)*(1 if acc else .45)
def logdrum(m,dur):
    n=int(dur*SR); t=np.arange(n)/SR; f=hz(m)*(1+.6*np.exp(-t/.025))
    ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(2.2*(np.sin(ph)+.25*np.sin(2*ph)))*env(n,.004,.28)
def pluck(m,dur=1.2,bright=.5):
    f=hz(m); p=int(SR/f); n=int(dur*SR)
    buf=rng.uniform(-1,1,p); out=np.empty(n)
    for i in range(n):
        out[i]=buf[i%p]; buf[i%p]=.5*(buf[i%p]+buf[(i+1)%p])*(.994+.004*bright)
    return out*env(n,.002,.5)
def pad(ms,dur):
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in ms:
        for d in (-.07,.07): x+=np.sin(2*np.pi*hz(m)*(1+d/100)*t+rng.uniform(0,6))
    a=np.minimum(1,t/.3)*np.minimum(1,(dur-t)/.3)
    return x*a/len(ms)/2
chords=[(53,[65,68,72,75]),(49,[65,68,72,77]),(56,[63,67,72,75]),(51,[63,67,70,74])]  # Fm7 Dbmaj7 Abmaj7 Eb(add9)
K,Ri,C,SH=kick(),rim(),clap(),None
for bar in range(BARS):
    t0=bar*16*ST; root,ch=chords[bar%4]; first=bar==0
    add(pad(ch,16*ST),t0,.10)
    for s in range(16):
        t=t0+s*ST+(ST*.12 if s%2 else 0)            # light swing on 16ths
        if not first or s>=8:
            if s in (0,7,8,14 if bar%2 else 11): add(K,t,.9)
            if s in (3,6,10,13): add(Ri,t,.22,-.3)
            if s in (4,12): add(C,t,.32,.05)
        add(shaker(s%2==1 or s%4==2),t,.08,.4)
        if not first and s in (0,3,6,10,12): add(logdrum(root-12+(7 if s==10 else 0),.35),t,.32)
        # highlife guitar: syncopated chord stabs + a little lick
        if s in (2,5,8,11,14):
            for k,m in enumerate(ch[1:]): add(pluck(m+12,.5,.8),t+k*.006,.10,.35)
    lick=[ch[3]+12,ch[2]+12,ch[1]+12,ch[2]+12,ch[0]+12] if bar%2 else [ch[0]+12,ch[1]+12,ch[2]+12,ch[3]+12]
    for k,m in enumerate(lick): add(pluck(m+12,.6,.9),t0+(1+3*k)*ST,.12,-.35)
mx=np.stack([L,R],1); mx/=np.abs(mx).max()*1.05
mx=np.tanh(mx*1.6)/np.tanh(1.6)
mx=(mx*32767*.9).astype(np.int16)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(mx.tobytes()); w.close()
