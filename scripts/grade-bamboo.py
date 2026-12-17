"""안개 낀 대나무 숲 사진에서 안개를 조금만 걷어 낸다(첫 화면 사진과 영상의 원본).
사용: python3 scripts/grade-bamboo.py <원본> <결과> [걷어 내는 정도 0~1, 기본 0.5]
- 자리마다 안개 두께를 어림해 그만큼만 뺀다. 가까운 대나무는 또렷해지고 먼 안개는 남는다.
- 전체를 밝게 덧씌우지 않는다(뿌옇게 보이는 원인). 어두운 곳은 지키고 중간 밝기만 조금 올린다."""
import sys, cv2, numpy as np
src = cv2.imread(sys.argv[1]); k = float(sys.argv[3]) if len(sys.argv) > 3 else .5
f = src.astype(np.float32) / 255
g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
# 안개 두께: 주변에서 가장 어두운 값이 밝을수록 안개가 짙다. 윤곽을 따라 부드럽게 다듬는다
A = np.percentile(f.reshape(-1, 3), 99.5, axis=0)
dark = cv2.erode((f / A).min(2), np.ones((13, 13), np.uint8))
def guided(I, p, r, e):
    b = lambda x: cv2.blur(x, (r, r))
    mi, mp = b(I), b(p); a = (b(I * p) - mi * mp) / (b(I * I) - mi * mi + e)
    return b(a) * I + b(mp - a * mi)
haze = np.clip(guided(g, dark, 81, 1e-3), 0, 1)
near = np.clip(1.35 - 1.5 * haze, 0, 1)                      # 가까운 대나무 = 1, 먼 안개 = 0
t = np.clip(1 - k * haze, .5, 1)
G = lambda x, r: cv2.GaussianBlur(x, (0, 0), r)
mix = lambda x, y, w: x * w + y * (1 - w)
l, a, b = cv2.split(cv2.cvtColor(f, cv2.COLOR_BGR2LAB))      # L 0~100
# 밝기: 안개 두께만큼 뺀다. 먼 안개에서는 흐린 결만 쓰고 압축 얼룩은 키우지 않는다
AL = np.percentile(l, 99.5)
base = G(l, 2.2); fine = l - base
l = (base - AL) / t + AL + fine * (1 + .5 * near)
l = 100 * np.clip(l / 100, 0, 1) ** .56                      # 중간 밝기를 올린다
l += .30 * (l - G(l, 18)) * near                              # 가까운 줄기의 입체감
# 색: 먼 안개는 넓게 고른 색, 가까운 곳은 원래 색. 회색 기만 조금 덜어 낸다
a = mix(G(a, 2), G(a, 28), near) / t * (1.1 + .25 * near) - 1.0
b = mix(G(b, 2), G(b, 28), near) / t * (1.02 + .2 * near) + 1.4
out = cv2.cvtColor(cv2.merge([np.clip(x, lo, 100).astype(np.float32) for x, lo in ((l, 0), (a, -100), (b, -100))]), cv2.COLOR_LAB2BGR)
rng = np.random.default_rng(3).normal(0, .0035, l.shape).astype(np.float32)[..., None]   # 계단 무늬 방지
cv2.imwrite(sys.argv[2], (np.clip(out + rng, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
