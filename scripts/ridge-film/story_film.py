"""대나무 이야기 영상: 첫 화면과 같은 대숲을 숲 가장자리에서 바라본 모습. 양옆 줄기는 하나씩 따로 흔들린다.
쓰는 법: python3 story_film.py wide|tall look 0 5 | film 파일 ffmpeg옵션..."""
import sys,os,time,ctypes,subprocess
from story_scene import *
cv2.setNumThreads(2)
LR=ctypes.CDLL('./libridge.so');F32=ctypes.c_float;PT=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t));FP=lambda a:PT(a,F32)
sc=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in GS else 'wide';c=GS[sc];TALL=sc=='tall';HZ_=2 if os.environ.get('HALF') else 1;E=lambda k,x:float(os.environ.get(k,x))
W0,H0=c['W'],c['H'];W,H=W0//HZ_,H0//HZ_;FPS=int(E('FPS',30));N=16*FPS+1;T=N/FPS                      # 16초 남짓. 마지막 장이 첫 장으로 이어진다
ST=16//HZ_;GW,GH=W//ST+2,H//ST+2;U,V=np.meshgrid(np.arange(GW)*16.,np.arange(GH)*16.);U=U.astype(np.float32);V=V.astype(np.float32);UU,VV=U/W0,V/H0
C1=lambda a:np.ascontiguousarray(np.asarray(a,np.float32));K1=1. if not TALL else .82                 # K1: 휴대폰 화면에 견준 흔들림의 크기
MX,MY=52//HZ_,20//HZ_;PW,PH=2*(W+2*MX),2*(H+2*MY);ZP=2./HZ_
def plates():
    f='plates_story_%s%d.npz'%(sc,HZ_)
    if os.path.exists(f) and os.path.getmtime(f)>max(os.path.getmtime(x) for x in('scene.py','story_scene.py')):z=np.load(f);return z['b'],z['m'],z['n']
    b=np.clip(bg(sc,PW,PH,ZP)+.5,0,255).astype(np.uint8);P=np.zeros((PH,PW,3),np.float32);A=np.zeros((PH,PW,1),np.float32)
    for l in c['st']:
        o,a=stalk(l,sc,PW,PH,ZP);P=P*(1-a)+o;A=A*(1-a)+a
    q=8;sh=cv2.GaussianBlur(cv2.resize(A[...,0],(PW//q,PH//q),interpolation=cv2.INTER_AREA),(0,0),34*ZP/q);sh=cv2.resize(sh,(PW,PH),interpolation=cv2.INTER_LINEAR)*.34      # 줄기 둘레의 옅은 그늘. 줄기와 함께 움직인다
    fin=lambda p,a:np.clip(np.dstack([p,a*255])+.5,0,255).astype(np.uint8);m=fin(np.zeros_like(P),sh);n=fin(P,A[...,0]);np.savez(f,b=b,m=m,n=n);return b,m,n
BG,MD,NR=(np.ascontiguousarray(x) for x in plates())
# ---------- 바람: 첫 화면과 같은 바람이 왼쪽에서 오른쪽으로 지나간다
TB=2048;_ts=np.arange(TB)/TB*T
def _gust(a0,a,r=.62,d=1.35):
    x=(_ts-a0+T/2)%T-T/2;return a*np.where(x<0,np.exp(-.5*(x/r)**2),np.exp(-.5*(x/d)**2))
_r=np.random.default_rng(3);WIND=.30+_gust(1.75,1.)+_gust(6.6,.74)+_gust(11.7,.92)+sum(.10*(5/k)**1.2*np.cos(2*np.pi*k*_ts/T+_r.uniform(0,6.28)) for k in range(5,15))
_WF=np.fft.rfft(WIND);_om=2*np.pi*np.arange(len(_WF))/T;BLOW=(WIND-WIND.min())/(WIND.max()-WIND.min())
def ring(f0,z):
    w0=2*np.pi*f0;x=np.fft.irfft(_WF/(1-(_om/w0)**2+2j*z*_om/w0),TB);x-=(x.max()+x.min())/2*.82;return x/((x.max()-x.min())/2)
def tab(x,t):
    u=(np.asarray(t,np.float64)/T%1.)*TB;i=u.astype(np.int64)%TB;f=u-np.floor(u);return x[i]*(1-f)+x[(i+1)%TB]*f
def n2(seed,l,lv=None):
    lv=lv or l*.8;r=np.random.default_rng(seed).standard_normal((GH+80,GW+80)).astype(np.float32);g=cv2.GaussianBlur(r,(0,0),sigmaX=max(l*K1/16/2.2,.7),sigmaY=max(lv*K1/16/2.2,.7),borderType=cv2.BORDER_REFLECT)[40:40+GH,40:40+GW];return (g-g.mean())/g.std()
K=5;R1=[ring(f,z) for f,z in ((.21,.15),(.235,.13),(.26,.16),(.29,.14),(.32,.17))];R2=[ring(f*2.5,.12) for f in (.21,.235,.26,.29,.32)]
_w=np.exp(1.0*np.stack([n2(71+k,460) for k in range(K)]));_w/=_w.sum(0);DL=UU*(2.0 if not TALL else 1.1)-VV*.5+.17*n2(80,520)
def leafy():                                                                          # 햇빛 받은 우듬지는 크게, 그늘진 안쪽은 작게 흔들린다
    y=cv2.resize(cv2.cvtColor(BG,cv2.COLOR_BGR2GRAY)[2*MY:PH-2*MY,2*MX:PW-2*MX],(W0//8,H0//8),interpolation=cv2.INTER_AREA).astype(np.float32);b=cv2.GaussianBlur(y,(0,0),6)/(cv2.GaussianBlur(y,(0,0),42)+8)
    return cv2.GaussianBlur(ss(.58,1.30,cv2.remap(b,(U/8).astype(np.float32),(V/8).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)),(0,0),3.)
AB=E('AB',19.)*K1*(.45+.70*leafy())
# ---------- 줄기: 저마다의 빠르기로, 위로 갈수록 크게
STK=[];_ys=(np.arange(GH)*16.)
for i,l in enumerate(c['st']):
    n,cx,k,fl=l[:4];s_=SP[n];m=2320//2-s_['y0'];m=s_['rgba'].shape[0]//2-s_['y0'];yy=np.clip((_ys-H0/2)/k+m,0,len(s_['L'])-1).astype(int);md=(np.asarray(s_['L'],float)+np.asarray(s_['R'],float))/2;sh_=l[4] if len(l)>4 else 0.
    xc=cx*W0+(-1 if fl else 1)*k*(md[yy]-md[int(np.clip(m,0,len(md)-1))])+sh_*k*(np.clip((_ys-H0/2)/k+m,0,2400)-m);wd=float(np.median(np.asarray(s_['R'],float)-np.asarray(s_['L'],float)))*k
    f=float(np.interp(wd,[55,80,120,165],[.27,.235,.20,.17]));am=float(np.interp(wd,[55,80,120,165],[34,29,23,17]))*E('AS',1.)*K1;STK.append((xc.astype(np.float32),wd,am,ring(f,.10),ring(f*2.3,.12),cx*(2.0 if not TALL else 1.1)+.13*i))
_d=np.stack([np.abs(U-xc[:,None])-wd/2 for xc,wd,*_ in STK]);_d=np.maximum(_d,0);SW=np.exp(-(_d-_d.min(0))/16.);SW/=SW.sum(0);PF=(.14+.86*np.clip(1-VV,0,1)**1.25).astype(np.float32)
def field(t):
    s=sum(_w[k]*tab(R1[k],t-DL) for k in range(K));q=sum(_w[k]*tab(R2[k],t-DL) for k in range(K));th=2*np.pi*t/T;e=(.35+.95*tab(BLOW,t-DL-.15))*(AB/AB.max())*1.25;u,v=U/K1,V/K1
    dx=AB*(s+.20*q)+e*(1.0*np.sin(9*th-u/110+v/140)+.8*np.sin(13*th+u/60+v/76+1.3)+.45*np.sin(19*th-u/44+v/54+.4))
    dy=AB*.30*(np.abs(s)*1.1-.3+.35*q)+e*(1.1*np.sin(8*th-u/126-v/110+.6)+.85*np.sin(12*th+u/64-v/80+2.1)+.45*np.sin(17*th-u/46-v/60+3.))
    g=1+E('LIT',.055)*s*(.4+.6*AB/AB.max());X=sum(SW[i]*(am*(float(tab(a,t-d))+.10*float(tab(b,t-d)))) for i,(xc,wd,am,a,b,d) in enumerate(STK))*PF;Z=np.zeros_like(U);o=np.ones_like(U)
    return C1(np.stack([dx/HZ_,dy/HZ_,X/HZ_,Z,X/HZ_,Z])),C1(np.stack([g,o,o]))
M0=C1(np.zeros((3,GH,GW)));MC=C1(np.zeros((3,GH,GW))+150);VG=C1(1-.10*ss(.66,1.2,np.hypot((UU-.5)*2,(VV-.5)*1.5)));PU8=lambda a:PT(a,ctypes.c_uint8)
def frame(t):
    out=np.empty((H,W,3),np.uint16);D,g=field(t);LR.ridge16(PU8(BG),PU8(MD),PU8(NR),PW,PH,PT(out,ctypes.c_uint16),W,H,FP(D),FP(g),FP(M0),FP(MC),FP(VG),GW,GH,ST,F32(MX),F32(MY));return out
if __name__=='__main__':
    m=sys.argv[2];a=sys.argv[3:]
    if m=='look':
        for i,t in enumerate(a):s=time.time();o=frame(float(t));print('한 장',round(time.time()-s,2),'s');cv2.imwrite(f'story_{sc}{i}.png',(o/257.+.5).astype(np.uint8)[:,:,::-1])
    if m=='check':
        for (xc,wd,am,a1,b1,d),l in zip(STK,c['st']):x=am*(a1+.1*b1);print(l[0],'폭 %d'%wd,'위쪽 흔들림 %.0f~%.0f'%(x.min(),x.max()))
        q=np.stack([field(t)[0] for t in np.arange(0,T,.5)]);print('숲 가로 %.0f~%.0f'%(q[:,0].min()*HZ_,q[:,0].max()*HZ_),'줄기 가로 최대 %.0f, 여백 %d'%(np.abs(q[:,4]).max()*HZ_,MX*HZ_),'가로 늘어남 최대 %.2f'%(np.abs(np.diff(q[:,0],axis=-1)).max()*HZ_/16))
    if m=='film':
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+a[1:]+[a[0]],stdin=subprocess.PIPE);t0=time.time();i0,i1=(int(x) for x in os.environ.get('RANGE',f'0:{N}').split(':'))
        for i in range(i0,i1):p.stdin.write(memoryview(np.ascontiguousarray(frame(i/FPS))))
        p.stdin.close();r=p.wait();print(sc,i1-i0,'장',round(time.time()-t0),'s');sys.exit(r)
