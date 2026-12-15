#!/usr/bin/env bash
# Rebuild both videos from the enhanced voice. Usage: video/remux.sh [semitones]   (default 2)
set -euo pipefail
cd "$(dirname "$0")"
ST=${1:-2}
P=$(python3 -c "print(2**($ST/12))")
VOICE="rubberband=pitch=$P:formant=preserved:pitchq=quality:transients=smooth,equalizer=f=3000:t=q:w=1.2:g=1,loudnorm=I=-16:TP=-1.5:LRA=9"
# teaser: pitch, then a 1.6 s pause at 29.4 s
ffmpeg -loglevel error -y -i teaser/voice/teaser_vo_enhanced.wav -filter_complex \
  "[0]$VOICE,asplit[x][y];[x]atrim=0:29.4,apad=pad_dur=1.6[a];[y]atrim=29.4,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[o]" -map "[o]" -ar 48000 teaser/voice/teaser_vo_final.wav
D=$(python3 -c "print(42.564714+2.9)")
ffmpeg -loglevel error -y -i teaser/media/videos/teaser2/1080p30/Teaser2.mp4 -i title/TeaserTitle.mp4 -i teaser/voice/teaser_vo_final.wav -filter_complex \
  "[1:v]trim=0:2.9,setpts=PTS-STARTPTS[t];[0:v][t]concat=n=2:v=1:a=0,format=yuv420p[v];[2:a]apad=whole_dur=$D,aformat=channel_layouts=stereo[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -movflags +faststart -t $D teaser/teaser.mp4
# demo: pitch, then a 3 s pause at 17.6 s
ffmpeg -loglevel error -y -i demo_walkthrough/voice/demo_vo_enhanced.wav -filter_complex \
  "[0]$VOICE,asplit[x][y];[x]atrim=0:17.6,apad=pad_dur=3.0[a];[y]atrim=17.6,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[o]" -map "[o]" -ar 48000 demo_walkthrough/voice/demo_vo_final.wav
D=$(python3 -c "print(21.0+82.4667+14.5333)")
ffmpeg -loglevel error -y -i demo_walkthrough/media/videos/cards/1080p30/DemoIntro.mp4 -i demo_walkthrough/demo_tour.mp4 -i demo_walkthrough/media/videos/cards/1080p30/DemoOutro.mp4 -i demo_walkthrough/voice/demo_vo_final.wav -filter_complex \
  "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[2:v]fps=30,setsar=1[c];[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v];[3:a]apad=whole_dur=$D,aformat=channel_layouts=stereo[au]" \
  -map "[v]" -map "[au]" -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -movflags +faststart -t $D demo_walkthrough/demo_walkthrough.mp4
echo done
