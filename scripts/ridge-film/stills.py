"""영상의 첫 장면을 홈페이지 사진으로 저장한다. 쓰는 법: python3 stills.py wide|tall <저장 폴더>"""
import sys
from film import *
from PIL import Image
R=sys.argv[2].rstrip('/')+'/';im=Image.fromarray((frame(0.)/257.+.5).astype(np.uint8))
def save(i,name,q):i.save(R+name+'.webp',quality=q,method=6);print(name,i.size,os.path.getsize(R+name+'.webp')//1024,'KB')
if sc=='wide':save(im.resize((1920,1008),Image.LANCZOS),'hero',72);save(im.resize((2880,1512),Image.LANCZOS),'hero-lg',64)
else:save(im,'hero-tall',68)
