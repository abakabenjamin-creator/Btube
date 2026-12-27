"""Iterative band EQ that makes the voiceover's spectrum match the presenter's -> work/vo_eq.npy"""
import numpy as np, subprocess
from scipy.signal import firwin2, fftconvolve, welch
SR=48000; b=[60,100,150,200,300,400,600,800,1000,1500,2000,3000,4000,6000,8000,10000,12000,16000]
cent=[np.sqrt(b[i]*b[i+1]) for i in range(len(b)-1)]
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(float)/32768
def bs(v):
    n=int(0.05*SR); fr=v[:len(v)//n*n].reshape(-1,n); e=np.sqrt((fr**2).mean(1)); sp=fr[e>np.percentile(e,40)].ravel()
    f,p=welch(sp,SR,nperseg=4096); p/=p[(f>300)&(f<3000)].mean()
    return np.array([10*np.log10(p[(f>=b[i])&(f<b[i+1])].mean()) for i in range(len(b)-1)])
ref=(bs(load('src/front.mp4'))+bs(load('src/side.mp4')))/2; v0=load('src/voiceover.wav')
g=np.clip(ref-bs(v0),-10,10)
for it in range(5):
    taps=firwin2(4095,np.array([0]+cent+[24000])/24000,10**(np.array([g[0]]+list(g)+[g[-1]])/20))
    err=ref-bs(fftconvolve(v0,taps,'same')); g=np.clip(g+0.8*err,-12,12)
    print(it,'max err %.1f dB'%np.abs(err[:-1]).max())
np.save('work/vo_eq.npy',taps); print('EQ',np.round(g,1))
