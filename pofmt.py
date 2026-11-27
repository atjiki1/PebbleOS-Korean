import unicodedata
WIDTH=79
def cw(c): return 2 if unicodedata.east_asian_width(c) in 'WF' else 1
def esc(s): return s.replace('\\','\\\\').replace('"','\\"').replace('\t','\\t').replace('\n','\\n')
NOBREAK_BEFORE=set('、。，．！？：；」』）)]}>,.!?:;%')
NOBREAK_AFTER=set('「『（([{<')
def wide(c): return cw(c)==2
def tokens(s):
    """split escaped string into units (escape sequences kept whole) with break-opportunity flags before each unit"""
    units=[]; i=0
    while i<len(s):
        if s[i]=='\\': units.append(s[i:i+2]); i+=2
        else: units.append(s[i]); i+=1
    return units
def wrap(raw, prefix):
    e=esc(raw)
    has_inner_nl = '\n' in raw[:-1]
    if not has_inner_nl and len(prefix)+1+sum(cw(c) for c in e)+2 <= WIDTH:
        return [f'{prefix} "{e}"']
    out=[f'{prefix} ""']
    # split at \n first
    segs=[]; cur=''
    for u in tokens(e):
        cur+=u
        if u=='\\n': segs.append(cur); cur=''
    if cur: segs.append(cur)
    for seg in segs:
        units=tokens(seg); line=[]; width=2; last_break=None
        def opp(i):  # break allowed before units[i]
            if i==0: return False
            p=units[i-1]; c=units[i]
            if p==' ' and c!=' ': return True
            if len(p)==1 and len(c)==1:
                if c in NOBREAK_BEFORE or p in NOBREAK_AFTER: return False
                if wide(p) or wide(c): return c!=' '
            return False
        i=0; start=0; w=2; brk=None
        lines=[]
        while i<len(units):
            u=units[i]; uw=sum(cw(c) for c in u)
            if opp(i): brk=i
            if w+uw>WIDTH and brk is not None and brk>start:
                lines.append(''.join(units[start:brk])); start=brk; brk=None
                w=2+sum(sum(cw(c) for c in x) for x in units[start:i])
                continue
            w+=uw; i+=1
        lines.append(''.join(units[start:]))
        out+= [f'"{l}"' for l in lines if l!='']
    return out
