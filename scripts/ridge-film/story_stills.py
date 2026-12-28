"""대나무 이야기 영상의 첫 장면을 홈페이지 사진으로 저장한다. 쓰는 법: python3 story_stills.py wide|tall <저장 폴더>"""
import sys
from story_film import *
from PIL import Image
R=sys.argv[2].rstrip('/')+'/';im=Image.fromarray((frame(0.)/257.+.5).astype(np.uint8))
def save(i,name,q):i.save(R+name+'.webp',quality=q,method=6);print(name,i.size,os.path.getsize(R+name+'.webp')//1024,'KB')
if sc=='wide':save(im.resize((2560,1152),Image.LANCZOS),'grove',66)
else:save(im,'grove-tall',68)
