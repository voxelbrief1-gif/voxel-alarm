#!/usr/bin/env python3
"""Daily runner, text jobs on the FREE router (Groq / Gemini / GitHub Models / OpenRouter), never Claude (Dec 21).
  python pack_text.py <kit dir> <out dir>
Reads <kit>/work/pack_brief.json (written by Claude with the script, once a day):
  {"s1": {"topic": "...", "angle": "...", "keywords": [...], "ref_title": "...", "hook": "...", "platforms": ["yt","ig","fb"]}, ...}
A ready pack from Claude (<kit>/work/packs/UPLOAD_PACK_<video>.txt) always wins and is copied as is.
Writes <out>/drive/<out_folder>/PACKS/UPLOAD_PACK_<video>.txt (titles A/B/C, description, tags, hashtags, pinned comment,
thumbnail text). No source links (user rule). A router failure leaves a short TODO pack instead of stopping the set."""
import sys, os, json, re, shutil
KIT, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
of = os.environ.get('VB_OUT_FOLDER') or 'VB_daily_OUT'; D = os.path.join(OUT, 'drive', of, 'PACKS'); os.makedirs(D, exist_ok=True)
bp = os.path.join(KIT, 'work', 'pack_brief.json'); brief = json.load(open(bp)) if os.path.exists(bp) else {}
SYS = ("You write YouTube/Instagram/Facebook upload text for a gaming channel named Voxelbrief. Plain English, honest curiosity, "
       "no links, no emojis in titles, never the word Playnox. Keep the reference title's STYLE (length, question form, caps words) "
       "but use our topic and keywords. Answer in the exact block format asked.")
def ask(job, prompt):
    try:
        import vb_router
        return vb_router.ask(job, prompt, system=SYS, max_tokens=900, verbose=False)[0]
    except Exception as e:
        return 'TODO (router failed: %s)' % str(e)[:120]
for v, b in brief.items():
    mine = os.path.join(KIT, 'work', 'packs', 'UPLOAD_PACK_%s.txt' % v)
    dst = os.path.join(D, 'UPLOAD_PACK_%s.txt' % v)
    if os.path.exists(mine): shutil.copyfile(mine, dst); print(v, 'pack: Claude-made copy'); continue
    long_ = v == 'long'
    p = ('Video: %s (%s)\nTopic: %s\nUnique angle: %s\nHook line: %s\nKeywords: %s\nReference title (copy its style): %s\n\n'
         'Write:\nTITLE_A:\nTITLE_B:\nTITLE_C:\nDESCRIPTION: (%s, first line = the hook as a question, end with 3 hashtags)\n'
         'TAGS: (15 comma separated, search phrases first)\nPINNED_COMMENT: (one A/B question that makes people answer)\n'
         'THUMBNAIL_TEXT: (2-4 words, caps)\nIG_CAPTION: (2 lines + "link in bio to watch all gaming news")\n') % (
        v, 'long video' if long_ else 'Short', b.get('topic', ''), b.get('angle', ''), b.get('hook', ''),
        ', '.join(b.get('keywords', [])), b.get('ref_title', ''), '5-7 lines' if long_ else '2-3 lines')
    txt = ask('titles', p); txt = re.sub(r'https?://\S+', '', txt)           # no source links in packs
    open(dst, 'w', encoding='utf-8').write('# AUTO pack (free router) for %s\n%s\n' % (v, txt.strip())); print(v, 'pack: router')
