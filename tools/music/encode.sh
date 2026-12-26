#!/bin/bash
# Turn a performance into the streaming files the /music page plays (HLS, fMP4):
#   three video sizes (1080p, 720p, 480p, all 2 s keyframes, graded with grade.cube) and one AAC track per audio mix.
# Usage: encode.sh VIDEO OUTDIR "Name:mix.wav:offset" ["Name:mix.wav:offset" ...]
#   offset = seconds to trim from the start of the mix so it lines up with the video (from align.py)
#   Browsers show the first picture of these files at 0.067 s (two frames, for the B-frames), whatever ffprobe says, and AAC adds
#   0.023 s of its own, so the sound should start 0.044 s in: take 0.044 off the offset. Check with a cross-correlation.
#   For Raag Yaman the export itself has its sound a little late: Rohit chose it 50 ms earlier by eye, hence 0.576 below.
# Example (Raag Yaman):
#   encode.sh "RagaYamanDhrupad - HD 1080p.mov" out \
#     "Natural hall:Final_Cut_Rohit_1_PhatfxCEQAirRev.wav:0.576" "Studio:Final_Cut_Rohit_4_PhatfxCEQ-DigRev32b-SEQ.wav:0.576" \
#     "Tuned:Final_Cut_Rohit_7_PhatfxCEQAirRevLow32b-PitchCor.wav:0.576"
# Then:  python grade.py grade.cube (once, before this);  python analyse.py MIX.wav OFFSET DURATION OUTDIR/analysis
set -e
IN=$1; OUT=$2; shift 2
HERE=$(cd "$(dirname "$0")" && pwd); LUT="$HERE/grade.cube"; [ -f "$LUT" ] || python3 "$HERE/grade.py" "$LUT"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
mkdir -p "$OUT"
O="-an -c:v libx264 -preset veryfast -profile:v high -pix_fmt yuv420p -g 60 -keyint_min 60 -sc_threshold 0 -flags +cgop"
H="-f hls -hls_time 4 -hls_playlist_type vod -hls_segment_type fmp4 -hls_flags independent_segments -hls_fmp4_init_filename init.mp4"
mkdir -p "$OUT/v1080" "$OUT/v720" "$OUT/v480"
ffmpeg -nostdin -y -i "$IN" -filter_complex "[0:v:0]lut3d=$LUT,split=3[a][b][c];[b]scale=1280:720[b2];[c]scale=854:480[c2]" \
  -map "[a]" $O -b:v 7000k -maxrate 8000k -bufsize 14000k $H -hls_segment_filename "$OUT/v1080/seg%04d.m4s" "$OUT/v1080/index.m3u8" \
  -map "[b2]" $O -b:v 3000k -maxrate 3500k -bufsize 6000k $H -hls_segment_filename "$OUT/v720/seg%04d.m4s" "$OUT/v720/index.m3u8" \
  -map "[c2]" $O -b:v 1200k -maxrate 1400k -bufsize 2400k $H -hls_segment_filename "$OUT/v480/seg%04d.m4s" "$OUT/v480/index.m3u8"
{ echo '#EXTM3U'; echo '#EXT-X-VERSION:7'; echo '#EXT-X-INDEPENDENT-SEGMENTS'; } > "$OUT/master.m3u8"
k=0
for spec in "$@"; do
  name=${spec%%:*}; rest=${spec#*:}; wav=${rest%:*}; off=${rest##*:}; dir="a$k"; mkdir -p "$OUT/$dir"
  ffmpeg -nostdin -v error -y -i "$wav" -af "atrim=start=$off,asetpts=PTS-STARTPTS,apad=whole_dur=$DUR" -t "$DUR" \
    -c:a aac -b:a 256k -ar 44100 -ac 2 $H -hls_segment_filename "$OUT/$dir/seg%04d.m4s" "$OUT/$dir/index.m3u8"
  def=$([ $k = 0 ] && echo YES || echo NO)
  echo "#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID=\"aud\",NAME=\"$name\",DEFAULT=$def,AUTOSELECT=$def,CHANNELS=\"2\",URI=\"$dir/index.m3u8\"" >> "$OUT/master.m3u8"
  k=$((k + 1))
done
cat >> "$OUT/master.m3u8" <<M
#EXT-X-STREAM-INF:BANDWIDTH=8400000,AVERAGE-BANDWIDTH=7300000,RESOLUTION=1920x1080,CODECS="avc1.640028,mp4a.40.2",AUDIO="aud"
v1080/index.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=3900000,AVERAGE-BANDWIDTH=3300000,RESOLUTION=1280x720,CODECS="avc1.64001f,mp4a.40.2",AUDIO="aud"
v720/index.m3u8
#EXT-X-STREAM-INF:BANDWIDTH=1700000,AVERAGE-BANDWIDTH=1500000,RESOLUTION=854x480,CODECS="avc1.64001e,mp4a.40.2",AUDIO="aud"
v480/index.m3u8
M
echo "done: $OUT"
