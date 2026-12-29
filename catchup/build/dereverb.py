"""Gentle dereverberation (WPE) of the raw HeyGen parts -> build/part{1,2}_dry.wav, then join them -> build/orig_dry.wav"""
import numpy as np,soundfile as sf,sys
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft,istft
B='/home/user/Btube/catchup/'
outs=[]
for p in ('part1','part2'):
    y,sr=sf.read(B+p+'.wav'); y=y if y.ndim==1 else y.mean(1)
    size,shift=512,128
    Y=stft(y[None,:],size=size,shift=shift).transpose(2,0,1)   # F x D x T
    Z=wpe(Y,taps=int(sys.argv[1]) if len(sys.argv)>1 else 12,delay=3,iterations=3,statistics_mode='full').transpose(1,2,0)
    z=istft(Z,size=size,shift=shift)[0][:len(y)]
    z=np.pad(z,(0,len(y)-len(z)))
    sf.write(B+f'build/{p}_dry.wav',z,sr); outs.append(z)
    print(p,'rms in %.1f out %.1f dB'%(20*np.log10(np.sqrt((y**2).mean())),20*np.log10(np.sqrt((z**2).mean()))))
sf.write(B+'build/orig_dry.wav',np.concatenate([outs[0],np.zeros(int(0.7*sr)),outs[1]]),sr)
y1,_=sf.read(B+'part1.wav'); y2,_=sf.read(B+'part2.wav')
sf.write(B+'build/orig.wav',np.concatenate([y1,np.zeros(int(0.7*sr)),y2]),sr)
