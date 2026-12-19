"""대나무 숲 사진 한 장으로 끊김 없이 반복되는 첫 화면 영상을 만든다.

움직임
  1) 대나무: 위쪽으로 갈수록 크게, 한 덩어리로 천천히 흔들린다(16초·8초 주기). 잘게 떠는 움직임은 넣지 않는다.
  2) mist: 안개 두 겹이 왼쪽으로 천천히 흐른다.  light: 잎에 비친 햇살이 천천히 밝아졌다 가라앉는다.
떨림을 막는 장치
  - 2배로 키운 사진에서 자리를 읽어 1픽셀보다 작은 움직임도 계단 없이 이어진다.
  - 밝기는 소수로 계산하고 고정된 고운 입자를 섞어 반올림해, 안개에 등고선 무늬가 기어가지 않는다.
  - 1초 30장(60Hz 화면과 박자가 맞음), 기준 화면은 맨 앞 한 장만 두어 중간에 화면이 툭 바뀌지 않는다.
모든 움직임은 영상 길이(T)의 약수 주기라 마지막 장면이 첫 장면으로 이어진다.

사용:  python3 scripts/make-hero-film.py <원본 사진> <출력 폴더> [mist|light] [tall]
      → <출력 폴더>/jjuk-hero-bamboo.mp4 (2560×1440), 끝에 tall을 붙이면 jjuk-hero-bamboo-tall.mp4 (1080×1920)
필요: OpenCV(cv2), NumPy, ffmpeg(libx264)
"""
import math, os, subprocess, sys
import cv2
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'mist'
os.makedirs(OUT, exist_ok=True)
src = cv2.imread(SRC)
assert src is not None, SRC
# 영상 두 벌: 넓은 화면 2560×1440, 휴대폰 세로 1080×1920(같은 장면의 가운데만 계산)
TALL = len(sys.argv) > 4 and sys.argv[4] == 'tall'
H, W = (1920, 3414) if TALL else (1440, 2560)
K = H / 1080                                   # 1080 기준 값에 곱하는 배율
XS = slice((W - 1080) // 2, (W - 1080) // 2 + 1080) if TALL else slice(0, W)
CW = XS.stop - XS.start
FPS, T = 30, 16.0
N = int(round(FPS * T))
S, h, w = 4, 270, 480
# 2배로 키운 사진에서 자리를 읽는다(원본이 가로 5000픽셀 이상이면 마디와 잎이 또렷하다)
th = round(src.shape[0] * W * 2 / src.shape[1])
assert th >= H * 2 - 2, '사진 비율이 16:9보다 길쭉해야 합니다'
big2 = cv2.resize(src, (W * 2, max(th, H * 2)), interpolation=cv2.INTER_AREA if src.shape[1] >= W * 2 else cv2.INTER_CUBIC)
y0 = (big2.shape[0] - H * 2) // 2
big2 = cv2.GaussianBlur(big2[y0:y0 + H * 2], (0, 0), .8)
img = cv2.resize(big2, (W, H), interpolation=cv2.INTER_AREA)

def pnoise(hp, wp, beta, fc, seed):
    rng = np.random.default_rng(seed)
    F = np.fft.rfft2(rng.standard_normal((hp, wp)))
    f = np.sqrt(np.fft.rfftfreq(wp)[None, :] ** 2 + np.fft.fftfreq(hp)[:, None] ** 2)
    amp = np.maximum(f, 1e-3) ** (-beta / 2) * np.exp(-(f / fc) ** 2)
    amp[0, 0] = 0
    n = np.fft.irfft2(F * amp, s=(hp, wp))
    return ((n - n.mean()) / n.std()).astype(np.float32)

WP = 640
def shifted(tex, ox, oy):
    # 정수 부분은 그대로 옮기고 소수 부분은 두 값을 섞어 계단 없이 흐르게 한다
    ix, iy = math.floor(ox), math.floor(oy); fx, fy = ox - ix, oy - iy
    t = np.roll(tex, (-iy, -ix), (0, 1))
    t = t * (1 - fx) + np.roll(t, -1, 1) * fx
    t = t * (1 - fy) + np.roll(t, -1, 0) * fy
    return t[:h, :w]

def flow(pair, vx, vy, Tc, t):
    """같은 방향으로 계속 흐르면서도 Tc마다 제자리로 돌아오는 결(두 겹을 번갈아 섞음)."""
    u = (t % Tc) / Tc; ub = ((t + Tc / 2) % Tc) / Tc
    wa, wb = math.sin(math.pi * u) ** 2, math.cos(math.pi * u) ** 2
    g = 1 / math.sqrt(wa * wa + wb * wb)
    return (wa * shifted(pair[0], vx * u * Tc / S, vy * u * Tc / S)
            + wb * shifted(pair[1], vx * ub * Tc / S, vy * ub * Tc / S)) * g

xs = (np.arange(w, dtype=np.float32) + .5) / w
ys = (np.arange(h, dtype=np.float32) + .5) / h
def smooth(e0, e1, x):
    k = np.clip((x - e0) / (e1 - e0), 0, 1)
    return k * k * (3 - 2 * k)
up = lambda a: np.ascontiguousarray(cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[:, XS])

if MODE == 'mist':
    big = [pnoise(h, WP, 3.0, 1 / 55, s) for s in (11, 12)]
    wisp = [pnoise(h, WP, 2.4, 1 / 22, s) for s in (21, 22)]
    gx = 0.55 + 0.45 * np.exp(-((xs - 0.5) / 0.30) ** 2)
    gy = smooth(0.06, 0.38, ys) * (1 - 0.25 * smooth(0.88, 1.0, ys))
    MASK = (gy[:, None] * gx[None, :]).astype(np.float32)
    L = np.median(img[int(.35 * H):int(.62 * H), int(.44 * W):int(.56 * W)].reshape(-1, 3), axis=0)
    L = np.clip(L * 1.04 + 4, 0, 250).astype(np.float32)
    LIMG = np.empty((H, CW, 3), np.float32); LIMG[:] = L
    A = 0.17                                   # 안개가 짙어졌다 옅어지는 폭
    def light(f, t):
        n = 0.8 * flow(big, -14.0, -2.0, T, t) + 0.35 * flow(wisp, -20.0, -3.0, T, t)
        a = up(A * np.tanh(n / 1.8) * MASK)
        return cv2.add(f, cv2.multiply(cv2.subtract(LIMG, f), cv2.merge([a, a, a])))
else:
    glow = [pnoise(h, WP, 3.0, 1 / 55, s) for s in (11, 12)]
    lum = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 10).astype(np.float32)
    LIT = cv2.resize(np.clip((lum - 70) / 100, 0, 1), (w, h), interpolation=cv2.INTER_AREA)
    def light(f, t):
        g = up(1 + .10 * LIT * np.tanh(flow(glow, 10.0, 3.0, T, t) / 1.6))
        return cv2.multiply(f, cv2.merge([g, g, g]))

HY = (np.clip((0.93 - ys) / 0.93, 0, 1) ** 1.8).astype(np.float32)
AMP = 2.4 * K                                      # 맨 위 이동 폭(px)
def wave(t):
    X = xs[None, :]
    s = (0.72 * np.sin(2 * np.pi * (t / T - X / 2.6) + 0.3)
         + 0.28 * np.sin(2 * np.pi * (2 * t / T + X / 2.0) + 1.7))
    return s
W0 = wave(0)
# 첫 장면은 사진과 같은 자리에서 시작한다(사진에서 영상으로 겹쳐 바뀔 때 두 겹으로 보이지 않게)
def sway(t): return AMP * HY[:, None] * (wave(t) - W0)
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
GX2, GY2 = np.ascontiguousarray(GX[:, XS]) * 2 + .5, np.ascontiguousarray(GY[:, XS]) * 2 + .5
rng = np.random.default_rng(5)
DITHER = cv2.merge([rng.uniform(-.5, .5, (H, CW)).astype(np.float32)] * 3)

def frame(t):
    f = cv2.remap(big2, GX2 + 2 * up(sway(t)), GY2, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.convertScaleAbs(cv2.max(cv2.add(light(f.astype(np.float32), t), DITHER), 0))

def enc(path, size, crf):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
        '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', crf,
        '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-g', '9999', '-sc_threshold', '0',
        '-x264-params', 'no-dct-decimate=1:no-fast-pskip=1:deadzone-inter=10:ipratio=1.1:pbratio=1.1:aq-mode=3:psy-rd=0.4,0',
        '-movflags', '+faststart', '-an', path], stdin=subprocess.PIPE)
crf = os.environ.get('CRF', '22')
p = enc(f'{OUT}/jjuk-hero-bamboo' + ('-tall' if TALL else '') + '.mp4', (CW, H), crf)
for i in range(N):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()
print('done', N, 'frames')
