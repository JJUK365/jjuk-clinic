"""사진 잡티 제거 신경망 DRUNet(cszn/KAIR, MIT). 가중치는 저장소에 넣지 않았다: https://github.com/cszn/KAIR/releases/download/v1.0/drunet_color.pth"""
import torch,torch.nn as nn,safeload
class Res(nn.Module):
    def __init__(s,c):super().__init__();s.res=nn.Sequential(nn.Conv2d(c,c,3,1,1,bias=False),nn.ReLU(True),nn.Conv2d(c,c,3,1,1,bias=False))
    def forward(s,x):return x+s.res(x)
class DRUNet(nn.Module):
    def __init__(s,ci=4,co=3,nc=(64,128,256,512),nb=4):
        super().__init__();s.m_head=nn.Conv2d(ci,nc[0],3,1,1,bias=False)
        dn=lambda a,b:nn.Sequential(*[Res(a) for _ in range(nb)],nn.Conv2d(a,b,2,2,0,bias=False));up=lambda a,b:nn.Sequential(nn.ConvTranspose2d(a,b,2,2,0,bias=False),*[Res(b) for _ in range(nb)])
        s.m_down1,s.m_down2,s.m_down3=dn(nc[0],nc[1]),dn(nc[1],nc[2]),dn(nc[2],nc[3]);s.m_body=nn.Sequential(*[Res(nc[3]) for _ in range(nb)]);s.m_up3,s.m_up2,s.m_up1=up(nc[3],nc[2]),up(nc[2],nc[1]),up(nc[1],nc[0]);s.m_tail=nn.Conv2d(nc[0],co,3,1,1,bias=False)
    def forward(s,x):
        a=s.m_head(x);b=s.m_down1(a);c=s.m_down2(b);d=s.m_down3(c);y=s.m_body(d);y=s.m_up3(y+d);y=s.m_up2(y+c);y=s.m_up1(y+b);return s.m_tail(y+a)
def load(p='drunet_color.pth'):
    m=DRUNet();m.load_state_dict(safeload.load(p),strict=True);return m.eval()
