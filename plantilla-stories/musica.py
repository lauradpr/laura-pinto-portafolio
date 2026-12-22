# Genera la pista instrumental suave (100 BPM) que usa la plantilla.
# Uso: python3 musica.py
import numpy as np, wave
SR=44100; BPM=100; beat=60/BPM; bar=4*beat; DUR=26.4+1.0
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def midi(n): return 440*2**((n-69)/12)
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR)
    if i>=N: return
    j=min(N,i+len(sig)); s=sig[:j-i]*gain
    L[i:j]+=s*np.sqrt((1-pan)/2); R[i:j]+=s*np.sqrt((1+pan)/2)
def ep(note,dur,vel=0.25):
    t=np.arange(int(SR*(dur+1.5)))/SR; f=midi(note)
    env=np.exp(-t*2.2)*(1-np.exp(-t*200))
    s=np.sin(2*np.pi*f*t+0.6*np.exp(-t*4)*np.sin(2*np.pi*f*t))+0.25*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)+0.08*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*7)
    s*=1+0.12*np.sin(2*np.pi*4.5*t)
    rel=np.clip((dur+1.5-t)/1.5,0,1); return s*env*rel*vel
def pad(notes,dur,vel=0.05):
    t=np.arange(int(SR*dur))/SR; s=np.zeros_like(t)
    for n in notes:
        for det in (-0.12,0.0,0.12):
            s+=np.sin(2*np.pi*midi(n+det)*t+rng.random()*6)
    a=np.minimum(1,t/0.6)*np.minimum(1,(dur-t)/0.6); return s*a*vel/len(notes)
def bass(note,dur,vel=0.35):
    t=np.arange(int(SR*dur))/SR; f=midi(note)
    return (np.sin(2*np.pi*f*t)+0.2*np.sin(2*np.pi*2*f*t))*np.exp(-t*1.2)*np.minimum(1,t/0.01)*np.minimum(1,(dur-t)/0.05)*vel
def kick():
    t=np.arange(int(SR*0.35))/SR; f=50+90*np.exp(-t*35)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*0.55
def hat(vel=0.05):
    t=np.arange(int(SR*0.06))/SR; n=rng.standard_normal(len(t)); n=np.diff(np.concatenate([[0],n]))
    return n*np.exp(-t*70)*vel
def snap():
    t=np.arange(int(SR*0.2))/SR; n=rng.standard_normal(len(t))
    n=n-np.convolve(n,np.ones(8)/8,'same'); return n*np.exp(-t*25)*0.13
# Fmaj9, Em7, Dm9, Cmaj7(add G)
prog=[([53],[57,60,64,67]),([52],[55,59,62,67]),([50],[57,60,64,65]),([48],[55,59,62,64])]
nbars=int(np.ceil(DUR/bar))
for b in range(nbars):
    t0=b*bar; root,ch=prog[b%4]; root=root[0]
    add(pad([n+12 for n in ch]+[n for n in ch],bar+0.6),t0,0,1.0)
    # rhodes comping: hit on 1 and the "and" of 2
    for off,v in ((0,0.22),(1.5*beat,0.16),(3*beat,0.12)):
        for k,n in enumerate(ch): add(ep(n+12,beat*1.2,v*0.55),t0+off+k*0.012,(-0.3+0.2*k))
    if b>=1:
        add(bass(root-12,beat*1.6),t0); add(bass(root-12+7,beat*0.9,0.25),t0+2.5*beat)
        for q in range(8):
            add(hat(0.045 if q%2 else 0.025),t0+q*beat/2+ (0.02 if q%2 else 0),0.35)
        add(kick(),t0); add(kick(),t0+2*beat)
        add(snap(),t0+beat); add(snap(),t0+3*beat)
    # melody sparkle
    if b%2==1:
        mel=[ch[-1]+12,ch[-2]+12]
        add(ep(mel[0],beat,0.09),t0+2*beat,0.4); add(ep(mel[1],beat*1.5,0.07),t0+3*beat,0.4)
# reverb (FFT convolution)
irl=int(SR*2.2); t=np.arange(irl)/SR
def verb(x,seed):
    ir=np.random.default_rng(seed).standard_normal(irl)*np.exp(-t*3.0); ir/=np.sqrt((ir**2).sum())
    n=len(x)+irl; nf=1<<(n-1).bit_length()
    return np.fft.irfft(np.fft.rfft(x,nf)*np.fft.rfft(ir,nf),nf)[:len(x)]
L2=L+0.35*verb(L,1); R2=R+0.35*verb(R,2)
st=np.stack([L2,R2],1); tt=np.arange(N)/SR
st*=np.minimum(1,tt/1.0)[:,None]*np.clip((DUR-tt)/2.0,0,1)[:,None]
st=np.tanh(st*1.2); st/=np.abs(st).max(); st*=0.89
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"recursos","musica-lounge.wav")
with wave.open(OUT,"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype("<i2").tobytes())
print("ok",DUR)
