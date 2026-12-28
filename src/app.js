import {clinic} from './clinic-config.js';
import {media} from './media.js';
import {koreaNow,availableHours,firstBookDate} from './scheduling.js';
document.documentElement.dataset.theme=['lime','orange','sky'].includes(clinic.theme)?clinic.theme:'lime';


// Symptom descriptions are grouped in the same order as their hub cards.
const departments = {
  pain: {name:'통증·재활', en:'Pain & Rehabilitation', icon:'spine', home:'허리와 관절이\n자꾸 아파요', desc:'허리 · 목 · 어깨 · 무릎 · 골반 · 손목 · 발목', intro:'어디를 움직일 때 가장 불편한가요?', action:'통증·재활 상담'},
  accident: {name:'교통사고', en:'Traffic Accident', icon:'car', home:'사고 뒤 몸이\n불편해요', desc:'사고 후 목·허리 통증 · 두통 · 저림', intro:'사고 뒤 달라진 몸 상태를 알려주세요.', action:'교통사고 상담'},
  herbal: {name:'체질', en:'Herbal Medicine', icon:'herb', home:'기운이 없고\n잠이 달라졌어요', desc:'자율신경 실조증 · 불면증 · 여성 질환 · 갱년기', intro:'요즘 가장 달라진 일상은 무엇인가요?', action:'체질 상담'},
  rehab: {name:'체형·운동재활', en:'Posture & Exercise Rehab', icon:'figure', home:'자세가 자꾸 무너지고\n운동이 겁나요', desc:'자세 교정 · 운동 복귀 · 재발 관리', intro:'어떤 움직임으로 돌아가고 싶으신가요?', action:'체형·운동재활 상담'}
};
// id, card label, page title, scope, illustration, example, patient's words,
// clinical explanation, four prompts for the consultation.
const topics = {
pain:[
['back','허리','허리가 아프고, 다리가 저려요','만성 요통 · 허리 디스크 · 척추관협착','spine','박은경 님 · 57세','장을 보다가 다리가 저려서, 어디 앉을 곳부터 찾아요.','허리에서 다리로 이어지는 통증은 신경 자극과 관련되기도 합니다. 걷기 전후의 변화와 다리 힘·감각을 살피고, 필요하면 추가 영상검사를 안내합니다.','걸으면 종아리가 저려요|잠시 앉으면 걷기가 편해져요|한쪽 엉덩이부터 다리로 당겨요|오래 서서 일하기가 힘들어요'],
['neck','목','목이 뻐근하고, 팔이 저려요','만성 목 통증 · 거북목 · 목 디스크','neck','이정혜 님 · 53세','고개를 돌릴 때 팔까지 찌릿해서 운전할 때마다 신경 쓰여요.','목 주변 근육과 신경, 어깨의 문제가 비슷한 통증으로 느껴지기도 합니다. 목을 움직여 증상이 달라지는지 보고 팔의 힘과 손끝 감각을 확인합니다.','고개를 돌리면 팔까지 찌릿해요|책상 앞에 오래 앉기가 힘들어요|팔을 올리면 느낌이 달라져요|어느 손가락이 저린지 구분돼요'],
['shoulder','어깨','어깨가 뻣뻣하고, 안 올라가요','오십견 · 회전근개 · 자세성 통증','shoulder','이경희 님 · 63세','머리를 감으려고 팔을 들면 어깨가 중간에서 딱 멈춰요.','팔을 스스로 올릴 때와 도움을 받아 올릴 때의 범위를 비교합니다. 힘줄 문제를 의심하면 초음파로 회전근개(어깨를 감싸는 힘줄)의 상태를 살피기도 합니다.','선반에서 그릇을 꺼내기 어려워요|등 뒤로 손을 보내기 힘들어요|아픈 쪽으로 누우면 잠이 깨요|팔을 올리는 중간에 특히 아파요'],
['knee','무릎','무릎이 시큰하고, 계단이 겁나요','퇴행성 무릎 관절염 · 반월상연골 · 슬개골 주변 통증','knee','정미숙 님 · 56세','계단을 내려갈 때마다 무릎이 시큰해서 난간부터 잡아요.','무릎 통증은 관절뿐 아니라 허벅지 힘과 골반, 발목의 움직임과도 관련됩니다. 붓기와 굽혀지는 범위, 걸음걸이를 살피고, 초음파로 무릎에 찬 물과 힘줄을 확인합니다. 필요하면 추가 영상검사를 안내합니다.','계단을 내려갈 때 더 아파요|앉았다 일어설 때 뻣뻣해요|쪼그려 앉기가 힘들어요|오래 걸으면 무릎이 부어요'],
['pelvis','골반','골반이 틀어진 느낌이에요','좌우 불균형 · 출산 후 변화','pelvis','한수민 님 · 29세','아이를 안고 서 있으면 한쪽 골반만 묵직해져요.','좌우가 다르게 느껴지는 데에는 근력과 관절 움직임도 영향을 줄 수 있습니다. 서 있을 때, 걸을 때, 한 발로 체중을 지탱할 때의 차이를 살핍니다.','한쪽 다리에 기대 서게 돼요|계단에서 골반이 불편해요|아이를 안으면 한쪽만 무거워요|한쪽으로 누울 때 더 아파요'],
['wrist','손목','손목을 쓰면 시큰거려요','손목 과사용 · 손끝 저림','wrist','김도현 님 · 33세','마우스를 오래 쓰면 손목이 시큰한데, 요즘은 손끝도 저려요.','아픈 지점과 저린 손가락을 구분해 힘줄과 신경을 살핍니다. 필요한 경우 초음파로 손목 힘줄이나 신경 주변을 확인합니다.','병뚜껑을 돌리면 아파요|엄지를 움직이면 손목이 당겨요|밤에 손끝이 저려서 깨요|손으로 바닥을 짚기가 어려워요'],
['ankle','발목','발목이 시큰하고, 자꾸 접질려요','반복 염좌 · 만성 불안정','ankle','오지훈 님 · 35세','한 번 삐었던 발목이 울퉁불퉁한 길만 걸으면 다시 꺾여요.','반복해서 접질릴 때는 인대와 발목의 균형 조절 능력을 함께 살핍니다. 붓기와 체중을 싣는 능력에 따라 초음파나 다른 검사가 필요할 수 있습니다.','고르지 않은 길이 불안해요|발목 바깥쪽이 자주 부어요|방향을 바꾸다가 휘청거려요|오래 걸으면 발목이 시큰해요']
],
accident:[
['whiplash','목','사고 뒤 목이 뻣뻣하고 아파요','편타성 손상(충격으로 목이 앞뒤로 흔들린 뒤의 통증)','neck','운전자 · 46세','사고 난 날보다 다음 날 아침에 목을 돌리기가 더 힘들었어요.','충격의 방향, 머리를 부딪혔는지, 팔까지 증상이 이어지는지 묻습니다. 골절이나 신경 손상이 의심되면 추가 검사를 우선합니다.','고개를 돌릴 때 아파요|어깨까지 뻐근해요|아침에 더 뻣뻣해요|팔에 힘이 덜 들어가요'],
['after-back','허리','사고 뒤 허리가 계속 아파요','사고 후 허리 통증','spine','동승자 · 51세','차에서 내릴 땐 괜찮았는데, 의자에서 일어날 때 허리가 아파요.','충격 이후 생긴 통증인지, 이전 통증이 달라졌는지를 구분합니다. 허리의 압통과 다리 힘, 감각을 확인해 필요한 검사와 치료를 정합니다.','앉았다 일어날 때 아파요|엉덩이까지 묵직해요|오래 앉기가 힘들어요|사고 전과 아픈 위치가 달라요'],
['head','두통·어지럼','사고 뒤 두통과 어지럼이 남아요','사고 후 두통 · 어지럼','head','동승자 · 38세','사고 뒤로 자꾸 어지러워서 어디부터 진료를 봐야 할지 모르겠어요.','머리를 부딪혔는지와 당시 기억, 구토, 복용 약을 먼저 확인합니다. 사고 후 두통과 어지럼은 뇌진탕 등 머리 손상 평가가 필요할 수 있습니다.','머리를 부딪힌 기억이 있어요|두통의 강도가 달라져요|화면을 보면 어지러워요|사고 당시가 잘 기억나지 않아요'],
['tingling','팔·다리','팔 · 다리가 저릿해요','사고 후 팔다리 저림','wrist','운전자 · 42세','사고 뒤 팔이 저린데 어느 손가락부터인지 잘 모르겠어요.','저림이 시작된 시점과 범위를 확인하고 좌우의 감각과 근력을 비교합니다. 새로 생긴 마비나 감각 소실은 응급 평가가 필요합니다.','한쪽 손끝이 저려요|팔에서 손으로 찌릿해요|다리 감각이 전과 달라요|물건을 쥐는 힘이 달라요'],
],
herbal:[
['autonomic','자율신경','검사는 괜찮다는데, 몸은 계속 불편해요','자율신경 실조증 · 두근거림 · 어지럼 · 소화불량','head','직장인 · 44세','가슴이 두근거리고 어지러워서 검사를 받았는데 이상이 없대요.','두근거림과 어지럼, 소화불량, 손발 냉증이 함께 나타나면 자율신경의 균형을 살펴봅니다. 심장이나 갑상선 질환, 빈혈로도 비슷한 증상이 생길 수 있어 그동안 받은 검사와 복용 약부터 확인합니다.','이유 없이 가슴이 두근거려요|일어설 때 핑 도는 느낌이 들어요|긴장하면 소화가 안 돼요|손발이 차거나 땀이 많이 나요'],
['insomnia','불면','누워도 잠이 안 오고, 자꾸 깨요','불면증 · 잦은 각성 · 새벽에 깨는 잠','moon','자영업 · 48세','새벽 세 시면 눈이 떠져서 아침까지 뒤척여요.','잠드는 데 걸리는 시간과 깨는 횟수, 낮의 피로를 함께 듣습니다. 통증이나 카페인, 복용 약이 잠을 방해하는지 확인하고, 코골이와 숨 멈춤이 있으면 수면검사를 먼저 안내합니다.','눕고 한참 지나야 잠들어요|새벽에 깨면 다시 못 자요|자고 나도 개운하지 않아요|수면제를 줄이고 싶어요'],
['women','여성 질환','생리 때마다 일상이 힘들어요','월경통 · 월경불순 · 산후 회복','pelvis','직장인 · 31세','생리 첫날은 진통제를 먹어도 일을 하기가 힘들어요.','통증이 시작된 시기와 월경 주기, 출혈량의 변화를 묻습니다. 자궁내막증이나 자궁근종처럼 원인 질환이 의심되면 산부인과 검사를 먼저 권하고, 그 결과에 맞춰 침과 한약 치료를 상의합니다.','생리통으로 일정을 미뤄요|주기가 들쑥날쑥해요|아랫배가 차고 묵직해요|출산 뒤 몸이 회복되지 않아요'],
['menopause','갱년기','갱년기','얼굴 열감 · 야간 발한 · 수면 변화','moon','직장인 · 52세','밤에 갑자기 더워서 이불을 걷어차고 나면 다시 잠들기 어려워요.','열감과 수면 변화는 갱년기에 겪을 수 있는 증상입니다. 월경 변화와 복용 약, 생활에 미치는 영향을 듣고 필요한 평가와 관리 방법을 논의합니다.','밤중에 땀 때문에 깨요|갑자기 얼굴이 달아올라요|월경 주기가 달라졌어요|수면 변화로 낮에 피곤해요'],
['gongjin','공진단','공진단','기력 저하 · 복용 적합성 상담','herb','직장인 · 49세','피곤해서 공진단을 생각 중인데 지금 먹는 약과 같이 먹어도 될까요?','피로의 경과와 복용 중인 약, 질환을 먼저 확인합니다. 공진단을 고려할 때는 개인의 건강 상태와 구성 약재를 함께 검토합니다.','충분히 쉬어도 피곤해요|다른 약을 여러 가지 먹어요|약재에 알레르기가 있어요|복용 방법과 비용이 궁금해요'],
['gyeongok','경옥고','경옥고','식욕과 컨디션 · 복용 상담','herb','보호자 · 54세','식사량이 줄어든 부모님께 드려도 될지 먼저 물어보고 싶어요.','식욕이나 체중이 달라졌다면 변화의 원인부터 살핍니다. 기존 질환과 혈당 관리 여부, 복용 약을 확인한 뒤 처방을 논의합니다.','식사량이 전보다 줄었어요|최근 체중이 변했어요|혈당을 관리하고 있어요|부모님의 복용약이 걱정돼요'],
['prescription','체질 상담','체질 맞춤 처방','생활 리듬 · 복용 약 · 처방 상담','herb','교대 근무자 · 41세','끼니와 잠이 들쑥날쑥한데 어디서부터 이야기하면 좋을까요?','수면, 소화, 식사와 배변의 변화를 함께 살핍니다. 복용 약과 과거의 이상반응을 검토하고 목표에 따라 처방 여부를 정합니다.','소화가 편한 날이 드물어요|수면 시간이 일정하지 않아요|이미 복용하는 약이 있어요|한약 복용 뒤 불편했던 적이 있어요']
],
rehab:[
['posture','자세 교정','어깨가 말리고, 자세가 자꾸 무너져요','굽은 등 · 거북목 · 좌우 불균형','figure','직장인 · 39세','거울을 보면 어깨 높이가 다르고, 펴고 앉아도 금세 다시 굽어요.','서 있을 때와 움직일 때를 나눠 살핍니다. 굳은 곳과 힘이 덜 들어가는 곳을 찾아 추나로 움직임을 돕고, 자세를 버티는 근육을 쓰는 운동을 함께 정합니다.','어깨 높이가 다르게 보여요|오래 앉으면 등이 굽어요|바르게 앉으면 오히려 불편해요|신발이 한쪽만 닳아요'],
['return','운동 복귀','다친 뒤 운동을 다시 시작하고 싶어요','스포츠 손상 · 러닝 · 골프 · 헬스','ankle','러닝 동호인 · 42세','쉬면 괜찮은데 다시 뛰기만 하면 같은 자리가 아파요.','다친 부위의 회복 정도와 좌우 힘, 균형을 비교합니다. 하던 운동의 동작을 살펴 강도와 거리를 단계별로 정하고, 통증이 달라지면 계획을 조정합니다.','쉬면 낫는데 운동하면 아파요|다친 쪽에 힘이 덜 들어가요|언제부터 뛰어도 되는지 궁금해요|대회나 라운딩을 앞두고 있어요'],
['recurrence','재발 관리','나았다 싶으면 또 아파요','되풀이되는 허리 · 목 · 관절 통증','spine','자영업 · 55세','치료받으면 편해지는데, 바쁜 철만 되면 다시 허리가 뭉쳐요.','언제, 어떤 일을 한 뒤 다시 아픈지 되짚습니다. 반복되는 동작과 근력, 체성분을 확인해 일하는 틈에 할 수 있는 운동과 피해야 할 자세를 정합니다.','한 해에 몇 번씩 같은 곳이 아파요|무거운 것을 들고 나면 도져요|운동을 해도 오래 못 가요|어떤 동작을 피해야 할지 모르겠어요'],
['consult','운동 상담','어떤 운동부터 할지 모르겠어요','통증이 있을 때 · 운동이 처음일 때','figure','주부 · 61세','운동하라는데 무릎도 허리도 아파서 무엇부터 해야 할지 모르겠어요.','아픈 곳과 앓고 있는 질환, 복용 약을 먼저 확인합니다. 지금 할 수 있는 동작부터 고르고, 집에서 혼자 할 수 있는지 함께 해 보며 정합니다.','운동을 해 본 적이 거의 없어요|걷기만 해도 되는지 궁금해요|영상을 따라 하다가 더 아팠어요|혈압이나 당뇨 약을 먹고 있어요']
]};
const careSteps={
pain:[['정밀 평가','움직임과 힘, 감각을 비교하고 필요한 검사를 고릅니다.'],['움직임 회복','필요시 섬세한 추나요법으로 적합한 움직임과 틀어짐을 교정합니다.'],['침·약침','침이나 약침으로 통증과 염증을 제어합니다.'],['일상 관리','올바른 동작을 바탕으로 건강한 일상으로 복귀합니다!']],
accident:[['손상 평가','충격 방향과 사고 뒤 달라진 증상을 확인합니다.'],['움직임 확인','골절과 신경 손상 가능성을 먼저 살핀 뒤 움직임을 평가합니다.'],['치료 상의','검사 결과에 따라 진료 의뢰나 침·추나 등 가능한 방법을 논의합니다.'],['경과 확인','수면과 활동량, 증상 변화를 보며 복귀 계획을 조정합니다.']],
herbal:[['생활 문진','수면, 식사, 증상의 시작과 변화를 듣습니다.'],['복용약 확인','질환과 복용 약, 알레르기, 임신 가능성을 확인합니다.'],['처방 상의','처방 여부와 약재, 예상 비용, 주의할 점을 설명합니다.'],['경과 확인','복용 뒤 불편감과 목표 증상의 변화를 확인합니다.']],
rehab:[['움직임 평가','서고 걷고 앉는 동작과 좌우 힘을 비교합니다.'],['체성분 확인','근육량과 좌우 균형을 재서 운동의 기준으로 삼습니다.'],['치료와 운동','굳은 곳은 추나와 침으로 풀고, 필요한 동작을 함께 익힙니다.'],['경과 확인','달라진 움직임을 보고 운동의 강도와 종류를 조정합니다.']]};

const iconPaths={
 arrow:'<path d="M4 12h15m-6-6 6 6-6 6"/>',back:'<path d="M20 12H5m6-6-6 6 6 6"/>',
 chev:'<path d="m9 5 7 7-7 7"/>',down:'<path d="m5 9 7 7 7-7"/>',menu:'<path d="M3 6h18M3 12h18M3 18h18"/>',close:'<path d="M5 5l14 14M19 5 5 19"/>',
 phone:'<path d="m8 3 3 5-2.5 2a12 12 0 0 0 5.4 5.4l2-2.4 5 3c.1 2.4-1.4 4.8-3.8 4.8C10.2 20.8 3.2 13.8 3.2 6.6 3.2 4.4 5.5 2.8 8 3Z"/>',
 chat:'<path d="M4 16C-1 7 7 3.5 12 3.5c6 0 9 3 9 7.3s-4.2 7.5-9.4 7.5H10l-5 3 .8-4.1Z"/><path d="M7.8 11h.5m3.5 0h.5m3.5 0h.5"/>',
 book:'<rect x="3.5" y="5" width="17" height="16" rx="2"/><path d="M7.5 3v4m9-4v4M4 10h16m-12 5h2m4 0h2"/>',
 pin:'<path d="M19.5 9.5C19.5 15.5 12 21 12 21S4.5 15.5 4.5 9.5a7.5 7.5 0 1 1 15 0Z"/><circle cx="12" cy="9.5" r="2.5"/>',
 clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
 home:'<path d="m2 11 10-8 10 8M5 9v11h14V9m-9 11v-7h4v7"/>',
 check:'<path d="m4 12 5 5L20 6"/>',plus:'<path d="M12 5v14M5 12h14"/>',info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.5"/>',
 north:'<path d="M5 18 18 5M7 5h11v11"/>',sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>'};
iconPaths.play='<path d="m9 5 11 7-11 7Z"/>';
iconPaths.pause='<path d="M8.5 5v14M15.5 5v14"/>';
iconPaths.receipt='<path d="M6 3h12v18l-3-2-3 2-3-2-3 2Z"/><path d="M9 8h6M9 12h6M9 16h3"/>';
function icon(name,size=20){return `<svg class="icon" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${iconPaths[name]||''}</svg>`;}
function oldMark(){return '<svg class="mark" viewBox="0 0 48 52" aria-hidden="true"><ellipse cx="20" cy="26" rx="13" ry="20" transform="rotate(-16 20 26)" fill="none" stroke="currentColor" stroke-width="2" opacity=".45"/><path fill="currentColor" fill-rule="evenodd" d="M30 4C20 4 13 13 13 26s6 22 16 22 17-9 17-22S40 4 30 4Zm-.4 2c6.7 0 10.5 7.5 10.5 20s-4 20.1-10.8 20.1S18.8 38.4 18.8 26 23 6 29.6 6Z"/></svg>';}
const spineSegments=Array.from({length:11},(_,i)=>{const y=18+i*6.1,x=48+Math.sin((i-2)*.54)*4.2,w=4.4+i*.25;return `<path d="M${x-w} ${y-1.2} q${w} 2.8 ${2*w} 0 l1.1 3.4 q-${w+1} 3 -${2*w+2} .2Z M${x-w} ${y} l-3.4 -1m${2*w+4.4} 1 2.9-1" />`}).join('');
const artPaths={
spine:`<path d="M38 7c-2 8-6 12-14 16-7 4-9 8-10 16m44-32c2 8 6 12 14 16 7 4 9 8 10 16M20 39c3 11 8 18 9 26 1 8-3 16-5 22m50-48c-4 11-8 18-9 26-1 8 3 16 5 22" opacity=".45"/>${spineSegments}<path d="m42 85 7 7 6-7"/>`,
car:'<path d="M9 61v-8c0-4 2-6 7-8l9-3 10-14c3-4 6-5 11-5h16c5 0 8 1 11 5l11 15 5 3c3 2 4 4 4 8v7H83m-15 0H36m-16 0H9"/><path d="m29 42 10-13h10v13Zm25-13h8c3 0 5 .6 7 3l7 10H54Zm-16 19h6m35 1h7M13 50h8"/><circle cx="28" cy="61" r="8"/><circle cx="75" cy="61" r="8"/><circle cx="28" cy="61" r="3"/><circle cx="75" cy="61" r="3"/><path d="M4 73h86M8 36h12M3 31h10m66-15 1-5m5 8 5-3" opacity=".55"/>',
herb:'<path d="M27 87c14-23 29-47 43-71M41 64c-15-2-20-14-19-29 14 4 23 15 19 29Zm10-18c-8-6-10-17-8-27 11 8 13 16 8 27Zm8-14c-1-13 5-21 17-25-1 13-5 21-17 25Zm-12 24c6-15 17-21 32-20-8 14-18 21-32 20ZM35 75c7-13 18-17 31-15-9 13-19 17-31 15Z"/><path d="m25 42 14 19m7-35 5 16m11-15 9-13m-20 39 19-12M40 72l18-8" opacity=".5"/>',
face:'<path d="M28 84c4-11 4-16 0-26-6-17-9-35 4-45C43 4 63 6 72 19c4 6 3 13 3 18 0 5 8 12 8 14 0 2-4 3-7 3l-1 6c0 2-3 3-5 3 4 1 4 3 2 6-1 3-5 4-9 4h-9l-2 12"/><path d="M31 56c-4-7-5-16-1-22 6-9 16-11 22-19m-8 49c4 3 8 5 14 6m3-31c4-2 7-2 11-1m-9 5c2 1 5 1 8-1"/><path d="M22 89c11-4 17-4 28-3 7 1 13 3 18 6" opacity=".6"/>',
neck:'<path d="M28 91c7-13 13-19 14-29 1-7-2-13-8-18-8-7-10-17-6-25 4-9 14-14 24-13 13 1 20 7 21 18 1 5-1 10 1 13l5 7-6 3-1 7-6 4-10-1c-2 10 3 18 10 23l12 8M39 41c4-3 8-1 7 3-1 4-4 5-6 2"/><path d="M40 53c11 12 13 21 10 32m-6-29c10 10 14 17 13 27" opacity=".55"/>',
shoulder:'<path d="M43 10c1 10 0 18-6 22-7 4-17 7-21 17-4 9-3 21-2 36m39-75c-1 8 2 15 8 20 7 5 15 7 19 16s5 22 4 39M18 43c7-5 17-5 24 1m18-4c9-2 14 1 18 7M30 47c-5 10-7 21-7 33m48-32c5 12 6 19 6 29"/><path d="M20 39c7-7 16-9 23-6m-28 15c4-5 8-6 13-6" stroke-width="2.3"/>',
pelvis:'<path d="M29 12c4 14 2 24-5 34-7 11-10 24-9 39m52-73c-4 14-2 24 5 34 8 11 10 24 9 39M27 43c8-2 15 3 21 11 6-8 13-13 21-11 6 3 6 9 2 16-5 8-10 11-16 13l-7-6-7 6c-7-2-14-7-17-13-4-8-3-13 3-16Z"/><path d="M39 58c0 5 3 8 7 8m11-8c0 5-3 8-7 8M48 28v17" opacity=".6"/>',
wrist:'<path d="m37 88 1-17c-1-7-8-17-11-23l-8-14c-1-4 3-7 6-4l12 15-6-30c-1-5 4-7 6-2l7 23-2-28c-.4-6 5-7 7-2l4 30 2-25c1-5 6-5 6 1l-1 27 6-19c2-5 7-3 6 2l-6 28c-1 10-4 17-8 23l-1 15"/><path d="M39 67q9 4 18 1m-17 5q7 3 15 1m-10-15 4-13" opacity=".55"/>',
knee:'<path d="M23 7c2 17-5 27-6 43-1 14 5 25 5 40M73 7c-2 17 5 27 6 43 1 14-5 25-5 40" opacity=".5"/><path d="M38 7c1 13 0 20-4 27-5 8-7 18 0 21 5 2 10 0 14-4 4 4 9 6 14 4 7-3 5-13 0-21-4-7-5-14-4-27"/><path d="M30 63c10-3 26-3 36 0 2 6-4 10-6 16-1 4-1 7-1 11M30 63c-2 6 4 10 6 16 1 4 1 7 1 11M67 69c5 2 4 7 2 11l-1 10"/><path d="M48 25c6 0 9 5 8 10-1 6-5 9-8 9s-7-3-8-9c-1-5 2-10 8-10Z"/><path d="M33 59c4 2 9 2 12 0m6 0c3 2 8 2 12 0" stroke-width="2"/>',
ankle:'<path d="M35 7c2 22 1 35-3 47-2 6-5 12-3 16 3 6 11 8 20 8l25 1c8 0 11-5 7-8-5-4-11-4-18-8l-11-9c-4-4-4-10-3-16l5-31"/><path d="M39 53c-5 7-5 12 0 15 5 3 10-1 9-6-1-4-4-6-9-9Zm5 17 19 4M28 83h51" opacity=".65"/>',
head:'<path d="M29 84c5-10 8-19 0-31-10-15-8-29 2-39 12-11 32-10 41 2 7 9 2 20 6 25l5 9-7 2-2 9c-2 7-8 9-18 7l-2 16"/><path d="M34 31c3-10 13-15 23-12m-22 20c4-8 13-12 21-12m-16 19c4-5 11-8 16-8" opacity=".6"/>',
moon:'<path d="M66 67c-19-1-32-16-31-33 0-7 3-13 7-18-16 2-28 15-28 31 0 18 14 32 32 32 10 0 18-5 24-12Z"/><path d="m68 16 2 7 7 2-7 2-2 7-2-7-7-2 7-2Zm11 23 1 4 4 1-4 1-1 4-1-4-4-1 4-1Z"/>',
figure:'<path d="M35 8c-2 9-9 16-10 25-1 8 3 13 6 19 3 7 1 14-3 23l-4 12m33-79c3 9 9 15 10 25 1 8-2 14-6 20-3 5-2 12 3 23l4 11M31 53c10 5 19 6 29 1m-25 18c8 5 18 5 25 0"/><path d="M19 64c15 4 40 3 61-3m-6-2 6 2-5 5" stroke-dasharray="3 3"/>'};
function art(name){return `<svg class="drawing" viewBox="0 0 96 96" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round">${artPaths[name]||artPaths.herb}</svg>`;}

// Set verified clinic details before opening real appointments. No data is sent in preview.


const byId=id=>document.getElementById(id);
const escapeHTML=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const secureUrl=value=>{try{const url=new URL(value);return url.protocol==='https:'?url.href:''}catch{return ''}};
const ready=Boolean(clinic.booking.enabled&&secureUrl(clinic.booking.endpoint)&&clinic.phone&&clinic.booking.replyHours>0&&clinic.booking.privacyText);
const names={doctor:'의료진',fees:'비급여 진료비용',visit:'오시는 길',first:'초진 안내',privacy:'개인정보처리방침',hours:'진료시간',booking:'진료 예약'};
const departmentKeys=Object.keys(departments);
// 주 메뉴: 병원 안내 · 진료 분야(증상별 하위 메뉴) · 예약·문의. 헤더 메가 메뉴, 전체 메뉴, 현재 위치 표시줄이 함께 씁니다.
const gnbGroups=[
 {id:'doctor',label:'병원 안내',keys:'doctor hours visit fees',subs:[['doctor','의료진 소개'],['hours','진료시간'],['visit','오시는 길'],['fees','비급여 진료비']]},
 ...Object.entries(departments).map(([id,d])=>({id,label:d.name,keys:id,subs:topics[id].map(r=>[id+'/'+r[0],r[1]])})),
 {id:'booking/general',label:'예약·문의',keys:'booking first privacy',subs:[['booking/general','진료 예약'],['first','초진 안내']]}
];
// 확정 로고(2026.12): 마른 붓으로 세 번 그은 대나무 줄기 + 명조 글자. 그림은 assets/brand/jjuk-stem-brush.svg를 색 마스크로 씁니다.
const brandStem=()=>'<span class="brand-stem" aria-hidden="true"></span>';
// 원장 친필 두 장(2026-12-17 사진)에서 좋은 획을 골라 배치를 다듬은 서명
const signature='<svg class="signature" viewBox="0 0 391 126" role="img" aria-label="이성민"><path fill="currentColor" fill-rule="evenodd" d="M23.9 45.7L20.3 48.1L17.7 50.3L14.0 53.8L10.3 57.9L7.5 61.5L5.6 64.6L3.6 68.5L2.5 71.5L2.0 74.0L2.0 76.0L2.5 77.9L3.6 79.7L5.2 81.4L7.5 83.0L10.0 84.2L13.0 85.3L15.2 85.8L18.4 86.1L21.0 86.2L24.8 85.8L28.0 85.3L31.0 84.5L33.7 83.5L36.1 82.3L38.4 80.8L41.1 78.6L43.1 76.7L45.3 74.2L46.9 72.1L48.4 69.5L49.7 66.7L50.7 63.9L51.3 61.0L51.6 57.8L51.3 54.4L50.6 51.4L49.5 48.7L48.0 46.1L46.2 44.1L43.6 42.0L40.9 40.4L38.1 39.4L35.9 39.0L33.6 39.0L32.3 39.4L31.0 40.1L29.5 41.4L27.6 43.3ZM25.1 78.2L22.0 78.6L19.7 78.7L17.5 78.6L15.5 78.2L12.8 77.3L10.6 76.1L9.5 75.1L9.6 74.3L10.7 71.5L12.4 68.2L13.5 66.3L16.5 62.0L20.6 57.0L22.6 54.8L24.8 52.6L33.7 44.5L34.2 44.5L35.2 44.7L37.5 45.7L39.8 47.2L41.5 48.9L42.6 50.8L43.6 53.5L44.1 56.4L43.9 58.9L43.3 61.6L42.1 64.8L40.7 67.3L38.6 70.2L36.0 73.0L33.7 74.8L31.0 76.5L28.1 77.5ZM77.5 13.5L81.8 14.5L81.6 17.8L81.1 32.8L77.5 102.9L77.4 109.8L77.5 121.1L77.9 121.8L78.5 122.0L79.1 121.8L79.5 121.2L81.2 111.4L83.0 99.0L84.7 84.8L86.0 71.5L87.4 54.1L89.5 18.9L90.4 14.2L90.4 12.5L89.9 10.5L89.4 9.6L88.7 8.6L87.7 7.8L87.0 7.4L85.8 6.9L84.7 6.6L83.1 6.4L79.1 6.3L75.6 6.6L70.4 7.3L69.4 7.9L68.7 8.7L68.4 9.8L68.5 10.9L69.0 11.9L69.9 12.6L71.0 12.9ZM167.4 47.9L141.5 74.2L141.2 74.6L141.2 75.1L141.3 75.6L141.6 75.9L142.4 76.2L143.1 76.0L154.9 67.8L160.2 63.9L164.3 60.5L169.3 56.1L173.8 51.8L178.6 46.8L181.2 49.1L183.5 50.9L185.7 52.2L188.2 53.3L190.9 54.1L198.3 56.2L198.9 56.2L199.7 56.1L200.5 55.8L201.1 55.2L201.6 54.2L201.7 53.4L201.7 52.8L201.3 51.8L200.5 51.0L189.4 46.1L182.6 42.5L187.1 37.4L190.3 33.3L192.5 29.8L194.2 26.5L195.9 22.0L198.6 12.6L198.6 11.6L198.4 10.7L198.1 10.1L197.4 9.3L196.2 8.7L194.9 8.6L193.6 8.9L192.5 9.8L191.8 11.2L188.7 19.4L187.1 23.1L185.3 26.3L182.7 30.1L178.4 35.5L172.0 42.9ZM183.0 100.9L181.1 102.6L179.4 104.5L178.3 106.0L177.4 107.5L176.6 109.3L176.3 110.8L176.3 112.2L176.7 113.8L177.4 115.4L178.6 117.3L180.2 119.0L182.3 120.7L184.3 121.9L186.0 122.6L188.2 123.3L190.8 123.7L193.1 124.0L196.5 124.1L199.8 123.9L202.6 123.6L205.8 123.1L208.9 122.3L211.4 121.4L213.8 120.3L215.5 119.4L217.3 117.9L219.0 116.3L220.5 114.5L221.9 112.5L223.1 110.1L223.8 108.5L224.2 106.6L224.2 105.5L224.1 103.7L223.3 101.3L221.8 98.7L220.8 97.5L219.5 96.1L217.2 94.3L214.7 93.0L211.7 91.9L208.3 91.3L205.7 91.1L203.9 91.2L202.1 91.5L200.3 92.1L199.1 92.3L191.3 95.5L188.6 96.7L186.1 98.3ZM198.5 116.5L195.9 116.6L193.3 116.5L190.7 116.2L188.7 115.6L187.2 114.9L185.5 113.6L184.1 112.0L183.8 111.4L183.9 111.1L184.7 109.7L186.1 107.9L190.4 103.3L193.6 100.9L199.9 97.1L201.8 96.7L203.2 96.6L204.6 96.7L206.5 97.0L208.9 97.7L210.8 98.5L212.3 99.3L213.7 100.4L215.0 101.8L215.9 103.1L216.5 104.4L216.7 105.3L216.5 106.4L215.7 108.0L214.8 109.3L213.5 110.8L212.4 112.0L211.2 112.9L209.7 113.8L208.0 114.5L206.2 115.1L203.7 115.8L201.2 116.2ZM212.1 31.5L203.4 32.5L202.6 32.7L201.7 33.3L201.2 34.0L200.9 35.1L201.0 36.2L201.2 36.7L201.7 37.4L202.4 37.9L203.2 38.2L210.9 38.5L213.6 38.4L216.8 38.0L226.0 36.1L225.2 56.5L225.1 66.2L225.6 78.8L225.9 79.4L226.3 79.7L226.7 79.8L227.2 79.8L227.8 79.4L228.1 78.8L230.4 67.4L231.3 61.8L232.4 51.7L233.7 34.6L234.5 22.3L234.6 14.5L234.8 10.6L234.7 9.0L234.3 7.6L233.6 6.3L232.5 5.1L231.1 4.2L229.9 3.9L228.4 3.7L226.7 3.9L222.7 4.7L221.9 4.9L221.3 5.4L220.9 5.9L220.5 6.9L220.4 7.8L220.6 8.6L221.1 9.3L221.7 9.9L222.9 10.4L226.4 11.2L226.7 15.9L226.7 18.8L226.3 30.2ZM291.2 18.2L290.8 19.1L290.7 20.4L292.3 26.1L292.7 29.3L292.7 33.3L292.4 43.0L292.6 51.3L292.9 62.6L293.3 63.7L293.7 64.3L294.9 65.0L296.2 65.1L297.4 64.5L298.0 63.9L298.3 63.3L308.2 62.7L314.5 62.0L327.9 59.7L328.5 59.8L329.4 59.8L330.4 59.4L331.3 58.6L331.8 57.9L332.1 57.1L332.2 56.2L331.9 55.4L334.4 38.3L336.0 29.5L336.5 25.8L336.5 23.3L336.1 21.1L335.3 19.4L333.9 17.4L332.6 16.3L330.6 15.4L328.4 14.7L325.8 14.5L323.3 14.7L320.5 15.1L297.4 19.4L297.0 18.5L296.4 17.7L295.6 17.1L294.7 16.8L293.7 16.7L292.7 17.0L291.9 17.5ZM313.9 55.1L308.2 55.8L298.8 57.3L300.5 32.6L300.4 28.0L299.8 24.8L314.6 23.4L323.4 22.4L325.9 22.4L327.4 22.7L327.9 23.1L328.2 23.5L328.4 24.6L328.4 26.0L327.1 37.9L326.1 53.9ZM308.7 95.6L308.3 96.5L308.1 97.8L309.8 105.1L310.9 108.3L311.7 109.8L313.1 112.0L314.7 114.2L316.2 115.9L317.9 117.4L319.3 118.5L320.9 119.5L322.6 120.4L324.1 120.9L326.3 121.5L329.3 122.0L332.4 122.2L343.6 122.3L351.4 121.9L360.0 121.0L368.4 119.7L376.2 117.9L387.6 114.8L388.1 114.6L388.5 114.2L388.9 113.4L388.9 112.6L388.5 111.8L388.0 111.3L387.1 111.1L368.3 112.8L354.4 113.7L348.1 114.1L342.7 114.1L334.9 113.8L330.8 113.4L328.0 113.0L325.6 112.1L323.8 111.0L322.0 109.4L320.1 107.3L318.7 105.5L317.8 104.1L316.9 102.1L314.6 96.2L314.3 95.6L313.6 94.9L312.5 94.2L311.2 94.1L310.2 94.4L309.6 94.7ZM356.7 10.0L357.4 10.9L358.0 12.7L358.4 14.4L358.6 16.6L358.6 22.4L357.9 38.0L357.6 54.1L357.6 60.6L357.9 67.2L358.6 78.7L358.8 79.2L359.1 79.5L359.9 79.8L360.7 79.5L361.1 78.8L363.2 65.8L364.2 57.7L364.7 50.4L365.5 37.3L366.6 22.4L366.7 16.3L366.4 12.3L365.5 8.4L364.5 6.0L363.8 4.9L363.0 4.1L361.9 3.2L360.7 2.5L359.4 2.1L358.4 2.0L357.0 2.0L355.7 2.2L350.0 3.4L349.2 3.7L348.4 4.5L348.0 5.6L348.0 6.7L348.4 7.7L349.2 8.5L350.6 9.0L355.4 9.6Z"/></svg>';
// 대나무 죽(竹): 획은 정확히 지키고 두 다리만 ㅉ처럼 살짝 벌린 붓글씨
const jukHanja='<svg class="juk-hanja" viewBox="0 0 99 107" role="img" aria-label="竹"><path fill="currentColor" fill-rule="evenodd" d="M20.8 22.5L16.7 31.5L12.8 42.4L11.2 46.3L8.8 50.4L2.4 59.1L2.0 59.7L2.0 60.2L2.1 60.5L2.4 60.7L2.8 60.7L3.1 60.6L10.5 54.1L12.3 52.4L14.0 50.5L15.6 48.3L17.0 45.8L18.2 43.2L21.0 36.3L22.3 33.4L24.3 29.6L27.5 24.2L30.7 24.3L31.6 37.2L32.5 59.8L33.2 69.4L36.6 98.2L36.8 98.6L37.1 98.9L37.5 99.1L37.9 99.1L38.5 98.8L38.8 98.1L39.2 79.5L39.3 66.5L39.0 51.4L38.5 42.4L37.8 35.7L36.9 31.1L35.1 24.3L37.8 24.0L40.7 23.4L50.6 20.7L51.3 20.2L51.8 19.6L52.0 19.0L52.0 18.1L51.8 17.4L51.2 16.7L50.6 16.4L49.7 16.2L38.3 17.6L30.5 18.9L31.9 16.0L32.8 13.6L33.3 11.6L33.6 9.3L33.7 4.0L33.6 3.4L33.4 2.9L32.8 2.3L32.1 2.0L31.5 2.0L30.6 2.3L29.9 3.1L26.2 11.3ZM55.6 47.5L53.1 51.4L47.1 59.6L47.0 60.2L47.3 60.6L47.8 60.7L48.1 60.6L54.1 55.4L56.8 52.9L59.0 50.5L60.6 48.3L62.0 45.8L63.2 43.2L66.0 36.3L67.3 33.4L69.3 29.6L72.5 24.2L75.7 24.3L76.7 38.1L77.8 65.6L79.8 86.0L80.1 91.1L80.1 94.2L79.7 96.5L79.1 98.1L77.9 99.7L77.1 100.5L76.5 100.8L75.2 99.9L72.2 96.6L71.0 95.5L70.7 95.4L70.4 95.5L70.1 95.7L70.1 96.1L72.9 102.0L73.8 103.5L74.7 104.4L75.9 105.0L77.2 105.3L78.6 105.2L80.2 104.7L81.8 103.8L83.3 102.6L84.4 101.3L85.6 99.6L86.2 98.2L86.7 96.2L87.0 93.8L87.1 91.1L87.0 88.1L86.7 83.9L84.9 70.5L84.4 65.0L83.6 45.9L83.1 38.4L82.7 34.8L82.2 32.1L80.1 24.3L82.8 24.0L85.7 23.4L95.6 20.7L96.3 20.2L96.9 19.2L97.0 18.1L96.6 17.2L95.8 16.5L95.1 16.2L94.5 16.2L82.8 17.7L75.5 18.9L77.4 14.6L78.3 11.6L78.7 9.0L78.7 4.0L78.6 3.4L78.4 2.9L77.6 2.2L77.1 2.0L76.5 2.0L75.6 2.3L74.9 3.1L71.2 11.3L62.6 29.4L60.9 33.5L57.6 43.0L56.6 45.4Z"/></svg>';
const brandWordmark=()=>`<span class="brand-type" aria-hidden="true">${brandStem()}<span>쭉한의원</span></span>`;
const wordmark=()=>`<a class="logo logo-final" href="#home" aria-label="쭉한의원 홈">${brandWordmark()}<span class="brand-caption" lang="en">JJUK CLINIC</span></a>`;
const button=(label,url,secondary=false,sign='arrow')=>`<a class="${secondary?'btn2':'btn'}" href="#${url}">${label}${icon(sign,16)}</a>`;
function contact(type,label='',cls='',size=20){const text=label||(type==='phone'?'전화':'카카오톡');const symbol=type==='phone'?'phone':'chat';const href=type==='phone'&&clinic.phone?'tel:'+clinic.phone.replace(/[^+\d]/g,''):type==='chat'&&secureUrl(clinic.kakao);const c=cls?` class="${cls}"`:'';return href?`<a${c} href="${escapeHTML(href)}">${icon(symbol,size)}<span>${text}</span></a>`:`<button${c} type="button" data-contact="${type}">${icon(symbol,size)}<span>${text}</span></button>`;}
const bookingLink=key=>'booking/'+(departments[key]?key:'general');
function band(key){const d=departments[key];return `<section class="close" aria-labelledby="close-title"><div class="wrap close-grid"><div class="close-main"><h2 id="close-title">${d?d.name+' 진료, 바로 상담하세요':'쭉한의원과 바로 상담하세요'}</h2><p class="close-lead">${ready?'희망 일정을 남기면 담당자가 확인 후 연락드립니다.':'2027년 개원 예정입니다. 지금은 예약 화면을 미리 둘러보실 수 있습니다.'}</p><div class="quick-grid" data-bar-hide><a class="quick-btn is-main top-book" href="#${bookingLink(key)}">${icon('book',26)}<span>진료 예약</span></a>${contact('phone','전화 상담','quick-btn',26)}${contact('chat','카카오톡 상담','quick-btn',26)}<a class="quick-btn" href="#visit">${icon('pin',26)}<span>오시는 길</span></a></div></div><div class="close-info"><h3>진료시간</h3>${hoursTable()}<p class="close-note">${hourNote()}</p></div></div></section>`;}
const wide=new Map([[media.bamboo,[media.bambooLg,1920]],[media.heroStill,[media.heroStillLg,1920]],[media.pain,[media.painLg,1200]],[media.road,[media.roadLg,1200]],[media.herb,[media.herbLg,1200]],[media.posture,[media.postureLg,1200]],[media.lobby,[media.lobbyLg,1920]]]);
// 화면 가득 쓰는 사진에 큰 판을 함께 적는다(원본만 있는 사진은 그대로)
const srcs=(url,sizes='max(100vw,620px)')=>wide.has(url)?` srcset="${url} ${wide.get(url)[1]}w, ${wide.get(url)[0]} 2880w" sizes="${sizes}"`:'';
// 대나무 사진은 첫 화면·대나무 이야기와 같은 숲입니다. 좁은 화면에는 양옆의 대나무가 잘리지 않게 짠 세로로 넉넉한 판을 씁니다.
function topBanner(title,sub,photo=media.bamboo){const grove=photo===media.bamboo,img=`<img src="${photo}"${srcs(photo)} alt="">`;return `<header class="sub-visual${grove?' is-grove':''}">${grove?`<picture><source media="(max-width: 860px)" srcset="${media.bambooTall}">${img}</picture>`:img}<div class="wrap"><h1>${title}</h1>${sub?'<p class="sv-sub">'+sub+'</p>':''}</div></header>`;}
// 현재 위치 표시줄: 홈 / 1단계(메뉴 묶음) / 2단계(같은 묶음의 다른 페이지). 각 단계는 펼쳐서 옮겨 갈 수 있습니다.
function crumb(groupId,current){
 const group=gnbGroups.find(g=>g.id===groupId);
 const list=(items,cur)=>'<ul>'+items.map(([href,n])=>`<li><a href="#${href}"${n===cur||'#'+href===location.hash?' aria-current="page"':''}>${n}</a></li>`).join('')+'</ul>';
 const drop=(label,items)=>`<details class="bc-drop"><summary>${label}${icon('down',14)}</summary>${list(items,label)}</details>`;
 return `<nav class="bc" aria-label="현재 위치"><div class="wrap bc-in"><a class="hm" href="#home" aria-label="홈">${icon('home',17)}</a>${group?drop(group.label,gnbGroups.map(g=>[g.id,g.label])):''}${group&&current?drop(current,group.subs):''}</div></nav>`;
}
function section(title,inner){return `<section class="pad numbered"><div class="sechd"><h2>${title}</h2></div>${inner}</section>`;}
function pairs(arr){return '<dl class="info-list">'+arr.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')+'</dl>';}
function steps(rows){return '<ol class="steps">'+rows.map(([title,body],i)=>`<li class="step"><span class="step-no" aria-hidden="true">${i+1}</span><h3>${title}</h3><p>${body}</p></li>`).join('')+'</ol>';}
const hoursTable=()=>pairs([['월–금',clinic.weekdayDisplay],['토요일',clinic.saturdayDisplay],['평일 점심',clinic.lunch],['일요일','휴진']]);
const hourNote=()=>ready?'날짜별 예약 가능 시간은 예약 화면에서 확인하세요.':'예약 화면을 위한 예시 시간표입니다. 실제 운영시간과 공휴일 운영 여부는 개원 시 안내합니다.';
const visitTable=()=>pairs([['주소·층',escapeHTML([clinic.address,clinic.floor].filter(Boolean).join(' '))||'개원 장소 확정 후 안내'],['대중교통',escapeHTML(clinic.transit)||'가까운 역·출구와 도보 시간 확인 중'],['주차',escapeHTML(clinic.parking)||'주차 가능 여부·대수·요금 확인 중']]);
const primaryCredentials=[
'한방재활의학과 전문의',
'자생한방병원 강남 본원 TA센터 진료원장',
'경희대학교 한의과대학원 본초학교실 박사과정',
'경희대학교 한의과대학원 석사',
'미국 근골격계초음파 (RMSK) 인증',
'NASM-CES',
'NSCA 상급 스포츠영양학 코치',
'장성공립노인전문요양병원 한방과장'
];
// 홈의 의료진 소개에 쓰는 약력. 기본 약력 아래에 진료 분야별로 나눠 적습니다.
const homeCredentials={
 main:['자생한방병원 강남 본원 진료원장 (TA센터)','자생한방병원 강남 본원 한방재활의학과 전공의 수료','경희대학교 한의과대학원 박사과정 (본초학)','경희대학교 한의과대학원 석사 졸업 (본초학)','동국대학교 한의과대학 졸업','일차의료 부문 보건복지부장관 표창','국제학술지(SCIE) 논문 3편 게재 및 KCI 논문 다수','근거중심 일차의료 진료 가이드 교과서 개발 참여 (불면증)','네이버 지식iN 상담한의사','장성공립노인전문요양병원 한방과장'],
 fields:[
  ['통증·재활',['RMSK 미국 근골격계 초음파 인증<small lang="en">Registered in Musculoskeletal® sonography, APCA</small>','FIFA Diploma in Football Medicine<small>국제축구연맹 축구의학 과정 수료</small>','Muju Taekwondowon 2026 World Taekwondo Grand Prix Series 한의과 의무위원','대한스포츠한의학회 팀닥터 프로그램 수료 및 기획위원','Michigan State University 정골의과대학 고급 정골의학 연수 수료']],
  ['체형·<wbr>운동재활',['NASM-CES 교정운동 전문가 자격증<small lang="en">Corrective Exercise Specialist, National Academy of Sports Medicine</small>','NSCA 상급 스포츠영양학 코치 자격증<small lang="en">Advanced Sport Nutrition Coach, NSCA Korea</small>','한방비만치료 전문가 과정 수료']]
 ]
};
const credentials='<ul class="primary-credentials">'+primaryCredentials.map(item=>`<li>${item}</li>`).join('')+'</ul>';
// 수상 항목에 쓰는 표창장 그림. 정부·부처 마크는 허가 없이 쓸 수 없어 직접 그린 그림을 씁니다.
const awardMark='<svg class="award-mark" viewBox="0 0 64 64" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="M8 10h48v36H41M31 46H8V10"/><path d="M12.5 14.5h39v27H42M30 41.500H12.5z" opacity=".45"/><path d="M24 22h16M19 28h26M19 33h12"/><circle cx="36" cy="42" r="6"/><path d="M32.500 47v10l3.500-2.600 3.500 2.600V47"/></svg>';
const cvList=items=>'<ul class="cv-list">'+items.map(item=>'<li>'+item+'</li>').join('')+'</ul>';
const cvGroup=(title,description,body,open=false)=>`<details class="cv-group" ${open?'open':''}><summary><span><strong>${title}</strong><small>${description}</small></span>${icon('plus',20)}</summary><div class="cv-group-body">${body}</div></details>`;
function mediaField(){if(!clinic.clinicPhoto)return '';return `<section class="pad field"><div><h2>편안하게 머무는 공간</h2><p>쭉한의원의 진료 공간을 만나보세요.</p></div><figure><img loading="lazy" src="${escapeHTML(clinic.clinicPhoto)}" alt="쭉한의원 진료 공간"></figure></section>`;}
// 초진 안내 페이지의 질문 목록에 함께 쓰입니다.
const homeFaq=[
['처음 가면 어떤 순서로 진료하나요?','어디가 언제부터 불편한지 듣고, 움직임과 힘·감각을 확인합니다. 필요하면 초음파로 살핀 뒤 치료 방법을 함께 정합니다.'],
['추나도 건강보험이 되나요?','침·추나는 급여 요건과 환자 상황에 따라 본인부담금이 달라집니다. 약침 등 비급여 항목은 시행 전에 비용을 안내합니다.'],
['교통사고 접수번호가 없어도 예약할 수 있나요?','네. 접수번호가 없어도 상담 예약은 가능합니다. 자동차보험 적용은 보험사의 지급보증과 진료 항목에 따라 달라집니다.'],
['지금 먹는 약이 있어도 한약을 먹을 수 있나요?','복용 중인 약 이름이나 포장 사진을 가져오시면 함께 확인합니다. 확인 후 처방 여부를 정합니다.']];
// 블로그 글 목록. clinic.columns에 글을 넣으면 홈에 나타나고, 비어 있으면 구획 자체를 숨깁니다.
function columnList(){
 const posted=(clinic.columns||[]).filter(c=>secureUrl(c[2]));if(!posted.length)return '';
 return `<section class="col-sec" aria-labelledby="col-title"><div class="wrap">${secHead('COLUMN','건강 칼럼','col-title')}<ul class="column-list">`+posted.slice(0,4).map(([date,title,url])=>`<li><a href="${escapeHTML(secureUrl(url))}"><time>${escapeHTML(date)}</time><strong>${escapeHTML(title)}</strong></a></li>`).join('')+'</ul></div></section>';
}
const mapCard=()=>`<div class="map-card"><svg viewBox="0 0 320 150" aria-hidden="true"><path d="M0 104H320M118 0V150M0 30 320 140" stroke="currentColor" stroke-opacity=".12" stroke-width="12" fill="none"/><path d="M0 62H320" stroke="var(--accent)" stroke-width="4" stroke-dasharray="10 7"/><circle cx="150" cy="70" r="24" fill="var(--accent)" fill-opacity=".35"/><path d="M150 48c-11 0-19 8-19 19 0 13 19 29 19 29s19-16 19-29c0-11-8-19-19-19Z" fill="var(--navy)"/><circle cx="150" cy="66" r="6.5" fill="var(--accent)"/></svg>${secureUrl(clinic.mapUrl)?`<a class="btn2" href="${escapeHTML(secureUrl(clinic.mapUrl))}">${icon('pin',16)}지도 앱에서 열기</a>`:'<span class="map-pending">지도는 개원 장소가 정해지면 연결됩니다</span>'}</div>`;
// ---------- 홈 ----------
// 사진은 사물·공간·손 위주로 쓰고, 원장 사진은 의료진 소개 한 곳에만 둡니다.
const slogan={en:'BACK TO EASE, ALL THE WAY.',ko:'다시, 편안하게. 아픔 없이 쭉.'};
// 글자가 하나씩 나타나는 문장. 화면 낭독기에는 한 문장으로 읽힙니다.
const letters=(text,step=45,start=0)=>{let i=0;return `<span class="visually-hidden">${text}</span><span class="letters" aria-hidden="true">${text.split(' ').map(word=>`<span class="word">${[...word].map(ch=>`<span style="animation-delay:${start+step*i++}ms">${ch}</span>`).join('')}</span>`).join(' ')}</span>`;};
const secHead=(en,title,id,lead=null)=>`<div class="sec-head"><p class="eyebrow" lang="en">${en}</p><h2 id="${id}">${title}</h2>${lead?`<p class="sec-lead">${lead[0]}<br><strong>${lead[1]}</strong></p>`:''}</div>`;
// 배경 영상. 휴대폰은 세로판, 일반 모니터는 2k, 고해상도 화면은 큰 판을 씁니다. 옅은 농담이 계단지지 않도록 모두 10비트로 구웠습니다.
// [가로, 세로, 초당 장수, AV1 단계, HEVC 단계]
const smallScreen=()=>matchMedia('(max-width: 640px)').matches;
// 첫 화면은 세워 든 태블릿에도 세로판을 씁니다(가로판은 양옆으로 갈라진 비탈이 잘려 나갑니다).
const tallFilm=name=>smallScreen()||name==='heroFilm'&&matchMedia('(max-aspect-ratio: 1/1)').matches;
const filmSizes={
 heroFilm:{Tall:[1296,2356,30,'12M','L150'],'2k':[1920,1008,30,'08M','L120'],'4k':[3840,2016,30,'12M','L150']},
 groveFilm:{Tall:[1296,1440,30,'08M','L120'],'2k':[1920,864,30,'08M','L120'],'3k':[3200,1440,30,'12M','L150']}};
// 화면에 맞는 후보를 권하는 차례로 돌려줍니다. 같은 용량에서 더 선명한 AV1판이 먼저, 큰 화면은 2k판을 예비로 붙입니다.
function filmList(name){
 const sizes=filmSizes[name],large=Object.keys(sizes).at(-1);
 return (tallFilm(name)?['Tall']:innerWidth*devicePixelRatio>2200?[large,'2k']:['2k']).flatMap(size=>{
  const [width,height,framerate,av1,hevc]=sizes[size];
  return [['Av1',`av01.0.${av1}.10`],['Hevc',`hvc1.2.4.${hevc}.B0`]].map(([kind,codec])=>({src:media[name+size+kind],large:size===large,video:{contentType:`video/mp4; codecs="${codec}"`,width,height,framerate,bitrate:size===large?6e6:3e6}}));
 }).filter(film=>film.src);// 한 파일로 내보낸 미리보기에는 영상이 없습니다(scripts/export-preview.mjs).
}
// 첫 화면 배경. 푸른 대나무 산 사진을 먼저 보여 주고, 같은 장면에서 시작하는 반복 영상이 재생되면 그대로 이어집니다.
// clinic.video(실제 한의원 영상)를 지정하면 그 영상을 씁니다. 데이터 절약 모드에서는 사진만 둡니다.
// 동작 줄이기 설정이면 영상을 틀지 않고, 일시정지 버튼으로 언제든 멈출 수 있습니다.
// 사이트에 처음 들어왔을 때 한 번, 옅은 안개 너머로 보이던 산과 대나무 숲이 안개가 걷히면서 또렷해집니다(assets/calm.css의 .hero-dawn).
const hasFilm=name=>name==='heroFilm'&&clinic.video?true:!(navigator.connection&&navigator.connection.saveData)&&filmList(name).length>0;
function heroPicture(){
 const dawn=`<span class="hero-dawn" aria-hidden="true"><img src="${media.mist}" alt=""><img src="${media.mist}" alt=""></span>`;
 const photo=tallFilm('heroFilm')?`<img src="${media.heroStillTall}" width="1296" height="2356" alt="" fetchpriority="high">`:`<img src="${media.heroStill}"${srcs(media.heroStill,'100vw')} width="1920" height="1008" alt="" fetchpriority="high">`;
 if(!hasFilm('heroFilm'))return `<div class="hero-media">${photo}${dawn}</div>`;
 return `<div class="hero-media">${photo}<video muted loop playsinline webkit-playsinline preload="auto" disablepictureinpicture tabindex="-1" aria-hidden="true" data-film="heroFilm"></video>${dawn}</div><button class="hero-pause" type="button" data-motion-toggle aria-label="배경 영상 일시정지">${icon('pause',14)}</button>`;
}
// 대나무 이야기 구획의 배경. 첫 화면과 같은 숲에서 안개가 걷힌 모습입니다. 영상의 첫 장면을 사진으로 먼저 보여 주고, 화면에 가까워지면 영상을 불러와 이어서 재생합니다.
function grovePicture(){
 const photo=`<img src="${smallScreen()?media.groveStillTall:media.groveStill}" alt="" loading="lazy">`;
 if(!hasFilm('groveFilm'))return photo;
 return `${photo}<video muted loop playsinline webkit-playsinline preload="none" disablepictureinpicture tabindex="-1" aria-hidden="true" data-film="groveFilm"></video><button class="grove-pause" type="button" data-motion-toggle aria-label="배경 영상 일시정지">${icon('pause',14)}</button>`;
}
const topicRow=(key,r)=>`<li><a class="topic-row" href="#${key}/${r[0]}"><span class="tr-part">${r[1]}</span><span class="tr-title">${r[2]}</span>${icon('chev',16)}</a></li>`;
const deptPhoto={pain:media.pain,accident:media.road,herbal:media.herb,rehab:media.posture};
// 풀고 · 펴고 · 쭉. 진료 순서이자 쭉한의원의 이름풀이입니다.
const treatSteps=[
['scan','장갑 낀 손으로 어깨에 초음파를 대고 살피는 모습','풀고','아픈 이유부터 풀어 봅니다','언제부터, 어떤 동작에서 불편한지 먼저 듣습니다. 전문의가 직접 움직임을 보고, 근골격계 초음파로 아픈 자리를 확인합니다.'],
['chuna','이성민 원장이 두 손으로 환자의 등을 눌러 추나 치료를 하는 모습','펴고','굳은 몸을 바르게 폅니다','추나와 교정운동으로 틀어진 정렬과 움직임을 함께 바로잡습니다. 침이나 추나가 걱정되시면 말씀해 주세요.'],
['stretch','창가에서 팔을 올려 옆으로 몸을 펴는 사람의 뒷모습','쭉','편안한 일상으로 이어 갑니다','치료실에서 좋아진 움직임이 집에서도 이어져야 합니다. 혼자 할 수 있는 동작과 피해야 할 자세를 알려드립니다.']];
// 첫 화면 바로 아래: 찾아오는 분들이 품고 있을 법한 물음. 실제 환자의 후기가 아니라 질문 예시입니다.
const worries=[
'설명이 병원마다 달라서,<br>누구 말을 따라야 할지 모르겠어요.',
'조금 뻐근한데 시간 지나면 괜찮아지겠지,<br>그게 계속 반복이에요.',
'운동하라는 말은 들었는데,<br>아픈 몸으로 뭘 해도 되는지 궁금해요.'];
const careWays=[
['추나요법','굳은 관절과 근육을 손으로 풀고, 틀어진 움직임을 바로잡습니다.'],
['침 · 약침','아픈 근육과 힘줄을 찾아 놓습니다. 필요하면 초음파로 위치를 확인합니다.'],
['한방물리요법','척추 감압기를 비롯한 장비로 굳은 근육과 척추의 부담을 덜어 줍니다. 진찰 뒤 맞는 분께만 권합니다.'],
['한약','잠과 소화, 드시는 약까지 살핀 뒤 필요한 분께만 처방합니다.'],
['교정운동','인바디로 근육량과 좌우 균형을 재고, 집에서 이어갈 동작을 추려 알려드립니다.']];
const locRow=(title,body)=>`<div class="loc-row"><h3>${title}</h3>${body}</div>`;
function home(){return `<section class="home-hero" aria-labelledby="hero-title">${heroPicture()}
<div class="hero-center"><span class="hero-mark">${brandStem()}</span><p class="hero-en" lang="en">${letters(slogan.en,28,200)}</p><h1 id="hero-title">${letters(slogan.ko,70,900)}</h1></div>
<div class="hero-foot">${ready?'':'<p>2027년 개원 예정</p>'}<span class="hero-scroll" lang="en" aria-hidden="true">SCROLL<i></i></span></div></section>
<section class="worry" aria-labelledby="worry-title"><div class="wrap worry-grid"><div class="worry-head"><h2 id="worry-title">혹시 이런 생각으로<br>찾아보고 계신가요</h2><figure><img src="${media.linen}" alt="" loading="lazy"></figure></div>
<div class="worry-body"><ul>${worries.map(t=>`<li>${t}</li>`).join('')}</ul><p>왜 아픈지, 무엇을 해도 되는지.<br><strong>그 답부터 차근차근 설명드리겠습니다.</strong></p></div></div></section>
<section class="depts" id="clinic" aria-labelledby="dept-title"><div class="wrap">${secHead('JJUK CLINIC','쭉한의원 진료과목','dept-title',['오래된 통증부터 일상의 불편함까지','지금 가장 힘든 곳을 먼저 살핍니다.'])}
<ul class="field-grid">${departmentKeys.map((k,i)=>`<li><a class="field-card" href="#${k}"><img src="${deptPhoto[k]}"${srcs(deptPhoto[k],'(max-width:640px) 100vw,50vw')} alt="" loading="lazy"><span class="field-in"><span class="dept-no" aria-hidden="true">0${i+1}</span><strong>${departments[k].name}</strong><span class="dept-en" lang="en">${departments[k].en}</span><span class="dept-desc">${departments[k].desc}</span></span></a></li>`).join('')}</ul></div></section>
<section class="doc" aria-labelledby="doc-title"><div class="wrap">${secHead('DOCTOR','의료진 소개','doc-title')}
<div class="doc-grid"><figure class="doc-figure"><img src="${media.mainSide}" width="1440" height="1800" alt="흰 가운을 입은 이성민 대표원장" loading="lazy"></figure><div class="doc-copy"><blockquote class="doc-quote"><p>“아픈 곳 너머, 아프게 된 이야기를 먼저 듣습니다.”</p></blockquote><p class="doc-name"><span>대표원장</span><strong>이성민</strong></p><p class="doc-sub">한방재활의학과 전문의</p><hr class="hair"><ul class="doc-cred">${homeCredentials.main.map(c=>`<li>${c}</li>`).join('')}</ul><dl class="doc-fields">${homeCredentials.fields.map(([field,items])=>`<div><dt>${field}</dt><dd><ul class="doc-cred">${items.map(c=>`<li>${c}</li>`).join('')}</ul></dd></div>`).join('')}</dl><a class="link link-arrow" href="#doctor">원장 이야기와 약력 보기${icon('arrow',16)}</a></div></div></div></section>
<section class="grove" aria-label="대나무에 담은 뜻">${grovePicture()}<div class="grove-in">${brandStem()}<div class="grove-words"><p class="grove-lead"><span>대나무(${jukHanja})는 마디를 딛고 <b>쭉</b> 자랍니다.</span> <span>우리 몸도, 우리의 삶도</span> <span>저마다의 마디를 지나갑니다.</span></p><p class="grove-say"><span>다시 편안하게 힘차게,</span> <span>당신의 일상을</span></p><p class="grove-sign"><span>한방재활의학과 전문의</span>${signature}</p></div></div></section>
<section class="treat is-split" aria-labelledby="treat-title"><div class="wrap">${secHead('HOW WE TREAT','쭉한의원은 이렇게 진료합니다','treat-title',['원인부터,','끝까지.'])}
<ol class="treat-rows">${treatSteps.map(([img,alt,key,title,body])=>`<li class="treat-row"><figure><img src="${media[img]}" alt="${alt}" loading="lazy"></figure><div class="row-text"><h3><b>${key}</b>${title}</h3><p>${body}</p></div></li>`).join('')}</ol></div></section>
<section class="care" aria-labelledby="care-title"><img src="${media.room}" alt="" loading="lazy"><div class="wrap"><h2 id="care-title">필요한 치료만 골라서 합니다</h2><p class="care-lead">진찰에서 확인한 내용에 맞춰 순서와 횟수를 함께 정합니다. <br>원하지 않는 치료는 빼고, 다른 진료가 먼저면 그쪽을 권합니다.</p>
<ul class="care-list">${careWays.map(([t,b])=>`<li><h3>${t}</h3><p>${b}</p></li>`).join('')}</ul><a class="care-link" href="#fees">비급여 비용 안내${icon('arrow',16)}</a>${ready?'':'<p class="care-note">인바디와 척추 감압기는 개원에 맞춰 들일 예정입니다.</p>'}</div></section>
${columnList()}<section class="invite" aria-labelledby="invite-title"><img src="${media.lobby}"${srcs(media.lobby,'max(100vw,700px)')} alt="" loading="lazy"><div class="invite-in"><p class="invite-en" lang="en">LOOSEN. ALIGN. KEEP GOING.</p><h2 id="invite-title">몸이 편해지는 첫걸음</h2><a class="btn-ghost top-book" href="#booking/general">진료 예약 바로가기</a></div></section>
<section class="loc" aria-labelledby="loc-title"><div class="wrap"><h2 id="loc-title">오시는 길</h2><p class="loc-lead">개원 장소가 정해지면 이곳에서 가장 먼저 안내드립니다.</p>
<div class="loc-grid"><div>${locRow('주소',`<p>${escapeHTML([clinic.address,clinic.floor].filter(Boolean).join(' '))||'개원 장소 확정 후 안내'}</p>`)}${locRow('진료 시간',`<dl><div><dt>평일</dt><dd>${escapeHTML(clinic.weekdayDisplay)}<small>점심 ${escapeHTML(clinic.lunch)}</small></dd></div><div><dt>토요일</dt><dd>${escapeHTML(clinic.saturdayDisplay)}</dd></div><div><dt>일요일</dt><dd>휴진</dd></div></dl><p class="loc-note">${hourNote()}</p>`)}${locRow('문의 안내',`<div class="loc-contact">${contact('phone',escapeHTML(clinic.phone)||'대표전화는 개설 후 안내','',22)}${contact('chat','카카오톡 상담','',22)}${secureUrl(clinic.blog)?`<a href="${escapeHTML(secureUrl(clinic.blog))}">${icon('receipt',22)}<span>네이버 블로그</span></a>`:''}</div>`)}</div>${mapCard()}</div></div></section>`;}
const accidentReception=[['희망일 선택','보험 접수번호가 없어도 상담을 신청할 수 있습니다.'],['접수 정보 확인','사고일과 보험사 대인 접수번호가 있다면 알려주세요.'],['보장 범위 확인','담당자가 지급보증 여부와 필요한 서류를 확인합니다.'],['예약 확정','담당자 연락으로 시간을 확인한 뒤 방문합니다.']];
function hub(key){const d=departments[key];return crumb(key,'')+topBanner(d.name,d.intro,deptPhoto[key])+(key==='pain'?`<section class="jjuk-why" aria-label="척추, 관절은 쭉"><div class="wrap"><ul class="jw-lines"><li>척추, 관절은 <b>쭉</b></li></ul></div></section>`:'')+(key==='accident'?section('자동차보험 접수 순서',steps(accidentReception)):'')+
`<section class="pad hub-topics" aria-label="${d.name} 증상 목록"><ul class="topic-list">${topics[key].map(r=>topicRow(key,r)).join('')}</ul></section>`+band(key);}
function faq(rows){return '<div class="faq">'+rows.map(([q,a])=>`<details><summary><b>Q.</b><span>${q}</span>${icon('plus',16)}</summary><p>${a}</p></details>`).join('')+'</div>';}
function faqsFor(key){const first={pain:'검사와 동작 확인부터 시작합니다. 침이나 추나가 두렵다면 먼저 말씀해 주세요. 예상되는 자극과 불편을 듣고 치료를 선택할 수 있습니다.',accident:'사고 뒤 어디가 달라졌는지 듣고 위험 신호부터 확인합니다. 아픈 동작이나 무서운 치료가 있으면 먼저 말씀해 주세요.',herbal:'생활 리듬과 복용 약을 확인하는 상담부터 받을 수 있습니다. 복용이 걱정된다면 약 이름이나 포장 사진을 가져오세요.',rehab:'무리한 동작은 시키지 않습니다. 지금 할 수 있는 움직임부터 확인하고, 아프면 바로 멈추고 방법을 바꿉니다.'};
 const freq={pain:'처음에는 한 번 방문해 상태를 확인합니다. 통증의 기간과 움직임을 살핀 뒤 다음 평가 시점을 정하고, 그때 방문 간격을 조정합니다.',accident:'사고의 충격과 증상 변화에 따라 다릅니다. 첫 평가 뒤 다음 방문 시점을 정하고 생활 복귀 경과를 함께 봅니다.',herbal:'처방을 선택하면 복용 기간과 첫 경과 확인일을 함께 정합니다. 불편감이 생기면 그 전에 상담하세요.',rehab:'첫 평가 뒤 목표와 생활 일정에 맞춰 정합니다. 집에서 혼자 할 수 있게 되면 방문 간격을 늘립니다.'};
 const insurance=key==='accident'?'자동차보험은 보험사의 지급보증과 진료 항목에 따라 달라집니다. 대인 접수번호가 없어도 예약 상담은 가능합니다.':key==='rehab'?'진단과 치료 항목에 따라 건강보험 적용 여부가 다릅니다. 비급여 항목은 시작하기 전에 금액을 안내합니다.':key==='herbal'?'건강보험 적용 여부는 처방 종류와 대상 질환 등 요건에 따라 다릅니다. 처방 전에 본인부담금과 비급여 금액을 확인하세요.':'침·추나는 급여 요건과 환자 상황에 따라 본인부담금이 달라질 수 있습니다. 약침 등 비급여 항목은 시행 전에 비용을 안내합니다.';
 return [['처음인데 아프거나 무섭지 않을까요?',first[key]],['몇 회 정도 받아야 하나요?',freq[key]],['건강보험이 적용되나요?',insurance+' <a class="plainlink" href="#fees">비용 안내 '+icon('chev',12)+'</a>']];}
function urgentFor(key,id){return '';if(0)return '사고 뒤 팔다리에 새로 힘이 빠지거나 감각이 둔해지면 응급실로 가세요. 머리를 다친 뒤 두통이 심해지거나 반복해서 토하거나 의식이 흐려져도 즉시 119 또는 응급실을 이용하세요.';if(id==='back')return '회음부 감각이 둔해지거나 소변이 나오지 않는 등 대소변 조절에 갑자기 문제가 생기면 즉시 응급실로 가세요.';if(id==='knee')return '무릎이 갑자기 붉게 붓고 열이 나거나, 다친 뒤 체중을 싣지 못하거나 무릎이 걸려 펴지지 않으면 정형외과나 응급실에서 먼저 확인하세요.';if(id==='autonomic')return '가슴 통증이나 숨참이 함께 오거나 실신했다면 즉시 119 또는 응급실을 이용하세요.';if(id==='insomnia')return '잠든 사이 숨이 멈춘다는 말을 들었거나 우울한 기분이 2주 넘게 이어지면 수면 또는 정신건강의학과 진료를 함께 받으세요.';if(id==='women')return '갑자기 심한 아랫배 통증이 생기거나 출혈이 평소보다 크게 늘었을 때, 임신 가능성이 있을 때는 산부인과에서 먼저 확인하세요.';if(id==='menopause')return '폐경 후 질 출혈은 갱년기 증상으로 넘기지 말고 산부인과에서 확인하세요.';return '';}
function detail(key,r){const [id,label,title,scope,drawing,persona,quote,body,signals]=r,d=departments[key],urgent=urgentFor(key,id);return crumb(key,label)+topBanner(title,scope,deptPhoto[key])+
section('증상 이야기',`<div class="s1"><div><p class="persona">자주 듣는 이야기</p><h3>“${quote}”</h3><p class="body">${body}</p><p class="caption">진료실에서 자주 듣는 표현을 옮긴 예시입니다.</p></div><div class="ill">${art(drawing)}<span class="ill-label">${label}</span></div></div>`)+
section('이런 신호가 있다면',`<div class="sig">${signals.split('|').map(s=>`<div class="c">${icon('check',17)}<span>${s}</span></div>`).join('')}</div>${urgent?`<aside class="urgent"><strong>${['knee','insomnia','women','menopause'].includes(id)?'먼저 확인하세요':'예약보다 응급 평가가 먼저인 경우'}</strong>${urgent}</aside>`:''}`)+section('진료는 이렇게 진행해요',steps(careSteps[key]))+section('자주 묻는 질문',faq(faqsFor(key)))+band(key);}
function doctor(){
 const education=cvList([
 '경희대학교 한의과대학원 본초학교실 박사과정 재학',
 '경희대학교 한의과대학원 본초학교실 석사 졸업',
 '동국대학교 한의과대학 졸업'
 ]);
 const experience=cvList([
 '자생한방병원 강남 본원 TA센터 진료원장',
 '자생한방병원 강남 본원 한방재활의학과 전공의 수료',
 '자생한방병원 강남 본원 인턴 수료',
 'Muju Taekwondowon 2026 World Taekwondo Grand Prix Series 한의 진료실 의무위원',
 '자생 메디컬 아카데미 원장 · Project Manager',
 '해외 의료 연수단 교육 · ACCME 인증 관리 · 병원 투어 · 의료진 교육 자료 제작',
 '네이버 지식iN 상담한의사',
 '공중보건의사 직무교육 강사',
 '장성공립노인전문요양병원 한방과장',
 '전라남도 공중보건한의사 대표'
 ]);
 const certifications=cvList([
 '미국 근골격계초음파 (RMSK) 인증<small lang="en">Registered in Musculoskeletal® sonography, APCA</small>',
 '미국 교정운동전문가 NASM-CES<small lang="en">Corrective Exercise Specialist, National Academy of Sports Medicine</small>',
 'NSCA 상급 스포츠영양학 코치<small lang="en">Advanced Sport Nutrition Coach, NSCA Korea</small>',
 'FIFA Diploma in Football Medicine',
 '대한스포츠한의학회 공인 팀닥터 프로그램 수료',
 '척추신경추나의학회 정규과정 수료',
 '근거중심 일차의료 진료 가이드 교과서 개발 참여 (불면증, 암 치료 후유증)',
 '한방비만치료 전문가 과정 수료',
 'Michigan State University 정골의과대학(MSUCOM) 고급 정골의학 연수 완료'
 ]);
 const societies=cvList([
 '대한스포츠한의학회 정회원 · 기획위원',
 '대한통합레이저의학회 정회원',
 '한방재활의학과학회 평생회원',
 '한방비만학회 정회원',
 '대한동의방약학회 정회원',
 '대한한의약해외의료봉사단(KOMSTA) 정회원'
 ]);
 const papers=[
 ['만성 경항통 환자의 건강 관련 삶의 질 평가','Comparison of preference-based health-related quality of life measures for chronic neck pain: a pooled analysis of data from three RCTs','BMJ Open','https://pubmed.ncbi.nlm.nih.gov/39725423/',media.paperBmj],
 ['포공영의 전립선비대증 동물모델 연구','Effects of Taraxaci Herba (Dandelion) on Testosterone Propionate-Induced Benign Prostatic Hyperplasia in Rats','Nutrients','https://pubmed.ncbi.nlm.nih.gov/38674879/',media.paperNutrients],
 ['암 환자 보완치료에 관한 체계적 문헌고찰 개요','An Overview of Systematic Reviews: Complementary Therapies for Cancer Patients','Integrative Cancer Therapies','https://pubmed.ncbi.nlm.nih.gov/31876212/',media.paperIct]
 ];
 return crumb('doctor','의료진 소개')+topBanner('의료진 소개','진심으로 듣고, 정성껏 살피고, 친절하게 설명합니다.')+
 section('이성민 원장',`<div class="story doctor-story"><img src="${media.mainSide}" alt="이성민 대표원장"><div><h2>불편하다는 말부터<br>충분히 듣겠습니다</h2><p>언제부터, 어떤 때 불편한지 먼저 여쭙고 몸을 직접 살핍니다. 치료 방향은 알기 쉽게 설명드리고 함께 정하겠습니다.</p><p>아프지 않은 평범한 하루는 소중합니다. 그 하루를 되찾는 데 한의학의 강점을 가장 잘 살릴 수 있는 분야가 한방재활의학과라고 판단해 전공했습니다.</p><h3 class="credentials-heading">주요 약력</h3>${credentials}</div></div>`)+
`<section class="vow" aria-label="원장의 다짐"><div class="wrap"><p>예로부터 <b>쭉</b> 이어져 온 한의학,<br>그리고 하루가 다르게 변화하는 오늘의 한의사.</p><p>근거를 중심에 두고 현대과학과 발맞추며<br>한의학 본연의 가치를 지켜 가겠습니다.</p><p class="vow-last">무엇보다 찾아주시는 분들의 하루가<br>조금 더 행복해질 수 있도록,<br>스스로에게 떳떳한 의료인이 되겠습니다.</p><div class="vow-sign"><span>한방재활의학과 전문의</span>${signature}</div></div></section>`+
 section('학력·경력·자격',`<div class="cv-chapters">${[[null,'Education','학력','경희대학교 · 동국대학교',education],[null,'Clinic & Teaching','진료·교육·대외활동','임상 진료와 의료 교육, 지역사회 활동',experience],[null,'Certification','자격 및 연수','근골격계 초음파 · 교정운동 · 스포츠의학 · 추나',certifications],[null,'Society','학회 활동','학회 회원 및 위원 활동',societies]].map(([img,en,title,sub,body],i)=>`<article class="cv-chapter"><div class="cv-head"><p class="cv-no" lang="en">${String(i+1).padStart(2,'0')} · ${en}</p><h3>${title}</h3><p class="cv-sub">${sub}</p></div>${body}</article>`).join('')}</div>`)+
 section('수상 및 연구 이력',`<article class="award-one">${awardMark}<div><span class="award-year">수상</span><h3>보건복지부장관 표창</h3><p>일차의료건강증진사업</p></div></article><div class="research-heading"><h3>SCIE 1저자 다수 및 학술활동</h3><p>SCI(E) 논문 3편 · KCI 논문 5편 게재<br>ISPOR ASIA Tokyo 학회 포스터 제1저자 발표</p></div><div class="paper-list">${papers.map(paper=>`<article class="paper-card"><a class="paper-sheet" href="${paper[3]}" target="_blank" rel="noopener noreferrer" tabindex="-1" aria-hidden="true"><img src="${paper[4]}" width="1000" height="820" alt="" loading="lazy"></a><div><p class="paper-journal">${paper[2]}</p><h4>${paper[0]}</h4><p class="paper-title" lang="en">${paper[1]}</p><a href="${paper[3]}" target="_blank" rel="noopener noreferrer" class="plainlink">논문 정보 보기 ${icon('north',13)}<span class="sr-only">(새 창)</span></a></div></article>`).join('')}</div>`)+band(null);
}
function infoPage(id){let title=names[id],content='';
 if(id==='first')content=section('첫 방문 전에 궁금한 점',faq([['한 번 방문하면 얼마나 걸리나요?',escapeHTML(clinic.visitDuration)+' 초진에는 문진과 움직임 평가가 포함됩니다.'],['몇 번 방문해야 하나요?','첫 방문에서 생활 목표를 정하고, 증상과 재평가 결과에 따라 방문 간격을 상의합니다.'],['침이나 추나가 아플까 걱정돼요.','먼저 진찰을 받고 방법을 결정할 수 있습니다. 바늘이나 특정 동작이 두렵다면 진료 전에 말씀해 주세요.'],['보험과 비용은 어떻게 확인하나요?','진료 항목에 따라 급여 여부와 본인부담금이 달라집니다. <a class="plainlink" href="#fees">비급여 비용 안내 '+icon('chev',13)+'</a>'],['차를 가져가도 되나요?',escapeHTML(clinic.parking)||'주차 여부·대수·비용은 개원 장소 확정 후 오시는 길에 안내합니다.'],['무엇을 준비할까요?','복용 중인 약 목록과 기존 검사 결과가 있다면 가져오세요. 교통사고 상담은 대인 접수번호가 있으면 함께 준비해 주세요.']].concat(homeFaq)))+section('치료받은 날, 이렇게 지내세요',pairs([['침 · 약침','맞은 자리에 멍이 들거나 뻐근할 수 있습니다. 당일에는 사우나와 음주, 무리한 운동을 피해 주세요.'],['추나','근육통처럼 뻐근할 수 있습니다. 무거운 물건을 드는 일은 하루 이틀 미뤄 주세요.'],['한약','속이 불편하거나 두드러기가 생기면 복용을 멈추고 연락해 주세요.'],['바로 연락 주세요','통증이 갑자기 심해지거나 열이 날 때, 힘이 빠질 때 알려 주세요. 숨이 차거나 가슴이 아프면 119에 먼저 연락하세요.']]));
 if(id==='hours')content=section('요일별 진료시간',hoursTable()+'<p class="note">'+hourNote()+'</p>');
 if(id==='visit')content=section('방문 전 확인할 정보',visitTable()+(clinic.exteriorPhoto?`<img width="320" alt="한의원 건물 외관" src="${escapeHTML(clinic.exteriorPhoto)}">`:'<p class="note">건물 외관 사진과 출입구 안내는 개원 장소가 정해지면 등록합니다.</p>')+(secureUrl(clinic.mapUrl)?`<a class="plainlink" href="${escapeHTML(clinic.mapUrl)}">지도에서 보기 ${icon('north',14)}</a>`:''))+section('진료시간',hoursTable()+'<p class="note">'+hourNote()+'</p>');
 if(id==='fees')content=section('비급여 항목과 금액',`<p>${ready?'항목별 고지 금액입니다.':'개원 전 검토 중인 항목입니다. 세부 항목과 실제 금액은 확정 후 게시합니다.'}</p><table class="fees"><thead><tr><th>구분</th><th>단위</th><th>금액</th></tr></thead><tbody>${clinic.fees.map(row=>'<tr>'+row.map(s=>'<td>'+escapeHTML(s)+'</td>').join('')+'</tr>').join('')}</tbody></table><p class="note">건강보험 급여 항목은 본인부담금 기준이며 환자 상황과 적용 요건에 따라 달라질 수 있습니다.</p>`);
 if(id==='privacy')content=section(ready?'예약 개인정보 처리 안내':'개원 전 미리보기의 개인정보 처리',ready?`<p style="white-space:pre-line">${escapeHTML(clinic.booking.privacyText)}</p>`:`<div class="info-block"><h2>입력과 저장</h2><p>미리보기의 이름과 연락처는 예시값으로 고정되어 있습니다. 희망일과 시간은 현재 화면에만 표시되며, 예약 정보는 전송하거나 저장하지 않습니다.</p></div><div class="info-block"><h2>외부 서비스</h2><p>서체와 영상은 이 홈페이지에서 직접 제공하며 외부 서체 서비스에 연결하지 않습니다. 방문 통계 도구나 광고 쿠키도 사용하지 않습니다.</p></div><div class="info-block"><h2>실제 접수 시작 전</h2><p>예약 수집 항목과 목적, 보유 기간과 파기 방법, 수탁자와 국외 이전 해당 여부, 이용자 권리 및 담당자 연락처를 확정해 게시합니다.</p></div>`);
 const group=(id==='first'||id==='privacy')?'booking/general':'doctor';
 return crumb(group,title)+topBanner(title,'')+content+band(null);}
const hhmm=h=>String(Math.floor(h)).padStart(2,'0')+':'+(Number(h)%1?'30':'00');
function renderSlots(date,keep){
  const available=availableHours(date,clinic);
 if(!available.length)return '<p>선택할 수 있는 시간이 없습니다. 다른 날짜를 선택해 주세요.</p>';
 return [['오전',available.filter(h=>h<13)],['오후',available.filter(h=>h>13)]].filter(([,hours])=>hours.length).map(([label,hours])=>'<div class="slot-group"><span class="slot-label">'+label+'</span><div class="slot-options">'+hours.map(hour=>`<label class="slot"><input type="radio" name="time" value="${hour}" ${String(hour)===String(keep)?'checked':''} required><span>${hhmm(hour)}</span></label>`) .join('')+'</div></div>').join('');
}
function booking(key){
 const d=departments[key];const today=koreaNow().date,next=firstBookDate(clinic);
 const sample=ready?'':' readonly';
 return crumb('booking/general','진료 예약')+topBanner(d?d.name+' 진료 예약':'진료 예약',ready?'희망 일정을 남겨 주세요. 담당자 연락 후 예약이 확정됩니다.':'개원 전 미리보기 · 예약 절차를 살펴보세요.')+
 `<section class="pad form-section"><div class="form-intro"><strong>${ready?'예약 요청 안내':'예약 미리보기'}</strong><p>${ready?'담당자가 영업일 기준 '+clinic.booking.replyHours+'시간 이내에 연락드립니다.':'이름과 연락처는 예시로 표시됩니다. 날짜와 시간을 골라 다음 화면을 확인해 보세요. 실제 접수나 연락은 이루어지지 않습니다.'}</p></div><form id="appointment" data-key="${d?key:'general'}"><div class="form-grid">
 <div class="form-field wide"><label for="dept">진료 분야</label><select id="dept" name="department"><option value="general">아직 정하지 않았어요</option>${departmentKeys.map(k=>`<option value="${k}" ${key===k?'selected':''}>${departments[k].name}</option>`).join('')}</select></div>
 <div class="form-field"><label for="patient">이름</label><input id="patient" name="patient" type="text" maxlength="50" required autocomplete="${ready?'name':'off'}" ${sample} ${ready?'':'value="예시 방문자"'}></div>
 <div class="form-field"><label for="tel">연락처</label><input id="tel" name="phone" type="tel" ${ready?'inputmode="tel"':''} required autocomplete="${ready?'tel':'off'}" maxlength="22" ${sample} ${ready?'':'value="010-****-****"'}></div>
 <div class="form-field wide"><label for="date">희망일</label><input id="date" name="date" type="date" required min="${today}" value="${next}"></div>
 <fieldset class="wide"><legend>희망시간</legend><div id="slots" class="slots">${renderSlots(next)}</div><p class="note">한국 시간 기준 · 일요일, 휴진일, 점심시간 제외</p></fieldset>
 <div class="form-field wide" id="insurance-group" ${key==='accident'?'':'hidden'}><label for="insurance">보험 접수번호 (선택)</label><input id="insurance" name="insurance" maxlength="60" ${sample} placeholder="${ready?'접수번호가 있으면 입력하세요':'미리보기에서는 입력하지 않습니다'}"></div>
 <div class="form-field wide" id="accdate-group" ${key==='accident'?'':'hidden'}><label for="accdate">사고일자 (선택)</label><input id="accdate" name="accidentDate" type="date" max="${today}"></div>
 ${ready?`<div class="wide"><details><summary>예약 정보 수집 및 이용 안내</summary><p style="white-space:pre-line">${escapeHTML(clinic.booking.privacyText)}</p></details><label class="checklabel"><input type="checkbox" required name="consent" value="yes">예약 정보 수집·이용에 동의합니다.</label></div>`:''}</div><div class="formactions"><button class="btn" id="submit-book" type="submit">${ready?'예약 신청 보내기':'선택한 일정 확인하기'}${icon('arrow',16)}</button></div><div id="form-feedback" class="feedback" role="status"></div></form><div id="receipt" class="response" tabindex="-1" hidden></div></section>`;
}
function bindForm(){
 const form=byId('appointment');if(!form)return;
 const date=byId('date'),dept=byId('dept'),submit=byId('submit-book'),feedback=byId('form-feedback');
 const slots=byId('slots');
 function refresh(){const keep=form.elements.time?.value;slots.innerHTML=renderSlots(date.value,keep);submit.disabled=!availableHours(date.value,clinic).length;feedback.textContent='';}
 date.addEventListener('change',refresh);
 dept.addEventListener('change',()=>{const visible=dept.value==='accident';for(const name of ['insurance','accdate']){const el=byId(name);el.disabled=!visible;el.closest('.form-field').hidden=!visible;if(!visible)el.value='';}history.replaceState(null,'','#'+bookingLink(dept.value));const title=departments[dept.value]?.name;document.querySelector('.sub-visual h1').textContent=(title?title+' ':'')+'진료 예약';document.title=(title?title+' ':'')+'진료 예약 | '+clinic.brand;linkBooking(dept.value);document.querySelector('.bc').outerHTML=crumb(departments[dept.value]?dept.value:'','진료 예약');document.querySelectorAll('[data-nav]').forEach(a=>{if(a.dataset.nav===dept.value)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});});
 form.addEventListener('submit',async event=>{
   event.preventDefault();if(submit.disabled||!form.reportValidity())return;
   const hour=form.elements.time?.value;
   if(!hour||!availableHours(date.value,clinic).includes(Number(hour))){refresh();feedback.textContent='선택할 수 있는 시간을 다시 확인해 주세요.';return;}
   const displayDate=date.value.replace(/-/g,'. '),displayTime=hhmm(hour), chosen=departments[dept.value]?.name||'진료 분야 미정';
   const receipt=byId('receipt');
   function finish(title,body){form.hidden=true;receipt.hidden=false;receipt.innerHTML=`<h2>${title}</h2><p><strong>${chosen} · ${displayDate} · ${displayTime}</strong></p><p>${body}</p><div class="actions">${ready?'':'<button type="button" class="btn2" id="revise">일정 다시 선택</button>'}${button('홈으로','home',true,'home')}</div>`;const revise=byId('revise');if(revise)revise.onclick=()=>{receipt.hidden=true;form.hidden=false;refresh();date.focus();};receipt.focus();}
   if(!ready){finish('선택한 예시 일정입니다','예약 절차 미리보기를 마쳤습니다. 실제 예약 요청은 접수되지 않았습니다.');return;}
   if(form.elements.patient.value.trim()===''||!/^\+?\d{8,15}$/.test(form.elements.phone.value.replace(/[\s()-]/g,''))){feedback.textContent='이름과 연락 가능한 전화번호를 확인해 주세요.';return;}
   const data=Object.fromEntries(new FormData(form));data.time=displayTime;
   if(dept.value!=='accident'){delete data.insurance;delete data.accidentDate;}
   for(const control of form.elements)control.disabled=true;
   feedback.textContent='예약 요청을 전송하고 있습니다.';
   try{const result=await fetch(clinic.booking.endpoint,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(data),credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(15000)});if(!result.ok)throw Error('delivery');
     finish('예약 요청을 보냈습니다',`아직 확정 전입니다. 접수 담당자가 영업일 기준 ${clinic.booking.replyHours}시간 이내에 입력하신 연락처로 확인 연락을 드립니다.`);form.reset();
   }catch{feedback.innerHTML=`접수 여부를 확인할 수 없습니다. 다시 보내기 전에 <a href="tel:${escapeHTML(clinic.phone.replace(/[^+\d]/g,''))}">대표전화 ${escapeHTML(clinic.phone)}</a>로 확인해 주세요.`;}
   finally{for(const control of form.elements)control.disabled=false;}
 });
 refresh();
}
function layout(){
 const subList=g=>'<ul>'+g.subs.map(([href,n])=>`<li><a href="#${href}">${n}</a></li>`).join('')+'</ul>';
 const week=`평일 ${escapeHTML(clinic.weekdayDisplay)} · 토요일 ${escapeHTML(clinic.saturdayDisplay)} · 일요일 휴진`;
 byId('site-header').innerHTML=`<div class="head-main"><div class="wrap head-main-in">${wordmark()}<nav class="gnb" aria-label="주 메뉴"><ul class="gnb-list">${gnbGroups.map(g=>`<li class="gnb-item"><a class="gnb-top" href="#${g.id}" data-nav="${g.keys}">${g.label}</a>${subList(g).replace('<ul>','<ul class="gnb-sub">')}</li>`).join('')}</ul></nav><div class="head-actions"><a class="btn-solid top-book" href="#booking/general">진료 예약</a><button class="menu-btn" type="button" id="hamb" aria-label="전체 메뉴 열기" aria-expanded="false" aria-controls="drawer">${icon('menu',22)}</button></div></div></div>
<nav id="drawer" class="all-menu" aria-label="전체 메뉴" hidden><div class="all-menu-in">${gnbGroups.map(g=>`<section class="all-menu-group"><h2><a href="#${g.id}" data-nav="${g.keys}">${g.label}</a></h2>${subList(g)}</section>`).join('')}<div class="all-menu-actions"><a class="btn-solid top-book" href="#booking/general">진료 예약</a>${contact('phone','전화 상담','btn-line',18)}</div><p class="all-menu-foot">${ready?'':'2027년 개원 예정 · '}${week}</p></div></nav>`;
 byId('site-footer').innerHTML=`<div class="wrap foot-in"><p class="foot-slogan"><span lang="en">Back to ease,<br>all the way.</span><small>${slogan.ko}</small></p><div class="foot-top"><a class="foot-brand" href="#home" aria-label="쭉한의원 홈">${brandWordmark()}</a><nav class="foot-links" aria-label="이용 안내"><a href="#privacy"><strong>개인정보처리방침</strong></a><a href="#fees">비급여 진료비용</a><a href="#first">초진 안내</a><a href="#visit">오시는 길</a>${secureUrl(clinic.blog)?`<a href="${escapeHTML(secureUrl(clinic.blog))}">네이버 블로그</a>`:''}</nav></div><div class="foot-info"><p><span>상호 쭉한의원</span><span>대표자 이성민</span><span>사업자등록번호 ${escapeHTML(clinic.business)||'개원 시 공지'}</span><span>개설신고번호 ${escapeHTML(clinic.permit)||'개원 시 공지'}</span></p><p><span>주소 ${escapeHTML(clinic.address)||'개원 장소 확정 후 안내'}</span><span>대표전화 ${escapeHTML(clinic.phone)||'개설 후 안내'}</span><span>${week}</span></p><p class="foot-warn">치료 효과와 기간은 사람마다 다를 수 있습니다.</p><p class="foot-copy">© ${new Date().getFullYear()} 쭉한의원</p></div></div>`;
 byId('mobilebar').innerHTML=contact('phone','전화 상담','btn-line',18)+`<a class="btn-solid top-book" href="#booking/general">진료 예약</a>`;
 let side=byId('side-quick');if(!side){side=document.createElement('nav');side.id='side-quick';side.className='side-quick';side.setAttribute('aria-label','바로가기');document.body.append(side);}
 side.innerHTML=contact('phone','전화상담','',24)+contact('chat','카톡상담','',24)+`<a class="top-book" href="#booking/general">${icon('book',24)}<span>진료예약</span></a>`+(secureUrl(clinic.blog)?`<a href="${escapeHTML(secureUrl(clinic.blog))}">${icon('receipt',24)}<span>블로그</span></a>`:`<a href="#visit">${icon('pin',24)}<span>오시는 길</span></a>`);
}
// 휴대폰 아래 행동 줄: 첫 화면의 예약 버튼이 화면 밖으로 나간 뒤에만 보이고, 같은 버튼이 화면에 있으면 숨깁니다.
let barObserver=null;const barSeen=new Set();
function initActionBar(){
 const bar=byId('mobilebar');if(barObserver)barObserver.disconnect();barSeen.clear();
 const targets=[...document.querySelectorAll('[data-bar-hide]')];
 const show=on=>{if(bar.contains(document.activeElement)&&!on)return;bar.classList.toggle('is-shown',on);bar.inert=!on;bar.setAttribute('aria-hidden',String(!on));};
 if(!('IntersectionObserver' in window)||!targets.length){show(true);return;}
 barObserver=new IntersectionObserver(entries=>{entries.forEach(e=>{if(e.isIntersecting)barSeen.add(e.target);else barSeen.delete(e.target);});const hero=document.querySelector('.home-hero [data-bar-hide]');const heroGone=!hero||hero.getBoundingClientRect().bottom<0;show(heroGone&&barSeen.size===0);});
 targets.forEach(t=>barObserver.observe(t));show(false);
}

function linkBooking(key){document.querySelectorAll('.top-book').forEach(a=>a.href='#'+bookingLink(key));}
function setMenu(open){const btn=byId('hamb');byId('drawer').hidden=!open;btn.setAttribute('aria-expanded',String(open));btn.setAttribute('aria-label',open?'전체 메뉴 닫기':'전체 메뉴 열기');btn.innerHTML=icon(open?'close':'menu',24);document.documentElement.classList.toggle('menu-open',open);paintHeader();}
function renderRoute(focus=true){
 const [id='home',part='']=location.hash.slice(1).split('/');let html,title,axis=null;
 if(departments[id]){axis=id;const row=topics[id].find(x=>x[0]===part);html=row?detail(id,row):hub(id);title=row?row[2]:departments[id].name;}
 else if(id==='booking'){axis=departments[part]?part:null;html=booking(axis);title=(axis?departments[axis].name+' ':'')+'진료 예약';}
 else if(id==='doctor'){html=doctor();title='의료진';}
 else if(Object.hasOwn(names,id)){html=infoPage(id);title=names[id];}
 else{html=home();title='다시, 편안하게. 아픔 없이 쭉.';}
 const dialog=byId('dialog');if(dialog.open)dialog.close();setMenu(false);const app=byId('app');app.innerHTML=html;document.title=title+' | '+clinic.brand;
 const current=axis||id;document.querySelectorAll('[data-nav]').forEach(a=>{const keys=a.dataset.nav.split(' ');a.classList.toggle('is-current',keys.includes(current));if(keys[0]===current&&!part)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
 linkBooking(axis);bindForm();if(focus){app.focus({preventScroll:true});window.scrollTo(0,0);}
 initHomeMotion();initActionBar();initHeader();initRise();
}
let riseObserver;
function initRise(){
 if(riseObserver)riseObserver.disconnect();
 const items=[...document.querySelectorAll('.cv-chapter')];if(!items.length)return;
 items.forEach(el=>el.querySelectorAll('li').forEach((li,i)=>li.style.setProperty('--i',i)));
 if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 items.forEach(el=>el.classList.add('rise-ready'));
 riseObserver=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('is-in');riseObserver.unobserve(e.target);}}),{threshold:.18,rootMargin:'0px 0px -8% 0px'});
 items.forEach(el=>riseObserver.observe(el));
}

// 첫 화면 배경 영상: 화면에 보일 때만 재생하고, 동작 줄이기 설정이면 정지 화면으로 둡니다.
let userPaused=matchMedia('(prefers-reduced-motion: reduce)').matches;
let motionObserver=null, heroInView=true, dawnShown=false;
function applyMotion(){
 const hero=document.querySelector('.home-hero'); if(!hero)return;
 const paused=userPaused||!heroInView||document.hidden;
 hero.classList.toggle('is-paused',paused);
 applyGrove();
 for(const button of document.querySelectorAll('[data-motion-toggle]')){button.innerHTML=icon(userPaused?'play':'pause',14);button.setAttribute('aria-label',userPaused?'배경 영상 재생':'배경 영상 일시정지');}
 const video=hero.querySelector('video');
 if(!video||video.hidden||!video.src)return;
 if(paused){video.pause();return;}
 const source=video.src;
 video.play().catch(error=>{
  if(source!==video.src)return;// 이미 다음 판으로 넘어갔습니다.
  // Pausing or leaving the page can interrupt play(); this is not a failure.
  if(error.name==='AbortError'||!hero.isConnected||video.hidden)return;
  if(video.error)return;// 깨진 영상은 loadFilm이 다음 판으로 넘깁니다.
  if(error.name==='NotSupportedError'){video.hidden=true;return;}
  userPaused=true;applyMotion();
 });
}
// 기기가 하드웨어로 부드럽게 트는 판을 먼저 고릅니다. 큰 판이 버거운 기기는 2k판으로 내려가고, 고른 영상이 깨지면 다음 판, 그것도 안 되면 사진만 둡니다.
async function loadFilm(video,play){
 let films=[{src:clinic.video}];
 if(video.dataset.film!=='heroFilm'||!clinic.video){
  films=filmList(video.dataset.film).filter(film=>video.canPlayType(film.video.contentType));
  const check=navigator.mediaCapabilities;
  // 1초 안에 답이 없으면 기다리지 않고 가벼운 판부터 틉니다.
  const ask=film=>Promise.race([check.decodingInfo({type:'file',video:film.video}).catch(()=>null),new Promise(done=>setTimeout(done,1000))]);
  const facts=check?await Promise.all(films.map(ask)):[];
  const rank=(film,i)=>{const fact=facts[i];return !fact?(film.large?1:0):!fact.supported?4:fact.smooth&&fact.powerEfficient?0:film.large?3:fact.smooth?1:2;};
  films=films.map((film,i)=>[rank(film,i),film]).sort((a,b)=>a[0]-b[0]).map(pair=>pair[1]);
 }
 if(!video.isConnected)return;
 const next=()=>{const film=films.shift();if(!film){video.hidden=true;return;}video.src=film.src;play();};
 video.addEventListener('error',next);
 next();
}
let groveObserver=null, groveInView=false, cueObserver=null, groveCued=false;
function applyGrove(){
 const video=document.querySelector('.grove video');if(!video||video.hidden||!video.src)return;
 if(userPaused||!groveInView||document.hidden){video.pause();return;}
 video.play().catch(()=>{});// 재생이 막히면(저전력 모드 등) 첫 장면 사진이 그대로 보입니다.
}
function initGrove(){
 if(groveObserver)groveObserver.disconnect();
 groveInView=false;const video=document.querySelector('.grove video');if(!video)return;
 video.muted=true;video.defaultMuted=true;
 video.addEventListener('playing',()=>video.classList.add('is-playing'),{once:true});
 loadFilm(video,applyGrove);
 if(!('IntersectionObserver' in window)){groveInView=true;applyGrove();return;}
 groveObserver=new IntersectionObserver(entries=>{groveInView=entries[entries.length-1].isIntersecting;applyGrove();},{rootMargin:'500px 0px'});
 groveObserver.observe(video.parentElement);
}
// 대나무 이야기 글: 구획이 화면에 들어오면 광고 자막처럼 한 줄씩 또렷해집니다. 한 번만 보여 주고, 움직임을 줄인 기기에서는 처음부터 다 보입니다.
function initGroveWords(){
 if(cueObserver)cueObserver.disconnect();
 const words=document.querySelector('.grove-in');
 if(!words||groveCued||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 words.classList.add('is-waiting');
 // 서명까지 다 쓰이면 효과를 걷어 내 글자를 원래의 또렷한 상태로 돌려놓습니다.
 words.addEventListener('animationend',event=>{if(event.target.classList.contains('signature'))words.classList.remove('is-cued');});
 cueObserver=new IntersectionObserver(entries=>{
  if(!entries.some(entry=>entry.isIntersecting))return;
  groveCued=true;cueObserver.disconnect();words.classList.replace('is-waiting','is-cued');
 },{threshold:.35});
 cueObserver.observe(words);
}
function initHomeMotion(){
 initGrove();initGroveWords();
 if(motionObserver)motionObserver.disconnect();
 heroInView=true;const hero=document.querySelector('.home-hero');
 if(!hero)return;
 if(!dawnShown){
  dawnShown=true;hero.classList.add('is-dawn');
  // 안개가 다 걷히면 덮개를 치워 영상만 남깁니다.
  hero.querySelector('.hero-dawn').addEventListener('animationend',event=>{if(event.animationName==='mistFar')hero.classList.remove('is-dawn');});
 }
 const video=hero.querySelector('video');
 if(video){video.muted=true;video.defaultMuted=true;video.addEventListener('playing',()=>video.classList.add('is-playing'),{once:true});loadFilm(video,applyMotion);}
 if('IntersectionObserver' in window){
  motionObserver=new IntersectionObserver(entries=>{heroInView=entries[0].isIntersecting;applyMotion();},{threshold:.05});motionObserver.observe(hero);
 }
 applyMotion();
}
document.addEventListener('visibilitychange',applyMotion);
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',e=>{userPaused=e.matches;applyMotion();});
document.addEventListener('click',e=>{
 if(e.target.closest('[data-motion-toggle]')){userPaused=!userPaused;document.querySelector('.home-hero')?.classList.toggle('is-held',userPaused);applyMotion();}
});

// 홈 첫 화면 위에서는 머리글을 투명하게, 내려가면 흰 바탕으로 바꿉니다.
function initHeader(){const onHome=Boolean(document.querySelector('.home-hero'));document.body.classList.toggle('is-home',onHome);paintHeader();}
function paintHeader(){byId('site-header').classList.toggle('is-over',document.body.classList.contains('is-home')&&window.scrollY<40&&byId('drawer').hidden);}
window.addEventListener('scroll',paintHeader,{passive:true});

layout();renderRoute(false);
window.addEventListener('hashchange',()=>{renderRoute();});
document.addEventListener('click',e=>{
 if(e.target.closest('.skip')){e.preventDefault();byId('app').focus();return;}
 const hamburger=e.target.closest('#hamb,[data-open-menu]');if(hamburger){setMenu(byId('drawer').hidden);return;}
 document.querySelectorAll('.bc-drop[open]').forEach(d=>{if(!d.contains(e.target))d.open=false;});
 const target=e.target.closest('[data-contact]');
 if(target){if(target.dataset.contact==='phone'&&clinic.phone){location.href='tel:'+clinic.phone.replace(/[^+\d]/g,'');return;}const isPhone=target.dataset.contact==='phone';byId('dialog-title').textContent=isPhone?'대표전화 안내':'카카오톡 상담 안내';byId('dialog-text').textContent=isPhone?'개원 전으로, 대표번호는 개설 후 이곳에 안내합니다.':'개원 전으로, 상담 채널은 개설 후 이곳에 안내합니다.';byId('dialog').showModal();return;}
 const a=e.target.closest('a[href^="#"]');if(a&&a.hash===location.hash){setMenu(false);if(a.hash!=='#app'){e.preventDefault();window.scrollTo(0,0);}}
});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){const drop=document.querySelector('.bc-drop[open]');if(drop){drop.open=false;drop.querySelector('summary').focus();return;}if(!byId('drawer').hidden){setMenu(false);byId('hamb').focus();}return;}
});
byId('dismiss').onclick=()=>byId('dialog').close();

