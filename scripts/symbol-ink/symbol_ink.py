"""대나무 이야기에 쓰는 심볼 그림과 한지 결을 만든다.
쓰는 법: python3 symbol_ink.py <저장 폴더>      (필요한 것: numpy, opencv-python, Pillow)
  stem-ink.webp : 확정 심볼(assets/brand/jjuk-stem-brush.svg)의 세 마디를 묵죽처럼 한 획씩 붓으로 친 그림. 바탕은 투명
  hanji.webp    : 이음매 없이 이어 붙는 한지 결(512x512 화면 화소, 2배)
붓털 한 올마다 먹의 양을 다르게 두고, 마르면서 갈라지는 비백, 가장자리와 끝에 고이는 먹, 물기가 번지는 큰 농담을 계산한다."""
import sys,os,numpy as np,cv2
from PIL import Image
PAPER,DEEP='#f5f4f0','#143a30'                      # 종이색과 짙은 초록(assets/calm.css의 --paper, --brand)
INK=np.float32([1.66,1.45,2.42])                    # 먹이 짙어질수록 빛을 덜 돌려주는 정도(파랑, 초록, 빨강). 가장 짙은 곳이 DEEP에 닿는다
SEG=((237.8/285.8,1.,.62),(144.7/285.8,226.7/285.8,.80),(0.,135.6/285.8,1.))        # 심볼에서 잰 마디의 위·아래 끝(전체 높이 1)과 먹의 양. 아래, 가운데, 위 차례
G=lambda x,s,sy=None:cv2.GaussianBlur(x,(0,0),sigmaX=max(s,.3),sigmaY=max(sy if sy is not None else s,.3))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hexc=lambda h:np.float32([int(h[i:i+2],16) for i in (5,3,1)])/255
def noise(H,W,s,sy=None,seed=0):
    g=G(np.random.default_rng(seed).standard_normal((H,W)).astype(np.float32),s,sy);return (g-g.mean())/g.std()
def fibre(H,W,seed=1,n=5,l=16.):
    """종이 섬유: 여러 방향으로 짧게 흘린 결"""
    o=np.zeros((H,W),np.float32);r=np.random.default_rng(seed);K=int(l*2)|1
    for _ in range(n):
        a=np.radians(r.uniform(0,180));k=np.zeros((K,K),np.float32);dx,dy=np.cos(a)*l,np.sin(a)*l;cv2.line(k,(int(K/2-dx),int(K/2-dy)),(int(K/2+dx),int(K/2+dy)),1.,1,cv2.LINE_AA);k/=k.sum();q=cv2.filter2D(r.standard_normal((H,W)).astype(np.float32),-1,k,borderType=cv2.BORDER_REFLECT);o+=q/q.std()
    return o/n**.5
def stem(H,W,cx,top,h,w,d,seed,dry,streak,wet):
    """먹의 짙기 0~1. cx 가운데, top 위 끝, h 높이, w 너비(모두 화소), d 화면 배율, dry 마른 정도, streak 비백의 세기, wet 물기"""
    y,x=np.mgrid[0:H,0:W].astype(np.float32);out=np.zeros((H,W),np.float32);x0,x1=max(0,int(cx-w*1.6)),min(W,int(cx+w*1.6));X=x[:,x0:x1];Y=y[:,x0:x1];h1,w1=X.shape
    grain=.6*noise(h1,w1,.75*d,seed=seed+9)+.55*fibre(h1,w1,seed+10,5,7*d);end=lambda q,l:np.exp(-np.clip(q,0,None)/l)
    for i,(a,b,ink) in enumerate(SEG):
        ya,yb=top+a*h,top+b*h;t=(Y-ya)/(yb-ya);s=seed+i*37;dt,db=(Y-ya)/d,(yb-Y)/d                                                             # t: 마디 안에서 위 0, 아래 1
        wob=(noise(h1,1,60*d,seed=s)[:,:1]*.35+noise(h1,1,190*d,seed=s+1)[:,:1]*.55)*w*.022;hw=w/2*(.93+.13*end(dt,7.)+.19*end(db,8.5)+.03*np.cos(np.pi*2*t+.6));u=(X-cx-wob)/hw+.018*grain*.6
        r1=lambda k:cv2.resize(noise(1,260,.9,1.,s+k)*.42+noise(1,260,7,1.,s+k+1)*.75,(w1,1),interpolation=cv2.INTER_CUBIC);r2=G(noise(h1,w1,.7*d,seed=s+8),.3)*.22        # 붓을 대고 떼는 끝: 모서리는 둥글고 털 길이만큼만 들쭉날쭉하다
        c=np.clip((np.abs(u)-.52)/.48,0,1.3)**2.6;ta=dt-c*3.1+r1(2)*.62+r2+.5*u;tb=db-c*3.4+r1(13)*.70+r2-.6*u;edge=np.clip((1-np.abs(u))*hw/(.55*d)+.5,0,1)*np.clip(ta/.75+.5,0,1)*np.clip(tb/.75+.5,0,1)
        n1=noise(h1,w1,.42*d,38*d,s+4);n2=noise(h1,w1,1.25*d,95*d,s+5);n3=noise(h1,w1,3.6*d,150*d,s+6);up=1-t
        load=ink*1.55+.50*np.exp(-((u+.55)/.45)**2)-.30*u-.95*dry*(1-ink)*ss(.10,.85,up)-.28*dry*ss(.25,1.,up)+.55*(end(dt,10.)+end(db,9.))                                    # 왼쪽에 먹이 많고, 위로 그어 갈수록 마른다
        cov=1/(1+np.exp(-(load-.62+streak*(.50*n1+.34*n2+.24*n3)+.20*grain)/.13))
        pool=(.34*np.exp(-((1-np.abs(u))*hw/(1.5*d))**2)+.26*np.exp(-(np.clip(dt,0,None)/3.2)**2)+.34*np.exp(-(np.clip(db,0,None)/3.6)**2))*(1+.25*wet)                         # 가장자리와 끝에 고이는 먹
        cl=cv2.resize(noise(max(8,h1//int(9*d)),max(6,w1//int(5*d)),1.6,2.6,s+7),(w1,h1),interpolation=cv2.INTER_CUBIC)                                                         # 물기가 번져 생기는 큰 농담
        tone=.70+.10*ink-.20*u+.075*n2+.10*n3+pool+.05*n1-wet*(.30-.16*cl+.22*np.exp(-((u-.18)/.42)**2)*(1-end(dt,16.)-end(db,18.)))
        out[:,x0:x1]=np.maximum(out[:,x0:x1],edge*cov*np.clip(tone,.16,1.12))
    return np.clip(out,0,1.15)
def draw(h=400,w=25,d=3,seed=83,dry=.9,streak=.55,wet=.70,pad=6):
    """화면 크기 h x w(심볼의 비율)로 그려 투명 바탕 그림으로 돌려준다"""
    H,W=round(h*d)+2*round(pad*d),round(w*1.5*d)+2*round(pad*d);k=stem(H,W,W/2,round(pad*d),h*d,w*d,d,seed,dry,streak,wet)
    p=hexc(PAPER);C=p*np.exp(-k[...,None]*INK);a=np.clip(((p-C)/p).max(-1),0,1);q=a[...,None];c=np.where(q>1e-3,(C-(1-q)*p)/np.maximum(q,1e-3),hexc(DEEP))
    return Image.fromarray(np.dstack([np.clip(c[...,::-1]*255+.5,0,255).astype(np.uint8),np.clip(a*255+.5,0,255).astype(np.uint8)]),'RGBA')
def hanji(n=1024,d=2,seed=3,amp=.009):
    m=n//2;N=n+2*m;t=.55*fibre(N,N,seed,5,9*d)+.45*noise(N,N,.9*d,seed=seed+1);b=G(t,.55*d);s=-.55*cv2.Sobel(b,cv2.CV_32F,1,0,ksize=3)-.72*cv2.Sobel(b,cv2.CV_32F,0,1,ksize=3);x=.8*s/s.std()+.25*t        # 왼쪽 위에서 비스듬히 드는 빛
    w=ss(0,1,np.arange(m,dtype=np.float32)/m);k=np.sqrt(w**2+(1-w)**2);mix=lambda p,q:(p*(1-w)+q*w)/k                                                                              # 가장자리를 서로 섞어 이음매를 없앤다
    c=x[m:m+n,m:m+n].copy();c[:,n-m:]=mix(c[:,n-m:],x[m:m+n,:m]);y=x[:m,m:m+n].copy();y[:,n-m:]=mix(y[:,n-m:],x[:m,:m]);c[n-m:]=mix(c[n-m:].T,y.T).T
    return Image.fromarray(np.clip(hexc(PAPER)*(1+amp*c)[...,None]*255+.5,0,255).astype(np.uint8)[...,::-1])
if __name__=='__main__':
    R=sys.argv[1].rstrip('/')+'/'
    for name,im,q in (('stem-ink',draw(),90),('hanji',hanji(),82)):im.save(R+name+'.webp',quality=q,method=6);print(name,im.size,os.path.getsize(R+name+'.webp')//1024,'KB')
