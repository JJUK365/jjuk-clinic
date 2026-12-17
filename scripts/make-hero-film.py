"""대나무 숲 사진 한 장으로 끊김 없이 반복되는 첫 화면 영상을 만든다.

움직임은 세 가지뿐이다.
  1) 안개: 크기가 다른 두 겹의 안개 결이 왼쪽으로 천천히 흐른다(짙어졌다 옅어졌다).
  2) 대나무: 위쪽으로 갈수록 크게, 바람결처럼 아주 조금 흔들린다. 아래 둥치는 거의 그대로.
  3) 모든 움직임은 영상 길이(T)의 약수 주기라 마지막 장면이 첫 장면으로 이어진다.

사용:  python3 scripts/make-hero-film.py <원본 사진> <출력 폴더>
      → <출력 폴더>/jjuk-hero-bamboo.mp4 (1920×1080), jjuk-hero-bamboo-tall.mp4 (608×1080)
필요: OpenCV(cv2), NumPy, ffmpeg(libx264)
"""
import math, os, subprocess, sys
import cv2
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

src = cv2.imread(SRC)
assert src is not None, SRC
if src.shape[1] != 1920:                       # 폭 1920으로 맞춘 뒤 가운데 1080 높이를 쓴다
    src = cv2.resize(src, (1920, round(src.shape[0] * 1920 / src.shape[1])), interpolation=cv2.INTER_AREA)
assert src.shape[0] >= 1080, '사진 비율이 16:9보다 길쭉해야 합니다'
y0 = (src.shape[0] - 1080) // 2
img = src[y0:y0 + 1080].copy()
H, W = img.shape[:2]
FPS, T = 24, 16.0
N = int(round(FPS * T))
S = 4                                          # 안개·흔들림 계산은 1/4 크기에서
h, w = H // S, W // S

# ---------- 주기적인 잡음(안개 결) ----------
def pnoise(hp, wp, beta, fc, seed):
    rng = np.random.default_rng(seed)
    F = np.fft.rfft2(rng.standard_normal((hp, wp)))
    fy = np.fft.fftfreq(hp)[:, None]
    fx = np.fft.rfftfreq(wp)[None, :]
    f = np.sqrt(fx ** 2 + fy ** 2)
    amp = np.maximum(f, 1e-3) ** (-beta / 2) * np.exp(-(f / fc) ** 2)
    amp[0, 0] = 0
    n = np.fft.irfft2(F * amp, s=(hp, wp))
    n = (n - n.mean()) / n.std()
    return n.astype(np.float32)

WP = 640                                       # 가로 주기(저해상도 px) > 화면 폭 480
big = [pnoise(h, WP, 3.0, 1 / 55, s) for s in (11, 12)]     # 큰 안개 덩어리
wisp = [pnoise(h, WP, 2.4, 1 / 16, s) for s in (21, 22)]    # 가는 안개 결

def shifted(tex, ox, oy):
    M = np.float32([[1, 0, -ox], [0, 1, -oy]])
    return cv2.warpAffine(tex, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

def flow(pair, vx, vy, Tc, t):
    """같은 방향으로 계속 흐르면서도 Tc마다 제자리로 돌아오는 잡음(두 겹을 번갈아 섞음)."""
    u = (t % Tc) / Tc
    ub = ((t + Tc / 2) % Tc) / Tc
    tri = 1 - abs(2 * u - 1)                   # 0→1→0
    wa, wb = math.sin(math.pi / 2 * tri), math.cos(math.pi / 2 * tri)   # 제곱합 1: 진하기 일정
    a = shifted(pair[0], vx * u * Tc / S, vy * u * Tc / S)
    b = shifted(pair[1], vx * ub * Tc / S, vy * ub * Tc / S)
    return wa * a + wb * b

# ---------- 어디에 안개가 움직이는지 ----------
xs = (np.arange(w, dtype=np.float32) + .5) / w
ys = (np.arange(h, dtype=np.float32) + .5) / h
def smooth(e0, e1, x):
    k = np.clip((x - e0) / (e1 - e0), 0, 1)
    return k * k * (3 - 2 * k)
gx = 0.55 + 0.45 * np.exp(-((xs - 0.5) / 0.30) ** 2)
gy = smooth(0.06, 0.38, ys) * (1 - 0.25 * smooth(0.88, 1.0, ys))
MASK = (gy[:, None] * gx[None, :]).astype(np.float32)

# 안개 색: 가운데 가장 짙은 안개의 색
cy0, cy1, cx0, cx1 = int(.35 * H), int(.62 * H), int(.44 * W), int(.56 * W)
L = np.median(img[cy0:cy1, cx0:cx1].reshape(-1, 3), axis=0)
L = np.clip(L * 1.04 + 4, 0, 250).astype(np.int16)
Limg = np.empty((H, W, 3), np.int16); Limg[:] = L

A_POS, A_NEG = 0.13, 0.15                      # 짙어짐 / 옅어짐 세기(옅어지는 쪽을 더 크게: 안개가 걷히는 느낌)

def fog_alpha(t):
    n = 0.78 * flow(big, -16.0, -2.5, T, t) + 0.42 * flow(wisp, -30.0, -4.0, T / 2, t)
    n = np.clip(n / 2.0, -1, 1)
    a = np.where(n > 0, n * A_POS, n * A_NEG) * MASK
    return a

# ---------- 대나무 흔들림 ----------
yg = 0.93                                      # 이 아래(땅)는 움직이지 않음
HY = (np.clip((yg - ys) / yg, 0, 1) ** 1.8).astype(np.float32)
AMP = 4.0                                      # 맨 위 최대 이동(원본 px)

def sway(t):
    X = xs[None, :]
    s = (0.55 * np.sin(2 * np.pi * (t / (T / 4) - X / 1.6) + 0.3)
         + 0.30 * np.sin(2 * np.pi * (t / (T / 3) + X / 0.9) + 1.7)
         + 0.15 * np.sin(2 * np.pi * (t / (T / 2) - X / 2.4) + 4.0))
    return (AMP * HY[:, None] * s).astype(np.float32)

GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

def frame(t):
    dx = cv2.resize(sway(t), (W, H), interpolation=cv2.INTER_CUBIC)
    f = cv2.remap(img, GX + dx, GY, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    a = cv2.resize(fog_alpha(t), (W, H), interpolation=cv2.INTER_LINEAR)
    a16 = (a * 256).astype(np.int16)
    a3 = cv2.merge([a16, a16, a16])
    f16 = f.astype(np.int16)
    diff = cv2.subtract(Limg, f16)
    delta = cv2.multiply(diff, a3, scale=1 / 256, dtype=cv2.CV_16S)
    out = cv2.add(f16, delta)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------- 넓은 화면(16:9)과 휴대폰(세로) 두 파일 ----------
TW = 608                                       # 세로 영상 폭(1080 높이의 9:16)
tx0 = (W - TW) // 2
def enc(path, size):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                             '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', sys_crf, '-pix_fmt', 'yuv420p',
                             '-profile:v', 'high', '-tune', os.environ.get('TUNE', 'grain'), '-movflags', '+faststart', '-an', path], stdin=subprocess.PIPE)
sys_crf = os.environ.get('CRF', '23')
pw = enc(f'{OUT}/jjuk-hero-bamboo.mp4', (W, H))
pt = enc(f'{OUT}/jjuk-hero-bamboo-tall.mp4', (TW, H))
for i in range(N):
    f = frame(i / FPS)
    pw.stdin.write(f.tobytes())
    pt.stdin.write(np.ascontiguousarray(f[:, tx0:tx0 + TW]).tobytes())
for p in (pw, pt):
    p.stdin.close(); p.wait()
print('done', N, 'frames')
