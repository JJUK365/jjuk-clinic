"""잡티를 걷은 실제 사진에서 줄기 조각을 오려 내고(sprites.pkl), 그 뒤의 숲을 채운다(back.png).
조각의 화소는 사진 그대로다. 가장자리는 줄기마다 사진 속 초점만큼만 부드럽게 하고(가까운 줄기는 또렷, 먼 줄기는 은은), 다른 줄기에 가렸던 좁은 띠만 옆 결을 되비춰 메운다."""
import cv2,numpy as np,pickle,time,sys
from culms import C,KS,OX,ROWS as H
PADR=220;Z=np.load('edges.npz')
def E(n):y0,y1=Z[n+'_y'];return int(y0),int(y1),Z[n+'_L'].astype(np.float32),Z[n+'_R'].astype(np.float32)
def SG(n):
    s=Z[n+'_s'];v=np.nanmin(s) if np.isfinite(s).any() else 2.6;return float(np.clip(v*1.05,.72,4.2))
SGM={n:SG(n) for n in C};SGM['B26']=2.2;SGM['T3']=1.7
pad=lambda x:cv2.copyMakeBorder(x,0,0,0,PADR,cv2.BORDER_REPLICATE)
def rl(a,s=.95,n=6):                                      # 렌즈의 번짐을 조금 되돌린다(리처드슨-루시)
    a=np.maximum(a,1.);x=a.copy()
    for _ in range(n):x=x*cv2.GaussianBlur(a/np.maximum(cv2.GaussianBlur(x,(0,0),s),1.),(0,0),s)
    return np.clip(x,0,255)
def cover(names,W,g0,g1):
    m=np.zeros((H,W),np.uint8)
    for n in names:
        y0,y1,L,R=E(n);g=g0+g1*SGM[n]
        for i in range(y1-y0):m[y0+i,max(int(np.floor(L[i]-g)),0):max(int(np.ceil(R[i]+g)),0)]=1
    return m
PHI=lambda z:.5*(1+np.tanh(z*1.21))
def sprite(P,n,occ):
    y0,y1,L,R=E(n);W=P.shape[1];sg=SGM[n];mg=int(np.ceil(2.6*sg))+3;x0=max(int(np.floor(L.min()))-mg,0);x1=min(int(np.ceil(R.max()))+mg,W);xs=np.arange(x0,x1,dtype=np.float32)+.5;w=x1-x0
    mx=np.empty((y1-y0,w),np.float32);my=np.tile(np.arange(y0,y1,dtype=np.float32)[:,None],(1,w));IN=min(1.5*sg+.8,.3*float(np.median(R-L)));a=L+IN;b=R-IN
    if occ is not None:                                    # 다른 줄기에 가렸던 쪽: 보이는 띠의 안쪽을 되비춘다
        va_,vb_=a.copy(),b.copy()
        for i in range(y1-y0):
            y=y0+i;ca,cb=max(int(L[i]),0),min(int(np.ceil(R[i])),W);v=np.nonzero(occ[y,ca:cb]==0)[0]
            if len(v)>=6:
                s=np.split(v,np.nonzero(np.diff(v)>1)[0]+1);s=max(s,key=len);va,vb=ca+s[0],ca+s[-1]
                if len(s)>=6:va_[i]=max(a[i],va+(2. if va>ca+1 else 0));vb_[i]=min(b[i],vb-(2. if vb<cb-2 else 0))
        k=np.ones((31,1),np.uint8);sm=lambda z:cv2.GaussianBlur(z.reshape(-1,1),(1,0),sigmaX=.1,sigmaY=16,borderType=cv2.BORDER_REPLICATE).ravel()
        a=sm(cv2.dilate((va_-L).reshape(-1,1),k).ravel())+L;b=sm(cv2.erode((vb_-R).reshape(-1,1),k).ravel())+R
    for i in range(y1-y0):
        p,q=(a[i],b[i]) if b[i]-a[i]>=4 else ((a[i]+b[i])/2-2,(a[i]+b[i])/2+2);x=xs-.5;m_=2*(q-p);g=np.mod(x-p,m_);mx[i]=p+np.where(g>q-p,m_-g,g)
    img=cv2.remap(P,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if occ is not None:
        f=cv2.GaussianBlur(np.clip(np.abs(mx-(xs-.5))-1,0,1),(0,0),2.)[...,None];img=np.clip(img*(1-f)+cv2.GaussianBlur(img,(0,0),sigmaX=1.2,sigmaY=9)*f,0,255).astype(np.uint8)
    al=PHI((xs[None]-L[:,None])/sg)*PHI((R[:,None]-xs[None])/sg);y=(np.arange(y0,y1)+.5)/KS;p=C[n][2]
    if p[0][0]>2:al=al*np.clip((y-p[0][0])/60,0,1)[:,None]
    if p[-1][0]<1796:al=al*np.clip((p[-1][0]-y)/40,0,1)[:,None]
    return dict(level=C[n][0],root=C[n][1],y0=y0,x0=x0+OX,rgba=np.dstack([img,(al*255+.5).astype(np.uint8)]),L=L+OX,R=R+OX,sg=sg)
def lama(img,mask,tw=848,n=4):
    import torch,lama as LM
    net=LM.load();h,w=img.shape[:2];xs=[int(round(i*(w-tw)/(n-1)))//8*8 for i in range(n)];xs[-1]=w-tw
    out=np.zeros((h,w,3),np.float32);ws=np.zeros((h,w,1),np.float32);H8=(h+7)//8*8
    for x in xs:
        t=cv2.copyMakeBorder(img[:,x:x+tw],0,H8-h,0,0,cv2.BORDER_REFLECT);m=cv2.copyMakeBorder(mask[:,x:x+tw],0,H8-h,0,0,cv2.BORDER_REFLECT)
        a=torch.from_numpy(t[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;b=torch.from_numpy((m>0).astype(np.float32))[None,None]
        with torch.inference_mode():o=net(a,b)[0].permute(1,2,0).numpy()[:h,:,::-1]*255
        r=np.ones(tw,np.float32);f=min(180,tw-(xs[1]-xs[0]))
        if x>0:r[:f]=np.linspace(0,1,f)
        if x<w-tw:r[-f:]=np.linspace(1,0,f)
        r=np.maximum(r,1e-3)[None,:,None];out[:,x:x+tw]+=o*r;ws[:,x:x+tw]+=r
    return out/ws
if __name__=='__main__':
    t=time.time();o=cv2.imread('plate.png')[:H].astype(np.float32);a14=np.load('a14.npy')[:H].astype(np.float32);a8=np.load('a8.npy')[:H].astype(np.float32)
    near=rl(a14+.35*(a8-a14)+.10*(o-a8));far=a14+.2*(a8-a14);u8=lambda x:np.clip(x+.5,0,255).astype(np.uint8)
    NEAR,FAR=pad(u8(near)),pad(u8(far));B=pad(u8(cv2.GaussianBlur(a14,(0,0),.8)));W=B.shape[1];spr={}
    for lv in (1,2,3):
        up=[n for n in C if C[n][0]<lv];occ=cover(up,W,2.,1.4) if up else None
        for n in C:
            if C[n][0]==lv:
                k=float(np.clip((2.4-SGM[n])/1.2,0,1));P=NEAR if k>=1 else FAR if k<=0 else cv2.addWeighted(NEAR,k,FAR,1-k,0);spr[n]=sprite(P,n,occ)
    pickle.dump(spr,open('sprites.pkl','wb'));print('조각',len(spr),round(time.time()-t),'s',flush=True)
    if '-nobg' not in sys.argv:
        m=cover(C,W,4.5,2.4);w2,h2=(W//2)//8*8,H//2;t=time.time()
        sm=cv2.resize(B,(w2,h2),interpolation=cv2.INTER_AREA);ms=(cv2.resize(m.astype(np.float32),(w2,h2),interpolation=cv2.INTER_AREA)>0).astype(np.uint8)
        o=lama(sm,ms);print('채움',round(time.time()-t),'s');big=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)
        a=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),2.)[...,None];cv2.imwrite('back.png',np.clip(B*(1-a)+big*a,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
