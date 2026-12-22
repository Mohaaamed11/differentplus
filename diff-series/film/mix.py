import numpy as np,soundfile as sf,subprocess,json
S='/tmp/claude-0/s/153378744349/scratchpad/';SR=44100;n=int(84.375*SR)
mus=np.load(S+'build/mus.npy');sfx=np.load(S+'build/sfx.npy')
def cut(x):
    a,b,k=int(6.3*SR),int(7.55*SR),int(.04*SR);r=np.linspace(0,1,k)[:,None];return np.concatenate([x[:a],x[a:a+k]*(1-r)+x[b:b+k]*r,x[b+k:]])[:n]
mus,sfx=cut(mus),cut(sfx)
def clip(i):
    w=S+f'build/c{i}_44.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',S+f'hf/c{i}.mp4','-ac','2','-ar','44100','-af','highpass=f=70',w]);return sf.read(w)[0]
tl=json.load(open('/home/user/different-plus/diff/film/tl.json'));o=tl['off']
key={'p':'c5','c4a':'c4','c4b':'c4'}
A={c:clip(c[1]) for c in('c2','c3','c4','c5')}
# per-line levelling: every spoken line lands at the same loudness
dx=np.zeros((n,2));t=0
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
segname=['p',None,'c2','c4a','c3','c4b','c5',None]
for (c,f0,k),nm in zip(tl['segs'],segname):
    if nm:
        a=A[c][int(f0/24*SR):int((f0+k)/24*SR)];g=np.zeros(len(a));
        pts=[]
        for s in tl['subs']:
            if s[0]!=nm:continue
            b=int((s[1]+o[nm]-t)*SR);e=int(min(s[2]+o[nm]-t,k/24)*SR)
            tgt=-20 if s[3]!='P' else -22.5
            x=a[b:e].mean(1);fr=x[:len(x)//882*882].reshape(-1,882);l=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9);v=rms(np.concatenate(fr[l>l.max()-15]))
            G=np.clip(tgt-v,-8,12);pts+=[(b/SR,G),(e/SR,G)];print(nm,s[4],round(v,1),round(G,1))
        T=np.arange(len(a))/SR;db=np.interp(T,[p[0] for p in pts],[p[1] for p in pts]);k_=int(.08*SR)
        a=a*(10**(db/20))[:,None];r=int(.012*SR);a[:r]*=np.linspace(0,1,r)[:,None];a[-r:]*=np.linspace(1,0,r)[:,None]
        i=int(t*SR);dx[i:i+len(a)]+=a[:n-i]
    t+=k/24
# duck music under lines
d=np.zeros(n)
for s in tl['subs']:d[int((s[1]+o[s[0]]-.12)*SR):int((s[2]+o[s[0]]+.1)*SR)]=1
w=int(.22*SR);d=np.convolve(d,np.hanning(w)/np.hanning(w).sum(),'same')
mg=10**((-7-8.5*d)/20);sg=10**((-6-3*d)/20)
out=dx+mus*mg[:,None]+sfx*sg[:,None]
sf.write(S+'build/pre.wav',(out/max(1,np.abs(out).max())*.98).astype(np.float32),SR,subtype='FLOAT')
for nm,x in(('voice',dx[d>.9]),('music under voice',(mus*mg[:,None])[d>.9]),('music alone',(mus*mg[:,None])[d<.1])):print(nm,round(rms(x),1))
