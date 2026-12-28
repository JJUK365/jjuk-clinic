"""대나무 능선 한 겹: 원하는 능선 아래에 있는 나무 덩이만 통째로 골라, 잎 하나하나의 윤곽을 살려 오려 낸다"""
import cv2,numpy as np
def ss(a,b,x):
    z=np.clip((x-a)/(b-a),0,1);return z*z*(3-2*z)
HILL=cv2.imread('hill.png');_z=np.load('crowns.npz');SEG,CX,CY,BR,CNT=(_z[k] for k in ('L','cx','cy','br','cnt'));SH,SW=HILL.shape[:2]
def curve(P,n=1600):
    x,y=np.array(P,float).T;xs=np.linspace(-.2,1.2,n);c=np.interp(xs,x,y);k=np.exp(-.5*(np.arange(-60,61)/20)**2);k/=k.sum();return xs,np.convolve(np.pad(c,60,mode='edge'),k,'valid')
_y4=cv2.GaussianBlur(cv2.cvtColor(cv2.resize(HILL,(SEG.shape[1],SEG.shape[0]),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2)
REF=cv2.GaussianBlur(np.percentile(_y4,72,axis=1).astype(np.float32)[:,None],(1,0),sigmaX=.1,sigmaY=60,borderType=cv2.BORDER_REPLICATE)     # 높이마다 햇빛 받은 잎의 밝기
_ADJ=np.zeros((len(CX),)*2,bool)
for _a,_b in ((SEG[:,1:],SEG[:,:-1]),(SEG[1:],SEG[:-1])):_ADJ[_a.ravel(),_b.ravel()]=1
_ADJ|=_ADJ.T;np.fill_diagonal(_ADJ,False);_ADJ[0]=False;_ADJ[:,0]=False
ABS=np.bincount(SEG.ravel(),(_y4/REF).ravel(),len(CX))/np.maximum(CNT,1)      # 같은 높이의 햇빛 받은 잎에 견준 밝기
DF=np.bincount(SEG.ravel(),((_y4<.55*REF)|(_y4<33)).ravel().astype(float),len(CX))/np.maximum(CNT,1)      # 덩이에서 그늘이 차지하는 몫
def reach(seed,allow):
    r=seed&allow
    while True:
        n=r|(_ADJ[r].any(0)&allow)
        if (n==r).all():return r
        r=n
def choose(on,cy,R,band,cut,dark=.84,abs_=.62):
    """on: 능선 아래의 덩이. 능선에 걸친 어두운 틈과 떠 있는 나무는 빼고, 숲 안의 구멍은 메운다"""
    on=on.copy();on[0]=False;on&=~cut
    for _ in range(12):
        d=on&(_ADJ[~on].any(0)|cut)&((BR<dark)|(ABS<abs_)|(DF>.42))&(cy<R+band)
        if not d.any():break
        on&=~d
    left=on.copy();best=None
    while left.any():
        k=np.zeros(len(CX),bool);k[np.argmax(left*CNT)]=True;r=reach(k,on);left&=~r
        if best is None or CNT[r].sum()>CNT[best].sum():best=r
    sky=reach(cut|(cy<R-band*.2),~best);r=~best&~sky;r[0]=False;return best|r
_TOP=np.zeros(len(CX),bool);_TOP[np.unique(SEG[:6])]=True
def pick(P,s,ox,oy,flip,W,H,band=.09,m=0):
    """s: 화면 화소/사진 화소. ox,oy: 사진 왼쪽 위가 놓이는 자리(화면 화소). P: 능선(화면 비율)"""
    xs,ys=curve(P);cx=(SW-CX if flip else CX)*s+ox;cy=CY*s+oy;R=np.interp(cx/W,xs,ys)*H;cut=_TOP.copy()
    for e,x in ((SEG[:,0],SW*s if flip else 0),(SEG[:,-1],0 if flip else SW*s)):       # 화면 안에서 사진이 끝나는 쪽은 잘린 나무를 빼 우듬지 모양으로 끝나게
        if m+4<ox+x<W-m-4:cut[np.unique(e)]=True
    return choose(cy>R,cy,R,band*H,cut)
def slope(P,s,ox,y0,flip,W,H,q=1,fade=(50,210)):
    """비탈을 따라 이어지는 능선: 사진의 y0 줄이 능선이 되도록 세로로만 밀어 놓는다(나무는 똑바로 선 채). 햇빛 받은 윗부분만 쓰게 된다"""
    im,a,e=matte(choose(CY>y0,CY,np.full(len(CX),float(y0)),520.,_TOP),q,fade)
    if flip:im=im[:,::-1];a=a[:,::-1];e=e[:,::-1]
    S=s*q;j=1/S;im,a,e=(np.ascontiguousarray(z) for z in (im,a,e))
    if S<.8:g=(j*j-1)**.5*.40;im=cv2.GaussianBlur(im,(0,0),g);a=cv2.GaussianBlur(a,(0,0),g)
    xs,ys=curve(P);x=np.arange(W,dtype=np.float32);R=(np.interp((x+.5)/W,xs,ys)*H).astype(np.float32);mx=np.repeat(((x+.5-ox)/S-.5)[None],H,0).astype(np.float32);my=((np.arange(H,dtype=np.float32)[:,None]+.5-R[None])/S+y0/q-.5).astype(np.float32)
    o=cv2.remap(im,mx,my,cv2.INTER_CUBIC if S>.5 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);r=lambda z:cv2.remap(z,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);a=np.where(my<0,0,r(a));return o,np.clip(a,0,1),r(e)
def matte(on,q=1,fade=(26,96)):
    """고른 덩이의 바깥 둘레를 잎 밝기로 다듬는다. q: 사진을 줄인 배수"""
    m=on[SEG].astype(np.uint8);n,c,st,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,n):
        if st[i,4]<4200:m[c==i]=0
    sd=(cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5))*4
    w,h=SW//q,SH//q;im=cv2.resize(HILL,(w,h),interpolation=cv2.INTER_AREA) if q>1 else HILL.copy();sd=cv2.resize(cv2.GaussianBlur(sd,(0,0),1.5),(w,h),interpolation=cv2.INTER_CUBIC)
    y=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.3/q**.5);r=max(3,int(31/q))|1;k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r));yb=cv2.GaussianBlur(y,(0,0),3/q)
    ref=cv2.resize(REF,(1,h),interpolation=cv2.INTER_LINEAR);hi=np.maximum(cv2.GaussianBlur(cv2.dilate(yb,k),(0,0),26/q),ref*.98);lo=np.minimum(cv2.GaussianBlur(cv2.erode(yb,k),(0,0),26/q),ref*.62);t=ss(.30,.68,(y-lo)/(hi-lo+5))
    a=np.maximum(ss(*fade,sd),t*ss(-30,-6,sd)).astype(np.float32)
    n,c,st,_=cv2.connectedComponentsWithStats((a>.30).astype(np.uint8));big=np.zeros(n,np.uint8);big[1:]=st[1:,4]>26000/q/q;a*=cv2.GaussianBlur(cv2.dilate(big[c],np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.8)      # 떠 있는 잎 조각은 버린다
    e=(sd<110)&(sd>-40);w_=(a*a*np.clip((y-lo)/(hi-lo+5),0,1)+1e-3)[...,None]*1.;S=9./q+1;cd=cv2.GaussianBlur(im*w_,(0,0),S)/cv2.GaussianBlur(w_,(0,0),S)[...,None]
    im[e]=(im*a[...,None]+cd*(1-a[...,None])).clip(0,255).astype(np.uint8)[e]                       # 가장자리에 묻은 검은 그늘빛을 잎 빛깔로
    return im,a,(np.exp(-np.maximum(sd,0)/150)*(1-t)*(sd<700)).astype(np.float32)          # 마지막 값: 가장자리 가까운 어두운 틈(안개를 조금 더 깐다)
def lay(P,s,ox,oy,flip,W,H,q=1,fade=(26,96),**k):
    im,a,e=matte(pick(P,s,ox,oy,flip,W,H,**k),q,fade)
    if flip:im=im[:,::-1];a=a[:,::-1];e=e[:,::-1]
    S=s*q;M=np.float32([[S,0,ox+.5*S-.5],[0,S,oy+.5*S-.5]]);j=1/S
    if S<.8:g=(j*j-1)**.5*.40;im=cv2.GaussianBlur(im,(0,0),g);a=cv2.GaussianBlur(np.ascontiguousarray(a),(0,0),g)
    f=cv2.INTER_CUBIC if S>.5 else cv2.INTER_LINEAR
    o=cv2.warpAffine(np.ascontiguousarray(im),M,(W,H),flags=f,borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(np.ascontiguousarray(a),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0);e=cv2.warpAffine(np.ascontiguousarray(e),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0);return o,np.clip(a,0,1),e
