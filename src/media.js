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
  // 첫 화면 배경 영상(자막 없음). 넓은 화면 16:9, 휴대폰 세로 화면 9:16
  hero: new URL('../assets/videos/jjuk-hero.mp4', import.meta.url).href,
  heroPoster: new URL('../assets/images/jjuk-hero-poster.jpg', import.meta.url).href,
  heroTall: new URL('../assets/videos/jjuk-hero-tall.mp4', import.meta.url).href,
  heroTallPoster: new URL('../assets/images/jjuk-hero-tall-poster.jpg', import.meta.url).href
};
