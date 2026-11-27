import struct
def hashpjw(s):
    h=0
    for c in s:
        h=((h<<4)+c)&0xffffffff
        g=h&0xf0000000
        if g: h^=g>>24; h^=g
    return h
def is_prime(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1
    return True
def next_prime(n):
    n|=1
    while not is_prime(n): n+=2
    return n
def read_mo(mo):
    magic,rev,N,oo,to,hs,ho=struct.unpack_from('<7I',mo,0)
    out=[]
    for i in range(N):
        l1,o1=struct.unpack_from('<II',mo,oo+i*8); l2,o2=struct.unpack_from('<II',mo,to+i*8)
        out.append((mo[o1:o1+l1],mo[o2:o2+l2]))
    return out,(hs,ho,mo[ho:ho+hs*4])
def build_mo(pairs, hash_size=None):
    """pairs: list of (key_bytes, value_bytes); key b'' = header. GNU msgfmt layout with hash table."""
    pairs=sorted(pairs,key=lambda p:p[0])
    N=len(pairs)
    hs=hash_size if hash_size is not None else next_prime((N*4)//3)
    if hs<=2: hs=3
    table=[0]*hs
    for idx,(k,_) in enumerate(pairs):
        h=hashpjw(k); i=h%hs; inc=1+(h%(hs-2))
        while table[i]: i=(i+inc)%hs
        table[i]=idx+1
    oo=28; to=oo+N*8; ho=to+N*8; so=ho+hs*4
    ids=bytearray(); strs=bytearray(); otab=[]; ttab=[]
    pos=so
    for k,_ in pairs: otab.append((len(k),pos)); ids+=k+b'\0'; pos+=len(k)+1
    for _,v in pairs: ttab.append((len(v),pos)); strs+=v+b'\0'; pos+=len(v)+1
    out=bytearray(struct.pack('<7I',0x950412de,0,N,oo,to,hs,ho))
    for l,o in otab: out+=struct.pack('<II',l,o)
    for l,o in ttab: out+=struct.pack('<II',l,o)
    for t in table: out+=struct.pack('<I',t)
    out+=ids+strs
    return bytes(out)
