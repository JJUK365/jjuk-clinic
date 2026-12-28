"""영상의 첫 장면을 홈페이지 사진으로 저장한다. 쓰는 법: python3 stills.py <장면> <저장 폴더>"""
import sys
from film import *
from PIL import Image
sc,R=sys.argv[1],sys.argv[2].rstrip('/')+'/'
im=Image.fromarray((frame(0.)/257.+.5).astype(np.uint8))
def save(i,name,q):i.save(R+name+'.webp',quality=q,method=6);print(name,i.size,os.path.getsize(R+name+'.webp')//1024,'KB')
if sc=='mist':save(im.resize((1920,1008),Image.LANCZOS),'hero',91);save(im.resize((2880,1512),Image.LANCZOS),'hero-lg',89)
if sc=='misttall':save(im,'hero-tall',90)
if sc=='banner':save(im.resize((1920,480),Image.LANCZOS),'bamboo',91);save(im,'bamboo-lg',90)
if sc=='bannertall':save(im,'bamboo-tall',90)
if sc=='grove':save(im.resize((2560,1152),Image.LANCZOS),'grove',90);save(im.crop((952,0,952+1296,1440)),'grove-tall',90)
