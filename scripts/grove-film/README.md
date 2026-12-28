# 대나무 줄기 오리기

지금 홈페이지의 영상 두 편(첫 화면, 대나무 이야기)과 하위 페이지 위쪽 사진은 `../ridge-film/`에서 만듭니다. 이 폴더에서는 대나무 이야기와 하위 페이지 사진의 양옆에 세우는 줄기(`sprites.pkl`)를 오립니다.

실제 대나무 숲 사진 한 장에서 줄기 30개를 하나씩 오려 내고, 그 뒤 숲을 채운 다음, 줄기마다 따로 흔들어 만든 16초 반복 영상입니다. 줄기의 결과 마디는 사진에서 온 것이고, 새로 그려 넣은 무늬는 없습니다.

**사진 출처** Clement Souchet, Unsplash — https://unsplash.com/photos/juVccM81b_E (4928×3264, Unsplash License: 상업적 이용과 수정 가능, 출처 표기는 의무 아님). 원본 사진은 저장소에 넣지 않았습니다.

| 장면 | 쓰는 곳 | 크기 |
| --- | --- | --- |
| `mist`, `misttall` | 지난 첫 화면(대나무를 가까이서 본 안개 숲). 지금 첫 화면은 `../ridge-film/`이 만들며, 이 두 장면은 쓰지 않는다 | 3840×2016, 1296×2356 |
| `grove` | 지난 대나무 이야기 구획(줄기로 가득한 숲). 지금은 `../ridge-film/story_film.py`가 만들며, 이 장면은 쓰지 않는다 | 3200×1440, 1초 30장 |
| `banner` | 지난 하위 페이지 위쪽 사진(PC, 안개 속 대나무 몇 그루). 지금은 `../ridge-film/banner.py`가 만든다 | 2880×720 |
| `bannertall` | 지난 하위 페이지 위쪽 사진(폭 860px 이하) | 1640×936 |

안개와 색, 흔들림은 만들어 넣은 것입니다. 사진의 밝고 어두움과 결은 그대로 두고, 노란 초록만 차분한 세이지 쪽으로 돌렸습니다. 하위 페이지 사진은 줄기의 자리도 옮겼습니다(`film.py`의 `LAY`). 대나무 이야기는 사진 속 자리 그대로입니다.

첫 화면은 바람이 세 차례 지나가는 흔들림입니다. 줄기마다 고유한 빠르기가 있어(굵으면 느리고 가늘면 빠름) 바람을 받으면 휘었다가 저마다 다르게 돌아옵니다. 대나무 이야기는 그보다 잔잔하게, 일정한 물결로 흔들립니다.

## 다시 만들기

빈 폴더에 이 폴더의 파일을 복사하고 차례로 실행합니다. Python(OpenCV, NumPy, SciPy, PyTorch, Pillow), gcc, ffmpeg이 필요합니다. 신경망 가중치 `big-lama.pt`(배경 채우기, LaMa)와 `drunet_color.pth`(잡티 제거, [KAIR](https://github.com/cszn/KAIR/releases/tag/v1.0))는 크기 때문에 저장소에 넣지 않았으니 같은 폴더에 둡니다.

1. 위 사진을 원본 크기로 받아 왼쪽 565px을 잘라 내고 위에서 2320px까지만 남겨 `plate.png`(4363×2320)로 저장합니다.
2. `python3 clean.py` : 사진의 고감도 잡티를 걷어 냅니다(`a14.npy`, `a8.npy`).
3. `python3 layers.py` : 줄기 조각(`sprites.pkl`)과 줄기를 걷어 낸 배경(`back.png`)을 만듭니다. 대강의 윤곽은 `culms.py`, 실제 가장자리에 맞춘 선과 줄기마다의 초점은 `edges.npz`에 있습니다. 윤곽을 고쳤을 때만 `python3 snap.py`로 다시 맞춥니다.
4. `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libmist.so mist.c -lm`
5. `python3 film.py mist look 0 5 10` : 몇 장만 뽑아 봅니다. `python3 film.py mist check`는 줄기별 흔들림 크기와 빠르기를 보여 줍니다.
6. `bash encode.sh` : 그린 뒤 AV1판과 HEVC판으로 굽습니다. 홈페이지에 올릴 파일은 `out/`에 생깁니다.
7. `python3 stills.py mist <폴더>` : 첫 장면 사진을 저장합니다. 영상을 바꾸면 사진도 같이 바꿔야 처음에 화면이 튀지 않습니다(`assets/images/mood/`의 `hero*.webp`, `grove*.webp`, `bamboo*.webp`).

## 자주 바꿀 만한 값 (`film.py`)

- 첫 화면의 흔들림 크기: `Culm`의 `s.A2`와 장면별 `amp`. 빠르기: `f0`(1초에 흔들리는 횟수). 바람이 부는 때와 세기: `WIND`의 `_gust(몇 초에, 세기)`.
- 대나무 이야기의 흔들림: `s.A`와 `amp`, 빠르기 `K1,K2,K3`(16초 동안 흔들리는 횟수).
- 첫 화면의 줄기 자리와 잠긴 정도: `LAY`(가로 자리 0~1, 안개에 잠긴 정도 0~1, 좌우 뒤집기, 크기).
- 첫 화면의 안개: 전체 농도는 `FOG`(`FOG=.8 python3 film.py mist look 0`처럼 바꿔 봅니다), 땅에서 피어오르는 안개는 `GND`, 높이별 밝기는 `_R`, 뒤 숲을 덮는 정도는 `TB_`, 흐르는 무늬와 빠르기는 `FN`, 앞을 스쳐 가는 안개 무리는 `wisp`.
- 걷힌 숲(대나무 이야기)의 옅은 공기: 줄기는 `HSC`, 뒤 숲은 `B0`, 색은 그 아래 `MC`.
- 또렷함: `crisp`. 색: 사진에서 가져오는 색의 양은 `SATC`(줄기)와 `SATY`(잎), 세이지색 물은 `TINT`와 `DES`. 밝기와 대비: `GAM`, `CON`.
- 보이는 자리: `SCENES`의 `x0`, `y0`, `w`.
