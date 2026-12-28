"""능선마다, 우듬지가 밝고 빈 곳이 없는 자리를 찾아 사진을 놓을 곳을 정한다"""
from scene import *
import sys,time,json
def score(P,Pn,s,ox,oy,flip,W,H,xr):
    on=pick(P,s,ox,oy,flip,W,H);xs,ys=curve(P);xn,yn=curve(Pn) if Pn else (xs,ys*0+1.)
    X=np.linspace(xr[0],xr[1],70);R=np.interp(X,xs,ys);N=np.minimum(np.interp(X,xn,yn)+.03,1.);D=np.linspace(-.11,.62,74);Y=R[:,None]+D[None];XX=np.repeat(X[:,None],len(D),1)
    px=(XX*W-ox)/s;py=(Y*H-oy)/s;px=SW-1-px if flip else px;ok=(px>=0)&(px<SW)&(py>=0)&(py<SH);g=SEG[np.clip(py//4,0,SEG.shape[0]-1).astype(int),np.clip(px//4,0,SEG.shape[1]-1).astype(int)];c=on[g]&ok
    need=(D[None]>.012)&(Y<N[:,None]);cov=(c&need).sum()/max(need.sum(),1);need2=(D[None]>.035)&(Y<N[:,None]);hole=((~c)&need2).sum()/max(need2.sum(),1);over=(c&(D[None]<-.03)).sum()/len(X)/11.
    t=c.argmax(1);h=c.any(1);b=np.minimum(ABS[g[np.arange(len(X)),t]],1.15)[h].mean() if h.any() else 0;b2=np.minimum(BR[g[np.arange(len(X)),t]],1.2)[h].mean() if h.any() else 0
    top_=np.where(h,Y[np.arange(len(X)),t],9.);nr_=c&(Y>=top_[:,None])&(Y<top_[:,None]+.085)&(Y<N[:,None]);dk=(DF[g]*nr_).sum()/max(nr_.sum(),1);vis=c&(Y<N[:,None]);dk2=(DF[g]*vis).sum()/max(vis.sum(),1)
    j=np.abs(np.diff(np.where(h,D[t],.4))).mean()                          # 능선이 들쭉날쭉한 정도
    return 2.2*cov-2.*hole-1.*over+.9*b+.5*b2-2.5*j-2.2*dk-1.*dk2,cov,hole,over,b,j,dk,dk2
def run(sc,name,n=900,seed=0,keep=None,flip=None):
    c=SC[sc];W,H=c['W'],c['H'];L=c['L'];i=[l[1] for l in L].index(name);g,_,s,ox,oy,fl,P=L[i];r=np.random.default_rng(seed)
    nxt=dict(mc='mr',mr='nr',ml='nl',nr='nl',nl=None)[name];Pn=None
    if name=='mc':                                                         # 두 옆 능선 가운데 낮은 쪽까지 채우면 된다
        a,b=[l[6] for l in L if l[1]=='mr'][0],[l[6] for l in L if l[1]=='ml'][0];xa,ya=curve(a);xb,yb=curve(b);Pn=[(x,float(min(np.interp(x,xa,ya),np.interp(x,xb,yb)))) for x in np.linspace(-.1,1.1,60)]
    elif nxt:Pn=[l[6] for l in L if l[1]==nxt][0]
    if name in('mr','ml'):                                                 # 앞 능선 둘 가운데 높은 쪽 아래는 가려진다
        a,b=[l[6] for l in L if l[1]=='nr'][0],[l[6] for l in L if l[1]=='nl'][0];xa,ya=curve(a);xb,yb=curve(b);Pn=[(x,float(min(np.interp(x,xa,ya),np.interp(x,xb,yb)))) for x in np.linspace(-.1,1.1,60)]
    xs,ys=curve(P);xn,yn=curve(Pn) if Pn else (xs,ys*0+1.);q=np.linspace(0,1,200);vis=np.interp(q,xs,ys)<np.interp(q,xn,yn)+.01;xr=(q[vis].min(),q[vis].max());w,h=SW*c0[name],SH*c0[name];out=[]
    for _ in range(n):
        f=int(r.random()<.5) if flip is None else flip;x0=xr[0]*W-w*.12;x1=xr[1]*W-w*.88;x=r.uniform(min(x0,x1)-.05*w,max(x0,x1)+.05*w);ym=np.interp(np.linspace(*xr,50),xs,ys).min()*H;y=r.uniform(ym-.45*h,ym+.02*h);sk=c0[name]*r.uniform(.94,1.04)
        out.append((score(P,Pn,sk,x,y,f,W,H,xr),sk,x,y,f))
    out.sort(key=lambda z:-z[0][0]);print(sc,name,'보이는 구간 %.2f~%.2f'%xr);[print('  %.2f 채움 %.2f 구멍 %.2f 넘침 %.2f 밝기 %.2f 들쭉 %.3f 그늘 %.2f %.2f'%z[0],'| %.3f, %d, %d, %d'%z[1:]) for z in out[:4]];return [(round(z[1],3),round(z[2]),round(z[3]),z[4]) for z in out[:4]]
c0=dict(mc=.25,mr=.34,ml=.35,nr=.49,nl=.49)
if __name__=='__main__':
    t=time.time();R={}
    for sc in ('wide','tall'):
        c0.update(dict(mc=.25,mr=.34,ml=.35,nr=.49,nl=.49) if sc=='wide' else dict(mc=.24,mr=.30,ml=.30,nr=.41,nl=.44))
        for n,f in dict(wide=dict(mc=0,mr=1,ml=1,nr=0,nl=1),tall=dict(mc=1,mr=0,ml=1,nr=0,nl=1))[sc].items():R[sc+n]=run(sc,n,2600,flip=f)
    json.dump(R,open('search.json','w'));print(round(time.time()-t),'s')
