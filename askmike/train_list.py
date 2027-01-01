# Builds the daily Ask Mike training list from D1 exports (qs.json, rq.json, kinds.json). Private: goes to Drive only.
import json, datetime
def rows(f):
    d = json.load(open(f)); d = d[0] if isinstance(d, list) else d
    return d.get('results', [])
qs, rq, kinds = rows('qs.json'), rows('rq.json'), rows('kinds.json')
WHAT = {'no': 'Checked or web answer, viewer pressed "Did it work? No"', 'nosrc': 'No sure answer found', 'vague': 'Too vague, asked to say more',
        'request': 'Asked us to make a video', 'limit': 'Visitor limit used up', 'full': 'Daily search limit used up', 'off': 'Off topic (check for misses)',
        'busy': 'Server busy', 'eu': 'EU visitor, no web answer', 'ai': 'Answered from the web: frequent ones should become checked answers', 'unsafe': 'Refused as unsafe'}
print(f"# Ask Mike training list, {datetime.date.today()} (last 7 days)\n")
print("Totals: " + ", ".join(f"{k['kind']} {k['n']}" for k in kinds) + "\n")
print("Daily job: add checked answers (Sony, Microsoft, iFixit only) for the top asked ones, with our guide link where one exists.\n")
order = ['no', 'nosrc', 'request', 'ai', 'limit', 'full', 'vague', 'off', 'busy', 'eu', 'unsafe']
for k in order + sorted({r['kind'] for r in qs} - set(order)):
    g = [r for r in qs if r['kind'] == k]
    if not g: continue
    print(f"## {WHAT.get(k, k)} ({sum(r['n'] for r in g)})")
    for r in g[:40]: print(f"- {r['n']}x [{r['c'] or '-'}] {r['q']}")
    print()
print("## Request notes (console, problem, count, video/guide)")
for r in rq[:60]: print(f"- {r['n']}x [{r['c']}] {r['q']} (video {r['video']}, guide {r['guide']})")
