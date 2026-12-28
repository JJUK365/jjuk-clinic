"""하위 페이지 위쪽 사진: 첫 화면·대나무 이야기와 같은 대숲에 대나무 몇 그루만 세운 모습. 글자가 놓이는 가운데는 비운다.
쓰는 법: python3 banner.py <저장 폴더>"""
import sys,os
from story_scene import *
GS.update(
 banner=dict(W=2880,H=720,bg=(1630,1640,3700),up=1.10,low=.10,st=[('B3',.126,.66,0,.012,.94),('T1',.060,.62,0),('T2',.904,.62,1,-.008)]),
 bannertall=dict(W=1640,H=936,bg=(2060,2080,2500),up=1.12,low=.20,st=[('T2',.043,.80,0),('B12',.957,.80,1,0,1.0)]))
def make(sc,Z=1.):
    """두 배로 그려 줄인다. 줄기 둘레에는 옅은 그늘"""
    c=GS[sc];q=2*Z;W,H=int(c['W']*q),int(c['H']*q);b=bg(sc,W,H,q)
    for l in c['st']:
        o,a=stalk(l,sc,W,H,q);s=cv2.GaussianBlur(cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),34*q/8);b=b*(1-.34*cv2.resize(s,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]);b=b*(1-a[...,None] if a.ndim==2 else 1-a)+o
    return cv2.resize(np.clip(b+.5,0,255).astype(np.uint8),(int(c['W']*Z),int(c['H']*Z)),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    from PIL import Image
    R=sys.argv[1].rstrip('/')+'/'
    def save(a,name,size,q):i=Image.fromarray(a[:,:,::-1]);i=i if i.size==size else i.resize(size,Image.LANCZOS);i.save(R+name+'.webp',quality=q,method=6);print(name,i.size,os.path.getsize(R+name+'.webp')//1024,'KB')
    a=make('banner');save(a,'bamboo-lg',(2880,720),68);save(a,'bamboo',(1920,480),74);save(make('bannertall'),'bamboo-tall',(1640,936),70)
