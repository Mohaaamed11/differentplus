import cv2,numpy as np,json,subprocess,sys,os
S='/tmp/claude-0/s/153378744349/scratchpad/';H='/home/user/different-plus/diff/film/'
tl=json.load(open(H+'tl.json'));fr=[]
for c,f0,k in tl['segs']: fr+=[(c,f0+i) for i in range(k)]
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);vg=(1-.20*np.clip((((xx-540)/760)**2+((yy-900)/1250)**2)-.35,0,1))[:,:,None]
x=np.linspace(0,1,256);lut=np.clip((x+.035*np.sin(2*np.pi*(x-.5)))*255,0,255).astype(np.uint8)
ck=cv2.imread(S+'build/cake.png',-1)
X0,X1,Y0,Y1=330,860,1478,1612
def tmask(im):
    r=im[Y0:Y1,X0:X1];h=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY);m=(h<150).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(m,8);o=np.zeros_like(m)
    for i in range(1,n):
        a,b,w,q,ar=st[i]
        if ar>12 and b>6 and b+q<Y1-Y0-1:o[l==i]=1
    return o
def cake(im):
    m=tmask(im)
    if m.sum()<300:return im
    ys,xs=np.nonzero(m);cx,cy=(np.percentile(xs,1)+np.percentile(xs,99))/2+X0,(np.percentile(ys,1)+np.percentile(ys,99))/2+Y0
    M=np.zeros(im.shape[:2],np.uint8);M[Y0:Y1,X0:X1]=cv2.dilate(m,np.ones((13,13),np.uint8))
    a,b,c,d=X0-30,X1+30,Y0-20,Y1+20
    im=im.copy();im[c:d,a:b]=cv2.inpaint(im[c:d,a:b],M[c:d,a:b],9,cv2.INPAINT_TELEA)
    W,Hh=400,96;hw=W/2;p=np.float32([[0,0],[900,0],[900,360],[0,360]]);q=np.float32([[cx-hw*.9,cy-Hh/2],[cx+hw*.9,cy-Hh/2],[cx+hw,cy+Hh/2],[cx-hw,cy+Hh/2]])
    w=cv2.warpPerspective(ck.astype(np.float32),cv2.getPerspectiveTransform(p,q),(1080,1920),flags=cv2.INTER_AREA);al=w[:,:,3:]/255*.93
    return np.clip(im*(1-al)+w[:,:,:3]*al,0,255).astype(np.uint8)
def frame(i):
    c,f=fr[i]
    if c=='title': b=np.zeros((1920,1080,3),np.uint8)
    else:
        if c=='end': c,f='c5',479
        b=cv2.imread(f'{S}esr/v{c[1]}/{f:04d}.jpg')
        if c=='c3' and 325<=f<384:b=cake(b)
        b=np.clip(cv2.LUT(b,lut)*vg,0,255)
        t=i-1171; k=1
        if -7<=t<0:k=-t/8
        elif 0<=t<9:k=t/9
        b=b*k
    o=cv2.imread(f'{S}build/ov/{i:04d}.png',-1).astype(np.float32);a=o[:,:,3:]/255 if o.shape[2]==4 else np.ones((1920,1080,1),np.float32)
    return np.clip(b*(1-a)+o[:,:,:3]*a,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='t':
        os.makedirs(S+'build/chk',exist_ok=True)
        for s in sys.argv[2].split(','):cv2.imwrite(f'{S}build/chk/{float(s):05.1f}.jpg',frame(round(float(s)*24)))
    else:
        w,W=int(sys.argv[1]),int(sys.argv[2]);n=len(fr);a,b=n*w//W,n*(w+1)//W;cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','17','-profile:v','high','-threads','1',f'{S}build/part{w}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();p.wait()
