# times by name, so nothing in the day file is a fixed second: "B1:right-.05" (word), "B1:start", "B1:end-.02", "F2:that's#1" (2nd one), "T-.42", or a number
import json,re
D=json.load(open('day.json')); TL=json.load(open('tl_use.json')); T=TL['T']; L=TL['lines']; SH={s[3]:s for s in TL['shots']}
cl=lambda s:re.sub(r"[^a-z0-9']",'',str(s).lower().replace('’',"'"))
def at(s):
    if not isinstance(s,str): return float(s)
    m=re.fullmatch(r"(?:(\w+):([\w'’]+)(?:#(\d))?|(T))\s*([+-]\s*[\d.]+)?",s.strip())
    if not m: return float(s)
    sh,w,n,end,o=m.groups(); o=float((o or '0').replace(' ',''))
    if end: return T+o
    if sh not in SH: raise SystemExit(f'STOP: no shot {sh} in "{s}"')
    if w in('start','end'): return SH[sh][1 if w=='start' else 2]+o
    q=[x[1] for x in L['l'+SH[sh][0][1:]]['words'] if cl(x[0]).startswith(cl(w))]
    if len(q)<=int(n or 0): raise SystemExit(f'STOP: word "{w}" not in shot {sh}')
    return q[int(n or 0)]+o
