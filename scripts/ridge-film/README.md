# 첫 화면 영상, 대나무 이야기 영상, 하위 페이지 위쪽 사진

홈 첫 화면(`assets/videos/jjuk-hero-*`, `assets/images/mood/hero*.webp`), 첫 화면이 열릴 때 걷히는 안개(`mist.webp`), 대나무 이야기 구획(`jjuk-grove-*`, `grove*.webp`), 그리고 하위 페이지 위쪽 사진(`bamboo*.webp`)을 만드는 폴더입니다. 홈페이지를 쓰는 데는 필요 없고, 영상을 고칠 때만 씁니다.

**사진 출처** (모두 Unsplash License: 상업적 이용과 수정 가능, 출처 표기 의무 없음)
- 대나무 산비탈: Bi2Nb9O3 Zhang, 황산 — https://unsplash.com/photos/dense-green-bamboo-forest-xwY4N3SxCjM (11656×8742)
- 안개 낀 전나무 산골: Marita Kavelashvili, 조지아 아자라 — https://unsplash.com/photos/aerial-photo-of-green-trees-ugnrXk1129g (4288×2848)
- 마디가 보이는 대나무 줄기(대나무 이야기): Clement Souchet — https://unsplash.com/photos/juVccM81b_E. 줄기를 오리는 방법은 `../grove-film/`

**사진과 다른 점** 모두 실제 사진을 겹쳐 만든 합성 장면입니다. 실제로 있는 한 곳의 풍경이 아닙니다.
- 첫 화면의 뒤쪽은 전나무 산골 사진이고, 하얗게 마른 나무 몇 그루를 지웠습니다. 앞쪽 양옆의 대나무 숲은 산비탈 사진에서 나무를 통째로 골라 능선 모양으로 겹쳤습니다.
- 대나무 이야기는 첫 화면과 같은 산비탈 사진을 가까이서 본 자리에, 다른 사진에서 오린 대나무 줄기를 양옆에 세웠습니다. 하위 페이지 위쪽 사진도 같은 방법으로, 줄기를 두세 그루만 세웠습니다.
- 색을 맑은 초록으로 맞추고, 옅은 안개(첫 화면만)와 바람에 흔들리는 움직임을 더했습니다.

| 장면 | 쓰는 곳 | 크기 |
|---|---|---|
| `film.py wide` | 첫 화면: PC, 눕힌 태블릿 | 3840×2016, 1초 30장, 16초 반복 |
| `film.py tall` | 첫 화면: 휴대폰, 세워 든 태블릿 | 1296×2356, 1초 30장, 16초 반복 |
| `story_film.py wide` | 대나무 이야기: PC, 태블릿 | 3200×1440, 1초 30장, 16초 반복 |
| `story_film.py tall` | 대나무 이야기: 휴대폰 | 1296×1440, 1초 30장, 16초 반복 |
| `banner.py` | 하위 페이지 위쪽 사진: PC, 폭 860px 이하 | 2880×720(과 1920×480), 1640×936, 사진 |

## 다시 만드는 순서

필요한 것: Python(`opencv-python`, `numpy`, `Pillow`, `scikit-image`, `torch`), gcc, ffmpeg(libx265, libsvtav1). `lama.py`, `drunet.py`, `safeload.py`는 `../grove-film/`에 있고, 모델 `big-lama.pt`와 `drunet_color.pth`는 따로 받아 같은 폴더에 둡니다.

1. 원본 두 장을 `hill-original.jpg`, `fir-original.jpg`로 저장하고 `python3 photos.py`로 쓸 크기(`hill.png`, `fir_raw.png`)로 줄입니다.
2. `python3 fir_clean.py`, `python3 fir_fix.py` : 전나무 사진의 잡티를 걷고 하얀 마른 나무를 지워 `fir_g.png`를 만듭니다.
3. `python3 crowns.py` : 산비탈 사진을 나무 덩이로 나눠 `crowns.npz`를 만듭니다. 능선을 오릴 때 나무가 잘리지 않습니다.
4. `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libridge.so ridge.c -lm`
5. `python3 film.py wide look 0 5 10` : 몇 장만 뽑아 봅니다. `HALF=1`을 붙이면 절반 크기로 빨리 봅니다.
6. `bash encode.sh` : 첫 화면 영상 여섯 개를 굽습니다. 결과는 `out/`에 나옵니다.
7. `python3 stills.py wide <폴더>`, `python3 stills.py tall <폴더>` : 첫 장면 사진을 저장합니다. 영상을 바꾸면 사진도 같이 바꿔야 처음에 화면이 튀지 않습니다.
8. `python3 veil.py wide <폴더>`, `python3 veil.py tall <폴더>` : 여는 장면의 안개를 만듭니다. 흘러가는 안개 무리는 `mist.webp`, 고르게 깔린 안개는 `wide.txt`와 `tall.txt`에 적히며 `assets/calm.css`의 `--mist-wide`, `--mist-tall`에 붙여 넣습니다.

대나무 이야기는 1, 4번에 이어 `../grove-film/`에서 만든 `sprites.pkl`을 이 폴더에 두고 `python3 story_film.py wide look 0 5`로 보고, `bash story_encode.sh`로 굽고, `python3 story_stills.py wide|tall <폴더>`로 사진을 저장합니다. 하위 페이지 위쪽 사진은 `python3 banner.py <폴더>` 한 번이면 세 장이 나옵니다.

## 자주 바꿀 곳

- 뒤쪽 전나무 골짜기의 자리(`scene.py`의 `SC`에 있는 `fir`): 배율과 왼쪽 위 자리. 세로 값을 키우면 산이 내려가 안개가 넓어지고, 줄이면 산이 올라옵니다.
- 구도(`scene.py`의 `SC`): 겹마다 사진의 배율과 놓는 자리, 능선이 지나는 점. `far`는 골짜기 안쪽, `mid`는 비탈을 따라 내려오는 가운데 능선, `near`는 앞 숲. 앞 숲의 자리는 `python3 search.py`가, 비탈을 따라 내려오는 능선의 자리는 `python3 search_slope.py`가 햇빛 받은 나무가 능선에 오는 곳을 찾아 줍니다.
- 색(`scene.py`의 `G`): 겹마다 희뿌연 기운을 빼는 정도 `v`, 밝기 `gain`, 채도 `sat`, 옅은 안개 `k`.
- 흔들림(`film.py`): 크기는 `AB`(뒤쪽 나무)·`AM`(가운데 능선)·`AN`(앞 숲), 바람이 부는 때는 `WIND`, 바람이 지날 때 잎이 밝아지는 정도는 `LIT`.
- 안개(`film.py`): 전체 짙기는 `MIST`, 전나무 골짜기에 차오르는 안개는 `PK`, 능선 앞에 깔리는 안개는 `PV`. `MIST=.6 python3 film.py wide look 0`처럼 바꿔 볼 수 있습니다.
- 대나무 이야기(`story_scene.py`의 `GS`): `bg`는 숲 사진에서 보이는 자리(왼쪽, 위, 폭), `st`는 줄기마다의 이름, 가로 자리(0~1), 크기, 좌우 뒤집기, 기울기, 밝기. 흔들림은 `story_film.py`의 `AB`(숲)·`AS`(줄기).
