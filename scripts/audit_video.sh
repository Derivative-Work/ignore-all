# The auditors' copy (human interventions 72): rc2's shots 1 to 56 (its first 8,055 frames, unchanged since) and the
# closing's preview (57's live test and the typed credits' mock-up), with the edit's sound (take A's typing in it), at
# 1280x720, two-pass x264 (VB, default 470 kb/s), AAC mono (AB, default 64 kb/s), under 30 MiB. bash scripts/audit_video.sh
set -e
cd /home/antiai-aiclub/Projects/ignore-all
OUT=${OUT:-edit/audit/ignore-all-audit-720p.mp4}
F="[0:v]trim=end_frame=8055,setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,setsar=1[a];[1:v]setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,setsar=1[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]"
for p in 1 2; do
  A="-an -f null /dev/null"; [ $p = 2 ] && A="-map 2:a -ac 1 -c:a aac -b:a ${AB:-64k} -movflags +faststart $OUT"
  nice -n 10 ffmpeg -v error -y -i renders/final/ignore-all_1080p_rc2.mp4 -i scratch/tmp/closing_mock_v2.mp4 -i edit/audio/ignore-all-edit-nofallback.wav \
    -filter_complex "$F" -map "[v]" -c:v libx264 -preset slow -b:v ${VB:-470k} -pass $p -passlogfile scratch/tmp/audit2pass \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -map_metadata -1 -shortest $A
done
ls -la $OUT; ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,width,height,nb_frames -of compact $OUT
