"""대나무 숲 사진의 색을 맞춘다(첫 화면 사진과 영상의 원본).
사용: python3 scripts/grade-bamboo.py <원본> <결과>
- 형광빛 연두를 차분한 초록으로 누르고, 그늘은 조금 들어 올린다. 가장 어두운 곳은 남겨 맑게 보이게 한다.
- 줄기와 잎의 윤곽을 또렷하게 한다. 흰빛을 덧씌우지 않는다(뿌옇게 보이는 원인)."""
import sys, cv2, numpy as np
img = cv2.imread(sys.argv[1])
if img.shape[:2] != (1080, 1920): img = cv2.resize(img, (1920, 1080), interpolation=cv2.INTER_CUBIC)
l, a, b = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2LAB))
x = np.arange(256) / 255.0
l = cv2.LUT(l, np.clip((x + .85 * x * (1 - x) ** 2) * 255, 0, 255).astype(np.uint8))
a = cv2.LUT(a, np.clip((np.arange(256) - 128) * .80 + 127, 0, 255).astype(np.uint8))
b = cv2.LUT(b, np.clip((np.arange(256) - 128) * .62 + 129, 0, 255).astype(np.uint8))
l = cv2.addWeighted(l, 1.55, cv2.GaussianBlur(l, (0, 0), 1.4), -.55, 0)
cv2.imwrite(sys.argv[2], cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 84])
