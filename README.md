# 쭉한의원 홈페이지

공개 홈페이지: https://jjuk365.github.io/jjuk-clinic/

“다시, 편안하게. 아픔 없이 쭉.”을 중심으로 구성한 반응형 홈페이지입니다. 화면은 짙은 초록 한 계열과 흰색, 종이색으로 구성합니다. 의료진 상세 약력, 진료 안내, 소개 팝업, 예약 절차 미리보기가 동작합니다.

## 실행

Node.js 22 이상에서 별도 패키지 설치 없이 실행합니다.

```sh
npm run dev
```

표시되는 로컬 주소로 접속합니다. `index.html`을 파일로 직접 열면 ES 모듈이 제한되므로 개발 서버를 이용합니다.

```sh
npm run check
npm test
npm run build
```

`dist/`가 배포 결과입니다. 경로는 상대경로이며, GitHub 프로젝트 Pages의 저장소 이름 하위 경로에서도 동작합니다. 진료 상세 화면은 `#pain/back`처럼 해시 경로를 사용하므로 새로고침에도 별도 서버 설정이 필요 없습니다.

서버 없이 열어볼 수 있는 단일 HTML은 `npm run preview:file`로 만듭니다. `preview.html`에 현재 코드, 스타일, 로고, 사진이 함께 담깁니다. 다른 경로로 내보내려면 `npm run preview:file -- /원하는/경로/홈페이지.html`을 사용합니다. 실제 예약 서버와 외부 글꼴·영상 주소는 인터넷 연결이 필요합니다.

## GitHub Pages

1. 저장소 기본 브랜치를 `main`으로 지정하고 코드를 올립니다.
2. 저장소 **Settings → Pages → Build and deployment → Source → GitHub Actions**를 선택합니다.
3. **Actions → Check and deploy GitHub Pages → Run workflow**를 실행합니다. 이후 `main`에 push할 때마다 검사와 배포가 자동 실행됩니다.
4. 배포 작업에 표시되는 URL에서 홈페이지를 확인합니다.

GitHub Free에서는 공개 저장소에 Pages를 사용할 수 있습니다. 비공개 저장소의 Pages 지원은 계정 플랜에 따라 달라집니다. 공개 저장소에는 환자 정보, 개인 이력서 원문, 비밀키를 올리지 마세요.

## 내용과 색상 바꾸기

`src/clinic-config.js`에서 전화, 주소, 카카오 채널, 운영시간, 비급여, 영상, 색상을 수정합니다. 개원 전 미확정 정보는 빈 값으로 두었습니다. `theme`은 `lime`, `orange`, `sky` 중 하나입니다. 세 색의 동일 구성 비교는 `/docs/colors.html`에서 볼 수 있습니다. 비교 페이지는 검색을 차단하며 환자용 메뉴에 노출하지 않습니다.

브랜드 색상은 `assets/theme.css`, 전체 레이아웃은 `assets/site.css`, 화면 규칙(초록·라임 브랜드 면, 흰 바탕과 연한 회녹색, 12px 둥근 사진·카드, 알약 버튼, 메가 메뉴, 오른쪽 바로가기, 위치 표시줄, 휴대폰 아래 행동 줄, 서체·움직임)은 `assets/clinic.css`, 가장 나중에 적용되는 차분한 초록 화면(색, 명조 첫 문장, 엇갈린 사진 줄, 스크롤 움직임)은 `assets/calm.css`, 본문과 약력은 `src/app.js`에 있습니다. 확정 조합은 라임 `#C3E85A`, 짙은 초록 `#243D2B`, 아이보리 `#F7F8EF`입니다. 라임은 강조용이고 작은 글씨에는 짙은 초록을 사용합니다.

슬로건은 “진심 어린 건강 관리, 쭉.”입니다. 흰 배경·검은 로고 파일은 `assets/brand/jjuk-wordmark-black-on-white.png`에 마련했습니다.

홈페이지 화면(머리글·첫 화면·바닥글)은 붓으로 그은 대나무 줄기 심볼(`assets/brand/jjuk-stem-brush.svg`)과 명조 글자 로고를 씁니다(`src/app.js`의 `brandStem`, `brandWordmark`). 아래 둥근 로고는 간판·인쇄용 원본으로 보관합니다.

앞서 제작한 둥근 텍스트 로고를 `assets/brand/jjuk-wordmark.png`로 정리했습니다. 투명 이미지의 형태를 CSS 마스크로 사용해 상단·첫 화면·소개 팝업·푸터의 로고를 같은 형태와 정확한 지정색으로 표시합니다. `/docs/brand.html`에서 최종 컬러 적용안을 볼 수 있습니다.

## 사진

원장 사진은 의료진 소개(홈 한 곳, 의료진 페이지 한 곳)에만 씁니다. 이때 프로필 사진의 벽을 왼쪽으로 넓힌 `assets/images/main-side.jpg`를 써서 원장이 사진 오른쪽에 서도록 했습니다(원본은 `main.jpg`). 홈 소개의 ‘구겨진 자리를 펴듯, 바르게’ 사진(`assets/images/chuna-treatment.jpg`)은 원장의 실제 추나 진료 사진이며, 손과 환자의 등 위주로 자르고 가운에 있던 다른 병원 로고를 지웠습니다. 나머지는 `assets/images/mood/`의 사물·공간·손 사진이며 Canva 이미지 생성으로 만든 연출 이미지입니다(대나무 사진 `hero`·`bamboo`만 실제 사진). 대기 공간·치료실 사진은 실제 한의원이 아니라 구상 이미지이므로, 홈에 그 사실을 적어 두었습니다. 개원 후 같은 파일 이름으로 실제 사진을 덮어쓰면 바로 바뀝니다. 화면 가득 쓰는 일곱 장(hero·bamboo·pain·road·herb·posture·lobby)은 가로 2880의 큰 판 `이름-lg`가 함께 있으니 두 파일을 모두 바꿔야 합니다.

영상은 첫 화면 한 편입니다(`jjuk-hero-*`). 멀리서 내려다본 푸른 대나무 산골짜기로, 대나무 숲 너머로 안개 낀 전나무 비탈이 양 갈래로 열립니다. 실제 사진 두 장(대나무 산비탈은 Bi2Nb9O3 Zhang, [Unsplash](https://unsplash.com/photos/dense-green-bamboo-forest-xwY4N3SxCjM), 뒤쪽 전나무 비탈은 Marita Kavelashvili, [Unsplash](https://unsplash.com/photos/aerial-photo-of-green-trees-ugnrXk1129g), 둘 다 상업적 이용 가능)을 겹쳐 만든 장면이라 실제로 있는 한 곳의 풍경은 아닙니다(`scripts/ridge-film/`). 16초 반복 영상이며, 색을 다듬고 안개와 바람에 흔들리는 움직임을 만들어 넣었습니다. 첫 장면 사진(`assets/images/mood/`의 `hero.webp`, `hero-tall.webp`)을 먼저 보여 주고, 영상이 재생되면 같은 장면에서 그대로 이어집니다. 하위 페이지 위쪽의 대나무 사진(`bamboo.webp`)은 같은 숲 사진 앞에 다른 실제 사진(Clement Souchet, [Unsplash](https://unsplash.com/photos/juVccM81b_E), 상업적 이용 가능)에서 오린 대나무 줄기를 몇 그루만 세운 것으로, 글자가 놓이는 가운데는 비웠습니다. 폭 860px 이하 화면에는 따로 짠 `bamboo-tall.webp`를 씁니다(`scripts/ridge-film/banner.py`).

영상은 화면에 맞춰 세 가지 크기로 둡니다. 고해상도 화면은 `4k`(가로 3840), 일반 모니터는 `2k`(가로 1920), 휴대폰과 세워 든 태블릿은 `tall`(세로판)입니다. 모두 1초 30장입니다. 크기마다 AV1판과 HEVC판이 있고, 기기가 하드웨어로 부드럽게 틀 수 있는 판을 골라 씁니다. 큰 판이 버거운 기기는 `2k`판으로 내려갑니다(`src/app.js`의 `filmList`, `loadFilm`). 동작 줄이기 설정이나 데이터 절약 모드에서는 사진만 보이고, 오른쪽 아래 버튼으로 영상을 멈추거나 다시 틀 수 있습니다. 사이트에 처음 들어오면 산과 대나무 숲이 옅은 안개 너머로 보이다가, 7초쯤에 걸쳐 안개가 바람에 밀려 걷히면서 또렷해집니다. 영상이 아니라 위에 덮은 안개(`.hero-dawn`)가 걷히는 것이라, 시간과 처음의 짙기는 `assets/calm.css`의 `mistLift`(고르게 깔린 안개), `mistFar`·`mistNear`(흘러가는 안개 무리)에서 바꿉니다. 영상을 다시 만드는 방법은 `scripts/ridge-film/README.md`에, 줄기를 오리는 방법은 `scripts/grove-film/README.md`에 있습니다.

대나무 이야기 구획에는 사진이나 영상 대신 심볼 한 그루를 둡니다. 확정 로고의 세 마디(`assets/brand/jjuk-stem-brush.svg`)를 비율 그대로 붓으로 친 그림(`assets/images/mood/stem-ink.webp`)이 한지 결(`hanji.webp`) 위에 놓이고, 화면에 들어오면 아래 마디부터 한 칸씩 자랍니다. 두 그림은 `python3 scripts/symbol-ink/symbol_ink.py assets/images/mood`로 다시 만들 수 있습니다. 먹의 농담과 붓결은 그 안의 `draw`에서, 자라는 속도는 `assets/calm.css`의 `grove-grow`에서 바꿉니다.

실제 한의원 영상이 준비되면 `src/clinic-config.js`의 `video`에 파일 경로나 HTTPS 주소를 넣으면 첫 화면에서 대나무 영상 대신 소리 없이 재생됩니다. `columns`에 블로그 글을 넣으면 홈에 건강 칼럼 구획이 나타납니다.

예전 첫 화면 사진과 현장 영상 파일은 `assets/images`, `assets/videos`에 남아 있지만 화면에서는 쓰지 않습니다.

## 실제 예약 접수

현재는 **예약 절차 미리보기**입니다. 이름·전화는 예시값으로 고정되어 있고, 예약 요청은 저장하거나 전송하지 않습니다. 날짜와 시간 선택 기능만 작동합니다.

GitHub Pages는 정적 호스팅이므로 예약을 받으려면 별도의 HTTPS 접수 서버가 필요합니다. `booking.enabled`, `booking.endpoint`, `booking.replyHours`, `booking.privacyText`, 대표전화가 모두 설정돼야 실제 전송으로 바뀝니다. 서버는 이 사이트의 출처에 대해 CORS를 허용하고, `POST` JSON 요청을 처리해야 합니다. 성공 시 2xx, 실패 시 오류 응답을 반환합니다.

서버가 받는 필드는 `patient`, `phone`, `date`, `time`(HH:mm), `department`, `consent`이며 자동차보험 선택 시 `insurance`, `accidentDate`가 추가됩니다. 정확한 필드 이름은 `src/app.js`의 폼 `name` 속성을 함께 확인하세요. 서버에서 입력·영업시간·동의·중복 요청을 검증하고 접수 기록과 접근 권한을 관리해야 합니다. 브라우저의 시간 선택은 재고 예약이나 예약 확정을 의미하지 않습니다. 요청 후 담당자가 연락해 확정하는 흐름입니다.

예약 서버의 키를 프런트엔드 설정에 넣으면 공개됩니다. 키는 서버 쪽에서 관리해야 합니다.

## 공개 전 상태

개원 장소, 대표전화, 사업자 정보, 실제 운영시간, 비용은 확정 후 설정합니다. 현재 `index.html`은 `noindex, nofollow`로 검색 노출을 막고 있습니다. 정보 확정 후 필요에 따라 변경하세요. 서체는 Pretendard Variable(SIL OFL 1.1)을 `assets/fonts/pretendard/`에 담아 직접 제공하므로 외부 서체 서비스에 연결하지 않습니다. 화면에 필요한 글자 묶음만 내려받으며, 불러오지 못하면 시스템 한글 서체로 표시합니다.

사진·성명·브랜드는 쭉한의원 홈페이지에 사용하도록 제공된 자료입니다. 제3자의 재사용을 허용하는 오픈소스 라이선스는 부여하지 않았습니다.
