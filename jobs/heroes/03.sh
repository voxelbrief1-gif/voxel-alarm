# full-size stills of our clips (original seconds)
cd ../s; mkdir -p st; g() { n=$1; shift; for t in "$@"; do b=""; for f in c/*$n*.mp4; do s=${f%.mp4}; s=${s##*_}; [ "$s" -le "${t%.*}" ] && { [ -z "$b" ] || [ "$s" -gt "$bs" ]; } && { b=$f; bs=$s; }; done; ffmpeg -nostdin -v error -y -ss "$(python3 -c "print($t-$bs)")" -i "$b" -frames:v 1 -q:v 2 "st/${n}_$t.jpg"; done; }
g ieZb 7.6 8.8 9.6 24.6 26.0 35.0 66.0 67.0 86.5 130.0 133.0 152.3 276.5 296.5 304.5
g KH4t 79.0 104.5 105.2 106.3 435.0 477.0
g XF1O 41.0 43.0 49.5 51.5 55.5 56.6 57.0
g GTNN 11.0 13.0 24.0 64.5 70.0 72.5 92.5 100.0 106.5 107.5
g boT0 118.8 148.8 153.5 158.5 160.0 163.0 142.5
g VBYk 78.4 487.5 496.0
g JOeH 285.5 290.0 293.0 310.5 317.0 322.0
g 961x 39.6 41.5 58.6
g Vr0X 957.0 970.0 972.0 1000.0 1010.0
g WJjM 58.0 60.5
zip -q -0 st.zip st/*.jpg; split -b 9000000 -d -a 1 st.zip st_part; for x in st_part?; do mv $x $x.bin; done; rclone copy . "vb2drive:BUILDS/PX_$JOB/look" --include "st_part*" --max-depth 1 -q; ls -l st_part*; ls st | wc -l
