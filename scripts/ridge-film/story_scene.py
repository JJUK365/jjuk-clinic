"""대나무 이야기: 첫 화면과 같은 산기슭 대숲(같은 사진)을 숲 가장자리에서 바라본 모습. 양옆에 마디가 보이는 대나무 몇 그루를 세운다"""
import pickle
from scene import *
SP=pickle.load(open('sprites.pkl','rb'))
GS=dict(
 wide=dict(W=3200,H=1440,bg=(1100,1560,4300),st=[('B12',.026,.70,0,0,.92),('B3',.158,.68,0,.012,.95),('T2',.096,.70,0,-.01),('T3',.866,.70,1,0),('B3',.984,.72,1,-.01,.86),('T1',.934,.70,1,0)]),
 tall=dict(W=1296,H=1440,bg=(1960,1650,2360),up=1.10,low=.42,st=[('T3',.122,.68,0,0),('B12',.024,.68,0,0,.95),('B3',.880,.68,1,0),('T2',.972,.68,1,0)]))
BGG=dict(v=.12,gain=1.34,gam=.96,sat=1.14,tint=(1.05,1.,.90))
def stalkgrade(b,k=1.):
    """줄기 색을 첫 화면의 대숲에 맞춘다: 노란 기를 덜고 맑은 초록으로, 밝기는 숲의 우듬지와 비슷하게"""
    f=b.astype(np.float32)/255;y=(f@LUM)[...,None];z=1.24*k*np.clip(y,0,1)**.80;c=(f-y)/(y+.05);o=np.clip(z+(z+.035)*c*np.float32([.62,.66,.40]),0,1);L=cv2.cvtColor(o.astype(np.float32),cv2.COLOR_BGR2LAB);w=ss(4,30,L[...,0])
    L[...,1]=np.minimum((L[...,1]*1.22-3.2)*w,-5.5*ss(1,14,L[...,0]));L[...,2]=(L[...,2]*.74+1.4)*w;return np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR)+np.exp(-z*9)*np.float32([.020,.032,.012]),0,1)*255
def bg(sc,W,H,Z):
    c=GS[sc];x0,y0,w=c['bg'];s=c['W']*Z/w;M=np.float32([[s,0,-x0*s+(W-c['W']*Z)/2],[0,s,-y0*s+(H-c['H']*Z)/2]]);src=HILL if s>=1 else cv2.GaussianBlur(HILL,(0,0),max(.01,((1/s)**2-1)**.5*.4))
    o=grade(cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),**BGG);v=np.linspace(0,1,H,dtype=np.float32)[:,None,None];o=o*(c.get('up',1.)+c.get('low',.22)*ss(.40,.95,v))      # 사진의 그늘진 아래쪽을 조금 밝힌다
    L=cv2.cvtColor(np.clip(o/255,0,1).astype(np.float32),cv2.COLOR_BGR2LAB);a=L[...,1];w=ss(-7,1,a);L[...,1]=a*(1-w)+(-7+(a+7)*.12)*w;L[...,0]*=1-.22*w;return cv2.cvtColor(L,cv2.COLOR_LAB2BGR)*255          # 붉은 마른 가지는 숲 그늘 빛깔로
def stalk(l,sc,W,H,Z):
    """줄기 하나를 자리에 놓는다: 이름, 가로 자리(화면 가운데 높이에서 0~1), 크기(사진 화소에 대한 배율), 좌우 뒤집기[, 기울기, 밝기]. 색(불투명도를 곱한 것)과 불투명도를 돌려준다"""
    n,cx,k,fl=l[:4];sh=l[4] if len(l)>4 else 0.;kb=l[5] if len(l)>5 else 1.;c=GS[sc];s=SP[n];r=s['rgba'];h,w=r.shape[:2];q=k*Z;g=np.dstack([stalkgrade(r[...,:3],kb),r[...,3].astype(np.float32)]);g[...,:3]*=g[...,3:]/255
    if q<1:g=cv2.GaussianBlur(g,(0,0),max(.01,((1/q)**2-1)**.5*.36))
    m=h//2-s['y0'];mid=(float(s['L'][min(m,len(s['L'])-1)])+float(s['R'][min(m,len(s['R'])-1)]))/2-s['x0'];X=cx*c['W']*Z+(W-c['W']*Z)/2;Y=H/2;f=-1 if fl else 1
    M=np.float32([[f*q,sh*q,X-f*q*mid-sh*q*m],[0,q,Y-q*m]]);o=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC if q>.5 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    return o[...,:3],np.clip(o[...,3:]/255,0,1)
