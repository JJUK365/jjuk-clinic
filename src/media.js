// 원장 사진은 의료진 소개에만 쓰고, 나머지는 사물·공간·손 사진(assets/images/mood)을 씁니다.
export const media = {
  main: new URL('../assets/images/main.jpg', import.meta.url).href,
  // 같은 프로필 사진의 벽을 왼쪽으로 넓혀 원장이 화면 오른쪽에 서도록 한 판(홈·의료진 페이지)
  mainSide: new URL('../assets/images/main-side.jpg', import.meta.url).href,
  // 원장의 실제 추나 진료 사진(얼굴은 빼고 손과 환자 등 위주로 자름, 가운의 다른 병원 로고는 지움)
  chuna: new URL('../assets/images/chuna-treatment.jpg', import.meta.url).href,
  bamboo: new URL('../assets/images/mood/bamboo.jpg', import.meta.url).href,
  // 첫 화면: 대나무 사진에 안개가 흐르고 대나무 끝이 살짝 흔들리는 16초 반복 영상(넓은 화면 16:9, 휴대폰 세로)
  heroFilm: new URL('../assets/videos/jjuk-hero-bamboo.mp4', import.meta.url).href,
  heroFilmTall: new URL('../assets/videos/jjuk-hero-bamboo-tall.mp4', import.meta.url).href,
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
  bambooLg: new URL('../assets/images/mood/bamboo-lg.jpg', import.meta.url).href,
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
