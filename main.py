import json,os
from urllib.request import *
U=os.environ["MAKEFUN_ENV_URL"]
D=(0,1,2,3)
N=[]
for i in range(32):
    r=i>>2;f=2*(i&3)+(r&1);a=[]
    for y,x in((r+1,f-1),(r+1,f+1),(r-1,f-1),(r-1,f+1)):
        a.append((y<<2)+((x-(y&1))>>1) if 0<=y<8 and 0<=x<8 else -1)
    N.append(a)
M={'b':1,'B':2,'w':-1,'W':-2,'.':0}
S=[];K=[]
for i in range(32):
    r=i>>2;f=2*(i&3)+(r&1)
    a=(0,0,2,4,7,11,16,0)[r]
    if 2<=r<6 and 2<=f<6:a+=3
    if f in(0,7):a-=1
    if r==0:a+=[0,0,8,0,4,0,8,0][f]
    S.append(100+a)
    K.append(146+3*(min(f,7-f)+min(r,7-r)))
def V(b,p,n):
    s=0
    for i,v in enumerate(b):
        if v>0:s+=S[i] if v==1 else K[i]
        elif v<0:s-=S[31-i] if v==-1 else K[31-i]
    return (s+s*(24-n)//96)*p
def J(b,i,v,pa):
    o=[]
    for d in(D if v*v>1 else((0,1)if v>0 else(2,3))):
        j=N[i][d]
        if j<0 or b[j]*v>=0:continue
        w=b[j];k=N[j][d]
        if k<0 or b[k]:continue
        b[i]=0;b[j]=0
        c=v*v==1 and(k>27 if v>0 else k<4)
        b[k]=2*v if c else v
        o+=([pa+[k]] if c else J(b,k,b[k],pa+[k])or[pa+[k]])
        b[k]=0;b[j]=w;b[i]=v
    return o
def G(b,p):
    C=[];Q=[];n=0
    for i in range(32):
        v=b[i]
        if not v:continue
        n+=1
        if v*p<1:continue
        for d in(D if v*v>1 else((0,1)if v>0 else(2,3))):
            j=N[i][d]
            if j<0:continue
            w=b[j]
            if not w:Q+=[[i,j]];continue
            if w*v>0:continue
            k=N[j][d]
            if k<0 or b[k]:continue
            b[i]=0;b[j]=0
            c=v*v==1 and(k>27 if v>0 else k<4)
            b[k]=2*v if c else v
            C+=( [[i,k]] if c else J(b,k,b[k],[i,k])or[[i,k]])
            b[k]=0;b[j]=w;b[i]=v
    return(C or Q),n
def P(b,m):
    b=b[:];v=b[m[0]]
    for a,c in zip(m,m[1:]):
        for d in D:
            j=N[a][d]
            if j>=0 and N[j][d]==c:b[j]=0
        b[a]=0
    b[m[-1]]=v
    if v*v==1 and(m[-1]>27 if v>0 else m[-1]<4):b[m[-1]]=2*v
    return b
def T(m):return''.join('abcdefgh'[2*(k&3)+(k>>2&1)]+str(1+(k>>2))for k in m)
class X(Exception):pass
nodes=0;LIM=0;TT={}
def A(b,p,d,a,z,nc):
    global nodes
    nodes+=1
    if nodes>LIM:raise X
    if nc>39:return 0
    k=(tuple(b),p,nc);e=TT.get(k);bm=None
    if e:
        if e[0]>=d:
            if e[2]==0:return e[1]
            a=max(a,e[1]) if e[2]==1 else a
            z=min(z,e[1]) if e[2]>1 else z
            if a>=z:return e[1]
        bm=e[3]
    ms,n=G(b,p)
    if not ms:return-30000-d
    cap=abs((ms[0][1]>>2)-(ms[0][0]>>2))>1
    if d<1 and not cap:return V(b,p,n)
    if bm is not None:ms=[bm]+[m for m in ms if m!=bm]
    elif len(ms)>1:ms.sort(key=lambda m:-len(m))
    lo=-99999;f=2;a0=a
    for m in ms:
        v=-A(P(b,m),-p,d-1,-z,-a,0 if abs((m[1]>>2)-(m[0]>>2))>1 else nc+1)
        if v>lo:
            lo=v;bm=m
            if v>a:a=v
        if a>=z:f=1;break
    if lo<=a0:f=2
    TT[k]=(d,lo,f,bm)
    return lo
def B(pos,legal):
    global nodes,LIM,TT
    s=pos.split();b=[M[c]for c in s[0]];p=1 if s[1]=='b' else -1;nc=int(s[2])
    my={}
    for m in G(b,p)[0]:
        t=T(m)
        if t in legal:my[t]=m
    if not my:return legal[0]
    ms=[t for t in legal if t in my];best=ms[0];nodes=0;TT={}
    for d in range(1,40):
        try:
            a=-99999;bm=None
            for t in ms:
                v=-A(P(b,my[t]),-p,d-1,-99999,-a,0 if abs((my[t][1]>>2)-(my[t][0]>>2))>1 else nc+1)
                if v>a:a=v;bm=t
            best=bm;ms=[bm]+[t for t in ms if t!=bm]
        except X:break
    return best
def Q(p,b):
    try:return json.load(urlopen(Request(U+p,data=json.dumps(b).encode())))
    except:return None
spent=0;TOT=15000000
g=Q("/game",{})
while g and g["status"]!="done":
    while g["status"]=="your_move":
        LIM=max(2000,min(150000,(TOT-spent)//max(1,(g["games"]-g["game"]+1)*34)))
        mv=B(g["position"],g["legal_moves"])
        spent+=nodes
        g=Q("/move",{"game":g["game"],"move":mv})
    if g and g["status"]=="over":g=Q("/game",{})
    else:break
