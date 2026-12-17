"""대나무 숲 사진을 아침 빛이 드는 느낌으로 밝힌다(첫 화면 영상의 원본).
사용: python3 scripts/brighten-bamboo.py <원본> <결과> [밝기 0~1, 기본 0.6]"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else .6
img = cv2.imread(src); H, W = img.shape[:2]
# 1) 중간 톤을 들어 올리고 가장 어두운 곳은 남겨 깊이를 지킨다
x = np.arange(256) / 255.0
g = x ** (1 - .46 * k); curve = np.clip((g * (1 + .06 * k)) * 255, 0, 250).astype(np.uint8)
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); l, a, b = cv2.split(lab)
l = cv2.LUT(l, curve)
# 2) 회색 기를 덜고 연둣빛으로: a(초록)와 b(노랑)를 조금 옮긴다
sc = lambda c, gain, sh: np.clip((np.arange(256) - 128) * gain + 128 + sh, 0, 255).astype(np.uint8)
a = cv2.LUT(a, sc(a, 1 + .45 * k, -3.2 * k)); b = cv2.LUT(b, sc(b, 1 + .35 * k, 7.5 * k))
img = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
# 3) 위쪽 가운데에서 번지는 부드러운 햇빛(1/8 크기로 계산해 스크린 합성)
h, w = H // 8, W // 8
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx = xx / w - .52; yy = yy / h + .05
glow = np.exp(-((xx / .30) ** 2 + (yy / .62) ** 2)) * .42 * k
glow = cv2.resize(cv2.merge([glow * .80, glow * .97, glow]).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
g8 = (np.clip(glow, 0, 1) * 255).astype(np.uint8)
img = 255 - cv2.multiply(255 - img, 255 - g8, scale=1 / 255)
cv2.imwrite(out, img, [cv2.IMWRITE_JPEG_QUALITY, 88])
