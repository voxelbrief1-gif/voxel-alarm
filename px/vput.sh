# vput.sh LISTFILE : finished files from the delivery folder -> upload storage. The list (name|bytes|signed link) lives only on the private Drive.
D=vb2drive:BUILDS/PX_FINAL_${JOB%%_*}; mkdir -p ../s/up; cd ../s/up; rclone copyto "gd:PX_build/$JOB/$1" l.txt -q; chmod 600 l.txt
while IFS='|' read -r N S U; do [ -z "$N" ] && continue; rclone copyto "$D/$N" "$N" -q </dev/null; A=$(stat -c %s "$N"); [ "$A" = "$S" ] || { echo "SIZE $N $A want $S"; continue; }
  X=$(curl -sS -D - -o /dev/null -X POST -H "x-goog-resumable: start" -H "x-upload-content-type: video/mp4" -H "x-upload-content-length: $S" -H "Content-Length: 0" "$U" </dev/null | tr -d '\r' | grep -i '^location:' | tail -1 | sed 's/^[^:]*: *//')
  [ -n "$X" ] && echo "PUT $N $(curl -sS -o /dev/null -w '%{http_code}' -X PUT -T "$N" "$X" </dev/null)" || echo "REFUSED $N"
done < l.txt
