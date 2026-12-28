"""대나무 영상(실제 사진으로 만든 것). 쓰는 법: python3 film.py <장면> look 0 5 | check | film 파일 ffmpeg옵션...   (장면은 SCENES 참고)"""
import cv2,numpy as np,ctypes,pickle,subprocess,sys,os,time
from culms import C,KS,OX
cv2.setNumThreads(2)
LM=ctypes.CDLL('./libmist.so');P=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t));F32=ctypes.c_float;U8=ctypes.c_uint8;U16=ctypes.c_uint16
KR=2560/3300                                             # 흔들림 크기를 적어 둔 기준 배율(가로 2560px 화면)
# 자리의 단위 u = 원본(4928x3264)을 폭 3840으로 본 좌표. 1u = KS 원본 화소
# 장면: 출력 크기, 사진에서 쓰는 자리(왼쪽 위 u, 폭 u), 안개의 가운데, 흔들림 배율, 색(mist 안개, clear 걷힌 뒤)
SCENES={
 'mist':    dict(W=3840,H=2016,x0=520,y0=10,w=3260,cx=2150,amp=1.,tone='mist',fps=60),   # 첫 화면(PC). 줄기의 자리와 안개는 아래 LAY
 'misttall':dict(W=1296,H=2356,x0=580,y0=8,w=979,cx=1115,amp=.92,tone='mist',fps=60),    # 첫 화면(휴대폰)
 'grove':   dict(W=3200,H=1440,x0=520,y0=150,w=3260,cx=2150,amp=1.0,tone='clear'),   # 대나무 이야기
 'banner':  dict(W=2880,H=720,x0=760,y0=470,w=2800,cx=2160,amp=.2,tone='mist'),      # 하위 페이지 위쪽 사진(PC). 첫 화면과 같은 안개 숲에 대나무 몇 그루만
 'bannertall':dict(W=1640,H=936,x0=1190,y0=350,w=1930,cx=2155,amp=.2,tone='mist'),   # 하위 페이지 위쪽 사진(휴대폰)
}
# 첫 화면의 자리 잡기: 가운데를 비우고 대나무를 양옆으로 물린다. 이름: (가로 자리 0~1, 안개에 잠긴 정도 0~1, 좌우 뒤집기, 크기(없으면 1))
LAY={
 'misttall':dict(T1=(.945,.18,0,1.06),T3=(.79,.56,0),B18=(.715,.80,0),B22=(.65,.91,0),B16=(.87,.72,0),
                 T2=(.0,.36,1),A5=(.155,.62,1),A3=(.245,.81,1),A4=(.305,.89,1),B1=(.37,.94,0),B21=(.075,.80,0)),
 'mist':dict(T1=(.205,.15,0),B12=(.085,.42,1),B14=(.022,.62,1),B6=(.132,.68,1),B3=(.262,.62,0),A5=(.166,.60,1),A3=(.302,.82,1),B2=(.238,.84,0),A4=(.335,.905,1),A7=(.368,.945,0),B1=(.112,.86,0),A2=(.055,.86,1),
             T2=(.792,.18,0),B26=(.823,.50,0),T3=(.852,.34,0),T4=(.992,.30,0),B19=(.912,.60,0),B18=(.738,.70,0),B16=(.703,.85,0),B21=(.946,.66,0),B22=(.664,.925,0),C5=(.873,.74,0),C6=(.893,.78,0),C7=(.928,.74,0),B10=(.768,.86,0),B11=(.68,.935,0),B5=(.634,.95,0)),
 'banner':dict(T1=(.10,.12,0),B12=(.158,.62,1),A5=(.03,.80,1),T2=(.885,.46,1),B3=(.94,.84,0)),
 'bannertall':dict(T1=(.055,.12,0),B12=(.142,.80,1),T2=(.952,.50,1)),
}
SC=dict(SCENES[sys.argv[1]] if len(sys.argv)>1 and sys.argv[1] in SCENES else SCENES['grove'])
if os.environ.get('HALF'):SC['W']//=2;SC['H']//=2          # 빨리 볼 때
LAYOUT=LAY.get(sys.argv[1] if len(sys.argv)>1 else '');CLEAR=SC['tone']=='clear';W,H=SC['W'],SC['H'];KO=W/SC['w'];Q=KO/KR;FPS=SC.get('fps',30)
N=16*FPS+1;T=N/FPS                                       # 16초 남짓. 16초에 한 장을 더하면 마지막 장이 P 프레임이 되어 반복 이음매가 깨끗하다
ST=16;GW,GH=W//ST+2,H//ST+2;MX,MY=int(70*KO)+2,int(8*KO)+2
gx=(np.arange(GW)*ST)/KO+SC['x0'];gy=(np.arange(GH)*ST)/KO+SC['y0']
XX,YY=np.meshgrid(gx,gy);XX=XX.astype(np.float32);YY=YY.astype(np.float32)
UU=(XX-SC['cx'])/3300;VV=(YY-SC['y0'])/(H/KO)              # 안개를 그릴 때 쓰는 자리: 가로는 가운데가 0, 세로는 위 0 아래 1
TH=lambda t:2*np.pi*t/T
def smooth(a,b,x):
    z=np.clip((x-a)/(b-a),0,1);return z*z*(3-2*z)
def fetch(src,xa,ya,w,h,ox=0,oy=0,cub=cv2.INTER_CUBIC):
    """2배 격자의 (xa,ya)부터 w*h 만큼을 원본에서 가져온다. src의 왼쪽 위는 원본 (ox,oy)."""
    s=KS/(2*KO);tx=((xa+.5)/(2*KO)+SC['x0'])*KS-.5-ox;ty=((ya+.5)/(2*KO)+SC['y0'])*KS-.5-oy
    return cv2.warpAffine(src,np.float32([[s,0,tx],[0,s,ty]]),(w,h),flags=cub|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT if src.shape[2]==4 else cv2.BORDER_REPLICATE)
# ---------- 색: 사진의 밝고 어두움과 결은 그대로 두고, 노란 초록을 차분한 세이지 쪽으로 돌린다
LUMA=np.float32([.2126,.7152,.0722])
TINT=dict(mist=([0,28,70,120,175,225,255],[(12,24,19),(30,52,41),(66,95,78),(108,137,117),(163,186,168),(214,228,216),(238,244,238)]),
          clear=([0,28,70,120,175,225,255],[(7,17,13),(22,43,33),(56,87,68),(100,132,108),(158,184,160),(212,227,211),(238,244,236)]))[SC['tone']]
GAM,CON=(.68,.28) if not CLEAR else (.76,.42)
SATC,SATY,DES=(.50,.32,.54) if not CLEAR else (.48,.34,.68)                    # 줄기 색, 잎 색을 사진에서 얼마나 가져오는지 / 세이지 물을 얼마나 덜 들이는지
_t=np.stack([np.interp(np.arange(256.),TINT[0],[c[i] for c in TINT[1]]) for i in range(3)],-1).astype(np.float32)/255;_y=(_t@LUMA)[...,None];TT=_y+(_t-_y)*DES
def pre(bgr,k=1.):
    x=bgr[...,::-1].astype(np.float32)/255;y=x@LUMA;ch=(x-y[...,None])/(y[...,None]+.09)
    yel=np.clip((x[...,0]-x[...,2])/(x[...,1]+.06)*1.5-.35,0,1)                  # 노란 잎일수록 1
    z=np.clip(y*k,0,1)**GAM;z=z+CON*(z-.40)*z*(1-z)*2.4;z=np.clip(z,0,1)
    q=z*255;i=np.clip(q.astype(np.int32),0,254);f=(q-i)[...,None];o=TT[i]*(1-f)+TT[i+1]*f
    ch=ch*(np.float32([.97,1,.6])*(1-yel[...,None])+np.float32([1,1,.6])*yel[...,None]);s=(SATC*(1-yel)+SATY*yel)[...,None]   # 잎은 조금 따뜻하게, 줄기는 서늘하게
    o=o+ch*s*((o@LUMA)[...,None]+.02)
    return np.clip(o[...,::-1]*255+.5,0,255).astype(np.uint8)
def crisp(im,sg):
    """가까운(초점 맞은) 줄기일수록 둥근 명암과 결의 대비를 조금 세운다"""
    k=float(np.clip((3.4-sg)/2.6,0,1));f=im.astype(np.float32);y=f@np.float32([.0722,.7152,.2126])
    big=cv2.GaussianBlur(cv2.resize(y,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),9,borderType=cv2.BORDER_REPLICATE);big=cv2.resize(big,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_LINEAR)
    d=(.30*k+.08)*np.clip(y-big,-60,60)+.55*k*np.clip(y-cv2.GaussianBlur(y,(0,0),1.3),-16,16)
    return np.clip(f*((y+d+4)/(y+4))[...,None],0,255).astype(np.uint8)
# ---------- 바람: 왼쪽에서 오른쪽으로 지나가고 T초에 한 바퀴 돈다
K1,K2,K3=2,3,5
PHI=lambda x:2*np.pi*.66*(x-480)/3300
GUST=SC['tone']=='mist'                                   # 첫 화면은 바람이 몇 차례 불고, 줄기는 저마다의 빠르기로 휘청였다 돌아온다
TB=2048;_ts=np.arange(TB)/TB*T
def _gust(c,a,r=.62,d=1.35):
    x=(_ts-c+T/2)%T-T/2;return a*np.where(x<0,np.exp(-.5*(x/r)**2),np.exp(-.5*(x/d)**2))
_r=np.random.default_rng(3);WIND=.30+_gust(1.75,1.)+_gust(6.6,.74)+_gust(11.7,.92)+sum(.10*(5/k)**1.2*np.cos(2*np.pi*k*_ts/T+_r.uniform(0,6.28)) for k in range(5,15))
_WF=np.fft.rfft(WIND);_om=2*np.pi*np.arange(len(_WF))/T
def ring(f0,z):
    """바람을 받은 줄기의 흔들림(고유 진동수 f0, 감쇠 z). 폭이 -1~1이 되게 맞춘 한 바퀴 표"""
    w0=2*np.pi*f0;x=np.fft.irfft(_WF/(1-(_om/w0)**2+2j*z*_om/w0),TB);x-=(x.max()+x.min())/2*.82;return x/((x.max()-x.min())/2)
def tab(x,t):
    u=(np.asarray(t,np.float64)/T%1.)*TB;i=u.astype(np.int64)%TB;f=u-np.floor(u);return x[i]*(1-f)+x[(i+1)%TB]*f
WAVE=2.0/3300                                             # 바람결이 화면 폭(3300u)을 지나는 데 2초
BLOW=(WIND-WIND.min())/(WIND.max()-WIND.min())
rng=np.random.default_rng(7)
class Culm:
    def __init__(s,n,v):
        if LAYOUT:                                       # 줄기를 정한 자리로 옮긴다(필요하면 좌우를 뒤집어서)
            f,s.haze,flip,*z=LAYOUT[n];v=dict(v)
            if z:                                        # 밑동을 붙여 둔 채 키운다(휴대폰: 메뉴 단추 뒤에 흰 마디가 걸리지 않게)
                z=z[0];h0=len(v['L']);h1=round(h0*z);r=(np.arange(h1)+.5)/z-.5;v['rgba']=cv2.resize(v['rgba'],(round(v['rgba'].shape[1]*z),h1),interpolation=cv2.INTER_CUBIC)
                v['L'],v['R']=(np.interp(r,np.arange(h0),v[k])*z for k in 'LR');v['x0']=v['x0']*z;v['y0']=v['y0']+h0-h1
            yy=(np.arange(len(v['L']))+v['y0']+.5)/KS;xc=float(np.interp(900,yy,(v['L']+v['R'])/2/KS))*KS;to=(SC['x0']+f*SC['w'])*KS
            if flip:v['rgba']=v['rgba'][:,::-1];v['L'],v['R'],v['x0']=2*xc-v['R'],2*xc-v['L'],2*xc-(v['x0']+v['rgba'].shape[1])
            v['L'],v['R'],v['x0']=v['L']+to-xc,v['R']+to-xc,v['x0']+to-xc
        s.n=n;lv=v['level'];s.level=lv;s.root=v['root'];y=(np.arange(len(v['L']))+v['y0']+.5)/KS;s.ys=y;s.xcs=(v['L']+v['R'])/2/KS;s.w=w=float(np.median(v['R']-v['L']))/KS;s.top,s.bot=float(y[0]),float(y[-1])
        near=np.clip((w-18)/120,0,1);s.A=(16+.19*w)*SC['amp'];s.p=1.32
        s.A2=(25+.10*w)*1.4*SC['amp'];s.p2=1.28;j=rng.uniform(-1,1,4);s.f=PHI(float(np.interp(300,y,s.xcs)))+.40*j[0];s.c=np.array([.66+.08*j[1],.30+.09*j[2]+.07*(1-near),.05+.03*(1-near)]);s.q=.7+.5*j[3];s.lag=.42
        s.dl=(float(np.interp(300,y,s.xcs))-520)*WAVE+.16*j[0];f0=(.205+.17*(1-near))*(1+.07*j[1]);s.r1=ring(f0,.15+.03*j[2]);s.r2=ring(f0*2.7,.11)
        a=v['rgba'];a=np.dstack([crisp(pre(a[...,:3]),v.get('sg',9)) if GUST else pre(a[...,:3]),a[...,3]]).astype(np.float32);al=a[...,3:]/255;pm=np.dstack([a[...,2::-1]*al,a[...,3:]])
        k2=2*KO
        xa=int(np.floor((v['x0']/KS-SC['x0'])*k2))-6;xb=int(np.ceil(((v['x0']+a.shape[1])/KS-SC['x0'])*k2))+6
        ya=max(int(np.floor((v['y0']/KS-SC['y0'])*k2)),0);ya-=ya%2;yb=min(int(np.ceil(((v['y0']+a.shape[0])/KS-SC['y0'])*k2)),2*H);yb+=yb%2
        s.on=yb>ya and xb>-MX*2 and xa<2*(W+MX)
        if not s.on:return
        im=fetch(pm,xa,ya,xb-xa,yb-ya,v['x0'],v['y0']);im=cv2.GaussianBlur(im,(0,0),sigmaX=.6,sigmaY=.5);im=(im[0::2]+im[1::2])/2
        im[...,3]=np.clip(im[...,3],0,255);im[...,:3]=np.clip(im[...,:3],0,None);im[...,:3]=np.minimum(im[...,:3],im[...,3:])
        s.y0=ya//2;s.x0=xa;s.img=np.ascontiguousarray((im+.5).clip(0,255).astype(np.uint8));s.h,s.wpx=s.img.shape[:2]
        s.yu=(np.arange(s.h)+s.y0+.5)/KO+SC['y0'];s.xcu=s.xc(s.yu)
    def sway(s,t,yu):                                     # 기준 배율의 px
        b=np.clip((s.root-yu)/s.root,0,None)
        if GUST:return s.A2*(b**s.p2*tab(s.r1,t-s.dl-.22*b)+.13*b**1.3*(1-1.3*b)*2.2*tab(s.r2,t-s.dl))
        th=TH(t-s.lag*b)
        return s.A*b**s.p*(s.c[0]*np.sin(K1*th-s.f)+s.c[1]*np.sin(K2*th-1.3*s.f+s.q)+s.c[2]*np.sin(K3*th-2.1*s.f+2*s.q)+.06)
    def xc(s,yu):return np.interp(yu,s.ys,s.xcs)
SP=pickle.load(open('sprites.pkl','rb'));ORDER=sorted(LAYOUT,key=lambda n:-LAYOUT[n][1]) if LAYOUT else sorted(SP,key=lambda n:(-SP[n]['level'],float(np.median(SP[n]['R']-SP[n]['L']))))      # 먼 줄기부터 그린다
CU=[Culm(n,SP[n]) for n in ORDER];del SP
# ---------- 배경
_bg=cv2.imread('back.png')
if LAYOUT:SATC,SATY=SATC*.45,SATY*.25                       # 안개 속 뒤 숲은 마른 잎의 누런빛을 빼고 세이지 한 색으로
BGP=np.ascontiguousarray(cv2.cvtColor(cv2.GaussianBlur(fetch(pre(_bg),-2*MX,-2*MY,2*(W+2*MX),2*(H+2*MY),OX),(0,0),.6),cv2.COLOR_BGR2RGB));SH,SW=BGP.shape[:2]
if LAYOUT:                                               # 뒤 숲의 넓은 밝고 어두움은 고르게 하고 나무의 결만 남긴다(빛의 흐름은 안개가 맡아 가로로 끊긴 띠가 생기지 않는다)
    _l=cv2.resize(BGP,(SW//16,SH//16),interpolation=cv2.INTER_AREA).astype(np.float32);_l=cv2.GaussianBlur(_l,(0,0),80*KO/8,borderType=cv2.BORDER_REFLECT)
    _d=cv2.resize(.9*(_l.mean((0,1))-_l),(SW,SH),interpolation=cv2.INTER_LINEAR).astype(np.int16);BGP=np.ascontiguousarray(cv2.add(BGP.astype(np.int16),_d).clip(0,255).astype(np.uint8));del _l,_d
    # 가운데 뒤 숲은 나무의 세로 결만 비치게 위아래로 풀어 준다(먼 숲의 가로선이 띠처럼 보이지 않게)
    _l=cv2.resize(BGP,(SW//4,SH//4),interpolation=cv2.INTER_AREA);_l=cv2.GaussianBlur(_l,(0,0),sigmaX=1.2*KO,sigmaY=48*KO,borderType=cv2.BORDER_REFLECT)
    _u=np.abs((np.arange(SW)/2-MX)/W-.5);_w=((1-smooth(.20,.42,_u)*.8)*256).astype(np.uint16)[None,:,None]
    for _y in range(0,SH,256):                             # 띠로 나눠 섞는다
        _e=min(_y+256,SH);_m=cv2.remap(_l,*np.meshgrid(((np.arange(SW)+.5)/4-.5).astype(np.float32),((np.arange(_y,_e)+.5)/4-.5).astype(np.float32)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        BGP[_y:_e]=((_m.astype(np.uint16)*_w+BGP[_y:_e].astype(np.uint16)*(256-_w)+128)>>8).astype(np.uint8)
    del _l,_m
def leafmask():
    m0=1000/_bg.shape[1];s=cv2.resize(_bg,None,fx=m0,fy=m0,interpolation=cv2.INTER_AREA).astype(np.float32);b,g,r=cv2.split(s)
    m=np.clip((r-b-18)/45,0,1)*np.clip((g-45)/50,0,1);m=cv2.GaussianBlur(m,(0,0),3.5)
    return cv2.remap(m,((XX*KS-OX)*m0-.5).astype(np.float32),((YY*KS)*m0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
LEAF=leafmask();del _bg
FOL=LEAF*(1-.75*smooth(700,1500,YY))
PIN=lambda c:.38 if not GUST or c.n in ('C5','C6','C7','B16') else .07        # 첫 화면은 뒤 숲이 앞 줄기에 끌려가지 않아 앞뒤 거리가 느껴진다
WPIN=[(c,(PIN(c)*np.exp(-.5*((XX-c.xc(YY))/42)**2)).astype(np.float32)) for c in CU]
WSUM=sum(w for _,w in WPIN);RFAR=ring(.30,.2);FARB=np.clip((2550-YY)/2550,0,None)
def bump(x,y,sx,sy):return np.exp(-.5*(((XX-x)/sx)**2+((YY-y)/sy)**2)).astype(np.float32)
# 앞에 걸친 잎가지: 저마다 조금씩 더 까딱인다
HANG=[(bump(3290,90,150,110),8,3.5,1.1),(bump(3560,170,150,130),8,3.5,2.6),(bump(3420,330,130,90),6,2.5,.2),(bump(2370,150,80,110),5,2.5,3.4),(bump(1275,80,60,70),4,2,4.4),(bump(640,520,130,110),5,2.4,5.2),(bump(2690,170,110,90),4.5,2,.9),(bump(2110,140,90,120),5,2.4,2.0),(bump(1120,180,150,140),5,2.4,3.9),(bump(1930,260,60,60),4,2,1.7),(bump(3650,60,110,110),7,3,4.9)]
def field(t):                                            # 기준 배율의 px
    th=TH(t);ph=PHI(XX);lag=TH(1)*.4*FARB;G=SC['amp']
    s=.66*np.sin(K1*(th-lag)-ph)+.3*np.sin(K2*(th-lag)-1.3*ph+.8)+.05
    far=19*G*FARB**1.2*s
    if GUST:far=24*G*FARB**1.2*tab(RFAR,t-(XX-520)*WAVE-.5*FARB)
    num=.62*far
    for c,w in WPIN:num=num+w*c.sway(t,YY)
    dx=num/(.62+WSUM);dy=np.zeros_like(dx)
    if GUST:
        e=.35+1.25*tab(BLOW,t-(XX-520)*WAVE-.15);f=FOL*e;px=XX*KR;py=YY*KR
        for b,ax,ay,p in HANG:dx=dx+G*b*e*ax*1.5*(.75*np.sin(7*th+p)+.4*np.sin(11*th+1.7*p));dy=dy+G*b*e*ay*1.7*(.8*np.sin(7*th+p+1.1)+.4*np.sin(12*th+p))
        dx=dx+f*(2.1*np.sin(13*th-px/95+py/120)+1.5*np.sin(19*th+px/52+py/66+1.3)+.8*np.sin(25*th-px/38+py/47+.4))
        dy=dy+f*(2.6*np.sin(11*th-px/110-py/95+.6)+1.9*np.sin(17*th+px/56-py/70+2.1)+.9*np.sin(23*th-px/40-py/52+3.))
        return dx.astype(np.float32),dy.astype(np.float32)
    for b,ax,ay,p in HANG:
        dx=dx+G*b*ax*(.75*np.sin(K2*th+p)+.35*np.sin(K3*th+1.7*p));dy=dy+G*b*ay*(.8*np.sin(K2*th+p+1.1)+.3*np.sin(K3*th+p))
    f=FOL;px=XX*KR;py=YY*KR                               # 잎의 잔떨림
    dx=dx+f*(1.5*np.sin(5*th-px/95+py/120)+1.1*np.sin(7*th+px/52+py/66+1.3)+.6*np.sin(9*th-px/38+py/47+.4))
    dy=dy+f*(1.9*np.sin(4*th-px/110-py/95+.6)+1.4*np.sin(6*th+px/56-py/70+2.1)+.7*np.sin(8*th-px/40-py/52+3.))
    return dx.astype(np.float32),dy.astype(np.float32)
def light(t):
    th=TH(t);px=XX*KR;py=YY*KR
    n=.5*np.sin(2*th-px/210+py/330)+.3*np.sin(3*th-px/120-py/170+1.)+.2*np.sin(5*th-px/80+py/95+2.)
    return ((1+.07*n*(.35+.65*LEAF))).astype(np.float32)
LEAFY={'C5':(260,640),'C6':(240,600),'C7':(260,660),'B16':(160,460)}   # 앞에 잎이 걸친 줄기: 위쪽은 잎과 같이 움직인다
def shift(c,t,dx):
    sf=c.sway(t,c.yu);a,b=c.top,c.bot;z=LEAFY.get(c.n)
    if not LAYOUT and (a>20 or z or b<1780):                               # 화면 안에서 시작하거나 끝나는 줄기는 그 끝을 뒤 숲의 움직임에 이어 붙인다
        fx=((c.xcu-SC['x0'])*KO/ST).astype(np.float32).reshape(-1,1);fy=((c.yu-SC['y0'])*KO/ST).astype(np.float32).reshape(-1,1)
        g=cv2.remap(dx,fx,fy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel()
        if a>20:w=smooth(a+30,a+330,c.yu);sf=g*(1-w)+sf*w
        if z:w=.15+.85*smooth(z[0],z[1],c.yu);sf=g*(1-w)+sf*w
        if b<1780:w=smooth(b-260,b-60,c.yu);sf=sf*(1-w)+g*w
    return sf
# ---------- 안개
C1=lambda a:np.ascontiguousarray(a.astype(np.float32));FP=lambda a:P(a,F32)
G2=lambda x,y,sx,sy:np.exp(-.5*(((UU-x)/sx)**2+((VV-y)/sy)**2))
side=smooth(.18,.50,np.abs(UU));v_=np.clip(VV,0,1)
def ramp(ys,cs):return np.stack([np.interp(v_,ys,[c[i] for c in cs]) for i in range(3)],-1)
# 걷힌 숲: 위에서 드는 빛과 먼 숲의 옅은 공기만 남긴다(첫 화면의 안개는 아래 LAYOUT에서 따로 그린다)
B0=.10+.16*G2(0,-.05,.26,.16)+.05*G2(0,.45,.2,.4)
MC=ramp([0,.10,.30,.60,1.],[(202,220,200),(186,206,185),(130,156,136),(104,130,111),(86,110,93)])*(1-.08*side[...,None])
MC=C1(MC)
VIG=C1(1-.13*smooth(.62,1.18,np.hypot((XX-SC['x0']-SC['w']/2)/(SC['w']/2),(VV-.5)*1.6)))
# 흐르는 결: 큰 구름무늬 두 장을 천천히 옆으로 밀면서, 한 바퀴 도는 동안 서로 바꿔 끊김 없이 잇는다
def cloud(seed,lx,ly):
    r=np.random.default_rng(seed);h,w=230,760;o=np.zeros((h,w),np.float32)
    for k,a in ((1,1.),(2,.55),(4,.28)):
        n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),sigmaX=lx/8/k/2.6,sigmaY=ly/8/k/2.6);o+=a*(n-n.mean())/n.std()
    return np.tanh(o/o.std()*.8)
CL=[(cloud(11,1100,400),29.),(cloud(23,760,220),46.)]
def drift(i,t):
    c,vel=CL[i];w=(1+np.cos(np.pi*t/T))/2
    def at(s):return cv2.remap(c,((XX+1000-s)/8).astype(np.float32),((YY+60)/8).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return (w*at(vel*t)+(1-w)*at(vel*(t-T)))/np.sqrt(w*w+(1-w)**2)
# 줄기마다의 거리: 굵고 가까울수록 또렷하고, 가늘고 멀수록 안개에 잠긴다
HSC=dict(T1=.12,T2=.13,T3=.22,T4=.13,B26=.30,B12=.33,B6=.40,B3=.38,B14=.47,B18=.40,B16=.48,B22=.54,B21=.53,B19=.56,A1=.20,A5=.36,A3=.52,A4=.52,A7=.62,A2=.62,C5=.46,C6=.46,C7=.43,B2=.50,B10=.62,B17=.60,B11=.62,B1=.64,B4=.62,B5=.68)
for c in CU:
    c.hs=HSC[c.n]*.16
    if c.on:
        a,b=c.top,c.bot;w=np.zeros(c.h)
        if a>20:w=1-smooth(a+30,a+380,c.yu)
        if b<1780:w=np.maximum(w,smooth(b-260,b-60,c.yu))
        c.wr=C1(w)
# ---------- 첫 화면의 안개: 줄기마다의 거리만큼 겹겹이 끼고, 아래로 갈수록 짙어진다. 빛은 가운데 위에서 번진다
if LAYOUT:
    RU=(XX-SC['x0'])/SC['w']-.5;TALL=H>W;BAN=sys.argv[1].startswith('banner')                  # 가운데가 0, 양 끝이 ±.5
    def fbm(seed,lx,ly,warp=.45,oct=((1,1.),(2,.5),(4,.22),(8,.09))):                         # 연기처럼 풀린 구름무늬. 8u 격자
        r=np.random.default_rng(seed);h,w=250,820
        def nz(a,b):n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),sigmaX=max(a/8/2.6,.8),sigmaY=max(b/8/2.6,.8),borderType=cv2.BORDER_REFLECT);return (n-n.mean())/n.std()
        o=sum(a*nz(lx/k,ly/k) for k,a in oct);gy_,gx_=np.mgrid[0:h,0:w].astype(np.float32)
        o=cv2.remap(o,gx_+nz(lx*.8,ly*.8)*lx/8*warp*.5,gy_+nz(lx*.8,ly*.8)*ly/8*warp*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);return np.tanh((o-o.mean())/o.std()*.75).astype(np.float32)
    _z=.62 if TALL else .7 if BAN else 1.;FN=[(fbm(5,900*_z,400*_z,.45,((1,1.),(2,.34),(4,.10))),68*_z),(fbm(17,680*_z,290*_z),48*_z),(fbm(29,540*_z,240*_z),30*_z),(fbm(41,480*_z,330*_z),40*_z)]      # 앞·중간·먼 안개(가까울수록 빨리 흐른다), 빛의 얼룩
    _go=np.cumsum(1+.9*(BLOW-BLOW.mean()));_go=np.r_[0,_go]/TB*T                                                                # 바람이 불면 안개도 같이 밀린다
    def flow(i,t):
        c,vel=FN[i];t=t%T;g=float(np.interp(t/T*TB,np.arange(TB+1),_go));G=float(_go[-1]);w=(1+np.cos(np.pi*t/T))/2
        def at(d):return cv2.remap(c,((XX-SC['x0']+1000-vel*d)/8).astype(np.float32),((YY+60)/8).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        return (w*at(g)+(1-w)*at(g-G))/np.sqrt(w*w+(1-w)**2)
    _v=np.linspace(-.05,1.05,441);sm1=lambda xs,ys:np.interp(VV,_v,cv2.GaussianBlur(np.interp(_v,xs,ys).astype(np.float32).reshape(-1,1),(1,0),sigmaX=.1,sigmaY=34,borderType=cv2.BORDER_REPLICATE).ravel())      # 꺾이는 자리 없이 이어지는 명암
    r3=lambda xs,cs:np.stack([sm1(xs,[c[i] for c in cs]) for i in range(3)],-1)
    # 안개의 빛: 가운데 위(높이 1/5쯤)가 가장 밝고 글자 자리로 내려오면서 차분한 세이지로 가라앉는다
    if TALL:_R=([-.02,.06,.13,.20,.27,.34,.42,.50,.60,.70,.80,.90,1.02],[188,194,202,208,203,191,178,168,159,152,143,132,119])
    elif BAN:_R=([-.02,.10,.20,.30,.40,.50,.60,.70,.80,.90,1.02],[180,175,166,154,142,130,119,109,100,92,84])      # 하위 페이지: 위에서 빛이 들고 제목 자리부터 깊어진다
    else:_R=([-.02,.06,.13,.20,.27,.34,.42,.50,.60,.70,.80,.90,1.02],[196,202,207,208,202,191,178,167,156,147,138,128,116])
    _r=sm1(*_R);_g=_r+sm1([0,.2,.4,.55,1.],[17,15,18,21,22]);_b=_r+sm1([0,.2,.4,.55,1.],[5,2,4,7,7])
    _s=1-(.12+.05*np.exp(-.5*((VV-.2)/.16)**2))*(1-np.exp(-.5*(RU/(.34 if TALL else .25))**2))/(1-np.exp(-.5*(.5/(.34 if TALL else .25))**2))                      # 가장자리는 조금 어둡게
    _c=(.12,0,.24,.36,[20,18,18]) if BAN else (0,.205,.24 if TALL else .13,.085,[11,10,10]);MC=np.stack([_r,_g,_b],-1)*_s[...,None]+(np.exp(-.5*(((RU-_c[0])/_c[2])**2+((VV-_c[1])/_c[3])**2)))[...,None]*np.float32(_c[4])
    MC=C1(MC)
    DV=sm1([0,.12,.30,.55,.78,1.],[1.05,.92,1.,1.35,1.7,1.9]).astype(np.float32)
    GND=(sm1([0,.34,.46,.56,.66,.82,1.],[.03,.0,.14,.50,.78,1.0,1.25]) if TALL else sm1([0,.34,.50,.66,.82,1.],[.03,.0,.10,.30,.62,1.05])).astype(np.float32)            # 땅에서 피어오르는 안개: 줄기 아래쪽이 녹아 든다
    if BAN:DV=np.ones_like(VV,np.float32);GND=(.34*smooth(.45,1.05,VV)).astype(np.float32)
    TB_=np.interp(np.abs(RU),[0,.17,.34,.5],[3.3,3.0,2.6,2.3] if BAN else [3.3,3.0,2.0,1.6]).astype(np.float32)                                              # 뒤 숲: 가운데는 거의 잠기고 양옆은 비친다
    for c in CU:c.tau=float(-np.log(1-min(c.haze,.97)));c.far=0 if c.haze<.45 else 1 if c.haze<.8 else 2;c.wr=C1(np.zeros(c.h)) if c.on else None
    def fogs(t):
        n=[flow(i,t) for i in range(4)];br=1+.10*np.sin(2*np.pi*t/T-1.2)                                                        # 숨 쉬듯 짙어졌다 옅어진다
        wisp=np.clip(n[0]-.08,0,1)**1.25*(.10+.30*smooth(.22,.62,VV))*(1-.25*smooth(.8,1.,VV))                                   # 맨 앞을 스쳐 가는 안개 무리: 줄기와 뒤 숲을 함께 덮는다
        return n,br,wisp
FOG=float(os.environ.get('FOG',1.));AIR=.35
def frame(t):                                              # 16비트 RGB 한 장
    out=np.empty((H,W,3),np.uint16);dx,dy=field(t)
    if LAYOUT:
        n,br,wisp=fogs(t);MCt=C1(MC*(1+.042*n[3]*(1-.45*smooth(.4,.8,VV)))[...,None]);one=C1(np.ones_like(XX));hb=np.clip(1-np.exp(-TB_*(.85+.15*DV)*br*FOG*(1+.16*n[2])),0,.985)
        LM.bg16(P(BGP,U8),SW,SH,P(out,U16),W,H,FP(C1(dx*Q)),FP(C1(dy*Q)),FP(one),FP(C1(hb)),FP(MCt),GW,ST,F32(MX),F32(MY))
        for c in CU:
            if c.on:k=C1(1-np.exp(-(c.tau*DV+GND)*br*np.clip(1+(.36,.34,.26)[c.far]*n[c.far],.2,None)*FOG));LM.sprite16(P(c.img,U8),c.wpx,c.h,c.y0,F32(c.x0),FP(C1(shift(c,t,dx)*Q)),P(out,U16),W,H,FP(k),FP(k),FP(MCt),GW,ST,F32(1.),FP(c.wr))
        hf=np.clip(.03+.10*smooth(.55,1.,VV)+wisp*br,0,.45)*FOG;MCf=C1(MCt*(1+.05*(1-smooth(.4,.75,VV)))[...,None]+np.float32([5,5,5]))      # 앞 안개는 빛을 받아 조금 더 밝다
        LM.finish16(P(out,U16),W,H,FP(C1(hf)),FP(MCf),FP(VIG),GW,ST);return out
    n0,n1=drift(0,t),drift(1,t)
    hb=np.clip((B0+.10*AIR*n0*(.45+.55*B0))*FOG,0,.93);hs=np.clip((.82+.30*np.exp(-.5*((VV-.46)/.30)**2)+.24*AIR*n0)*FOG,0,1.7)
    lg=1+.6*(light(t)-1)
    LM.bg16(P(BGP,U8),SW,SH,P(out,U16),W,H,FP(C1(dx*Q)),FP(C1(dy*Q)),FP(C1(lg)),FP(C1(hb)),FP(MC),GW,ST,F32(MX),F32(MY))
    HS,HB=C1(hs),C1(hb)
    for c in CU:
        if c.on:LM.sprite16(P(c.img,U8),c.wpx,c.h,c.y0,F32(c.x0),FP(C1(shift(c,t,dx)*Q)),P(out,U16),W,H,FP(HS),FP(HB),FP(MC),GW,ST,F32(c.hs),FP(c.wr))
    hf=np.clip(.05*(1+n1)*np.exp(-.5*((VV-.80)/.20)**2)*(1-.4*side)+.03*(1+n0)*(1-smooth(.4,.85,VV)),0,.24)*FOG*.12              # 맨 앞을 스치는 아주 옅은 공기
    LM.finish16(P(out,U16),W,H,FP(C1(hf)),FP(MC),FP(VIG),GW,ST)
    return out
if __name__=='__main__':
    m=sys.argv[2];a=sys.argv[3:]
    if m=='look':
        for i,t in enumerate(a):cv2.imwrite(f'look_{sys.argv[1]}{i}.png',(frame(float(t))/257.+.5).astype(np.uint8)[:,:,::-1])
    if m=='check':
        ts=np.arange(N)/FPS
        for c in CU:
            if c.on:
                s=np.array([c.sway(t,np.array([SC['y0']]))[0] for t in ts])*Q;e=np.array([c.sway(t,np.array([SC['y0']+H/KO]))[0] for t in ts])*Q
                print(f'{c.n:4s} 폭{c.w*KO:4.0f} 위 {s.min():6.1f} {s.max():6.1f}px  아래 {e.min():6.1f} {e.max():6.1f}  최고 {np.abs(np.diff(np.r_[s,s[0]])).max():.2f}px/장')
    if m=='film':
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+a[1:]+[a[0]],stdin=subprocess.PIPE)
        i0,i1=(int(x) for x in os.environ.get('RANGE',f'0:{N}').split(':'));t0=time.time()
        for i in range(i0,i1):p.stdin.write(memoryview(np.ascontiguousarray(frame(i/FPS))))
        p.stdin.close();r=p.wait();print(sys.argv[1],i1-i0,'장',round(time.time()-t0),'s');sys.exit(r)
