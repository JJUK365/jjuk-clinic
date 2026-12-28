// 원장 사진은 의료진 소개에만 쓰고, 나머지는 사물·공간·손 사진(assets/images/mood)을 씁니다.
export const media = {
  main: new URL('../assets/images/main.jpg', import.meta.url).href,
  // 같은 프로필 사진의 벽을 왼쪽으로 넓혀 원장이 화면 오른쪽에 서도록 한 판(홈·의료진 페이지)
  mainSide: new URL('../assets/images/main-side.jpg', import.meta.url).href,
  // 원장의 실제 추나 진료 사진(얼굴은 빼고 손과 환자 등 위주로 자름, 가운의 다른 병원 로고는 지움)
  chuna: new URL('../assets/images/chuna-treatment.jpg', import.meta.url).href,
  // 하위 페이지 위쪽의 대나무 숲 사진
  bamboo: new URL('../assets/images/mood/bamboo.webp', import.meta.url).href,
  // 첫 화면 영상의 첫 장면(대나무 숲 너머 안개 낀 전나무 골짜기). 휴대폰은 세로로 자른 판을 씁니다.
  heroStill: new URL('../assets/images/mood/hero.webp', import.meta.url).href,
  heroStillTall: new URL('../assets/images/mood/hero-tall.webp', import.meta.url).href,
  // 첫 화면이 열릴 때 스쳐 지나가는 안개(투명한 그림, scripts/ridge-film/veil.py)
  mist: new URL('../assets/images/mood/mist.webp', import.meta.url).href,
  // 영상 두 편: 첫 화면(scripts/ridge-film의 film.py), 대나무 이야기(같은 폴더의 story_film.py). 바람에 흔들리는 16초 반복 영상입니다.
  // 4k·3k: 고해상도 화면, 2k: 일반 모니터, Tall: 휴대폰. 각각 HEVC판과 AV1판이 있고 기기가 부드럽게 트는 쪽을 고릅니다(app.js filmList, loadFilm).
  heroFilm4kHevc: new URL('../assets/videos/jjuk-hero-4k-hevc.mp4', import.meta.url).href,
  heroFilm4kAv1: new URL('../assets/videos/jjuk-hero-4k-av1.mp4', import.meta.url).href,
  heroFilm2kHevc: new URL('../assets/videos/jjuk-hero-2k-hevc.mp4', import.meta.url).href,
  heroFilm2kAv1: new URL('../assets/videos/jjuk-hero-2k-av1.mp4', import.meta.url).href,
  heroFilmTallHevc: new URL('../assets/videos/jjuk-hero-tall-hevc.mp4', import.meta.url).href,
  heroFilmTallAv1: new URL('../assets/videos/jjuk-hero-tall-av1.mp4', import.meta.url).href,
  groveFilm3kHevc: new URL('../assets/videos/jjuk-grove-3k-hevc.mp4', import.meta.url).href,
  groveFilm3kAv1: new URL('../assets/videos/jjuk-grove-3k-av1.mp4', import.meta.url).href,
  groveFilm2kHevc: new URL('../assets/videos/jjuk-grove-2k-hevc.mp4', import.meta.url).href,
  groveFilm2kAv1: new URL('../assets/videos/jjuk-grove-2k-av1.mp4', import.meta.url).href,
  groveFilmTallHevc: new URL('../assets/videos/jjuk-grove-tall-hevc.mp4', import.meta.url).href,
  groveFilmTallAv1: new URL('../assets/videos/jjuk-grove-tall-av1.mp4', import.meta.url).href,
  groveStill: new URL('../assets/images/mood/grove.webp', import.meta.url).href,
  groveStillTall: new URL('../assets/images/mood/grove-tall.webp', import.meta.url).href,
  pain: new URL('../assets/images/mood/pain.jpg', import.meta.url).href,
  road: new URL('../assets/images/mood/road.jpg', import.meta.url).href,
  herb: new URL('../assets/images/mood/herb.jpg', import.meta.url).href,
  posture: new URL('../assets/images/mood/posture.jpg', import.meta.url).href,
  rope: new URL('../assets/images/mood/rope.jpg', import.meta.url).href,
  linen: new URL('../assets/images/mood/linen.jpg', import.meta.url).href,
  path: new URL('../assets/images/mood/path.jpg', import.meta.url).href,
  tea: new URL('../assets/images/mood/tea.jpg', import.meta.url).href,
  scan: new URL('../assets/images/mood/scan.jpg', import.meta.url).href,
  hands: new URL('../assets/images/mood/hands.jpg', import.meta.url).href,
  stretch: new URL('../assets/images/mood/stretch.jpg', import.meta.url).href,
  lobby: new URL('../assets/images/mood/lobby.jpg', import.meta.url).href,
  room: new URL('../assets/images/mood/room.jpg', import.meta.url).href,
  vase: new URL('../assets/images/mood/vase.jpg', import.meta.url).href,
  tea2: new URL('../assets/images/mood/tea2.jpg', import.meta.url).href,
  herb2: new URL('../assets/images/mood/herb2.jpg', import.meta.url).href,
  // 화면 가득 쓰는 사진의 큰 판(가로 2880). 작은 판과 함께 내보내고 화면 크기에 맞는 쪽을 브라우저가 고른다
  heroStillLg: new URL('../assets/images/mood/hero-lg.webp', import.meta.url).href,
  bambooLg: new URL('../assets/images/mood/bamboo-lg.webp', import.meta.url).href,
  bambooTall: new URL('../assets/images/mood/bamboo-tall.webp', import.meta.url).href,
  painLg: new URL('../assets/images/mood/pain-lg.jpg', import.meta.url).href,
  roadLg: new URL('../assets/images/mood/road-lg.jpg', import.meta.url).href,
  herbLg: new URL('../assets/images/mood/herb-lg.jpg', import.meta.url).href,
  postureLg: new URL('../assets/images/mood/posture-lg.jpg', import.meta.url).href,
  lobbyLg: new URL('../assets/images/mood/lobby-lg.jpg', import.meta.url).href,
  // 원장 논문 원본 PDF의 첫 장(제목·저자·초록 부분만 자름)
  paperBmj: new URL('../assets/images/papers/bmj-open.jpg', import.meta.url).href,
  paperNutrients: new URL('../assets/images/papers/nutrients.jpg', import.meta.url).href,
  paperIct: new URL('../assets/images/papers/integr-cancer-ther.jpg', import.meta.url).href
};
