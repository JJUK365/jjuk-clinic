"""culms.py 에 대강 그은 줄기 윤곽을 잡티를 걷은 사진의 실제 가장자리에 맞추고, 줄기마다 가장자리가 얼마나 흐린지(초점)도 잰다 → edges.npz"""
import cv2,numpy as np
from scipy.linalg import solveh_banded
from culms import C,HID,KS,OX,ROWS
def track(E,Y0,app,R,lam=.055,slope=1.6):
    """대강 그은 선 근처에서 색 차이가 가장 큰 자리를 끊기지 않게 잇는다"""
    ys=np.arange(len(app));n=2*R+1;off=np.arange(n)-R;xs=np.clip(np.round(app[:,None]+off[None]).astype(int),0,E.shape[1]-1);e=E[Y0+ys[:,None],xs]
    e=e/(np.percentile(e,97)+8);cost=-e+lam*(np.abs(off)[None]/R)**2*4
    D=np.empty_like(cost);B=np.zeros(cost.shape,np.int32);D[0]=cost[0];st=np.array([-2,-1,0,1,2]);pen=np.array([.55,.16,0,.16,.55])*slope
    rc=np.round(app);dc=np.r_[0,np.diff(rc)].astype(int)
    for i in range(1,len(ys)):
        best=np.full(n,1e9);bi=np.zeros(n,int)
        for s,p in zip(st,pen):
            j=np.arange(n)+s+dc[i];ok=(j>=0)&(j<n);v=np.where(ok,D[i-1][np.clip(j,0,n-1)]+p,1e9);m=v<best;best[m]=v[m];bi[m]=j[m]
        D[i]=cost[i]+best;B[i]=np.clip(bi,0,n-1)
    j=int(D[-1].argmin());r=np.empty(len(ys))
    for i in range(len(ys)-1,-1,-1):r[i]=xs[i,j];j=B[i,j]
    x=np.clip(r.astype(int),1,E.shape[1]-2);a,b,d=E[Y0+ys,x-1],E[Y0+ys,x],E[Y0+ys,x+1];q=(a-d)/(2*(a-2*b+d)-1e-3)
    return x+np.clip(q,-.5,.5)+.5,e[ys,np.clip((x-rc+R).astype(int),0,n-1)]                       # 화소 사이까지
def smoothfit(r,app,wt,L,c):
    """r 을 매끈한 곡선으로. 이웃 줄기로 튄 자리는 무게를 뺀다"""
    n=len(r);mu=(L/6.283)**4;s=app.astype(np.float64).copy();d0=np.full(n,6.);d0[[0,-1]]=1;d0[[1,-2]]=5;d1=np.full(n,-4.);d1[[1,-1]]=-2;d2=np.ones(n)
    for i in range(7):
        w=wt*np.clip(1-((r-s)/(c*(1.6 if i<2 else 1)))**2,0,1)**2+.004;ab=np.zeros((3,n));ab[2]=w+mu*d0;ab[1]=mu*d1;ab[1,0]=0;ab[0]=mu*d2;ab[0,:2]=0;s=solveh_banded(ab,w*r)
    return s
BIG=('T1','T2','T3','T4','B12','B6','B3','B14','B18','B16','A1','A5','B22','B21','B19')
P=np.clip(np.load('a14.npy')[:ROWS].astype(np.float32)+.5,0,255).astype(np.uint8);H,W=P.shape[:2];PP=cv2.copyMakeBorder(P,0,0,0,220,cv2.BORDER_REPLICATE)
g=(np.clip(cv2.GaussianBlur(PP,(0,0),sigmaX=.6,sigmaY=1.6).astype(np.float32)/255,0,1)**.62*255).astype(np.uint8);lab=cv2.cvtColor(g,cv2.COLOR_BGR2LAB).astype(np.float32);n=4
k=np.zeros((1,2*n+1),np.float32);k[0,:n]=-1/n;k[0,n+1:]=1/n
E=np.sqrt(sum(w*cv2.filter2D(lab[...,c],-1,k)**2 for c,w in ((0,1.),(1,1.),(2,.8))))
out={};Y=cv2.cvtColor(PP,cv2.COLOR_BGR2GRAY).astype(np.float32)
names=list(C);LR={}
for nme in names:
    lv,root,pts=C[nme];Y0,Y1=int(round(pts[0][0]*KS)),min(int(round(pts[-1][0]*KS)),ROWS);u=(np.arange(Y0,Y1)+.5)/KS;w=float(np.median([p[2]-p[1] for p in pts]))*KS
    for s in 'LR':
        g0=np.interp(u,[p[0] for p in pts],[p[1 if s=='L' else 2] for p in pts])*KS-OX;h=(g0<8)|(g0>W-8)
        for a,b in HID.get(nme,{}).get(s,[]):h|=(u>=a)&(u<b)
        blur=lambda v,sg:cv2.GaussianBlur(v.astype(np.float32).reshape(-1,1),(1,0),sigmaX=.1,sigmaY=sg,borderType=cv2.BORDER_REPLICATE).ravel().astype(np.float64)
        m=cv2.GaussianBlur(h.astype(np.float32).reshape(-1,1),(1,0),sigmaX=.1,sigmaY=18,borderType=cv2.BORDER_REPLICATE).ravel() if h.any() else 0
        r,q=track(E,Y0,g0,int(np.clip(w*.2,5,10)));app=blur(smoothfit(r*(1-m)+g0*m,g0,np.clip(q,.05,1)*(1-.6*h),220 if w>52 else 300,5.),25)      # 대강 맞춘 선
        r,q=track(E,Y0,app,5);r=r*(1-m)+app*m;sm=smoothfit(r,app,np.clip(q,.05,1)*(1-.7*h),300 if w>100 else 420,4.)                                    # 그 둘레 5화소 안에서 다시
        d=r-sm;o=np.zeros_like(d)
        if nme in BIG:                                  # 마디의 튀어나온 테두리만 살린다
            dd=(-d if s=='L' else d);f=dd>2.4;i=0
            while i<len(d):
                if f[i]:
                    j=i
                    while j<len(d) and f[j]:j+=1
                    if 4<=j-i<=38:o[max(i-3,0):j+3]=np.clip(d[max(i-3,0):j+3],-11,11)
                    i=j
                else:i+=1
            o=cv2.GaussianBlur(o.astype(np.float32).reshape(-1,1),(1,0),sigmaX=.1,sigmaY=1.8,borderType=cv2.BORDER_REPLICATE).ravel()
        out[f'{nme}_{s}']=(sm+o).astype(np.float32);LR[nme,s]=(Y0,sm,h)
    out[nme+'_y']=np.int32([Y0,Y1])
# 가장자리의 흐린 정도: 줄마다 가장자리를 맞춰 겹친 밝기 단면에서 25~75% 폭을 잰다
cov=np.zeros((H,W+220),np.uint8)
for nme in names:
    Y0,L,_=LR[nme,'L'];_,R,_=LR[nme,'R']
    for i in range(len(L)):cov[Y0+i,max(int(L[i]),0):max(int(np.ceil(R[i])),0)]+=1
off=np.arange(-12,12.01,.5)
for nme in names:
    sg=[]
    for s in 'LR':
        Y0,e,h=LR[nme,s];sign=1 if s=='L' else -1;ys=np.arange(0,len(e),2);ys=ys[~h[ys]]
        if len(ys)<40:sg.append(np.nan);continue
        xq=(e[ys,None]+sign*off[None]).astype(np.float32);yq=np.tile((ys+Y0)[:,None],(1,len(off))).astype(np.float32)
        ok=(xq.min(1)>2)&(xq.max(1)<W-3);c=cv2.remap(cov,(e[ys]-sign*9).astype(np.float32).reshape(-1,1),yq[:,:1],cv2.INTER_NEAREST).ravel();ok&=c==0
        if ok.sum()<40:sg.append(np.nan);continue
        p=np.vstack([cv2.remap(Y,xq[a:a+1000]-.5,yq[a:a+1000],cv2.INTER_LINEAR) for a in range(0,len(ys),1000)])[ok];o_=p[:,2:7].mean(1);i_=p[:,-7:-2].mean(1);z=np.abs(i_-o_)>14
        if z.sum()<30:sg.append(np.nan);continue
        q=np.median((p[z]-o_[z,None])/(i_-o_)[z,None],0);q=np.maximum.accumulate(np.clip(q,0,1));a,b=np.interp([.25,.75],q+np.arange(len(q))*1e-6,off);sg.append((b-a)/1.349)
    v=np.nanmean(sg) if np.isfinite(sg).any() else np.nan;out[nme+'_s']=np.float32([sg[0],sg[1],v])
np.savez_compressed('edges.npz',**out);print({n:np.round(out[n+'_s'],1).tolist() for n in names})
