export const media = {
  main: new URL('../assets/images/main.jpg', import.meta.url).href,
  profile: new URL('../assets/images/profile.jpg', import.meta.url).href,
  training: new URL('../assets/images/msu-completion.jpg', import.meta.url).href,
  education: new URL('../assets/images/clinical-education.jpg', import.meta.url).href,
  story: new URL('../assets/videos/jjuk-clinic-story.mp4', import.meta.url).href,
  storyPoster: new URL('../assets/images/jjuk-clinic-story-poster.jpg', import.meta.url).href,
  // 휴대폰 세로 화면용 9:16 영상
  storyTall: new URL('../assets/videos/jjuk-clinic-story-tall.mp4', import.meta.url).href,
  storyTallPoster: new URL('../assets/images/jjuk-clinic-story-tall-poster.jpg', import.meta.url).href,
  // 첫 화면 사진(4:5)과 '먼저 확인하고' 구획 사진. 원본은 AI 업스케일 후 잘라 낸 실제 진료·연수 사진입니다.
  heroPhoto: new URL('../assets/images/jjuk-hero-photo.jpg', import.meta.url).href,
  checkPhoto: new URL('../assets/images/jjuk-check-photo.jpg', import.meta.url).href
};
