#!/bin/bash
# 대나무 이야기 영상을 다시 굽는다: bash story_encode.sh   (결과는 out/)
set -e
[ -f libridge.so ] || gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libridge.so ridge.c -lm
N=481;mkdir -p out
LL="-vf scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_inp -c:v libx264 -preset ultrafast -qp 0 -pix_fmt yuv420p10le -color_primaries bt709 -color_trc bt709 -colorspace bt709"
C709="-pix_fmt yuv420p10le -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an"
X="log-level=error:keyint=700:min-keyint=700:scenecut=0:bframes=4:b-adapt=0:ipratio=1.1:pbratio=1.15:qcomp=0.7:aq-mode=3:no-sao=1:deblock=-1,-1"
cut(){ ffmpeg -v error -y -i $1 -c copy -frames:v $N -bsf:v $2 $3 -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -movflags +faststart out/$4;rm $1; }
h5(){ ffmpeg -v error -y -i $1 $2 -c:v libx265 -preset fast -crf $3 -x265-params "$X" $C709 x.mp4;cut x.mp4 hevc_metadata=transfer_characteristics=13 "-tag:v hvc1" $4; }
a1(){ ffmpeg -v error -y -i $1 $2 -c:v libsvtav1 -preset 8 -crf $3 -g 700 -svtav1-params "tune=0:scd=0:enable-tf=0" $C709 y.mp4;cut y.mp4 av1_metadata=transfer_characteristics=13 "" $4; }
S="-vf scale=1920:864:flags=lanczos"
python3 story_film.py tall film gtall.mkv $LL
python3 story_film.py wide film gwide.mkv $LL
a1 gtall.mkv "" 32 jjuk-grove-tall-av1.mp4;  h5 gtall.mkv "" 25 jjuk-grove-tall-hevc.mp4
a1 gwide.mkv "$S" 28 jjuk-grove-2k-av1.mp4;  h5 gwide.mkv "$S" 24 jjuk-grove-2k-hevc.mp4
a1 gwide.mkv "" 36 jjuk-grove-3k-av1.mp4;    h5 gwide.mkv "" 25 jjuk-grove-3k-hevc.mp4
