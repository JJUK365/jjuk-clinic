"""내려받은 원본 두 장을 쓸 크기로 줄인다.
hill-original.jpg : 대나무 산비탈 (Bi2Nb9O3 Zhang, Unsplash xwY4N3SxCjM, 11656x8742) -> hill.png    5656x4240
fir-original.jpg  : 안개 낀 전나무 산골 (Marita Kavelashvili, Unsplash ugnrXk1129g, 4288x2848) 의 위쪽 2571줄 -> fir_raw.png 4242x2544"""
import cv2,numpy as np
a=cv2.imread('hill-original.jpg');cv2.imwrite('hill.png',cv2.resize(a[:8740],(5656,4240),interpolation=cv2.INTER_AREA))
b=cv2.imread('fir-original.jpg');cv2.imwrite('fir_raw.png',cv2.resize(b[:2571,:4287],(4242,2544),interpolation=cv2.INTER_AREA))
