"""하위 페이지 위쪽 사진에 세우는 대나무 줄기. 첫 화면과 같은 산비탈 사진(bg)과, ../grove-film/에서 오린 줄기(stalk)의 색과 자리를 맞춘다"""
import pickle
from scene import *
SP=pickle.load(open('sprites.pkl','rb'))
GS={}          # 장면마다의 크기와 자리(banner.py가 채운다)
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
