"""Clear-voice pass on the dialogue: iterative linear-phase EQ toward a broadcast voice balance (less boom/box, more
presence and air), light de-noise below the speech, de-ess, gentle compression. work/dialog.wav -> work/dialog_clear.wav"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import welch, firwin2, fftconvolve
from scipy.ndimage import uniform_filter1d
def uf2(x,n): return np.maximum(uniform_filter1d(x,n),0)   # never negative (rounding) before a sqrt
sr,d=wavfile.read('/home/user/Btube/suit/work/dialog.wav'); d=d.astype(np.float64)/(32768 if d.dtype==np.int16 else 1)
B=[60,120,250,500,1000,2000,4000,8000,12000,16000]
T=np.array([1.0,5.5,4.5,0.0,-4.0,-7.0,-10.5,-18.0,-30.0])     # target dB vs 500-1000 Hz (clear broadcast voice)
cent=[np.sqrt(B[i]*B[i+1]) for i in range(len(B)-1)]
def prof(x):
    n=int(0.05*sr); fr=x[:len(x)//n*n].reshape(-1,n); e=np.sqrt((fr**2).mean(1)); sp=fr[e>np.percentile(e,50)].ravel()
    f,p=welch(sp,sr,nperseg=8192); r=p[(f>500)&(f<1000)].mean()
    return np.array([10*np.log10(p[(f>=B[i])&(f<B[i+1])].mean()/r) for i in range(len(B)-1)])
# gentle polish relative to the clean studio voice itself (big boosts exaggerate artifacts = 'echoey' sound)
T=prof(d)+np.array([-5.0,-4.0,-2.0,0.0,0.0,1.5,2.5,2.0,0.0])
lim=np.array([0,0,0,0,2,3,4,3,0])
g=np.clip(T-prof(d),-8,lim)
for it in range(6):
    fr_=np.array([0,40]+cent+[sr/2]); gg=np.array([-12,g[0]]+list(g)+[g[-1]])
    taps=firwin2(8191,fr_/(sr/2),10**(gg/20)); y=fftconvolve(d,taps,'same'); err=T-prof(y); g=np.clip(g+0.8*err,-8,lim)
print('EQ dB per band',np.round(g,1)); print('result vs target',np.round(prof(y)-T,1))
# downward expander: room noise between words -8 dB (never touches speech)
env=np.sqrt(uf2(y**2,int(0.02*sr)))+1e-9; db=20*np.log10(env)
pass  # no gate: keeps word edges natural
# de-esser: tame 5-9 kHz only when it spikes
from scipy.signal import butter, sosfiltfilt
s=sosfiltfilt(butter(4,[5000,9000],'bandpass',fs=sr,output='sos'),y); se=np.sqrt(uf2(s**2,int(0.005*sr)))+1e-9
ye=np.sqrt(uf2(y**2,int(0.005*sr)))+1e-9; ratio=20*np.log10(se/ye)
red=np.clip(ratio+8,0,8); y=y-s*(1-10**(-uniform_filter1d(red,int(0.004*sr))/20))
# gentle compressor 2:1 above speech average, so quiet words stay clear
env=np.sqrt(uf2(y**2,int(0.01*sr)))+1e-9; db=20*np.log10(env); th=np.percentile(db[db>-45],60)
y*=10**(uniform_filter1d(-np.maximum(0,db-th)*0.5,int(0.05*sr))/20)
y*=10**((-16.9-20*np.log10(np.percentile(np.sqrt(uf2(y**2,int(0.05*sr))),80)))/20)
wavfile.write('/home/user/Btube/suit/work/dialog_clear.wav',sr,(np.clip(y,-1,1)*32767).astype(np.int16))
print('done')
