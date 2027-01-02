# draws every picture on the profile, run: python stage/build.py
# reads the numbers from GitHub, needs GITHUB_TOKEN
import base64,hashlib,html,json,math,os,pathlib,random,re,textwrap,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent; O=ROOT/"assets"

REPOS=["macro-event-lab","shrinkflation-detective","ad-auction-interference-sim","chatRAG","HiddenCare","shadow-rent-index"]
def fetch(login):
    one="".join(f'r{i}:repository(name:"{r}"){{defaultBranchRef{{target{{... on Commit{{history{{totalCount}}}}}}}}}}' for i,r in enumerate(REPOS))
    q="query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date contributionLevel}}}}"+one+"}}"
    req=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":q,"variables":{"l":login}}).encode(),{"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as f: return json.load(f)["data"]["user"]
def shape(u): return {"calendar":u["contributionsCollection"]["contributionCalendar"],"commits":[u[f"r{i}"]["defaultBranchRef"]["target"]["history"]["totalCount"] for i in range(len(REPOS))]}

# past year only, same window as the graph on the profile
def numbers(cal):
    days=[d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    run=best=0
    for n in days: run=run+1 if n else 0; best=max(best,run)
    return {"total":cal["totalContributions"],"active":sum(n>0 for n in days),"streak":best,"top":max(days)}

# STAGE_DATA names a saved reply to draw from, for looking at changes without a token
D=shape(json.loads(pathlib.Path(os.environ["STAGE_DATA"]).read_text(encoding="utf-8"))["data"]["user"] if "STAGE_DATA" in os.environ else fetch("aansensei"))
N=numbers(D["calendar"])
F="-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
BG,INK,SUB,A,B,C,P,K="#0d1117","#f2fafd","#9fb6c3","#83d5ec","#44b7d9","#288fc3","#e5f6f9","#f7c6d3"
# shine, art colors and rings differ from the text colors by one step, so the light theme can treat them apart
SH,A2,B2,K2,P2,RG="#f2fafe","#83d5ed","#44b7da","#f7c6d4","#e5f6fa","#f2faff"
LIGHT={BG:"#f4fbfe",INK:"#0b2c3d",SUB:"#4f6c7a",A:"#17769a",B:"#1f79ab",P:"#5b6fb8",K:"#b8466c",SH:"#ffffff",K2:"#f29ab4",P2:"#a9c4f5",RG:"#17769a","#8ff0d6":"#2fc4a1","#0a1a25":"#f4fbfe","#0b1a24":"#f4fbfe","#21394a":"#c3e2ee","#10293a":"#e1f3fa","#2a4c60":"#b5dae9","#2f5a70":"#9ed3e6","#0f2b3b":"#e1f4fb","#0b2230":"#ffffff","#081721":"#eaf7fc","#c4d6df":"#3d5f70","#b4c7d2":"#46687a","#4fe3d3":"#0fae9e","#7cc4ff":"#3b8ff0","#b3a4ff":"#8265f0","#ff9ccb":"#ef5a9d","#ffd86b":"#e39a10","#a6ea8f":"#4cb338","#1d5871":"#bfe6f5","#2b8db6":"#7fc8e4","#5cc6e6":"#2f97c4","#a8f0fe":"#0f5f86","#ff9bd3":"#c13d82"}
def T(x,y,s,z,f=INK,w=400,e=""): return f'<text x="{x}" y="{y}" font-size="{z}" fill="{f}" font-weight="{w}" {e}>{html.escape(s)}</text>'
def wrap(h,css,b,label,w=846): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{F}" role="img" aria-label="{label}"><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{b}</svg>'
lanes=["Python","SQL","Data Science","Economics","ML"]
beat,TR,TT=.5,1.7,12
# (beat, kind, lanes). h: hold (lane, beats), s: slide through (beat offset, lane) points, r: trace notes half a beat apart
song=[(0,'t',2),(1,'t',1),(1,'t',3),(2,'t',0),(2.5,'t',4),(3,'s',[(0,4),(1,3),(2,4)]),(3.5,'t',1),(4,'t',0),(4.5,'t',1),(6,'r',[0,1,2,3,4]),(8.5,'t',2),(9,'t',1),(9,'t',3),(10,'f',0),(10,'f',4),(11,'r',[4,3,2,1,0]),(13.5,'t',3),(14,'s',[(0,0),(1,1),(2,0)]),(14.5,'t',3),(15,'t',4),(15.5,'t',2),(17,'t',2),(17.5,'t',3),(18,'t',1),(18,'t',4),(19,'r',[1,2,1,2,3,2,3,4]),(23,'f',2),(23.5,'t',0)]
song+=[(0,'h',(0,1.5)),(5,'h',(2,1)),(8.5,'h',(0,1)),(12,'h',(4,1.5)),(16.5,'h',(0,2)),(20,'h',(0,2.5))]
COMBO=N["streak"]  # longest streak in days
# tap cyan, flick pink, hold mint, slide lilac, trace gold: the note and the hit it makes share the colour
G="#8ff0d6"; KC={"t":A,"f":K,"h":G,"s":"#b3a4ff","r":"#ffd86b"}; KG={"t":"gt","f":"gf","h":"gm","s":"gs","r":"gr"}; S0=.05; KE=math.log(1/S0)/TR
img="data:image/webp;base64,"+base64.b64encode((ROOT/"stage/character.webp").read_bytes()).decode()
# every note is drawn on the judgment line and scaled from the vanishing point
def stage(phone):
    random.seed(7)
    W,H,VX,VY,JY,W2,Y0=(400,640,200,338,566,184,404) if phone else (846,520,606,34,424,222,60)
    lw=2*W2/5; nh=16 if phone else 18; lx=lambda l:VX-W2+l*lw; at=lambda x,y:VX+(x-VX)*(y-VY)/(JY-VY)
    PY=490 if phone else 338; notes=holds=hits=""; bh=70 if phone else 120; durs={0}
    cn=lambda l:lx(l)+lw/2
    def tile(cx,kind,k,s=1):
        px=lambda x,y:(VX+(x-VX)*s,VY+(y-VY)*s)
        def bar(x,y,w,h,rx,fill,e=""): a,b_=px(x,y); return f'<rect x="{a:.1f}" y="{b_:.1f}" width="{w*s:.1f}" height="{h*s:.1f}" rx="{rx*s:.1f}" fill="{fill}"{e}/>'
        w=lw-10; x=cx-w/2; f=f"url(#{KG[kind]})"; edge=f' stroke="{SH}" stroke-opacity=".7" stroke-width="{1.1*s:.2f}"'
        if k=='r':
            a,b_=px(cx,JY); q=8*s
            return bar(x,JY-5,w,10,4,f,edge)+f'<path d="M{a:.1f} {b_-q:.1f}l{q*1.5:.1f} {q:.1f}l{-q*1.5:.1f} {q:.1f}l{-q*1.5:.1f} {-q:.1f}Z" fill="#fff"/>'
        o=bar(x,JY-nh/2,w,nh,6,f,edge)+bar(x+4,JY-nh/2+2.5,w-8,4,2,SH,' opacity=".75"')+bar(x+6,JY+nh/2-4,w-12,2,1,"#0a1a26",' opacity=".28"')
        if k=='f': a,b_=px(cx,JY); o+=f'<path d="M{a-17*s:.1f} {b_-17*s:.1f}l{17*s:.1f} {-14*s:.1f}l{17*s:.1f} {14*s:.1f}" fill="none" stroke="{K}" stroke-width="{6*s:.1f}" stroke-linecap="round" stroke-linejoin="round"/><path d="M{a-13*s:.1f} {b_-18.5*s:.1f}l{13*s:.1f} {-10.5*s:.1f}l{13*s:.1f} {10.5*s:.1f}" fill="none" stroke="{SH}" stroke-width="{2*s:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
        return o
    times=[]
    def hit(cx,t,kind,big=1):
        times.append(round(t+TR,2)); c=KC[kind]
        if big:
            q=lw/89; ry=12 if phone else 14
            pt="".join(f'<path d="M0-5C3.2-3 3.2 2 0 5C-3.2 2-3.2-3 0-5Z" transform="translate({cx+x*q:.0f} {JY+y*q:.0f}) rotate({a})" fill="{f}"/>' for x,y,a,f in ((-34,-18,-32,c),(33,-20,28,RG),(-14,-29,-14,RG),(17,-27,22,c)))
            g=(f'<path d="M{cx-lw/2:.0f} {JY}L{cx-lw*.32:.0f} {JY-bh}H{cx+lw*.32:.0f}L{cx+lw/2:.0f} {JY}Z" fill="url(#beam-{kind})"/>'
               f'<ellipse cx="{cx:.0f}" cy="{JY}" rx="{lw*.57:.0f}" ry="{ry}" fill="none" stroke="{c}" stroke-width="3"/><ellipse cx="{cx:.0f}" cy="{JY}" rx="{lw*.42:.0f}" ry="{ry*.7:.1f}" fill="{c}" fill-opacity=".22" stroke="{RG}" stroke-width="1.2"/>'+pt)
            if kind=="f": g+="".join(f'<path d="M{cx-lw*.22:.0f} {JY-22-v*17}l{lw*.22:.0f}-13l{lw*.22:.0f} 13" fill="none" stroke="{c}" stroke-width="{5-v:.1f}" stroke-linecap="round" stroke-linejoin="round"/>' for v in range(3))
            if kind=="s": g+="".join(f'<path d="M{cx+x*q:.0f} {JY+y*q-9:.0f}l6 9l-6 9l-6-9Z" fill="{c}"/>' for x,y in ((-40,-8),(40,-8),(0,-44)))
            if kind=="h": g+="".join(f'<rect x="{cx+x*q-1.5:.0f}" y="{JY-y*q:.0f}" width="3" height="{h*q:.0f}" rx="1.5" fill="{c}"/>' for x,y,h in ((-26,46,30),(0,62,38),(26,46,30)))
        else: g=f'<path d="M{cx:.0f} {JY-24}l5 19l19 5l-19 5l-5 19l-5-19l-19-5l19-5Z" fill="{c}"/>'
        return f'<g class="ht" style="animation-delay:{t+TR:.2f}s;transform-origin:{cx:.0f}px {JY}px">{g}</g>'
    # a phrase scales at a constant rate, so every part of it crosses the line on time
    def phrase(d,pts,w,op,extra,col):
        end=pts[-1][0]; durs.add(end); L,R=[],[]
        def X(u):
            for (a,x),(b_,y) in zip(pts,pts[1:]):
                if u<=b_: q=(u-a)/(b_-a); return x+(y-x)*q*q*(3-2*q)
            return pts[-1][1]
        n=max(2,round(end/.06))
        for q in range(n+1):
            u=end*q/n; s=math.exp(-KE*u); y=VY+(JY-VY)*s; L.append(f"{VX+(X(u)-w/2-VX)*s:.1f} {y:.1f}"); R.append(f"{VX+(X(u)+w/2-VX)*s:.1f} {y:.1f}")
        return f'<g class="nt d{round(end*100)}" style="animation-delay:{d:.2f}s"><path d="M{"L".join(L)}L{"L".join(R[::-1])}Z" fill="{col}" opacity="{op}"/>{extra}</g>',X
    for t,k,l in song:
        d=t*beat
        if k in 'tf': notes+=f'<g class="nt d0" style="animation-delay:{d:.2f}s">{tile(cn(l),k,k)}</g>'; hits+=hit(cn(l),d,k); continue
        pts=[(a*beat,cn(b_)) for a,b_ in l] if k=='s' else [(0,cn(l[0])),(l[1]*beat,cn(l[0]))] if k=='h' else [(q*beat/2,cn(b_)) for q,b_ in enumerate(l)]
        end=pts[-1][0]; sc=lambda u:math.exp(-KE*u)
        # a slide ends on a flick, so its last tile and hit are the flick's
        ex=(tile(pts[-1][1],*(("f","f") if k=='s' else ("h","t")),sc(end))+tile(pts[0][1],k,'t')) if k in 'sh' else "".join(tile(x,"r",'r',sc(u)) for u,x in pts[::-1])
        g,X=phrase(d,pts,lw*(.62 if k in 'sh' else .8),.5 if k in 'sh' else .3,ex,KC[k]); holds+=g
        if k in 'sh': hits+=hit(pts[0][1],d,k)+hit(pts[-1][1],d+end,"f" if k=='s' else k)+"".join(hit(X(q*.25),d+q*.25,k,0) for q in range(1,round(end/.25)))
        else: hits+="".join(hit(x,d+u,"r",0) for u,x in pts)
    # the combo goes up with every hit, then stays on the real number
    def combo(x,y,z):
        o,n,t0="",0,0; ts=sorted(set(times))
        for k in range(COMBO):
            for t in ts:
                if n>=COMBO: break
                t+=k*TT; o+=T(x,y,str(n),z,INK,700,f'text-anchor="end" class="c" style="animation:c {t-t0:.2f}s {t0:.2f}s linear"')
                n+=times.count(round(t-k*TT,2)); t0=t
        return o+T(x,y,str(COMBO),z,INK,700,f'text-anchor="end" style="animation:cl .01s {t0:.2f}s backwards"')
    pc=lambda s:f"{s/TT*100:.2f}%"
    def kf(end):
        n=16 if end else 12; T_=TR+end; o=[f"0%{{transform:scale({S0});opacity:1}}"]
        for q in range(1,n+1): u=T_*q/n; o.append(f"{pc(u)}{{transform:scale({S0*math.exp(KE*u):.3f});opacity:1}}")
        return f"@keyframes n{round(end*100)}{{"+"".join(o)+f"{pc(T_+.01)},to{{transform:scale(1);opacity:0}}}}.d{round(end*100)}{{animation-name:n{round(end*100)}}}"
    css=f".nt{{transform-origin:{VX}px {VY}px;animation:n0 {TT}s linear infinite;opacity:0}}"+"".join(map(kf,sorted(durs)))+".c{opacity:0}@keyframes c{from,to{opacity:1}}@keyframes cl{from,to{opacity:0}}"+f""".ht{{animation:ht {TT}s linear infinite;opacity:0}}@keyframes ht{{0%{{opacity:1;transform:scale(.7)}}{pc(.3)}{{opacity:0;transform:scale(1.25)}}to{{opacity:0}}}}
.pf{{animation:pf {beat}s ease-out {TR}s infinite backwards;transform-origin:{VX}px {PY-8}px}}@keyframes pf{{0%{{transform:scale(.8);opacity:.2}}25%{{transform:scale(1.06);opacity:1}}45%,80%{{transform:scale(1);opacity:1}}to{{opacity:.35}}}}
.pt{{animation:pt 11s linear infinite}}@keyframes pt{{from{{transform:translate(0,-60px) rotate(0)}}to{{transform:translate(-130px,{H+80}px) rotate(420deg)}}}}"""
    road=f'<path d="M{at(VX-W2,Y0):.1f} {Y0}H{at(VX+W2,Y0):.1f}L{at(VX+W2,H):.1f} {H}H{at(VX-W2,H):.1f}Z" fill="url(#road)"/>'
    # lane tint, beat lines, one soft light, a mark on each lane
    for l in (1,3): a_,b_=lx(l),lx(l+1); road+=f'<path d="M{at(a_,Y0):.1f} {Y0}H{at(b_,Y0):.1f}L{at(b_,H):.1f} {H}H{at(a_,H):.1f}Z" fill="{A}" opacity=".04"/>'
    for q in range(1,9):
        y=VY+(JY-VY)*math.exp(-KE*q*beat/2)
        if y>Y0+4: road+=f'<path d="M{at(VX-W2,y):.1f} {y:.1f}H{at(VX+W2,y):.1f}" stroke="{A}" opacity="{.03+.09*(y-VY)/(JY-VY):.2f}"/>'
    road+=f'<path d="M{at(VX-W2,Y0):.1f} {Y0}H{at(VX+W2,Y0):.1f}L{at(VX+W2,H):.1f} {H}H{at(VX-W2,H):.1f}Z" fill="url(#jl)"/>'
    for l in range(6): x=lx(l); e=l in (0,5); road+=f'<path d="M{at(x,Y0):.1f} {Y0}L{at(x,H):.1f} {H}" stroke="{"url(#rail)" if e else A}" stroke-width="{2 if e else 1}" opacity="{1 if e else .28}"/>'
    line=f'<rect x="{VX-W2}" y="{JY-8}" width="{2*W2}" height="16" fill="url(#jb)" opacity=".22"/><rect x="{VX-W2}" y="{JY-2}" width="{2*W2}" height="4" fill="url(#jb)"/>'+"".join(f'<path d="M{cn(l):.1f} {JY-5}l6 5l-6 5l-6-5Z" fill="#fff"/>' for l in range(5))
    c='text-anchor="middle"'; labs=""
    for l,s in enumerate(lanes):
        cx=lx(l)+lw/2
        if phone:
            for q,z in enumerate(s.split()): labs+=T(round(cx),599+q*16,z,14,INK,600,c)
        else: labs+=T(round(at(cx,470)),475,s,15,INK,600,c)
    pet="".join(f'<g transform="translate({random.randint(60,W)} {random.randint(-40,0)}) scale({random.uniform(.7,1.2):.2f})"><path class="pt" style="animation-delay:-{random.uniform(0,11):.1f}s" d="M0-8C6-5 6 3 0 8C-6 3-6-5 0-8Z" fill="{random.choice([P2,A2,K2])}" opacity=".8"/></g>' for _ in range(6 if phone else 9))
    ix,iy,iz=(-24,-14,440) if phone else (-22,0,520)
    grad='<linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="fade"><rect width="400" height="420" fill="url(#m)"/></mask>' if phone else f'<linearGradient id="m"><stop offset=".62" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="fade"><rect width="496" height="{H}" fill="url(#m)"/></mask>'
    beams=[f'<linearGradient id="beam-{k}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>' for k,c in KC.items()]
    b=f'''<defs>{grad}
<linearGradient id="dn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset=".75" stop-color="{BG}" stop-opacity=".9"/><stop offset="1" stop-color="{BG}" stop-opacity=".96"/></linearGradient>
<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b2230" stop-opacity=".2"/><stop offset=".4" stop-color="#0b2230" stop-opacity=".88"/><stop offset="1" stop-color="#081721" stop-opacity=".96"/></linearGradient>
<linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.26" stop-color="{A2}"/><stop offset="0.78" stop-color="{B2}"/><stop offset="1" stop-color="{C}"/></linearGradient><linearGradient id="gm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.35" stop-color="{G}"/><stop offset="1" stop-color="#4fc9ad"/></linearGradient><linearGradient id="gf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.32" stop-color="{K2}"/><stop offset="1" stop-color="#eaa3b7"/></linearGradient><linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{A}"/></linearGradient><linearGradient id="rail" gradientUnits="userSpaceOnUse" x1="0" y1="{Y0}" x2="0" y2="{H}"><stop offset="0" stop-color="{A}" stop-opacity="0"/><stop offset="0.18" stop-color="{A}" stop-opacity="0.85"/><stop offset="1" stop-color="{A}" stop-opacity="0.95"/></linearGradient><linearGradient id="jb" gradientUnits="userSpaceOnUse" x1="{VX-W2}" y1="0" x2="{VX+W2}" y2="0"><stop offset="0" stop-color="{B}" stop-opacity="0.35"/><stop offset="0.12" stop-color="{RG}"/><stop offset="0.88" stop-color="{RG}"/><stop offset="1" stop-color="{B}" stop-opacity="0.35"/></linearGradient><radialGradient id="jl" gradientUnits="userSpaceOnUse" cx="{VX}" cy="{JY}" r="{W2*1.1:.0f}"><stop offset="0" stop-color="{A2}" stop-opacity=".26"/><stop offset=".5" stop-color="{B2}" stop-opacity=".09"/><stop offset="1" stop-color="{B2}" stop-opacity="0"/></radialGradient>
<linearGradient id="gs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.34" stop-color="#b3a4ff"/><stop offset="1" stop-color="#8f7be8"/></linearGradient><linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.34" stop-color="#ffd86b"/><stop offset="1" stop-color="#e9b53c"/></linearGradient>{"".join(beams)}
<clipPath id="cj"><rect y="{Y0}" width="{W}" height="{JY-Y0}"/></clipPath><clipPath id="cn"><rect y="{Y0}" width="{W}" height="{H-Y0}"/></clipPath><clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>'''
    dy=230 if phone else 300
    b+=f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="#0a1a25"/><image href="{img}" x="{ix}" y="{iy}" width="{iz}" height="{iz}" mask="url(#fade)"/><rect y="{dy}" width="{W}" height="{H-dy}" fill="url(#dn)"/>{pet}{road}<g clip-path="url(#cj)">{holds}</g>{line}{labs}<g clip-path="url(#cn)">{notes}</g>{hits}'
    b+='<g class="pf">'+T(VX,PY,"PERFECT",30,"url(#pg)",800,c+' letter-spacing="2"')+"</g>"; e='text-anchor="end"'
    if phone: b+=T(20,340,"An Nguyen",42,INK,700,'letter-spacing="-1"')+T(21,366,"Data Science and Economics",16,INK)+T(21,388,"UW-Madison",15,"#c4d6df")+combo(380,340,34)+T(380,362,"day combo",14,"#c4d6df",400,e)
    else: b+=T(28,452,"An Nguyen",48,INK,700,'letter-spacing="-1.3"')+T(30,484,"Data Science and Economics",17,INK)+T(30,506,"University of Wisconsin-Madison",14,"#c4d6df")+combo(822,52,40)+T(822,74,"day combo",14,"#c4d6df",400,e)
    return wrap(H,css,b+"</g>","An Nguyen, Data Science and Economics at UW-Madison. Five lanes: Python, SQL, Data Science, Economics, ML.",W)
VER={}
def save(n,s):
    # every picture is saved twice, the light one is the same drawing with swapped colors
    for f,x in ((n,s),(n[:-4]+"-light.svg",re.sub("|".join(LIGHT),lambda m:LIGHT[m[0]],s))):
        VER[f]=hashlib.sha256(x.encode()).hexdigest()[:8]; (O/f).write_text(x,encoding="utf-8",newline="\n")
for ph in (0,1): save("rhythm-1-stage"+"-phone"*ph+".svg",stage(ph))
# light shapes that drift slowly behind the text: (kind, x, y, size, color, opacity)
def deco(W,H,g):
    o=""
    for i,(k,x,y,s,f,a) in enumerate(g):
        st=f'fill="none" stroke="{f}" stroke-width="{1.6/s:.2f}"' if k in ("to","ring") else f'fill="{f}"'
        d={"t":f'<path d="M0-10L9 6L-9 6Z" stroke-linejoin="round" {st}/>',"to":f'<path d="M0-10L9 6L-9 6Z" stroke-linejoin="round" {st}/>',"ring":f'<circle r="8" {st}/>',"dot":f'<circle r="4" {st}/>',"star":f'<path d="M0-10L2.2-2.2L10 0L2.2 2.2L0 10L-2.2 2.2L-10 0L-2.2-2.2Z" {st}/>'}[k]
        o+=f'<g transform="translate({x} {y}) scale({s}) rotate({(i*47)%90-30})" opacity="{a}"><g class="dc" style="animation-delay:-{i*2.3:.1f}s">{d}</g></g>'
    return f'<clipPath id="dc"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14"/></clipPath><g clip-path="url(#dc)">{o}</g>'
DC=".dc{animation:dc 18s ease-in-out infinite alternate}@keyframes dc{from{transform:translate(0,4px) rotate(-8deg)}to{transform:translate(0,-4px) rotate(14deg)}}"
# set list: name, line, stack and repository of each project
S=[("Macro Event Lab","Who predicted the economy best, before the numbers were revised?","Python, DuckDB, React","macro-event-lab"),("Shrinkflation Detective","Finds packages that shrink while the price stays the same.","Python, Kafka, Spark","shrinkflation-detective"),("Ad Auction Interference Sim","Shows when an ad A/B test leads to the wrong launch.","Python, DuckDB, React","ad-auction-interference-sim"),("ChatRAG","Answers questions from company documents, with sources.","FastAPI, React, pgvector","chatRAG"),("HiddenCare","Tests who a diabetes screening model leaves out.","Python","HiddenCare"),("Shadow Rent Index","Shows how long official rent inflation trails market rents.","Python, TypeScript, React","shadow-rent-index")]
# drifting shapes behind a panel: triangles, rings, dots, four point stars and diamonds, all hairline fine
STAR="M0-10C.9-3.4 3.4-.9 10 0C3.4.9.9 3.4 0 10C-.9 3.4-3.4.9-10 0C-3.4-.9-.9-3.4 0-10Z"
FX=(".fx{animation:fx 8s ease-in-out infinite alternate}@keyframes fx{from{transform:translate(-4px,9px)}to{transform:translate(6px,-11px)}}"
    ".sp{animation:sp 16s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}"
    ".tk{animation:tk 3s ease-in-out infinite}@keyframes tk{50%{opacity:.15;transform:scale(.55)}}")
def field(W,H,n,seed,op=(.2,.55)):
    r=random.Random(seed); o=""
    cols=max(1,round((n*W/H)**.5)); rows=math.ceil(n/cols)
    for i in range(n):
        # one shape per grid cell, so they spread over the panel without clumping
        x=(i%cols+r.uniform(.15,.85))*W/cols; y=(i//cols+r.uniform(.15,.85))*H/rows
        k=r.choice(["tri","line","line","ring","dot","star","star","dia"]); s=r.uniform(.4,1.05); f=r.choice([A,B,C,P,K])
        if r.random()<.07: k,s="tri",r.uniform(2.2,3.6)
        a=r.uniform(*op)*(.3 if s>2 else 1)*.72
        line=f'fill="none" stroke="{f}" stroke-width="{1.1/s:.2f}" stroke-linejoin="round"'
        d={"tri":f'<path d="M0-10L9 6L-9 6Z" fill="{f}"/>',"line":f'<path d="M0-10L9 6L-9 6Z" {line}/>',"ring":f'<circle r="8" {line}/>',
           "dot":f'<circle r="2.6" fill="{f}"/>',"star":f'<path d="{STAR}" fill="{f}"/>',"dia":f'<rect x="-5" y="-5" width="10" height="10" transform="rotate(45)" {line}/>'}[k]
        inner="tk" if k in ("star","dot") else "sp"
        o+=(f'<g transform="translate({x:.0f} {y:.0f})" opacity="{a:.2f}"><g class="fx" style="animation-duration:{r.uniform(11,22):.1f}s;animation-delay:-{r.uniform(0,22):.1f}s">'
            f'<g transform="scale({s:.2f})"><g class="{inner}" style="animation-duration:{r.uniform(5,8) if inner=="tk" else r.uniform(24,52):.1f}s;animation-delay:-{r.uniform(0,9):.1f}s'
            f'{";animation-direction:reverse" if r.random()<.5 else ""}">{d}</g></g></g></g>')
    return o

# jacket art, one square of 250 units per project: night glass, fine lines and one jewel colour each
# the art keeps its own colours in both themes
HUE=["#58d5e8","#f29bb4","#b79cff","#5fe0b4","#6fb4ff","#e39bd6"]
W_="#ffffff"
INKW="#fffffe"
SERIF="Georgia,'Times New Roman',serif"
def lg(i,stops,x2=0,y2=1,user=""):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"{user}>'+"".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+"</linearGradient>"
def rg(i,c,a=.55): return f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
def gem(x,y,s,d=0): return f'<g transform="translate({x} {y}) scale({s})"><path class="tk" style="animation-delay:-{d}s" d="{STAR}" fill="{INKW}"/></g>'
def dot(x,y,c,r_=3.2): return f'<circle cx="{x}" cy="{y}" r="{r_*3:.1f}" fill="{c}" opacity=".16"/><circle cx="{x}" cy="{y}" r="{r_}" fill="{c}"/><circle cx="{x}" cy="{y}" r="{r_*.45:.1f}" fill="{W_}"/>'
def scene(p,i,tint,body,title,sub):
    h=HUE[i]
    o=(f'<defs>{lg(p+"bg",((0,tint,1),(.62,"#0a1022",1),(1,"#05070f",1)),.35,1)}{rg(p+"gl",h,.42)}'
       f'{lg(p+"fl",((0,"#7ef0fe",1),(.34,"#c3a6fe",1),(.68,"#ff9ec3",1),(1,"#7ef0fe",1)),1,1)}</defs>'
       f'<rect width="250" height="250" fill="url(#{p}bg)"/><ellipse class="br" cx="125" cy="96" rx="130" ry="108" fill="url(#{p}gl)"/>')
    # two slow orbits of hairlines behind the object
    o+=(f'<g transform="translate(125 98)" fill="none" stroke="{h}"><circle class="sp" style="animation-duration:38s" r="104" stroke-opacity=".28" stroke-dasharray="1 7"/>'
        f'<circle class="sp" style="animation-duration:26s;animation-direction:reverse" r="88" stroke-opacity=".22" stroke-dasharray="120 40 10 40"/></g>')
    o+=body
    o+=f'<rect y="172" width="250" height="78" fill="#05070f" opacity=".55"/>'
    o+=(f'<text x="125" y="210" font-size="19" font-weight="300" letter-spacing="3" fill="{INKW}" text-anchor="middle" textLength="{min(206,len(title)*17)}" lengthAdjust="spacingAndGlyphs">{title}</text>'
        f'<path d="M48 221H112M138 221H202" stroke="{h}" stroke-width="1" stroke-opacity=".85"/><path d="M125 217l4 4l-4 4l-4-4Z" fill="{h}"/>'
        f'<text x="125" y="237" font-size="10.5" font-style="italic" font-family="{SERIF}" fill="#c9d6e8" text-anchor="middle">{sub}</text>')
    # an inner hairline frame with a curl in each corner, then the iridescent rim that turns
    o+=f'<rect x="9" y="9" width="232" height="232" rx="5" fill="none" stroke="{INKW}" stroke-opacity=".16"/>'
    o+="".join(f'<g transform="translate({x} {y}) scale({a} {b})" fill="none" stroke="{h}" stroke-width="1.2" stroke-linecap="round"><path d="M0 24V8Q0 0 8 0H24"/><path d="M5 17C5 10 10 5 17 5C13 7 12 12 16 13"/></g>' for x,y,a,b in ((9,9,1,1),(241,9,-1,1),(9,241,1,-1),(241,241,-1,-1)))
    o+=gem(34,34,.5,0)+gem(214,52,.75,1.1)+gem(40,150,.4,2)+gem(222,156,.5,.5)
    o+=(f'<rect x="1.5" y="1.5" width="247" height="247" rx="10" fill="none" stroke="url(#{p}fl)" stroke-width="3"/>'
        f'<rect class="rim" x="1.5" y="1.5" width="247" height="247" rx="10" fill="none" stroke="{W_}" stroke-width="2" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86"/>')
    return o
def art_macro(p):
    c=f'<defs>{lg(p+"a",((0,"#ff9ec4",.35),(1,"#ff9ec4",1)),1,0)}{lg(p+"b",((0,"#c9b6ff",.35),(1,"#c9b6ff",1)),1,0)}{lg(p+"c",((0,"#7ef0ff",.35),(1,"#7ef0ff",1)),1,0)}</defs>'
    c+="".join(f'<path d="M28 {y}H222" stroke="{INKW}" stroke-opacity=".08"/>' for y in range(40,170,22))
    for k,(d,ey,col,g) in enumerate((("M26 146C70 142 104 72 184 50",50,"#ff9ec4","a"),("M26 146C78 148 124 108 184 90",90,"#c9b6ff","b"),("M26 146C72 160 128 150 184 132",132,"#7ef0ff","c"))):
        c+=f'<path d="{d}" fill="none" stroke="url(#{p}{g})" stroke-width="2" stroke-linecap="round" pathLength="100" stroke-dasharray="100" class="m1" style="animation-delay:{k*.22-2.9:.2f}s"/><g class="m2" style="animation-delay:{k*.22-2.9:.2f}s">{dot(184,ey,col)}</g>'
    # the first print, then the revised figure it moves to
    c+=f'<path d="M204 112V58" stroke="{INKW}" stroke-opacity=".5" stroke-dasharray="2 4" class="m4"/>'
    c+=(f'<g class="m3"><g transform="translate(204 112)" fill="none" stroke="{INKW}"><circle r="15" stroke-width="1.3"/><circle r="9" stroke-opacity=".5"/><path d="M-23 0H-18M18 0H23M0-23V-18M0 18V23" stroke-width="1.3"/></g>{dot(204,112,"#7ef0ff",2.6)}</g>')
    return scene(p,0,"#0f3b52",c,"MACRO EVENT LAB","forecasts, then the revisions")
def art_shrink(p):
    face=lambda i,a,b:lg(p+i,((0,a,1),(1,b,1)),.4,1)
    c=f'<defs>{face("t","#ffe3ea","#f6a9bf")}{face("l","#d9728f","#7d2f52")}{face("r","#a84c72","#46183a")}</defs>'
    c+=f'<ellipse cx="112" cy="163" rx="70" ry="13" fill="#000" opacity=".45"/>'
    # the outline of the size it used to be
    c+=f'<path d="M62 52L112 27L162 52V136L112 161L62 136ZM62 52L112 77L162 52M112 77V161" fill="none" stroke="{INKW}" stroke-opacity=".34" stroke-dasharray="3 5"/>'
    c+=(f'<g class="s1" style="transform-origin:112px 160px"><path d="M62 52L112 27L162 52L112 77Z" fill="url(#{p}t)"/><path d="M62 52L112 77V161L62 136Z" fill="url(#{p}l)"/><path d="M162 52L112 77V161L162 136Z" fill="url(#{p}r)"/>'
        f'<path d="M62 52L112 77L162 52M112 77V161M62 52L112 27L162 52V136L112 161L62 136Z" fill="none" stroke="#ffd7e2" stroke-width=".9" stroke-opacity=".8"/>'
        f'<path d="M70 88L104 105V128L70 111Z" fill="{W_}" opacity=".16"/><path d="M76 99L98 110M76 108L90 115" stroke="#ffe9ef" stroke-width="1.6" stroke-linecap="round"/>'
        f'<path d="M134 39L84 64" stroke="{W_}" stroke-opacity=".55" stroke-width="6"/></g>')
    # the price stays where it is
    c+=(f'<g transform="translate(196 62)"><g class="r1"><rect x="-26" y="-22" width="52" height="46" rx="8" fill="{W_}" fill-opacity=".07" stroke="#ffd7e2" stroke-width="1"/>'
        f'<text y="7" font-size="27" font-family="{SERIF}" fill="#ffe9ef" text-anchor="middle">$</text><text y="19" font-size="7" letter-spacing="1.5" fill="#f6a9bf" text-anchor="middle">SAME</text></g></g>')
    c+=f'<g class="s4" style="transform-origin:196px 160px"><path d="M196 104V160M190 104H202M190 160H202" stroke="#ffd7e2" stroke-width="1" fill="none" stroke-opacity=".8"/></g>'
    return scene(p,1,"#4a1f3c",c,"SHRINKFLATION","same price, smaller box")
def art_auction(p):
    face=lambda i,a,b,o=.95:lg(p+i,((0,a,o),(1,b,.35)),0,1)
    c=f'<defs>{face("a","#8ff0ff","#1c6f92")}{face("b","#5cc6dc","#0f3f62")}{face("c","#e0ccff","#6a46b8")}{face("d","#b79cff","#3c2378")}</defs>'
    c+=f'<ellipse cx="125" cy="164" rx="88" ry="12" fill="#000" opacity=".45"/>'
    for x,h,l,r_,cap,cls,lab in ((46,84,"a","b","#d5fbff","a1","A"),(148,84,"c","d","#efe5ff","a2","B")):
        base=158
        c+=(f'<g class="{cls}" style="transform-origin:{x+28}px {base}px"><path d="M{x} {base-h}L{x+28} {base-h+13}V{base+13}L{x} {base}Z" fill="url(#{p}{l})"/><path d="M{x+56} {base-h}L{x+28} {base-h+13}V{base+13}L{x+56} {base}Z" fill="url(#{p}{r_})"/>'
            f'<path d="M{x} {base-h}L{x+28} {base-h-13}L{x+56} {base-h}L{x+28} {base-h+13}Z" fill="{cap}"/><path d="M{x} {base-h}L{x+28} {base-h+13}L{x+56} {base-h}M{x+28} {base-h+13}V{base+13}" stroke="{W_}" stroke-opacity=".7" stroke-width=".9" fill="none"/></g>'
            f'<text x="{x+28}" y="148" font-size="19" font-family="{SERIF}" fill="{INKW}" text-anchor="middle">{lab}</text>')
    # spend leaking from one arm of the test into the other
    c+=f'<path d="M176 52C150 12 100 12 74 52" fill="none" stroke="{INKW}" stroke-opacity=".4" stroke-dasharray="2 6" class="a4"/>'
    c+="".join(f'<g class="a3" style="animation-delay:-{i*.6:.1f}s">{dot(0,0,"#ffe9ff",3.4)}</g>' for i in range(4))
    return scene(p,2,"#31205e",c,"AD AUCTION","when an A/B test misleads")
def art_rag(p):
    c=f'<defs>{lg(p+"s",((0,"#d9fff2",.92),(1,"#3fb795",.55)),1,1)}{lg(p+"q",((0,"#a9f5da",.4),(1,"#1c6b57",.3)),1,1)}{rg(p+"o","#d9fff1",.9)}</defs>'
    c+=f'<ellipse cx="125" cy="165" rx="74" ry="11" fill="#000" opacity=".4"/>'
    for i,y in enumerate((140,124,108)):
        top=i==2
        c+=(f'<g class="r1" style="animation-delay:-{i*1.1:.1f}s"><path d="M45 {y}L125 {y-34}L205 {y}L125 {y+34}Z" fill="url(#{p}{"s" if top else "q"})" stroke="#d9fff1" stroke-width=".9" stroke-opacity=".75"/>')
        if top:
            c+="".join(f'<path d="M{76+q*12} {y-1-q*5.1+q*10.2:.1f}l{44:.0f} {-18.7:.1f}" stroke="#0f5a47" stroke-width="2" stroke-opacity=".5" stroke-linecap="round" transform="translate({-q*0:.0f} 0)"/>' for q in range(5))
            c+=f'<path class="r3" d="M100 {y+9}l46-19.6" stroke="#ffe9a8" stroke-width="7" stroke-linecap="round" stroke-opacity=".85"/>'
        c+="</g>"
    c+=f'<path class="a4" d="M125 58L108 104M125 58L146 96" stroke="#d9fff1" stroke-opacity=".7" stroke-dasharray="2 5" fill="none"/>'
    c+=(f'<g transform="translate(125 46)"><circle r="30" fill="url(#{p}o)" opacity=".5"/><circle r="15" fill="#e9fff7" fill-opacity=".14" stroke="#e9fff7" stroke-width="1"/>'
        f'<circle class="sp" r="23" fill="none" stroke="#e9fff7" stroke-opacity=".6" stroke-dasharray="36 14 6 14" style="animation-duration:12s"/>'
        +"".join(f'<circle class="tk" style="animation-duration:1.4s;animation-delay:-{1.4-q*.28:.2f}s;transform-box:fill-box;transform-origin:center" cx="{-7+q*7}" r="2.3" fill="{INKW}"/>' for q in range(3))+"</g>")
    c+="".join(f'<g transform="translate({x} {y})"><g class="r1" style="animation-delay:-{d}s"><circle r="9" fill="#0a1022" stroke="#d9fff1" stroke-width="1"/><text y="3.5" font-size="10" font-family="{SERIF}" fill="#d9fff1" text-anchor="middle">{n}</text></g></g>' for n,x,y,d in (("1",76,72,0),("2",180,66,1.4)))
    return scene(p,3,"#0d4438",c,"CHATRAG","answers with their sources")
def art_care(p):
    c=f'<defs>{lg(p+"w",((0,"#9fd0ff",0),(1,"#9fd0ff",.55)),1,0)}</defs>'
    c+="".join(f'<circle cx="125" cy="98" r="{r_}" fill="none" stroke="#9fd0ff" stroke-opacity="{o}"/>' for r_,o in ((24,.45),(48,.32),(72,.24)))
    c+=f'<path d="M53 98H197M125 26V170" stroke="#9fd0ff" stroke-opacity=".14"/>'
    c+=f'<g class="sp" style="transform-origin:125px 98px;animation-duration:5s"><path d="M125 98L125 26A72 72 0 0 1 187 62Z" fill="url(#{p}w)" opacity=".75"/><path d="M125 98L187 62" stroke="#dff0ff" stroke-width="1.4"/></g>'
    seen=[(24,40),(24,200),(48,110),(48,250),(48,330),(72,20),(72,80),(72,150),(72,215),(72,285),(48,30)]
    for k,(r_,a) in enumerate(seen):
        x=125+r_*math.sin(math.radians(a)); y=98-r_*math.cos(math.radians(a))
        c+=f'<g class="h1" style="animation-delay:{a/360*5-5:.2f}s">{dot(round(x,1),round(y,1),"#dff0ff",2.6)}</g>'
    for x,y in ((36,66),(214,126),(62,164)):
        c+=f'<g class="h2">{dot(x,y,"#ff9ec4",3)}</g><circle class="h3" cx="{x}" cy="{y}" r="12" fill="none" stroke="#ff9ec4" stroke-width="1"/>'
    c+=f'<circle cx="125" cy="98" r="5" fill="{INKW}"/>'
    return scene(p,4,"#123a66",c,"HIDDENCARE","who the screening misses")
def art_rent(p):
    c=f'<defs>{lg(p+"mn",((0,"#fff1fb",1),(1,"#d98fd0",1)))}</defs><circle cx="190" cy="46" r="17" fill="url(#{p}mn)"/><circle class="br" cx="190" cy="46" r="30" fill="none" stroke="#f3c6ec" stroke-opacity=".4"/>'
    tw=((14,26,40),(40,22,66),(62,30,34),(92,20,78),(112,32,50),(144,24,62),(168,28,38),(196,22,56),(218,20,30))
    sky="".join(f'M{x} 140V{140-h}L{x+w/2:.0f} {132-h}L{x+w} {140-h}V140' for x,w,h in tw)
    c+=f'<path d="{sky}Z" fill="#0b0f26" stroke="#c9a5e8" stroke-width=".9" stroke-opacity=".7"/>'
    c+="".join(f'<rect class="tk" style="animation-duration:{2.5+(i+q)%3}s;animation-delay:-{(i*3+q)%7*.5:.1f}s;transform-box:fill-box;transform-origin:center" x="{x+w/2-2:.0f}" y="{146-h+q*13}" width="4" height="6" fill="#ffe0b0"/>' for i,(x,w,h) in enumerate(tw) for q in range(2) if 146-h+q*13<134)
    c+=f'<path d="M14 140H236" stroke="#c9a5e8" stroke-opacity=".8"/><g transform="translate(0 280) scale(1 -1)" opacity=".2"><path d="{sky}Z" fill="#c9a5e8"/></g>'
    c+="".join(f'<path class="a4" d="M{30+q*9} {147+q*7}H{220-q*13}" stroke="#f3c6ec" stroke-opacity="{.35-q*.07:.2f}" stroke-dasharray="14 10"/>' for q in range(4))
    mk="M22 96C50 94 62 70 90 66S130 38 160 40S196 24 226 22"
    c+=f'<path d="{mk}" fill="none" stroke="#7ef0ff" stroke-width="2.2" stroke-linecap="round" pathLength="100" stroke-dasharray="100" class="n1" style="animation-delay:-3s"/>'
    c+=f'<g transform="translate(26 14)"><path d="M22 96C50 94 62 70 90 66S130 38 160 40S186 28 204 25" fill="none" stroke="#f1e9ff" stroke-width="1.6" stroke-linecap="round" pathLength="100" stroke-dasharray="100" class="n2" style="animation-delay:-2.1s"/></g>'
    return scene(p,5,"#3b1f55",c,"SHADOW RENT","what official inflation sees later")
AC=(".br{animation:br 4s ease-in-out infinite alternate}@keyframes br{from{opacity:.65}to{opacity:1}}"
    ".m1{animation:m1 4.8s ease-out infinite both}@keyframes m1{0%{stroke-dashoffset:100}18%,to{stroke-dashoffset:0}}"
    ".m2{animation:m2 4.8s ease-in-out infinite both}@keyframes m2{0%,14%{opacity:0}20%,to{opacity:1}}"
    ".m3{animation:m3 4.8s cubic-bezier(.5,0,.2,1) infinite}@keyframes m3{0%,45%{transform:none}62%,92%{transform:translateY(-54px)}}"
    ".m4{animation:m4 4.8s linear infinite}@keyframes m4{0%,50%{opacity:0}62%,92%{opacity:1}to{opacity:0}}"
    ".s1{animation:s1 4.4s cubic-bezier(.5,0,.2,1) infinite}@keyframes s1{0%,15%,to{transform:none}55%,80%{transform:scale(.72)}}"
    ".s4{animation:s4 4.4s cubic-bezier(.5,0,.2,1) infinite}@keyframes s4{0%,15%,to{transform:none}55%,80%{transform:scaleY(.72)}}"
    ".a1{animation:a1 2.8s ease-in-out infinite alternate}@keyframes a1{from{transform:scaleY(.8)}to{transform:scaleY(1.08)}}"
    ".a2{animation:a1 2.8s ease-in-out infinite alternate-reverse}"
    ".a3{animation:a3 2.4s linear infinite both}@keyframes a3{0%{transform:translate(176px,52px);opacity:0}12%{opacity:1}25%{transform:translate(157px,31px)}50%{transform:translate(125px,22px)}75%{transform:translate(93px,31px)}88%{opacity:1}to{transform:translate(74px,52px);opacity:0}}"
    ".a4{animation:a4 1.4s linear infinite}@keyframes a4{to{stroke-dashoffset:-24}}"
    ".r1{animation:r1 3.4s ease-in-out infinite alternate}@keyframes r1{from{transform:translateY(3px)}to{transform:translateY(-4px)}}"
    ".r3{animation:r3 3s ease-in-out infinite}@keyframes r3{50%{opacity:.2}}"
    ".h1{animation:h1 5s linear infinite}@keyframes h1{0%{opacity:1}55%,to{opacity:.3}}"
    ".h2{animation:h2 1.8s ease-in-out infinite alternate}@keyframes h2{from{opacity:.5}to{opacity:1}}"
    ".h3{transform-box:fill-box;transform-origin:center;animation:h3 1.8s ease-out infinite}@keyframes h3{from{transform:scale(.4);opacity:1}to{transform:scale(1.4);opacity:0}}"
    ".n1{animation:n1 5s ease-in-out infinite both}@keyframes n1{0%{stroke-dashoffset:100}45%,to{stroke-dashoffset:0}}"
    ".n2{animation:n1 5s ease-in-out infinite both}"
    ".rim{animation:rim 5s linear infinite}@keyframes rim{to{stroke-dashoffset:-100}}")

# song select: one row per song that opens its own card, so the picking is real
ART=[art_macro,art_shrink,art_auction,art_rag,art_care,art_rent]
ROMAN=["I","II","III","IV","V","VI"]
def num(x,y,v,z,f=INK,anchor="middle",extra=""): return f'<text x="{x}" y="{y}" font-size="{z}" font-family="{SERIF}" fill="{f}" text-anchor="{anchor}" {extra}>{v}</text>'
def rule(x,y,w,f): return f'<path d="M{x-w} {y}H{x-9}M{x+9} {y}H{x+w}" stroke="{f}" stroke-width="1" stroke-opacity=".7"/><path d="M{x} {y-4}l4 4l-4 4l-4-4Z" fill="{f}"/>'
# the light theme gets its own covers: pearl glass and deeper lines instead of night
PEARL={"#fffffe":"#1b3350","#c9d6e8":"#4f6a85","#0a1022":"#edf5ff","#05070f":"#ffffff",
 "#0f3b52":"#c6ecf6","#4a1f3c":"#ffdbe6","#31205e":"#e4d9ff","#0d4438":"#cdf3e4","#123a66":"#d0e6ff","#3b1f55":"#f5daf2",
 "#58d5e8":"#1290b0","#f29bb4":"#d0527a","#b79cff":"#7656d2","#5fe0b4":"#13906c","#6fb4ff":"#2a76c6","#e39bd6":"#ad4a98",
 "#7ef0fe":"#72d2e6","#c3a6fe":"#b7a0f4","#ff9ec3":"#f49cc4","#ff9ec4":"#d64f8a","#c9b6ff":"#7258d0","#7ef0ff":"#0c8aa4",
 "#ffe3ea":"#fff2f6","#f6a9bf":"#ffc4d5","#d9728f":"#f59fb9","#7d2f52":"#d26289","#a84c72":"#e882a3","#46183a":"#b84c76","#ffd7e2":"#a83a63","#ffe9ef":"#8f244b",
 "#8ff0ff":"#c9f6ff","#1c6f92":"#5cb8d6","#5cc6dc":"#a3e1ef","#0f3f62":"#3f92ba","#e0ccff":"#efe6ff","#6a46b8":"#a98cf0","#3c2378":"#8365cd","#d5fbff":"#e8fcff","#efe5ff":"#f7f2ff","#ffe9ff":"#8a49c0",
 "#d9fff2":"#f4fffb","#d9fff1":"#12765a","#3fb795":"#93dfc4","#a9f5da":"#c4f2e2","#1c6b57":"#86d2b8","#e9fff7":"#12765a","#ffe9a8":"#ffcf57",
 "#9fd0ff":"#3a7cc0","#dff0ff":"#2566a8","#fff1fb":"#ffd6f0","#d98fd0":"#ee9adc","#f3c6ec":"#c267b1","#c9a5e8":"#8862ba","#f1e9ff":"#7455a8","#ffe0b0":"#ffa940","#0b0f26":"#e8dcf6",
 'fill="#000"':'fill="#8aa0bc"'}
def themed(name,svg):
    light=re.sub("|".join(map(re.escape,PEARL)),lambda m:PEARL[m[0]],svg)
    light=re.sub("|".join(LIGHT),lambda m:LIGHT[m[0]],light)
    for f,x in ((name+".svg",svg),(name+"-light.svg",light)):
        VER[f]=hashlib.sha256(x.encode()).hexdigest()[:8]; (O/f).write_text(x,encoding="utf-8",newline="\n")
NOTE="M4 6a4.5 3.6 0 1 1-1.5-2.8V-11c2 3 8 3 7 9c-1-3-3-3-5.500-4V6Z"
PETAL="".join(f'<path d="M0 0C-4-3-4.500-9 0-11C4.500-9 4-3 0 0Z" transform="rotate({72*q})"/>' for q in range(5))
def patterns(W,H,h,seed):
    # the moving ornaments behind a picked song: tilted ribbons, tick rings, halftone, rising notes, petals and a wave
    r=random.Random(seed); o=""
    for x,y,s in ((W-36,34,1),(30,H-30,.8)):
        o+=(f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{h}"><circle class="sp" r="74" stroke-opacity=".55" stroke-width="7" stroke-dasharray="1.5 8" style="animation-duration:30s"/>'
            f'<circle class="sp" r="60" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="70 26 8 26" style="animation-duration:16s;animation-direction:reverse"/><circle r="46" stroke-opacity=".25"/></g>')
    for x,y in ((18,18),(W-118,H-62)):
        o+="".join(f'<g class="hf" style="animation-delay:-{q*.28:.2f}s">'+"".join(f'<circle cx="{x+c*13}" cy="{y+q*11}" r="{2.2-q*.28:.2f}" fill="{h}"/>' for c in range(8))+"</g>" for q in range(5))
    for i in range(7):
        x=r.uniform(.04,.96)*W; s=r.uniform(.6,1.15)
        o+=f'<g transform="translate({x:.0f} {H+20})"><g class="up" style="animation-duration:{r.uniform(9,15):.1f}s;animation-delay:-{r.uniform(0,15):.1f}s"><path d="{NOTE}" fill="{[h,A,K][i%3]}" transform="scale({s:.2f}) rotate({r.randint(-18,18)})"/></g></g>'
    for x,y,s,c in ((W*.06,H*.14,1.5,K),(W*.47,H*.08,1,h),(W*.94,H*.58,1.7,h),(W*.52,H*.9,1.2,A)):
        o+=f'<g transform="translate({x:.0f} {y:.0f}) scale({s})" fill="{c}" opacity=".55"><g class="sp" style="animation-duration:{r.uniform(8,14):.1f}s">{PETAL}<circle r="2" fill="{W_}"/></g></g>'
    n=int(W/11)
    o+="".join(f'<rect class="wb" style="animation-delay:-{r.uniform(0,1.6):.2f}s;animation-duration:{r.uniform(1,1.8):.2f}s" x="{6+q*11}" y="{H-16}" width="4" height="16" rx="2" fill="{h}" opacity=".3"/>' for q in range(n))
    return o
PAT=(".hf{animation:hf 2.8s ease-in-out infinite}@keyframes hf{50%{opacity:.25}}"
     ".up{animation:up 12s linear infinite}@keyframes up{0%{transform:translate(0,0) rotate(-10deg);opacity:0}12%{opacity:.75}80%{opacity:.55}to{transform:translate(28px,-460px) rotate(20deg);opacity:0}}"
     ".wb{transform-box:fill-box;transform-origin:50% 100%;animation:wb 1.4s ease-in-out infinite alternate}@keyframes wb{from{transform:scaleY(.2)}to{transform:scaleY(1)}}")
EACH=2.0  # seconds the screen stays on one song
def select(phone):
    W,H=(400,846) if phone else (846,464); n=len(S); each=EACH; cyc=each*n
    p=lambda s:f"{s/cyc*100:.3f}%"
    # grid cells, then the detail card beside or above them
    ts,gx,gy,gw,gh=(112,20,538,124,142) if phone else (148,76,86,162,176)
    cell=lambda i:(gx+(i%3)*gw, gy+(i//3)*gh)
    px,py,pw,ph=(36,62,328,454) if phone else (566,14,264,436)
    cx=px+pw/2; js=196 if phone else 188; jx=cx-js/2; jy=py+18
    slide=lambda i:f'style="animation-delay:{i*each-(cyc if i else 0)}s"'
    hide=lambda i:' opacity="0"' if i else ""
    b=f'<defs><clipPath id="sc"><rect width="{W}" height="{H}" rx="20"/></clipPath><clipPath id="k"><rect width="250" height="250" rx="11"/></clipPath>{lg("ed",((0,A,.6),(.45,A,.06),(1,K,.5)),1,1)}'
    b+="".join(rg(f"u{i}",h,.3) for i,h in enumerate(HUE))+lg("ap",((0,"#cdb8ff",1),(1,"#ff9bd3",1)),.5,1)+rg("ag","#e6a8f0",.55)+"</defs>"
    b+=f'<rect width="{W}" height="{H}" rx="20" fill="#0a1a25"/><g clip-path="url(#sc)">'
    for i in range(n): b+=f'<ellipse class="gw" {slide(i)}{hide(i)} cx="{cx}" cy="{jy+js/2}" rx="{js*1.6:.0f}" ry="{js*1.25:.0f}" fill="url(#u{i})"/>'
    edge=field(W,26,16 if phone else 22,11,(.3,.6))
    b+=f'<g transform="translate(0 {H-28})">{edge}</g>'
    # top bar: back, search, order, menu
    circle=lambda x,y,d:f'<circle cx="{x}" cy="{y}" r="17" fill="#10293a" stroke="{A}" stroke-opacity=".55"/><path d="{d}" transform="translate({x} {y})" fill="none" stroke="{INK}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
    pill=lambda x,y,w:f'<rect x="{x}" y="{y-16}" width="{w}" height="32" rx="16" fill="#10293a" fill-opacity=".8" stroke="{A}" stroke-opacity=".35"/>'
    bx,by,sw=(34,30,188) if phone else (38,40,296)
    b+=circle(bx,by,"M5 5q4-10-8-9M-7-4l5-5M-7-4l5 5")+pill(bx+28,by,sw)
    b+=T(bx+44,by+5,"Search the set list",13,"#b4c7d2",400,'font-style="italic"')
    b+=f'<g transform="translate({bx+28+sw-22} {by-2})" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"><circle r="5.5"/><path d="M4 4l5 5"/></g>'
    ox=bx+28+sw+12
    b+=pill(ox,by,76)+T(ox+38,by+4,"A - Z",12,INK,600,'text-anchor="middle" letter-spacing="2"')
    b+=circle(W-34 if phone else ox+76+30,by,"M-7-5H7M-7 0H7M-7 5H7")
    if not phone:
        # category rail, the light moves down it as the songs change
        b+=f'<rect x="16" y="76" width="44" height="352" rx="22" fill="#10293a" fill-opacity=".55" stroke="{A}" stroke-opacity=".2"/>'
        b+=f'<circle cx="38" cy="104" r="17" fill="{A}" opacity=".18"/>'+T(38,108,"ALL",11,INK,800,'text-anchor="middle" letter-spacing="1"')
        icons=["M-4 7a4 3 0 1 0 .1 0M0 10V-9l9 4","M0-10C.9-3.4 3.4-.9 10 0C3.4.9.9 3.4 0 10C-.9 3.4-3.4.9-10 0C-3.4-.9-.9-3.4 0-10Z","M0-9L9 0L0 9L-9 0Z","M0-9a9 9 0 1 0 .1 0M0-3a3 3 0 1 0 .1 0","M-9 7L-7-6L-2 1L0-9L2 1L7-6L9 7Z","M0 8C-14-1-7-12 0-4C7-12 14-1 0 8Z"]
        b+="".join(f'<g transform="translate(38 {150+q*50})"><g class="ic" style="animation-delay:-{q*.6:.1f}s"><path d="{d}" fill="none" stroke="{A}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></g></g>' for q,d in enumerate(icons[:6]))
    # the songs
    for i,(name,desc,stack,repo) in enumerate(S):
        x,y=cell(i)
        b+=(f'<g transform="translate({x} {y})"><rect x="-3" y="-3" width="{ts+6}" height="{ts+6}" rx="11" fill="#10293a" stroke="{A}" stroke-opacity=".22"/>'
            f'<g class="still" transform="scale({ts/250:.4f})"><g clip-path="url(#k)">{ART[i](f"j{i}")}</g></g>'
            # commit count in the corner, where the game prints a song level
            f'<g transform="translate(6 6)"><circle cx="10" cy="10" r="25" fill="url(#ag)" opacity=".7"/><circle cx="10" cy="10" r="17" fill="url(#ap)" stroke="{W_}" stroke-opacity=".9" stroke-width="1.4"/><text x="10" y="7" font-size="6.5" font-weight="800" letter-spacing=".5" fill="#4a2a72" text-anchor="middle">CMT</text>'
            f'<text x="10" y="19" font-size="11.5" font-weight="700" font-family="{SERIF}" fill="#2a1450" text-anchor="middle">{D["commits"][i]}</text></g>'
            +"".join(f'<path class="dm" style="animation-delay:{(i*5+q)*.14:.2f}s" d="M{ts/2-32+q*16:.0f} {ts+9}l4.5 4.5l-4.5 4.5l-4.5-4.5Z" fill="{[A,B,C,P,K][q]}"/>' for q in range(5))+"</g>")
    # the picked song wears a frame that hops from jacket to jacket
    b+=(f'<g class="cur"><rect x="-6" y="-6" width="{ts+12}" height="{ts+12}" rx="13" fill="none" stroke="{INK}" stroke-width="2.4"/>'
        f'<rect x="-6" y="-6" width="{ts+12}" height="{ts+12}" rx="13" fill="none" stroke="{A}" stroke-opacity=".35" stroke-width="7"/>'
        f'<g class="bob"><path d="M{ts/2-9} -17h18l-9 10Z" fill="{INK}"/></g></g>')
    # the card of the picked song, shaped like the phone in the game
    b+=(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="30" fill="#0b1a24" fill-opacity=".86" stroke="url(#ed)" stroke-width="1.5"/>'
        f'<rect x="{cx-34}" y="{py+6}" width="68" height="5" rx="2.5" fill="{A}" opacity=".35"/>')
    orn=patterns(pw,ph,"#c9a6f5",5)
    b+=f'<clipPath id="cd"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="30"/></clipPath><g clip-path="url(#cd)"><g transform="translate({px} {py})" opacity=".55">{orn}</g></g>'
    for i,(name,desc,stack,repo) in enumerate(S):
        g=f'<g transform="translate({jx} {jy})"><g class="bob"><g transform="scale({js/250:.4f})"><g clip-path="url(#k)">{ART[i](f"v{i}")}</g></g></g></g>'
        y=jy+js+27
        g+=T(cx,y,name,19,INK,600,'text-anchor="middle"')
        L=textwrap.wrap(desc,44 if phone else 38)
        g+="".join(f'<text x="{cx}" y="{y+21+q*17}" font-size="12.5" font-style="italic" font-family="{SERIF}" fill="#b4c7d2" text-anchor="middle">{html.escape(z)}</text>' for q,z in enumerate(L))
        g+=T(cx,y+62,"  \u00b7  ".join(stack.upper().split(", ")),9.5,A,700,'letter-spacing="1.5" text-anchor="middle" xml:space="preserve"')
        ly=y+98
        g+=(f'<g transform="translate({cx} {ly})"><circle class="br" r="42" fill="url(#ag)"/><circle r="27" fill="url(#ap)" stroke="{W_}" stroke-width="2"/><circle class="sp" r="33" fill="none" stroke="url(#ap)" stroke-width="1.4" stroke-dasharray="2 7" style="animation-duration:14s"/>'
            f'<text y="-8" font-size="8" font-weight="800" letter-spacing="1" fill="#4a2a72" text-anchor="middle">CMT</text>'+num(0,13,D["commits"][i],21,"#2a1450","middle",'font-weight="700"')+"</g>")
        g+=T(cx,ly+47,"COMMITS",10,"#ff9bd3",800,'text-anchor="middle" letter-spacing="3"')
        b+=f'<g class="sl" {slide(i)}{hide(i)}>{g}</g>'
    ly=jy+js+125
    for side,cl in ((-1,"al"),(1,"ar")):
        b+=f'<g transform="translate({cx+side*(92 if phone else 78)} {ly})"><g class="{cl}"><circle r="15" fill="#10293a" stroke="{A}" stroke-opacity=".5"/><path d="M{side*-3} -7L{side*5} 0L{side*-3} 7Z" fill="{INK}"/></g></g>'
    # the select button dips just before the next song
    sy=ly+74
    b+=(f'<g transform="translate({cx} {sy})"><g class="go"><rect x="-56" y="-16" width="112" height="32" rx="16" fill="#10293a" stroke="#8ff0d6" stroke-width="1.6"/>'
        +T(0,5,"SELECT",12,"#8ff0d6",800,'text-anchor="middle" letter-spacing="4"')+"</g></g>")
    b+=f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="19.5" fill="none" stroke="url(#ed)"/>'
    keys=""
    for i in range(n):
        x,y=cell(i); keys+=f"{p(i*each+.12)},{p(i*each+each-.14)}{{transform:translate({x}px,{y}px)}}"
    x0,y0=cell(0); keys=f"0%{{transform:translate({x0}px,{y0}px)}}"+keys+f"100%{{transform:translate({x0}px,{y0}px)}}"
    css=(f".cur{{transform:translate({x0}px,{y0}px);animation:cur {cyc}s cubic-bezier(.3,.8,.2,1) infinite}}@keyframes cur{{{keys}}}"
         f".sl{{animation:sl {cyc}s cubic-bezier(.2,.8,.2,1) infinite}}@keyframes sl{{0%{{opacity:0;transform:translateX(24px);visibility:visible}}{p(.22)},{p(each-.1)}{{opacity:1;transform:none}}{p(each)}{{opacity:0;transform:translateX(-24px);visibility:hidden}}{p(cyc-.01)}{{opacity:0;visibility:hidden}}to{{opacity:0;transform:translateX(24px)}}}}"
         f".gw{{animation:gw {cyc}s linear infinite}}@keyframes gw{{0%{{opacity:0;visibility:visible}}{p(.2)},{p(each-.1)}{{opacity:1}}{p(each)}{{opacity:0;visibility:hidden}}{p(cyc-.01)}{{opacity:0;visibility:hidden}}to{{opacity:0}}}}"
         f".ar{{animation:ar {each}s ease-out infinite}}@keyframes ar{{0%,90%,to{{transform:none}}95%{{transform:scale(1.3)}}}}.al{{animation:al 2s ease-in-out infinite alternate}}@keyframes al{{to{{transform:translateX(-3px)}}}}"
         f".go{{animation:go {each}s ease-out infinite}}@keyframes go{{0%,80%,to{{transform:none}}86%{{transform:scale(.9)}}92%{{transform:scale(1.06)}}}}"
         ".bob{animation:bob 2.4s ease-in-out infinite alternate}@keyframes bob{from{transform:translateY(2px)}to{transform:translateY(-3px)}}"
         ".ic{animation:ic 2.6s ease-in-out infinite}@keyframes ic{50%{transform:scale(1.18) rotate(8deg)}}"
         ".dm{animation:dm 2.4s ease-in-out infinite}@keyframes dm{0%,60%,to{opacity:.35}30%{opacity:1}}"
         ".still *:not(.rim){animation:none!important}")
    return W,H,FX+AC+PAT+css,b,"Set list, a song select screen. "+" ".join(f"{a}: {d}" for a,d,_,_ in S)
# one tile for each song, lit while the screen above has that song picked
def box(i,phone):
    name,desc,stack,repo=S[i]; n=len(S); cyc=EACH*n; h=HUE[i]
    p=lambda s:f"{s/cyc*100:.3f}%"
    W,H=(140,168) if phone else (282,98)
    ax,ay,art=(22,13,96) if phone else (13,13,72)
    delay=f'style="animation-delay:{i*EACH-(cyc if i else 0):.2f}s"'; off=' opacity="0"' if i else ""
    frame=f'x="4" y="4" width="{W-8}" height="{H-8}" rx="14"'
    b=(f'<defs><clipPath id="tk{i}"><rect width="250" height="250" rx="22"/></clipPath>{rg(f"th{i}",h,.42)}'
       f'<linearGradient id="tp{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cdb8ff"/><stop offset="1" stop-color="#ff9bd3"/></linearGradient>'
       f'<clipPath id="tc{i}"><rect {frame}/></clipPath></defs>'
       f'<rect {frame} fill="#0b1a24" stroke="#2a4c60" stroke-width="1.2"/>'
       f'<g class="ton" {delay}{off}><g clip-path="url(#tc{i})"><ellipse cx="{ax+art/2}" cy="{ay+art/2}" rx="{art*1.5}" ry="{art}" fill="url(#th{i})"/></g></g>'
       f'<g transform="translate({ax+art/2} {ay+art/2})"><g class="tup" {delay}><g transform="translate({-art/2} {-art/2}) scale({art/250:.4f})"><g class="still" clip-path="url(#tk{i})">{ART[i](f"b{i}")}</g></g></g></g>')
    short=name.replace(" Interference Sim"," Sim")
    says=(("Who forecast the","economy best?"),("Same price,","smaller pack"),("When an A/B","test misleads"),("Answers with","their sources"),("Who a diabetes","screen misses"),("How far official","rent data lags"))[i]
    line=lambda x,y,t,z,e="": f'<text x="{x}" y="{y}" font-size="{z}" font-style="italic" font-family="{SERIF}" fill="#b4c7d2" {e}>{html.escape(t)}</text>'
    if phone:
        b+=T(W/2,127,("Macro Event","Shrinkflation","Ad Auction","ChatRAG","HiddenCare","Shadow Rent")[i],14.5,INK,700,'text-anchor="middle"')
        b+="".join(line(W/2,144+q*14,t,12,'text-anchor="middle"') for q,t in enumerate(says))
    else:
        words=" \u00b7 ".join(stack.upper().split(", "))
        sentence=" ".join(says); fit=lambda n,t: f'textLength="{n}" lengthAdjust="spacingAndGlyphs"' if len(t)>(28 if n>160 else 22) else ""
        b+=(T(97,33,short,15,INK,700)+line(97,53,sentence,12,fit(172,sentence))+T(97,75,words,9,A,700,f'letter-spacing=".8" {fit(148,words)}')
            +f'<path class="tgo" d="M{W-23} 67l5 5l-5 5" fill="none" stroke="{A}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    # the lit tile: a ring in the song colour, bars that dance and a line that fills until the next song
    on=(f'<rect {frame} fill="none" stroke="{h}" stroke-width="7" stroke-opacity=".25"/><rect {frame} fill="none" stroke="{h}" stroke-width="2.2"/>'
        +(f'<g transform="translate(6 108)" fill="{h}">'+"".join(f'<rect class="teq" x="{q*3.1:.1f}" y="-12" width="2" height="12" rx="1.2" style="animation-delay:-{q*.23:.2f}s"/>' for q in range(4))+"</g>" if phone else "")
        +"".join(f'<g transform="translate({x} {y})"><path class="ttw" style="animation-delay:-{q*.5}s" d="{STAR}" fill="{INK}" transform="scale(.6)"/></g>' for q,(x,y) in enumerate(((W-16,15),(ax-1,ay+art-2))))
        +f'<g clip-path="url(#tc{i})"><rect class="trun" {delay} x="4" y="{H-8}" width="{W-8}" height="4" fill="{h}"/></g>')
    b+=f'<g class="ton" {delay}{off}>{on}</g>'
    css=(f".ton{{animation:ton {cyc}s ease-in-out infinite}}@keyframes ton{{0%{{opacity:0}}{p(.14)},{p(EACH-.04)}{{opacity:1}}{p(EACH+.08)},to{{opacity:0}}}}"
         f".tup{{animation:tup {cyc}s cubic-bezier(.2,.8,.2,1) infinite}}@keyframes tup{{0%{{transform:none}}{p(.2)},{p(EACH-.08)}{{transform:scale(1.09)}}{p(EACH+.12)},to{{transform:none}}}}"
         f".trun{{transform-origin:4px 0;animation:trun {cyc}s linear infinite}}@keyframes trun{{0%{{transform:scaleX(0)}}{p(EACH)},to{{transform:scaleX(1)}}}}"
         ".teq{transform-box:fill-box;transform-origin:50% 100%;animation:teq .45s ease-in-out infinite alternate}@keyframes teq{from{transform:scaleY(.25)}}"
         ".ttw{animation:ttw 1.4s ease-in-out infinite}@keyframes ttw{50%{opacity:.2}}"
         ".tgo{animation:tgo 1.4s ease-in-out infinite alternate}@keyframes tgo{to{transform:translateX(3px)}}")
    return b,css
# Crops of one file are one document to the browser, so screen and tiles run on one clock.
# The root carries only a viewBox, which lets each crop keep its own shape.
def sheet(phone):
    W,H,css,b,label=select(phone)
    tw_,th=(140,168) if phone else (282,98); sc=W/(3*tw_); gap=12
    views=f'<view id="screen" viewBox="0 0 {W} {H}"/>'
    for i in range(len(S)):
        body,tiles=box(i,phone)
        x,y=(i%3)*tw_*sc,H+gap+(i//3)*th*sc
        b+=f'<g transform="translate({x:.3f} {y:.3f}) scale({sc:.5f})">{body}</g>'
        views+=f'<view id="t{i+1}" viewBox="{x:.3f} {y:.3f} {tw_*sc:.3f} {th*sc:.3f}"/>'
    total=round(H+gap+2*th*sc)
    return wrap(total,css+tiles,views+b,label,W).replace(f' width="{W}" height="{total}"',"",1)
for ph in (0,1): themed("select-1-screen"+"-phone"*ph,sheet(ph))

# year beatmap: every active day is a cut stone, a line sweeps the year and lights them
LV={"FIRST_QUARTILE":("#1d5871",1),"SECOND_QUARTILE":("#2b8db6",2),"THIRD_QUARTILE":("#5cc6e6",3),"FOURTH_QUARTILE":("#a8f0fe",4)}
MON="JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
def smooth(pts):
    o=f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (a,b_),(c,d) in zip(pts,pts[1:]): m=(a+c)/2; o+=f"C{m:.1f} {b_:.1f} {m:.1f} {d:.1f} {c:.1f} {d:.1f}"
    return o
def beatmap(phone):
    weeks=D["calendar"]["weeks"]; nw=len(weeks); T_,SW_=16,14
    W,H=(400,850) if phone else (846,482)
    rows=2 if phone else 1; per=math.ceil(nw/rows); x0=20 if phone else 34; step=(W-2*x0)/per; dh=14.5 if phone else 19
    top=[398,610] if phone else [236]; at=lambda w:w/nw*SW_
    pos=lambda w,d:(x0+(w%per)*step+step/2, top[w//per]+d*dh)
    pc=lambda s:f"{s/T_*100:.3f}%"
    b=(f'<defs><clipPath id="bc"><rect width="{W}" height="{H}" rx="20"/></clipPath>{lg("tr",((0,A,0),(1,A,.22)),1,0)}{lg("ed",((0,A,.6),(.45,A,.06),(1,K,.5)),1,1)}'
       f'{lg("ln",((0,A,0),(.2,A,.2),(.8,A,.2),(1,A,0)),1,0,chr(32)+"gradientUnits="+chr(34)+"userSpaceOnUse"+chr(34))}{lg("wf",((0,A,.55),(1,C,.05)))}{rg("hl",B,.22)}{rg("gm","#a8f0fe",.6)}').replace('x2="1" y2="0" gradientUnits',f'x2="{W}" y2="0" gradientUnits')+"</defs>"
    b+=f'<rect width="{W}" height="{H}" rx="20" fill="#0a1a25"/><g clip-path="url(#bc)"><ellipse cx="{W*.72:.0f}" cy="0" rx="{W*.6:.0f}" ry="190" fill="url(#hl)"/>'
    b+=field(W,H,36 if phone else 40,23,(.1,.28))
    days=[(w,q,d) for w,wk in enumerate(weeks) for q,d in enumerate(wk["contributionDays"])]
    # the first week starts part way down, so every weekday keeps its own lane
    first=7-len(weeks[0]["contributionDays"])
    days=[(w,q+(first if w==0 else 0),d) for w,q,d in days]
    total=D["calendar"]["totalContributions"]
    head,head_css=title(20,58,36) if phone else title(30,62,40)
    b+=flowers([(364,30,2,B2),(334,20,1.2,A2),(380,64,1.3,C)] if phone else [(800,36,2.4,B2),(764,24,1.4,A2),(822,78,1.5,C),(782,70,1,P)])+head
    b+=T(20,88,"on rhythm games. My Python scripts",16,INK)+T(20,110,"still need a second try.",16,INK) if phone else T(30,92,"on rhythm games. My Python scripts still need a second try.",16,INK)
    cells=[(20,126,360),(20,202,176),(204,202,176),(20,278,176),(204,278,176)] if phone else [(30+i*159,116,150) for i in range(5)]
    # a day that has not ended yet does not break the streak
    counts=[d["contributionCount"] for wk in weeks for d in wk["contributionDays"]]
    if counts and not counts[-1]: counts=counts[:-1]
    now=0
    while now<len(counts) and counts[-1-now]: now+=1
    # the total climbs with the line across the map and rests on the real number
    x,y,w=cells[0]
    b+=(f'<rect x="{x}" y="{y}" width="{w}" height="66" rx="11" fill="#10293a" fill-opacity=".55" stroke="{A}" stroke-opacity=".2"/>'
        f'<rect class="ln" style="animation-delay:.2s" x="{x+14}" y="{y}" width="{w-28}" height="2" rx="1" fill="{PJ[0]}"/>'+T(x+14,y+54,"contributions",13,"#b4c7d2"))
    run=0
    for w_,wk in enumerate(weeks):
        run+=sum(d["contributionCount"] for d in wk["contributionDays"]); last=w_==nw-1
        b+=T(x+14,y+34,f"{total if last else run:,}",28,INK,700,f'class="{"cz" if last else "cw"}" opacity="{1 if last else 0}" style="animation-delay:{0 if last else at(w_)-T_:.3f}s"')
    for i,(v,l) in enumerate(((now,"current combo, days"),(N["streak"],"max combo, days"),(N["active"],"active days"),(N["top"],"best day")),1):
        b+=box(cells[i][0],cells[i][1],cells[i][2],v,l,i)
    for r_ in range(rows):
        b+="".join(f'<path d="M0 {top[r_]+q*dh}H{W}" stroke="url(#ln)"/>' for q in range(7))
    seen=None
    for w,wk in enumerate(weeks):
        m=int(wk["contributionDays"][-1]["date"][5:7])
        if m!=seen:
            if seen is not None: x,y=pos(w,0); b+=T(round(x-step/2),y-16,MON[m-1],8.5 if phone else 9.5,"#b4c7d2",600,'letter-spacing="2"')
            seen=m
    half=step*(.47 if phone else .45)
    stone=lambda x,y,k:f"M{x:.1f} {y-k:.1f}L{x+k:.1f} {y:.1f}L{x:.1f} {y+k:.1f}L{x-k:.1f} {y:.1f}Z"
    for w,q,d in days:
        x,y=pos(w,q)
        if not d["contributionCount"]: b+=f'<circle cx="{x:.1f}" cy="{y}" r="1.1" fill="{B}" opacity=".34"/>'; continue
        col,lv=LV[d["contributionLevel"]]; k=half*(.74+lv*.08)
        b+=f'<g class="no" style="animation-delay:{at(w)-T_+q*.018:.3f}s;transform-origin:{x:.1f}px {y}px">'
        if lv==4: b+=f'<circle class="br" cx="{x:.1f}" cy="{y}" r="{k*2.1:.1f}" fill="url(#gm)"/>'
        # the stone and the two facets that catch the light
        b+=(f'<path d="{stone(x,y,k)}" fill="{col}"/><path d="M{x:.1f} {y-k:.1f}L{x-k:.1f} {y:.1f}H{x:.1f}Z" fill="{W_}" opacity="{.12+lv*.1:.2f}"/>'
            f'<path d="M{x:.1f} {y+k:.1f}L{x+k:.1f} {y:.1f}H{x:.1f}Z" fill="#04101c" opacity=".22"/></g>')
        if lv==4: b+=f'<path class="hr" style="animation-delay:{at(w)-T_:.3f}s;transform-origin:{x:.1f}px {y}px" d="{stone(x,y,k*1.5)}" fill="none" stroke="#a8f0fe" stroke-width="1" opacity="0"/>'
    # longest run of days, a fine line with a stone at each end
    flat=[d for wk in weeks for d in wk["contributionDays"]]; wkof=[w for w,wk in enumerate(weeks) for _ in wk["contributionDays"]]
    cur=best=end=0
    for i,d in enumerate(flat):
        cur=cur+1 if d["contributionCount"] else 0
        if cur>best: best,end=cur,i
    a_,z_=wkof[end-best+1],wkof[end]
    for r_ in range(rows):
        lo,hi=max(a_,r_*per),min(z_,(r_+1)*per-1)
        if lo>hi: continue
        xa=pos(lo,0)[0]; xb=pos(hi,0)[0]; y=top[r_]+6*dh+17
        b+=f'<path d="M{xa:.1f} {y}H{xb:.1f}" stroke="#8ff0d6" stroke-opacity=".3"/><path class="ho" style="animation-delay:{at(lo)-T_:.3f}s;transform-origin:{xa:.1f}px {y}px;animation-name:h{r_}" d="M{xa:.1f} {y}H{xb:.1f}" stroke="#8ff0d6" stroke-width="2"/>'
        b+="".join(f'<path d="{stone(x,y,4.5)}" fill="#8ff0d6"/>' for x in (xa,xb))
        if r_==(a_//per): b+=f'<text x="{(xa+xb)/2:.0f}" y="{y+17}" font-size="11.5" font-style="italic" font-family="{SERIF}" fill="#8ff0d6" text-anchor="middle">max combo, {best} days</text>'
    # best day, crowned with a slowly turning glint
    top_i=max(range(len(flat)),key=lambda i:flat[i]["contributionCount"]); tw_=wkof[top_i]; tq=next(q for w,q,d in days if d is flat[top_i]); x,y=pos(tw_,tq)
    b+=(f'<g transform="translate({x:.1f} {y})"><circle class="sp" r="{half*2.1:.1f}" fill="none" stroke="{K}" stroke-width="1" stroke-dasharray="6 4" style="animation-duration:7s"/>'
        f'<g transform="translate({half*1.6:.1f} {-half*1.6:.1f}) scale(.6)"><path class="tk" d="{STAR}" fill="{K}"/></g></g>')
    # weekly totals as one silk ribbon, the part already played is lit
    sums=[sum(d["contributionCount"] for d in wk["contributionDays"]) for wk in weeks]; mx=max(sums) or 1
    clips=""
    for r_ in range(rows):
        idx=range(r_*per,min(nw,(r_+1)*per)); mid=top[r_]+6*dh+(58 if phone else 66)
        amp=lambda w:1.5+(sums[w]/mx)**.65*(24 if phone else 34)
        up=[(pos(w,0)[0],mid-amp(w)) for w in idx]; dn=[(pos(w,0)[0],mid+amp(w)*.55) for w in idx]
        area=smooth(up)+"L"+smooth(dn[::-1])[1:]+"Z"; span=up[-1][0]-up[0][0]
        clips+=f'<clipPath id="pl{r_}"><rect class="pw{r_}" x="{up[0][0]:.1f}" y="{mid-50}" width="{span:.1f}" height="90" style="transform-origin:{up[0][0]:.1f}px {mid}px"/></clipPath>'
        b+=(f'<path d="{area}" fill="url(#wf)" opacity=".22"/><g clip-path="url(#pl{r_})"><path d="{area}" fill="url(#wf)"/><path d="{smooth(up)}" fill="none" stroke="{INK}" stroke-width="1.2"/></g>'
            f'<path d="{smooth(up)}" fill="none" stroke="{A}" stroke-opacity=".45"/>')
    b+=f"<defs>{clips}</defs>"
    # the sweep line, one per row, each taking its share of the sweep
    for r_ in range(rows):
        y0=top[r_]-12; hh=6*dh+24; xs=pos(r_*per,0)[0]
        b+=(f'<g class="ph{r_}" opacity="0"><rect x="{xs-56:.1f}" y="{y0}" width="56" height="{hh}" fill="url(#tr)"/><path d="M{xs:.1f} {y0}v{hh}" stroke="{INK}" stroke-width="1.2"/>'
            f'<path d="{stone(xs,y0-5,5)}{stone(xs,y0+hh+5,5)}" fill="{INK}"/></g>')
    if phone: b+=T(x0,H-38,"Off stage: violin, piano, composing,",15,"#b4c7d2")+T(x0,H-18,"game dev, esports.",15,"#b4c7d2")
    else:
        b+=T(x0,H-14,"Off stage: violin, piano, composing, game dev, esports.",13,"#b4c7d2")
        b+=f'<text x="{W-x0}" y="{H-14}" font-size="10.5" font-style="italic" font-family="{SERIF}" fill="#b4c7d2" text-anchor="end">one stone is one active day, brighter means more</text>'
    b+=f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="19.5" fill="none" stroke="url(#ed)"/>'
    sweep=""; holds=""
    for r_ in range(rows):
        s=SW_/rows*r_; e=SW_/rows*(r_+1); cnt=min(per,nw-r_*per); span=(cnt-1)*step
        before=f"{pc(s-.01)}{{opacity:0;transform:none}}" if r_ else ""
        sweep+=(f".ph{r_}{{animation:p{r_} {T_}s linear infinite}}@keyframes p{r_}{{0%{{opacity:0;transform:none}}{before}{pc(s+.01)}{{opacity:1}}{pc(e)}{{opacity:1;transform:translateX({span:.1f}px)}}{pc(e+.25)},to{{opacity:0;transform:translateX({span:.1f}px)}}}}"
                f".pw{r_}{{animation:w{r_} {T_}s linear infinite}}@keyframes w{r_}{{0%{{transform:scaleX(0)}}"+(f"{pc(s)}{{transform:scaleX(0)}}" if r_ else "")+f"{pc(e)},to{{transform:none}}}}")
        lo,hi=max(a_,r_*per),min(z_,(r_+1)*per-1)
        if lo<=hi: holds+=f"@keyframes h{r_}{{0%{{transform:scaleX(0)}}{pc(at(hi+1)-at(lo))},to{{transform:none}}}}"
    css=(sweep+holds+f".no{{animation:no {T_}s ease-out infinite}}@keyframes no{{0%{{transform:scale(1.75)}}{pc(.6)},to{{transform:none}}}}"
         f".hr{{animation:hr {T_}s ease-out infinite}}@keyframes hr{{0%{{opacity:1;transform:scale(.6)}}{pc(1.1)},to{{opacity:0;transform:scale(2)}}}}"
         f".ho{{animation-duration:{T_}s;animation-timing-function:linear;animation-iteration-count:infinite}}"
         f".cw{{animation:cw {T_}s linear infinite}}@keyframes cw{{0%,{pc(SW_/nw)}{{opacity:1}}{pc(SW_/nw+.001)},to{{opacity:0}}}}"
         f".cz{{animation:cz {T_}s linear infinite}}@keyframes cz{{0%,{pc(at(nw-1))}{{opacity:0}}{pc(at(nw-1)+.001)},to{{opacity:1}}}}")
    label=f"{RA} Current streak {now} days. The year is drawn as a rhythm game beatmap. My Python scripts still need a second try. Off stage: violin, piano, composing, game dev, esports."
    return wrap(H,FX+AC+FC+head_css+css,b,label,W),label

# skills: each group is a lane, each tool is a note on it
SK=[("Analyze",A,["Python","SQL","R","Pandas","Polars","DuckDB"]),("Model",P,["scikit-learn","LightGBM","Statsmodels","A/B testing"]),("Build",B,["FastAPI","React","TypeScript","PostgreSQL","Docker"]),("Show",K,["Power BI","Tableau","Plotly","Streamlit"])]
# text widths at 32 px
WID={'Python': 104.0, 'SQL': 57.0, 'R': 20.0, 'Pandas': 104.984375, 'Polars': 88.984375, 'DuckDB': 116.0, 'scikit-learn': 159.96875, 'LightGBM': 145.0, 'Statsmodels': 176.984375, 'A/B testing': 163.0, 'FastAPI': 107.984375, 'React': 80.984375, 'TypeScript': 152.96875, 'PostgreSQL': 168.984375, 'Docker': 102.984375, 'Power BI': 127.984375, 'Tableau': 114.953125, 'Plotly': 82.0, 'Streamlit': 130.984375, 'Portfolio': 127.0, 'LinkedIn': 123.984375}
tw=lambda s,z:WID[s]*z/32
# skills: a lane for each group. A note runs down the lane and every tool it reaches is hit
def emblem(k,f):
    if k==0: return "".join(f'<rect class="eb" x="{-8+q*6}" y="{y}" width="4" height="{8-y}" rx="1.5" fill="{f}" style="animation-delay:-{q*.3}s"/>' for q,y in enumerate((0,-8,-4)))
    if k==1: return (f'<path d="M-7 5L0-7L8 3Z" fill="none" stroke="{f}" stroke-width="1.4"/>'
        +"".join(f'<circle class="nd" cx="{x}" cy="{y}" r="3" fill="{f}" style="animation-delay:-{q*.5}s"/>' for q,(x,y) in enumerate(((-7,5),(0,-7),(8,3)))))
    st=f'fill="none" stroke="{f}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    if k==2: return f'<path class="bl" d="M-5-6L-10 0L-5 6" {st}/><path class="br" d="M5-6L10 0L5 6" {st}/><path d="M2-7L-2 7" {st}/>'
    return f'<circle r="8.5" {st}/><g class="pie"><path d="M0 0V-8.5A8.5 8.5 0 0 1 8.5 0Z" fill="{f}"/></g>'
def skills(phone):
    W,z=(400,15) if phone else (846,14.5); T_=9; speed=340.0
    p=lambda s:f"{s/T_*100:.2f}%"
    defs="".join(f'<linearGradient id="ln{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{f}" stop-opacity=".2"/><stop offset=".75" stop-color="{f}" stop-opacity=".05"/><stop offset="1" stop-color="{f}" stop-opacity="0"/></linearGradient>' for k,(_,f,_) in enumerate(SK))
    b=""; runs=""; y=18 if phone else 24; count=0
    for k,(n,f,ts) in enumerate(SK):
        x0=20 if phone else 158; x=x0; top=y
        ex,ey=(32,y+12) if phone else (44,y+16)
        label=(f'<g transform="translate({ex} {ey})"><circle r="17" fill="{f}" fill-opacity=".14" stroke="{f}" stroke-opacity=".6"/>'
               f'<circle class="ro" r="21" fill="none" stroke="{f}" stroke-opacity=".55" stroke-dasharray="3 8"/>{emblem(k,f)}</g>')
        label+=T(ex+30,ey+6,n,17,f,700)
        if phone: y+=40
        chips=""; start=k*.5
        for t in ts:
            w=tw(t,z)+30
            if x+w>W-18: x=x0; y+=42
            hit=count*.13 if phone else start+(x+w/2-x0)/speed
            d=f'style="animation-delay:{hit:.2f}s"'
            box=f'x="{x:.1f}" y="{y}" width="{w:.1f}" height="32" rx="9"'
            chips+=(f'<g class="s" style="animation-delay:{count*.04:.2f}s">'
                f'<rect class="rp" {d} {box} fill="none" stroke="{f}" stroke-width="1.4" opacity="0"/>'
                f'<g class="tp" {d}><rect {box} fill="#10293a" stroke="#2a4c60"/>'
                f'<rect x="{x+8:.1f}" y="{y+27}" width="{w-16:.1f}" height="3" rx="1.5" fill="{f}" opacity=".45"/>'
                f'<g class="hl" {d} opacity="0"><rect {box} fill="{f}" fill-opacity=".22" stroke="{f}" stroke-width="1.8"/><rect x="{x+8:.1f}" y="{y+27}" width="{w-16:.1f}" height="3" rx="1.5" fill="{f}"/></g>'
                +T(round(x+w/2,1),y+20.5,t,z,INK,600,'text-anchor="middle"')+"</g></g>")
            x+=w+9; count+=1
        if not phone:
            # the lane, the running note and the judgement that appears when it arrives
            end=x-9; L=end-x0+8; go=L/speed; d=f'style="animation-delay:{start:.2f}s"'
            b+=f'<rect x="14" y="{top-7}" width="{W-28}" height="47" rx="13" fill="url(#ln{k})"/>'
            b+=(f'<g transform="translate({x0-8} {top+36})"><g class="run{k}" {d} opacity="0"><path d="M-34 0H0" stroke="{f}" stroke-width="2" stroke-linecap="round" opacity=".7"/>'
                f'<circle r="8" fill="{f}" opacity=".3"/><path d="M0-4.5L4.5 0L0 4.5L-4.5 0Z" fill="{INK}"/></g></g>')
            b+=f'<g transform="translate({end+18} {top+20})"><text class="ok{k}" {d} font-size="11" font-weight="800" letter-spacing="3" fill="{f}" opacity="0">PERFECT</text></g>'
            runs+=(f".run{k}{{animation:run{k} {T_}s linear infinite}}@keyframes run{k}{{0%{{transform:none;opacity:1}}{p(go)}{{transform:translateX({L:.0f}px);opacity:1}}{p(go+.25)},to{{transform:translateX({L:.0f}px);opacity:0}}}}"
                   f".ok{k}{{transform-box:fill-box;transform-origin:0 50%;animation:ok{k} {T_}s ease-out infinite}}@keyframes ok{k}{{0%,{p(go-.02)}{{opacity:0;transform:scale(1.5)}}{p(go+.18)},{p(go+1.1)}{{opacity:1;transform:none}}{p(go+1.5)},to{{opacity:0}}}}")
        b+=label+chips
        y+=52 if phone else 52
    h=y+(0 if phone else 0)
    base=f'<defs>{defs}</defs><rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="16" fill="#0a1a25" stroke="#21394a"/>'
    back=deco(W,h,[("t",384,36,3.6,C,.2),("to",340,22,1,A,.4),("ring",376,250,1.6,B,.35),("star",352,h-34,.9,K,.5),("dot",384,150,.7,P,.4)] if phone else [("t",806,30,4,C,.2),("to",752,40,1.1,A,.4),("ring",800,h-40,1.9,B,.35),("star",744,h-52,.9,K,.5),("dot",770,92,.8,P,.4)])+field(W,h,22 if phone else 26,31)
    css=(FX+DC+".s{animation:s .5s cubic-bezier(.2,.8,.2,1) backwards}@keyframes s{from{transform:translateY(-14px)}}"
         f".tp{{animation:tp {T_}s ease-out infinite}}@keyframes tp{{0%{{transform:none}}{p(.1)}{{transform:translateY(-6px)}}{p(.26)}{{transform:translateY(1px)}}{p(.38)},to{{transform:none}}}}"
         f".hl{{animation:hl {T_}s ease-out infinite}}@keyframes hl{{0%{{opacity:0}}{p(.08)},{p(.4)}{{opacity:1}}{p(1.1)},to{{opacity:0}}}}"
         f".rp{{transform-box:fill-box;transform-origin:center;animation:rp {T_}s ease-out infinite}}@keyframes rp{{0%{{opacity:.9;transform:none}}{p(.55)},to{{opacity:0;transform:scale(1.22,1.6)}}}}"
         ".ro{animation:ro 9s linear infinite}@keyframes ro{to{transform:rotate(360deg)}}"
         ".eb{transform-box:fill-box;transform-origin:50% 100%;animation:eb .8s ease-in-out infinite alternate}@keyframes eb{from{transform:scaleY(.4)}}"
         ".nd{animation:nd 1.5s ease-in-out infinite}@keyframes nd{50%{opacity:.3}}"
         ".bl,.br{animation:bl 1s ease-in-out infinite alternate}.br{animation-name:brr}@keyframes bl{to{transform:translateX(-2px)}}@keyframes brr{to{transform:translateX(2px)}}"
         ".pie{animation:ro 3s linear infinite}"+runs)
    return wrap(h,css,base+back+b,"Skills. "+" ".join(f"{n}: {', '.join(t)}." for n,_,t in SK),W)
for ph in (0,1): save("rhythm-4-skills"+"-phone"*ph+".svg",skills(ph))
flowers=lambda G:"".join(f'<g transform="translate({x} {y}) scale({s})"><g class="fl" style="animation-delay:-{i*.7:.1f}s">'+"".join(f'<path d="M0 0C-5-3-5.5-10 0-11.5C5.5-10 5-3 0 0Z" transform="rotate({72*q})" fill="{f}"/>' for q in range(5))+'<circle r="2.3" fill="#fff"/></g></g>' for i,(x,y,s,f) in enumerate(G))
FC=DC+".fl{animation:fl 6s ease-in-out infinite alternate}@keyframes fl{from{transform:rotate(-14deg)}to{transform:rotate(22deg)}}"
RA=f"All Perfect on rhythm games. {N['total']:,} contributions, {N['active']} active days, {N['streak']} day streak, {N['top']} on the best day."
# result screen
# numbers count up every 9 s, a README cannot tell when someone scrolls to the card
CY,ST,DT=16,26,.05  # the counters share the loop of the year map
def count(x,y,v,z,d):
    o="".join(T(x,y,f"{round(v*(1-(1-q/ST)**3)):,}",z,INK,700,f'class="c" style="animation-delay:{d+q*DT:.2f}s{"" if q else ";animation-fill-mode:backwards"}"') for q in range(ST))
    return o+T(x,y,f"{v:,}",z,INK,700,f'class="cl" style="animation-delay:{d:.2f}s"')
box=lambda x,y,w,v,l,i,z=13:f'<rect x="{x}" y="{y}" width="{w}" height="66" rx="11" fill="#10293a" fill-opacity=".55" stroke="{A}" stroke-opacity=".2"/><rect class="ln" style="animation-delay:{.2+i*.15:.2f}s" x="{x+14}" y="{y}" width="{w-28}" height="2" rx="1" fill="{PJ[i]}"/>'+count(x+14,y+34,v,28,.2+i*.15)+T(x+14,y+54,l,z,"#b4c7d2")
# ALL PERFECT: each letter is a window on one moving color band, letters hop in a wave
PJ=["#4fe3d3","#ff9ccb","#ffd86b","#b3a4ff","#7cc4ff","#a6ea8f"]
AW={'A': 30.0, 'L': 22.0, 'P': 26.0, 'E': 22.0, 'R': 27.0, 'F': 22.0, 'C': 25.0, 'T': 25.0, ' ': 11.0}  # letter widths at 40 px
def title(x,y,z):
    k=z/40; cs=["#4fe3d3","#7cc4ff","#b3a4ff","#ff9ccb","#ffd86b","#a6ea8f","#4fe3d3"]; per=300*k; cx=x; d=b=""
    d+=f'<linearGradient id="ap" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{per:.0f}" y2="{per*.25:.0f}" spreadMethod="repeat">'+"".join(f'<stop offset="{i/6:.3f}" stop-color="{c}"/>' for i,c in enumerate(cs))+"</linearGradient>"
    for i,c in enumerate("ALL PERFECT"):
        w=AW[c]*k
        if c!=" ":
            d+=f'<clipPath id="l{i}">{T(round(cx,1),y,c,z,"#000",900)}</clipPath>'
            b+=f'<g class="lt" style="animation-delay:{.9+i*.07:.2f}s"><g clip-path="url(#l{i})"><rect class="fw" x="{x-per*1.1:.0f}" y="{y-z}" width="{per*3.6:.0f}" height="{z*1.3:.0f}" fill="url(#ap)"/></g></g>'
        cx+=w+3*k
    star="M0-10L2.2-2.2L10 0L2.2 2.2L0 10L-2.2 2.2L-10 0L-2.2-2.2Z"
    for i,(px,py,s) in enumerate(((-6,-z*.8,.8),((cx-x)*.36,-z*.98,.65),(cx-x+6,-z*.62,1))): b+=f'<g transform="translate({x+px:.0f} {y+py:.0f}) scale({s})"><path class="tw" style="animation-delay:{i*.8:.1f}s" d="{star}" fill="{PJ[i]}"/></g>'
    # the band moves by one full period, so the loop has no jump
    m=per*(1+.25**2)
    css=f".fw{{animation:fw 5s linear infinite}}@keyframes fw{{to{{transform:translateX({m:.2f}px)}}}}.lt{{animation:lt 3.6s ease-in-out infinite}}@keyframes lt{{0%,14%,to{{transform:none}}6%{{transform:translateY(-{6*k:.1f}px)}}}}.tw{{animation:tw 2.4s ease-in-out infinite backwards}}@keyframes tw{{0%,60%,to{{transform:scale(0)}}30%{{transform:scale(1) rotate(45deg)}}}}.c{{opacity:0;animation:c {CY}s linear infinite}}@keyframes c{{0%,{DT/CY*100:.3f}%{{opacity:1}}{DT/CY*100+.001:.3f}%,to{{opacity:0}}}}.cl{{animation:cl {CY}s linear infinite backwards}}@keyframes cl{{0%,{ST*DT/CY*100:.3f}%{{opacity:0}}{ST*DT/CY*100+.001:.3f}%,to{{opacity:1}}}}.ln{{transform-box:fill-box;transform-origin:0 50%;animation:ln {CY}s ease-out infinite backwards}}@keyframes ln{{0%{{transform:scaleX(0)}}14%,to{{transform:none}}}}"
    return f"<defs>{d}</defs>{b}",css
for ph in (0,1): svg,BL=beatmap(ph); save("beatmap"+"-phone"*ph+".svg",svg)

# intro: a story dialogue box, name plate on top and text that wipes in
HI="Hi, I'm An. I'm a sophomore at UW-Madison studying Data Science and Economics. I enjoy exploring a wide range of topics through data, with a particular interest in economic trends and human behavior. Through projects in data analysis, machine learning, and visualization, I turn curiosity into practical insights and tools."
def intro(phone):
    W,z,lh,x=(400,17,27,24) if phone else (846,18,30,34); top=22
    L=("Hi, I'm An. I'm a sophomore at|UW-Madison studying Data Science|and Economics.|I enjoy exploring a wide range of|topics through data, with a|particular interest in economic|trends and human behavior. Through|projects in data analysis, machine|learning, and visualization, I turn|curiosity into practical insights|and tools." if phone else "Hi, I'm An. I'm a sophomore at UW-Madison studying Data Science and Economics.|I enjoy exploring a wide range of topics through data, with a particular interest in|economic trends and human behavior. Through projects in data analysis, machine|learning, and visualization, I turn curiosity into practical insights and tools.").split("|")
    assert " ".join(L)==HI; h=top+44+lh*len(L)+(30 if phone else 14)
    b=f'<defs><linearGradient id="g"><stop offset="0" stop-color="#0f2b3b"/><stop offset="1" stop-color="#0a1a25"/></linearGradient><linearGradient id="n"><stop offset="0" stop-color="{A2}"/><stop offset="1" stop-color="{B2}"/></linearGradient></defs>'
    b+=f'<rect x="1" y="{top}" width="{W-2}" height="{h-top-1}" rx="18" fill="url(#g)" stroke="#2f5a70" stroke-width="1.5"/><rect x="{x-6}" y="3" width="86" height="38" rx="12" fill="url(#n)"/>'
    b+=T(x+16,29,"An",20,"#06202c",750)+"".join(f'<rect class="v" style="animation-delay:-{q*.23:.2f}s" x="{x+48+q*7}" y="13" width="4" height="18" rx="2" fill="#06202c"/>' for q in range(3))
    b+=f'<g transform="translate(0 {top})">'+field(W,h-top,16 if phone else 22,53,(.16,.45))+deco(W,h-top,[("t",380,150,3.6,B,.16),("to",366,30,1,A,.4),("star",330,h-top-26,.8,K,.5),("ring",386,84,1.1,P,.3)] if phone else [("t",800,34,4.4,B,.16),("to",724,26,1.1,A,.4),("star",770,88,.9,K,.55),("ring",700,112,1.8,C,.4),("dot",746,60,.7,P,.4)])+"</g>"
    gap=lambda q:10*(phone and q>=L.index("I enjoy exploring a wide range of")) if phone else 0
    for q,s in enumerate(L): b+=T(x,top+50+q*lh+gap(q),s,z,INK,500,f'class="w" style="animation-delay:{.2+q*.35:.2f}s"')
    b+=f'<path class="a" d="M{W-42} {h-26}h16l-8 10Z" fill="{A}"/>'
    c=".w{animation:w .55s linear backwards}@keyframes w{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}.a{animation:a .8s ease-in-out infinite alternate}@keyframes a{to{transform:translateY(5px)}}.v{transform-box:fill-box;transform-origin:50% 50%;animation:v .6s ease-in-out infinite alternate}@keyframes v{from{transform:scaleY(.35)}}"
    return wrap(h,FX+c+DC,b,HI,W)
for ph in (0,1): save("rhythm-5-intro"+"-phone"*ph+".svg",intro(ph))
def button(n,f):
    w=round(tw(n,16))+74
    return wrap(44,".u{animation:u .8s ease-in-out infinite alternate}@keyframes u{to{transform:translateY(-3px)}}",f'<rect x="1" y="1" width="{w-2}" height="42" rx="13" fill="#10293a" stroke="{f}" stroke-width="1.5"/>'+T(20,28,n,16,INK,650)+f'<path class="u" d="M{w-38} 26l8-8l8 8" fill="none" stroke="{f}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>',n,w)
save("link-portfolio.svg",button("Portfolio",A)); save("link-linkedin.svg",button("LinkedIn",K))

url=lambda f:f"assets/{f}?v={VER[f]}"  # new file, new link, so no old picture stays in the cache
# GitHub drops the width rule from a source it recognizes as themed (it looks for "scheme: dark" with a space)
# so the phone source is written without the space and follows the device theme
DK='media="(prefers-color-scheme: dark)"'
pic=lambda f,alt,w=846:f'<picture><source media="(max-width: 767px) and (prefers-color-scheme:dark)" srcset="{url(f+"-phone.svg")}"><source media="(max-width: 767px)" srcset="{url(f+"-phone-light.svg")}"><source {DK} srcset="{url(f+".svg")}"><img src="{url(f+"-light.svg")}" width="{w}" alt="{alt}"></picture>'
btn=lambda f,alt:f'<picture><source {DK} srcset="{url(f+".svg")}"><img src="{url(f+"-light.svg")}" height="44" alt="{alt}"></picture>'
# one crop of the set list picture, named by its view. The GitHub phone app draws the whole file whatever the
# view says, so phones take the picture uncut in the first slot and an empty strip in the six tile slots
save("blank.svg",'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 1" width="400" height="1"/>')
def crop(v,alt,w):
    out=pic("select-1-screen",alt,w)
    if v!="screen": out=re.sub(r'(media="\(max-width: 767px\)[^"]*" srcset=")[^"]*"',lambda m:m[1]+url("blank.svg")+'"',out)
    return re.sub(r'(select-1-screen(?:-light)?\.svg\?v=\w+)"',rf'\1#{v}"',out)
ALT="An Nguyen, Data Science and Economics at UW-Madison. A rhythm game stage with five lanes: Python, SQL, Data Science, Economics and machine learning."
readme=f"""{pic("rhythm-1-stage",ALT)}

{pic("rhythm-5-intro",HI)}

<a href="https://aansensei.dev">{btn("link-portfolio","Portfolio")}</a> <a href="https://www.linkedin.com/in/cao-thien-an-nguyen">{btn("link-linkedin","LinkedIn")}</a>

### Set list

<a href="https://aansensei.dev/set-list/">{crop("screen","Set list, a song select screen. Open it to pick a track.",846)}</a>

<p align="center">{"".join(f'<a href="https://github.com/aansensei/{r}">{crop(f"t{i+1}",a,"33.3%")}</a>'+("<br>" if i==2 else "") for i,(a,d,_,r) in enumerate(S))}</p>

### Skills

{pic("rhythm-4-skills","Skills. "+" ".join(f"{n}: {', '.join(t)}." for n,_,t in SK))}

### Result

{pic("beatmap",BL)}

<sub>Character art: <a href="https://bsky.app/profile/acacia84847.bsky.social/post/3mog52wa76c2a">Kanade</a> by <a href="https://x.com/acacia84847">acacia (@acacia84847)</a>, cropped and animated for this page. Yoisaki Kanade is from Project Sekai. I do not own the art or the character.</sub>
"""
# the select screen on the website reads the commit counts from here
(O/"stats.json").write_text(json.dumps({"commits":D["commits"]})+"\n",encoding="utf-8",newline="\n")
(ROOT/"README.md").write_text(readme,encoding="utf-8",newline="\n")
