"""대나무 숲 사진 한 장으로 끊김 없이 반복되는 첫 화면 영상을 만든다.

움직임은 세 가지뿐이다. 안개나 흰 막은 덧씌우지 않아 사진의 맑기가 그대로 남는다.
  1) 대나무: 위쪽으로 갈수록 크게, 바람결처럼 아주 조금 흔들린다. 아래 둥치는 거의 그대로.
  2) 잎: 밝은 잎만 조금 더 잘게 떨린다.
  3) 햇살: 잎에 비친 빛이 나뭇잎 사이로 어른거리듯 밝아졌다 가라앉는다(어두운 곳은 그대로).
모든 움직임은 영상 길이(T)의 약수 주기라 마지막 장면이 첫 장면으로 이어진다.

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
S = 4                                          # 빛·흔들림 계산은 1/4 크기에서
h, w = H // S, W // S

# ---------- 주기적인 잡음(빛 얼룩·잎 떨림의 결) ----------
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
glow = [pnoise(h, WP, 2.6, 1 / 34, s) for s in (11, 12)]    # 빛 얼룩
leaf = [pnoise(h, WP, 1.6, 1 / 9, s) for s in (21, 22)]     # 잎 떨림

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

# ---------- 어디가 잎이고 어디에 햇살이 닿는지 ----------
ys = (np.arange(h, dtype=np.float32) + .5) / h
xs = (np.arange(w, dtype=np.float32) + .5) / w
lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
lit = np.clip((cv2.GaussianBlur(lum, (0, 0), 3).astype(np.float32) - 80) / 90, 0, 1)   # 밝은 잎 = 1
lit_s = cv2.resize(lit, (w, h), interpolation=cv2.INTER_AREA)
LIGHT, FLUT = 0.13, 1.5                        # 햇살 세기, 잎 떨림 최대 이동(px)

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
    n = np.clip(flow(leaf, 10.0, 3.0, T / 4, t) / 2, -1, 1)
    d = sway(t) + FLUT * lit_s * n
    dx = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
    dy = cv2.resize(FLUT * .6 * lit_s * n, (W, H), interpolation=cv2.INTER_CUBIC)
    f = cv2.remap(img, GX + dx, GY + dy, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    g = 1 + LIGHT * lit_s * np.clip(flow(glow, 14.0, 5.0, T / 2, t) / 1.8, -1, 1)
    g8 = cv2.resize((g * 128).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.multiply(f, cv2.merge([g8, g8, g8]), scale=1 / 128)

# ---------- 넓은 화면(16:9)과 휴대폰(세로) 두 파일 ----------
TW = 608                                       # 세로 영상 폭(1080 높이의 9:16)
tx0 = (W - TW) // 2
def enc(path, size):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                             '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', sys_crf, '-pix_fmt', 'yuv420p',
                             '-profile:v', 'high', '-tune', os.environ.get('TUNE', 'film'), '-movflags', '+faststart', '-an', path], stdin=subprocess.PIPE)
sys_crf = os.environ.get('CRF', '25')
pw = enc(f'{OUT}/jjuk-hero-bamboo.mp4', (W, H))
pt = enc(f'{OUT}/jjuk-hero-bamboo-tall.mp4', (TW, H))
for i in range(N):
    f = frame(i / FPS)
    pw.stdin.write(f.tobytes())
    pt.stdin.write(np.ascontiguousarray(f[:, tx0:tx0 + TW]).tobytes())
for p in (pw, pt):
    p.stdin.close(); p.wait()
print('done', N, 'frames')
