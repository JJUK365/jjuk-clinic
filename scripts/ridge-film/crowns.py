"""대나무 산비탈 사진을 나무 덩이(우듬지)로 나눈다. 능선을 오려 낼 때 나무를 자르지 않고 통째로 고르기 위한 것"""
import cv2,numpy as np
from skimage.segmentation import watershed
S=cv2.imread('hill.png');q=cv2.resize(S,(1414,1060),interpolation=cv2.INTER_AREA);y=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32)
rel=y/(cv2.GaussianBlur(y,(0,0),60)+4)                                         # 위쪽이 밝고 아래가 어두운 사진이라 둘레에 견준 밝기로 본다
b=cv2.GaussianBlur(rel,(0,0),6.5);mx=(b>=cv2.dilate(b,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))-1e-6);n,mk=cv2.connectedComponents(mx.astype(np.uint8))
L=watershed(-cv2.GaussianBlur(rel,(0,0),4),mk);k=L.max()+1;cnt=np.bincount(L.ravel(),minlength=k);gy,gx=np.mgrid[0:1060,0:1414]
f=lambda a:np.bincount(L.ravel(),a.ravel(),k)/np.maximum(cnt,1)
np.savez('crowns.npz',L=L.astype(np.int32),cx=f(gx.astype(float))*4+2,cy=f(gy.astype(float))*4+2,br=f(rel),cnt=cnt);print('덩이',k-1,'중앙 크기',int(np.median(cnt[1:])*16)**.5,'px')
