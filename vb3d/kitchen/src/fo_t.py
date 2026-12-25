"""floor counter of the Fortnite Short, in step with shots b, c and e"""
def FL(f):
    if f<51: return 0 if f<45 else 1
    if f<60: return 1
    if f<62: return 2
    if f<100: u=(f-62)/38; return int(2+44*u**1.6)
    if f<125: return int(46+30*(f-100)/25)
    if f<146: return int(76+23*(f-125)/21)
    return 99
