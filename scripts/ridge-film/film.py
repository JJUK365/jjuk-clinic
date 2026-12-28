"""첫 화면 영상: 멀리서 내려다본 대나무 산골짜기(실제 사진 두 장으로 만든 것).
쓰는 법: python3 film.py wide|tall look 0 5 | film 파일 ffmpeg옵션..."""
import sys,os,time,ctypes,subprocess
from scene import *
cv2.setNumThreads(2)
LR=ctypes.CDLL('./libridge.so');F32=ctypes.c_float;PT=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t));FP=lambda a:PT(a,F32)
sc=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in SC else 'wide';c=SC[sc];TALL=sc=='tall';HZ_=2 if os.environ.get('HALF') else 1
E=lambda k,x:float(os.environ.get(k,x))
W0,H0=c['W'],c['H'];W,H=W0//HZ_,H0//HZ_;FPS=int(E('FPS',30));N=16*FPS+1;T=N/FPS                      # 16초 남짓. 마지막 장이 첫 장으로 이어진다
ST=16//HZ_;GW,GH=W//ST+2,H//ST+2;U,V=np.meshgrid(np.arange(GW)*16.,np.arange(GH)*16.);U=U.astype(np.float32);V=V.astype(np.float32);UU,VV=U/W0,V/H0
C1=lambda a:np.ascontiguousarray(np.asarray(a,np.float32));K1=1. if not TALL else .62                 # K1: 휴대폰 화면에 견준 무늬의 크기
# ---------- 세 겹의 판(두 배 크기, 둘레에 여백)
MX,MY=36//HZ_,20//HZ_;PW,PH=2*(W+2*MX),2*(H+2*MY);ZP=2./HZ_
def plates():
    f='plates_%s%d.npz'%(sc,HZ_)
    if os.path.exists(f) and os.path.getmtime(f)>max(os.path.getmtime(x) for x in('scene.py','layer.py','fir_g.png')):z=np.load(f);return z['b'],z['m'],z['n']
    q=lambda s:4 if s*ZP<.22 else 2 if s*ZP<.62 else 1
    b=back(sc,PW,PH,ZP);out={}
    for l in c['L']:
        o,a=piece(sc,l,PW,PH,ZP,q(l[2]));a=a[...,None]
        if l[0]=='far':b=b*(1-a)+o*a;continue
        p=o*a;del o;P=out.get(l[0])
        if P is None:out[l[0]]=[p,a]
        else:P[0]=P[0]*(1-a)+p;P[1]=P[1]*(1-a)+a
        del p,a
    for g,sg,dk in (('mid',30,(41,66,38)),('near',38,(16,30,18))):                   # 숲 안쪽에 남은 구멍은 나무 사이의 그늘로 메운다
        P,A=out[g];q=4;e=cv2.GaussianBlur(cv2.resize(A[...,0],(PW//q,PH//q),interpolation=cv2.INTER_AREA),(0,0),sg*K1*ZP/q);e=cv2.resize(ss(.52,.84,e),(PW,PH),interpolation=cv2.INTER_LINEAR)[...,None];n=np.maximum(A,e);P+=(n-A)*np.float32(dk);out[g][1]=n
    fin=lambda P:np.clip(np.dstack([P[0],P[1]*255])+.5,0,255).astype(np.uint8)
    b=np.clip(b+.5,0,255).astype(np.uint8);m=fin(out['mid']);n=fin(out['near']);np.savez(f,b=b,m=m,n=n);return b,m,n
BG,MD,NR=(np.ascontiguousarray(x) for x in plates())
# ---------- 바람: 왼쪽에서 오른쪽으로 숲을 쓸고 지나간다
TB=2048;_ts=np.arange(TB)/TB*T
def _gust(a0,a,r=.62,d=1.35):
    x=(_ts-a0+T/2)%T-T/2;return a*np.where(x<0,np.exp(-.5*(x/r)**2),np.exp(-.5*(x/d)**2))
_r=np.random.default_rng(3);WIND=.30+_gust(1.75,1.)+_gust(6.6,.74)+_gust(11.7,.92)+sum(.10*(5/k)**1.2*np.cos(2*np.pi*k*_ts/T+_r.uniform(0,6.28)) for k in range(5,15))
_WF=np.fft.rfft(WIND);_om=2*np.pi*np.arange(len(_WF))/T;BLOW=(WIND-WIND.min())/(WIND.max()-WIND.min())
def ring(f0,z):
    w0=2*np.pi*f0;x=np.fft.irfft(_WF/(1-(_om/w0)**2+2j*z*_om/w0),TB);x-=(x.max()+x.min())/2*.82;return x/((x.max()-x.min())/2)
def tab(x,t):
    u=(np.asarray(t,np.float64)/T%1.)*TB;i=u.astype(np.int64)%TB;f=u-np.floor(u);return x[i]*(1-f)+x[(i+1)%TB]*f
def n2(seed,l,lv=None):                                                              # 부드러운 얼룩무늬. l: 크기(3840 화면 화소)
    lv=lv or l*.8;r=np.random.default_rng(seed).standard_normal((GH+80,GW+80)).astype(np.float32);g=cv2.GaussianBlur(r,(0,0),sigmaX=max(l*K1/16/2.2,.7),sigmaY=max(lv*K1/16/2.2,.7),borderType=cv2.BORDER_REFLECT)[40:40+GH,40:40+GW];return (g-g.mean())/g.std()
K=5;R1=[ring(f,z) for f,z in ((.21,.15),(.235,.13),(.26,.16),(.29,.14),(.32,.17))];R2=[ring(f*2.5,.12) for f in (.21,.235,.26,.29,.32)]
def group(seed,l):
    w=np.exp(1.0*np.stack([n2(seed+k,l) for k in range(K)]));w/=w.sum(0);d=UU*(2.3 if not TALL else 1.3)-VV*.5+.17*n2(seed+9,l*1.2);return w,d
def lum(p,al=None):                                                                   # 햇빛 받은 우듬지는 크게, 그늘진 아래는 작게 흔들린다
    y=cv2.resize(cv2.cvtColor(p[...,:3],cv2.COLOR_BGR2GRAY)[2*MY:PH-2*MY,2*MX:PW-2*MX],(W0//8,H0//8),interpolation=cv2.INTER_AREA).astype(np.float32);b=cv2.GaussianBlur(y,(0,0),5*K1)/(cv2.GaussianBlur(y,(0,0),34*K1)+8)
    g=cv2.remap(b,(U/8).astype(np.float32),(V/8).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return cv2.GaussianBlur(ss(.62,1.35,g),(0,0),2.6)
_yb=cv2.resize(cv2.cvtColor(BG,cv2.COLOR_BGR2GRAY)[2*MY:PH-2*MY,2*MX:PW-2*MX],(W0//8,H0//8),interpolation=cv2.INTER_AREA).astype(np.float32);_yb=cv2.remap(cv2.GaussianBlur(_yb,(0,0),4*K1),(U/8).astype(np.float32),(V/8).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
HAZE=cv2.GaussianBlur(ss(62,168,_yb),(0,0),3.2*K1);SL=1-ss(.45,.95,HAZE)      # 뒤쪽 사진에서 안개가 낀 자리. 나무가 드러난 곳만 아주 조금 흔들린다
GR=[(group(11,300),(E('AB',2.6)*K1)*SL),(group(31,380),(E('AM',11.)*K1)*(.55+.60*lum(MD))),(group(51,500),(E('AN',19.)*K1)*(.55+.62*lum(NR)))]
def field(t):
    D=[]
    for i,((w,d),A) in enumerate(GR):
        s=sum(w[k]*tab(R1[k],t-d) for k in range(K));q=sum(w[k]*tab(R2[k],t-d) for k in range(K));th=2*np.pi*t/T;e=(.35+.95*tab(BLOW,t-d-.15))*(A/(A.max()+1e-6))*(.55,.8,1.15)[i]*(1 if not TALL else .72);u,v=U/K1,V/K1
        dx=A*(s+.20*q)+e*(1.0*np.sin(9*th-u/95+v/120)+.8*np.sin(13*th+u/52+v/66+1.3)+.45*np.sin(19*th-u/38+v/47+.4))
        dy=A*.30*(np.abs(s)*1.1-.3+.35*q)+e*(1.1*np.sin(8*th-u/110-v/95+.6)+.85*np.sin(12*th+u/56-v/70+2.1)+.45*np.sin(17*th-u/40-v/52+3.));D+=[dx/HZ_,dy/HZ_]
        if i:G.append(1+E('LIT',.055)*s*(.4+.6*A/A.max()))                            # 바람이 지날 때 잎이 뒤집히며 조금 밝아진다
        else:G[:]=[np.ones_like(U)]
    return C1(np.stack(D)),C1(np.stack(G))
G=[]
# ---------- 안개
def fbm(seed,lx,ly,warp=.45,oct=((1,1.),(2,.5),(4,.22),(8,.09))):
    r=np.random.default_rng(seed);h,w=GH0+60,GW0*2+200
    def nz(a,b):n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),sigmaX=max(a/16/2.6,.8),sigmaY=max(b/16/2.6,.8),borderType=cv2.BORDER_REFLECT);return (n-n.mean())/n.std()
    o=sum(a*nz(lx/k,ly/k) for k,a in oct);gy_,gx_=np.mgrid[0:h,0:w].astype(np.float32)
    o=cv2.remap(o,gx_+nz(lx*.8,ly*.8)*lx/16*warp*.5,gy_+nz(lx*.8,ly*.8)*ly/16*warp*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);return np.tanh((o-o.mean())/o.std()*.75).astype(np.float32)
GW0,GH0=W0//16+2,H0//16+2
FN=[(fbm(5,820*K1,300*K1),30*K1),(fbm(17,700*K1,210*K1),42*K1),(fbm(29,620*K1,170*K1),34*K1),(fbm(41,1000*K1,420*K1),52*K1)]      # 산허리 구름, 골짜기 안개, 능선 사이를 스치는 안개, 맨 앞
_go=np.cumsum(1+.7*(BLOW-BLOW.mean()));_go=np.r_[0,_go]/TB*T
def flow(i,t):
    a,vel=FN[i];t=t%T;g=float(np.interp(t/T*TB,np.arange(TB+1),_go));Gm=float(_go[-1]);w=(1+np.cos(np.pi*t/T))/2
    def at(d):return cv2.remap(a,((U+900-vel*d)/16+40).astype(np.float32),(V/16+30).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return (w*at(g)+(1-w)*at(g-Gm))/np.sqrt(w*w+(1-w)**2)
GA=lambda m,s:np.exp(-.5*((VV-m)/s)**2)
if TALL:P0=HAZE*ss(.40,.26,VV);P1=GA(.365,.036)*(.75+.25*GA(.365,.02));P2=GA(.42,.07)                        # P0: 전나무 골짜기에 차오르는 안개. 우듬지를 덮었다 걷힌다
else:P0=HAZE*ss(.60,.44,VV)*(1-.55*np.exp(-((UU-.5)/.045)**2-((VV-.41)/.09)**2));P1=GA(.535,.052)*np.exp(-.5*((UU-.5)/.20)**2);P2=GA(.50,.12)*(.5+.5*np.exp(-.5*((UU-.5)/.3)**2))
MIX=E('MIST',1.);_a,_b=np.float32([208,219,208]),np.float32([184,202,184])            # 안개 색(파랑, 초록, 빨강): 위는 밝고 아래는 차분하게
MC=C1(np.moveaxis(_a+(_b-_a)*ss(.15,.60 if not TALL else .45,VV)[...,None],-1,0));VG=C1(1-.10*ss(.66,1.2,np.hypot((UU-.5)*2,(VV-.5)*1.5)))
def fogs(t):
    a,b,d,e=(flow(i,t) for i in range(4));br=1+.10*np.sin(2*np.pi*t/T-1.2)
    f0=E('PK',.40)*P0*np.clip(.36+.78*a,0,1)*br+E('PV',.72)*P1*np.clip(.36+.26*b,0,1)*br
    f1=.20*P2*np.clip(d-.12,0,1)**1.2;f2=.050*np.clip(e-.05,0,1)*ss(.12,.45,VV)*ss(1.05,.62,VV)
    return C1(np.clip(np.stack([f0,f1,f2])*MIX,0,.9))
PU8=lambda a:PT(a,ctypes.c_uint8)
def frame(t):
    out=np.empty((H,W,3),np.uint16);D,g=field(t);M=fogs(t)
    LR.ridge16(PU8(BG),PU8(MD),PU8(NR),PW,PH,PT(out,ctypes.c_uint16),W,H,FP(D),FP(g),FP(M),FP(MC),FP(VG),GW,GH,ST,F32(MX),F32(MY));return out
if __name__=='__main__':
    m=sys.argv[2];a=sys.argv[3:]
    if m=='look':
        for i,t in enumerate(a):s=time.time();o=frame(float(t));print('한 장',round(time.time()-s,2),'s');cv2.imwrite(f'look_{sc}{i}.png',(o/257.+.5).astype(np.uint8)[:,:,::-1])
    if m=='film':
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+a[1:]+[a[0]],stdin=subprocess.PIPE)
        i0,i1=(int(x) for x in os.environ.get('RANGE',f'0:{N}').split(':'));t0=time.time()
        for i in range(i0,i1):p.stdin.write(memoryview(np.ascontiguousarray(frame(i/FPS))))
        p.stdin.close();r=p.wait();print(sc,i1-i0,'장',round(time.time()-t0),'s');sys.exit(r)
