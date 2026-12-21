# VoxelBrief Dec 22 set clips (Megabonk + Karlson for the Dani long + Short 1, GTA 6 cheat clips for Short 2). Light job, ~10-15 min.
# Every video is LICENCE-CHECKED here (YouTube says "Creative Commons Attribution"), only the needed seconds, 1080p H.264, fixed names.
# All ids below were found with the YouTube API Creative Commons filter (voxel-alarm ccsearch, Dec 21). Run by Claude via the laptop session.
# Output: Downloads\VB_clips_2026-12-22 (+ licences.txt, picks.txt) -> private Kaggle dataset vb-clips-2026-12-22.
$d="$env:USERPROFILE\Downloads\VB_clips_2026-12-22"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d; $ProgressPreference='SilentlyContinue'
if(!(Test-Path yt-dlp.exe)){Invoke-WebRequest https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe -OutFile yt-dlp.exe}
if(!(Test-Path ffmpeg.exe)){Invoke-WebRequest https://github.com/yt-dlp/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip -OutFile ff.zip; Expand-Archive ff.zip ff -Force; Copy-Item ff\*\bin\ffmpeg.exe,ff\*\bin\ffprobe.exe .; Remove-Item ff.zip,ff -Recurse -Force}
$f='bv*[height<=1080][height>=720][vcodec^=avc1]+ba[ext=m4a]/b[height<=1080][height>=720][vcodec^=avc1]'
$lic=@(); $picks=@()
$BAN='(?i)\b(pc port|pc version|on pc|download|install|crack|launcher|repack|torrent|free|mod|mods|modded|fivem|leak|leaked|emulator|reshade|rtx|ray ?tracing|remaster|remake|graphics|4k60|reaction|react|tutorial|how to get)\b'
$REFS='(?i)(magicaroo|gamebroo|randomly speaking)'
function Get-Lic($id){ (.\yt-dlp.exe --skip-download --no-warnings --print "%(license)s|%(channel)s|%(width)s|%(height)s|%(duration)s|%(title)s" "https://www.youtube.com/watch?v=$id" 2>$null) }
function Save-Clip($id,$name,$sec,$info){
  .\yt-dlp.exe -q --progress -f $f --merge-output-format mp4 --ffmpeg-location . --download-sections "*$sec" --force-keyframes-at-cuts -o "$name.%(ext)s" "https://www.youtube.com/watch?v=$id"
  if(Test-Path "$name.mp4"){ $script:picks += "$name <- $id $sec | $info"; "OK $name ($id $sec)"; return $true } else { "FAIL $name ($id)"; return $false }
}
# fixed candidate (licence checked first), else CC search: first result whose title matches $must, not $BAN, not a reference creator
function Get-Best($name,$ids,$query,$must,$sec,$maxdur){
  $cands=@($ids)
  if($query){
    $u="https://www.youtube.com/results?search_query=$([uri]::EscapeDataString($query))&sp=EgIwAQ%253D%253D"   # sp = Creative Commons filter
    $cands += (.\yt-dlp.exe --flat-playlist --no-warnings --playlist-end 12 --print id $u 2>$null)
  }
  foreach($id in ($cands | Select-Object -Unique)){
    if(!$id){continue}
    $i = Get-Lic $id; $script:lic += "$name candidate $id : $i"
    if(!$i){continue}; $p=$i -split '\|',6
    if($p[0] -notmatch 'Creative Commons'){ "  skip $id (not CC BY: $($p[0]))"; continue }
    if($p[1] -match $REFS){ "  skip $id (reference creator)"; continue }
    if($p[5] -match $BAN){ "  skip $id (title: $($p[5]))"; continue }
    if($must -and $p[5] -notmatch $must){ "  skip $id (title does not match: $($p[5]))"; continue }
    $vw=0; $vh=0; $dur=0.0; [void][int]::TryParse($p[2],[ref]$vw); [void][int]::TryParse($p[3],[ref]$vh); [void][double]::TryParse($p[4],[ref]$dur)
    if($vh -gt $vw){ "  skip $id (vertical)"; continue }
    if($vh -lt 720){ "  skip $id (under 720p)"; continue }
    $s=$sec; if(!$s){ if($dur -le $maxdur){$s="0-$([int]$dur)"}else{$s="20-$([int](20+$maxdur))"} }
    if(Save-Clip $id $name $s "$($p[1]) | $($p[0]) | $($p[5])"){ return }
  }
  "MISSING $name : no Creative Commons video passed (tell Claude)"
}
function Get-Fixed($name,$id,$sec){
  $i = Get-Lic $id; $script:lic += "$name fixed $id : $i"
  if(!$i){ "MISSING $name : $id unreadable"; return }
  $p=$i -split '\|',6
  if($p[0] -notmatch 'Creative Commons'){ "MISSING $name : $id not CC BY ($($p[0]))"; return }
  $vw=0; $vh=0; [void][int]::TryParse($p[2],[ref]$vw); [void][int]::TryParse($p[3],[ref]$vh)
  if($vh -gt $vw -or $vh -lt 720){ "MISSING $name : $id vertical or under 720p"; return }
  [void](Save-Clip $id $name $sec "$($p[1]) | $($p[0]) | $($p[5])")
}
# ---- Megabonk gameplay (Gaming and Rock, "My Bandit Build (No Commentary)" KE9aFceJ-bw, CC BY) - long + Short 1
Get-Fixed 'm01_forest' 'KE9aFceJ-bw' '0:30-2:30'
Get-Fixed 'm02_shield' 'KE9aFceJ-bw' '7:30-9:30'
Get-Fixed 'm03_purple' 'KE9aFceJ-bw' '16:30-18:30'
Get-Fixed 'm04_boss' 'KE9aFceJ-bw' '25:30-27:30'
Get-Fixed 'm05_spiral' 'KE9aFceJ-bw' '29:00-31:00'
Get-Fixed 'm06_desert' 'KE9aFceJ-bw' '39:50-41:50'
# ---- Megabonk movement / chaos (snek, CC BY) - backups
Get-Fixed 'm07_moves' 'knszNWVfArQ' '0:05-2:20'
Get-Fixed 'm08_random' 'n1QxDtKz588' '10:00-12:00'
# ---- Karlson (Dani's older game) speedruns, CC BY
Get-Fixed 'k01_karlson' 'ZwryQWbIEvk' '0:00-0:18'
Get-Fixed 'k02_karlson' 'ifexh4CSw0U' '0:00-0:17'
Get-Fixed 'k03_karlson' 'LJTp8e2Gq2U' '0:20-2:20'
Get-Fixed 'k04_karlson' 'VF4WEnkocfY' '0:05-2:30'
# ---- GTA 6 cheats (Short 2), CC BY: DPJ "17 Working Cheat Codes", How to Everything cheat videos, LunarGaming tank
Get-Fixed 'g21_cheatenter' 'a78-WeEiTRs' '0:45-2:15'
Get-Fixed 'g22_cheatlist' 'a78-WeEiTRs' '3:00-4:50'
Get-Fixed 'g23_cheatsall' 'EAd8gCnfFFs' '0:00-2:00'
Get-Fixed 'g24_godmode' 'UuNNHyDDvl8' '0:00-1:23'
Get-Fixed 'g25_cheatsave' 'k7O5qf7vrj0' '0:00-1:15'
Get-Fixed 'g26_tank' 'PwhDKUx5lLY' '0:30-2:30'
$lic | Out-File licences.txt -Encoding utf8
$picks | Out-File picks.txt -Encoding utf8
if(Get-Command python -ErrorAction SilentlyContinue){ python -c "import scenedetect" 2>$null; if($LASTEXITCODE -eq 0){ foreach($m in Get-ChildItem *.mp4){ python -m scenedetect -q -i $m.Name detect-adaptive list-scenes -f "$($m.BaseName)_scenes.csv" 2>$null } } }
"---- PICKS:"; $picks
# ---- VoxelBrief: clips -> YOUR private Kaggle dataset (template v2, Dec 20 2026). Paste this block at the END of the day's clip
#      script, right BEFORE the line that removes yt-dlp.exe/ffmpeg.exe/ffprobe.exe (it needs ffprobe for the checks).
#      Needs once: the Kaggle token in %USERPROFILE%\.kaggle\access_token (done Dec 20). Token is never printed.
#      Tools: uv.exe (Astral, MIT/Apache) downloaded once to %USERPROFILE%\vb_uv; it runs the official "kaggle" CLI in its own cache.
#      No token -> nothing changes: upload the clips folder to Drive as before.
$tok = "$env:USERPROFILE\.kaggle\access_token"
if (!(Test-Path $tok)) { "KAGGLE TOKEN MISSING: clips stay here, upload the folder to Drive as before" }
else {
  # 1. checks BEFORE upload (same rules as preflight C2/C3): no vertical / under-720p clip, no two files with the same video
  $bad = @(); $seen = @{}
  foreach ($m in Get-ChildItem *.mp4) {
    $wh = ((.\ffprobe.exe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $m.Name) -split ',')
    if ($wh.Count -ge 2) { $w = [int]$wh[0]; $h = [int]$wh[1]; if ($h -gt $w -or [Math]::Min($w, $h) -lt 720) { $bad += "VERTICAL/LOW-RES: $($m.Name) ${w}x${h}" } }
    $hs = (Get-FileHash $m.FullName -Algorithm SHA1).Hash
    if ($seen.ContainsKey($hs)) { $bad += "SAME VIDEO: $($m.Name) = $($seen[$hs])" } else { $seen[$hs] = $m.Name }
  }
  if ($bad.Count) { "CLIP CHECK (send these lines to Claude):"; $bad }
  # 2. uv + kaggle CLI (first time only downloads)
  $U = "$env:USERPROFILE\vb_uv"; New-Item -ItemType Directory -Force $U | Out-Null
  if (!(Test-Path "$U\uvx.exe")) {
    Invoke-WebRequest https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip -OutFile "$U\uv.zip"
    Expand-Archive "$U\uv.zip" $U -Force; Remove-Item "$U\uv.zip" -Force
  }
  $env:UV_CACHE_DIR = "$U\cache"; $env:KAGGLE_API_TOKEN = (Get-Content $tok -Raw).Trim()
  function kg { & "$U\uvx.exe" --quiet --from kaggle kaggle @args }
  $own = ''
  try { $own = (((kg datasets list --mine --csv) | Select-Object -Skip 1 | Select-Object -First 1) -split ',')[0].Split('/')[0] } catch {}
  if (!$own) { "KAGGLE: could not read your Kaggle user name (token check failed?). Upload the folder to Drive as before." }
  else {
    # 3. dataset vb-clips-<date>: create first time, new version after that; files go as they are (no zip)
    $name = Split-Path (Get-Location) -Leaf
    $slug = ('vb-clips-' + ($name -replace '^VB_clips_', '')).ToLower() -replace '[^a-z0-9-]', '-'
    $name | Out-File folder.txt -Encoding ascii
    (@{ title = $slug; id = "$own/$slug"; licenses = @(@{ name = 'other' }); isPrivate = $true } | ConvertTo-Json -Depth 3) | Out-File dataset-metadata.json -Encoding ascii
    $tmp = "$env:TEMP\vb_up_$slug"; Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue; New-Item -ItemType Directory $tmp | Out-Null
    Copy-Item *.mp4, licences.txt, folder.txt, dataset-metadata.json $tmp -ErrorAction SilentlyContinue   # only clips + notes, no .exe
    $st = "$(kg datasets status "$own/$slug" 2>&1)"
    if ($st -match 'ready') { kg datasets version -p $tmp -m "clips $(Get-Date -Format HH:mm)" -r skip -q } else { kg datasets create -p $tmp -r skip -q }
    $ok = $false
    for ($i = 0; $i -lt 60; $i++) { Start-Sleep 10; if ("$(kg datasets status "$own/$slug" 2>&1)" -match 'ready') { $ok = $true; break } }
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
    $n = (Get-ChildItem *.mp4).Count
    if ($ok) { "CLIPS ON KAGGLE: $own/$slug ($n files, private). Drive upload ki zaroorat nahi." }
    else { "KAGGLE UPLOAD NOT READY YET ($own/$slug). Upload the folder to Drive as before, or send Claude this line." }
  }
  Remove-Item Env:KAGGLE_API_TOKEN -ErrorAction SilentlyContinue
}
Remove-Item yt-dlp.exe,ffmpeg.exe,ffprobe.exe -Force
$m=Get-ChildItem *.mp4; "FILES: $($m.Count) of 18 | SIZE: {0:N0} MB" -f (($m|Measure-Object Length -Sum).Sum/1MB)
"DONE"
