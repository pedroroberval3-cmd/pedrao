#!/bin/bash
# voz + trilha com ducking, normalizado em -14 LUFS / pico -1 dBTP
S=/tmp/claude-0/s/383307807710/scratchpad
for v in "$@"; do
D=$(python3 -c "import json;print(json.load(open('$S/nar/$v.json'))['dur']+1.6)")
F="[0:a]aformat=channel_layouts=mono,adelay=250,apad,atrim=0:$D,highpass=f=70,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=12:release=140:makeup=2,loudnorm=I=-16:TP=-2:LRA=7,aresample=44100,asplit=3[v][k][r];[r]aecho=0.7:0.5:43|71|113:0.22|0.16|0.10,highpass=f=300,volume=0.20[rv];[v]pan=stereo|c0=c0|c1=c0[vs];[rv]pan=stereo|c0=c0|c1=c0[rs];[1:a]loudnorm=I=-24:TP=-4:LRA=14,aresample=44100,equalizer=f=2500:t=q:w=1:g=-3[m];[k]pan=stereo|c0=c0|c1=c0[ks];[m][ks]sidechaincompress=threshold=0.03:ratio=3.5:attack=60:release=650[md];[vs][rs][md]amix=inputs=3:normalize=0:duration=first,atrim=0:$D[x]"
ffmpeg -v error -y -i $S/nar/$v.wav -i $S/mus/$v.wav -filter_complex "$F;[x]anull[o]" -map "[o]" -ar 44100 $S/mix/$v.tmp.wav
G=$(ffmpeg -hide_banner -i $S/mix/$v.tmp.wav -af loudnorm=print_format=json -f null - 2>&1 | grep input_i | grep -oE '[-0-9.]+')
ffmpeg -v error -y -i $S/mix/$v.tmp.wav -af "volume=$(python3 -c "print(-14-($G))")dB,alimiter=limit=0.87:attack=3:release=60:level=0" -ar 48000 $S/mix/$v.wav; rm $S/mix/$v.tmp.wav
echo $v $(ffmpeg -hide_banner -i $S/mix/$v.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|LRA|Peak):" | tail -3 | tr -s ' ')
done
