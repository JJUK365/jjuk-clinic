# 무손실 원본을 만들고(film.py) 홈페이지에 올릴 파일로 굽는다. 40장쯤 더 이어서 구운 뒤 마지막 장에서 자르면 반복 이음매 앞뒤 화질이 같아진다.
# 옅은 농담이 계단지지 않도록 모두 10비트로 만든다. 결과는 out/에 생긴다.   쓰는 법: bash encode.sh
set -e
PIX=yuv420p10le;COL="-color_primaries bt709 -color_trc bt709 -colorspace bt709"
raw(){ python3 film.py $1 film $1.mkv -vf scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_inp -c:v libx264 -preset ultrafast -qp 0 -pix_fmt $PIX $COL; }
cut(){ ffmpeg -v error -y -i $1 -c copy -frames:v $N -movflags +faststart $2 $3; rm $1; }
h5(){ ffmpeg -v error -y -stream_loop 1 -i $1 -frames:v $M $2 -c:v libx265 -preset fast -crf $3 -x265-params "$X" -pix_fmt $PIX $COL -an x.mp4; cut x.mp4 "-tag:v hvc1" $4; echo $4; }
a1(){ ffmpeg -v error -y -stream_loop 1 -i $1 -frames:v $M $2 -c:v libsvtav1 -preset 8 -crf $3 -g 1300 -svtav1-params "tune=0:scd=0:enable-tf=0" -pix_fmt $PIX $COL -an y.mp4 2>&1 | grep -v "^Svt" || true; cut y.mp4 "" $4; echo $4; }
X="log-level=error:keyint=1300:min-keyint=1300:scenecut=0:bframes=4:b-adapt=0:ipratio=1.1:pbratio=1.15:qcomp=0.7:aq-mode=3"

# 대나무 이야기: 1초 30장
N=481;M=520;X="$X:zones=0,14,b=1.6/446,520,b=1.7"
raw grove; S="-vf scale=1920:864:flags=lanczos";TALL="-vf crop=1296:1440:952:0"
a1 grove.mkv "" 24 jjuk-grove-3k-av1.mp4;        h5 grove.mkv "" 21.5 jjuk-grove-3k-hevc.mp4
a1 grove.mkv "$S" 19 jjuk-grove-2k-av1.mp4;      h5 grove.mkv "$S" 19.5 jjuk-grove-2k-hevc.mp4
a1 grove.mkv "$TALL" 21 jjuk-grove-tall-av1.mp4; h5 grove.mkv "$TALL" 20 jjuk-grove-tall-hevc.mp4

# 사진(sRGB)과 영상의 밝기가 맥에서도 같게 보이도록 전달 특성을 sRGB로 적어 넣는다(다시 굽지 않음)
mkdir -p out
for f in jjuk-*-av1.mp4 jjuk-*-hevc.mp4; do
 case $f in *av1*) B="av1_metadata=transfer_characteristics=13";G="";; *) B="hevc_metadata=transfer_characteristics=13";G="-tag:v hvc1";; esac
 ffmpeg -v error -y -i $f -c copy -bsf:v $B $G -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -movflags +faststart out/$f
done
