# draws every picture on the profile, run: python stage/build.py
# reads the numbers from GitHub, needs GITHUB_TOKEN
import base64,hashlib,html,json,math,os,pathlib,random,re,textwrap,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent; O=ROOT/"assets"

def fetch(login):
    q="query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"
    req=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":q,"variables":{"l":login}}).encode(),{"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as f: return json.load(f)["data"]["user"]["contributionsCollection"]["contributionCalendar"]

# past year only, same window as the graph on the profile
def numbers(cal):
    days=[d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    run=best=0
    for n in days: run=run+1 if n else 0; best=max(best,run)
    return {"total":cal["totalContributions"],"active":sum(n>0 for n in days),"streak":best,"top":max(days)}

N=numbers(fetch("aansensei")) if __name__=="__main__" else json.loads(os.environ["STAGE_NUMBERS"])
F="-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
BG,INK,SUB,A,B,C,P,K="#0d1117","#f2fafd","#9fb6c3","#83d5ec","#44b7d9","#288fc3","#e5f6f9","#f7c6d3"
# shine, art colors and rings differ from the text colors by one step, so the light theme can treat them apart
SH,A2,B2,K2,P2,RG="#f2fafe","#83d5ed","#44b7da","#f7c6d4","#e5f6fa","#f2faff"
LIGHT={BG:"#f4fbfe",INK:"#0b2c3d",SUB:"#4f6c7a",A:"#17769a",B:"#1f79ab",P:"#5b6fb8",K:"#b8466c",SH:"#ffffff",K2:"#f29ab4",P2:"#a9c4f5",RG:"#17769a","#8ff0d6":"#2fc4a1","#0a1a25":"#f4fbfe","#0b1a24":"#f4fbfe","#21394a":"#c3e2ee","#10293a":"#e1f3fa","#2a4c60":"#b5dae9","#2f5a70":"#9ed3e6","#0f2b3b":"#e1f4fb","#0b2230":"#ffffff","#081721":"#eaf7fc","#c4d6df":"#3d5f70","#b4c7d2":"#46687a","#4fe3d3":"#0fae9e","#7cc4ff":"#3b8ff0","#b3a4ff":"#8265f0","#ff9ccb":"#ef5a9d","#ffd86b":"#e39a10","#a6ea8f":"#4cb338"}
def T(x,y,s,z,f=INK,w=400,e=""): return f'<text x="{x}" y="{y}" font-size="{z}" fill="{f}" font-weight="{w}" {e}>{html.escape(s)}</text>'
def wrap(h,css,b,label,w=846): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{F}" role="img" aria-label="{label}"><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{b}</svg>'
lanes=["Python","SQL","Data Science","Economics","ML"]
beat,TR,TT=.5,1.7,12
# (beat, kind, lanes). h: hold (lane, beats), s: slide through (beat offset, lane) points, r: trace notes half a beat apart
song=[(0,'t',2),(1,'t',1),(1,'t',3),(2,'t',0),(2.5,'t',4),(3,'s',[(0,4),(1,3),(2,4)]),(3.5,'t',1),(4,'t',0),(4.5,'t',1),(6,'r',[0,1,2,3,4]),(8.5,'t',2),(9,'t',1),(9,'t',3),(10,'f',0),(10,'f',4),(11,'r',[4,3,2,1,0]),(13.5,'t',3),(14,'s',[(0,0),(1,1),(2,0)]),(14.5,'t',3),(15,'t',4),(15.5,'t',2),(17,'t',2),(17.5,'t',3),(18,'t',1),(18,'t',4),(19,'r',[1,2,1,2,3,2,3,4]),(23,'f',2),(23.5,'t',0)]
song+=[(0,'h',(0,1.5)),(5,'h',(2,1)),(8.5,'h',(0,1)),(12,'h',(4,1.5)),(16.5,'h',(0,2)),(20,'h',(0,2.5))]
COMBO=N["streak"]  # longest streak in days
G="#8ff0d6"; S0=.05; KE=math.log(1/S0)/TR
img="data:image/webp;base64,"+base64.b64encode((ROOT/"stage/character.webp").read_bytes()).decode()
# every note is drawn on the judgment line and scaled from the vanishing point
def stage(phone):
    random.seed(7)
    W,H,VX,VY,JY,W2,Y0=(400,640,200,338,566,184,404) if phone else (846,520,606,34,424,222,60)
    lw=2*W2/5; nh=16 if phone else 18; lx=lambda l:VX-W2+l*lw; at=lambda x,y:VX+(x-VX)*(y-VY)/(JY-VY)
    PY=490 if phone else 338; notes=holds=hits=""; bh=70 if phone else 120; durs={0}
    cn=lambda l:lx(l)+lw/2
    def tile(cx,f,k,s=1):
        px=lambda x,y:(VX+(x-VX)*s,VY+(y-VY)*s)
        def bar(x,y,w,h,rx,fill,e=""): a,b_=px(x,y); return f'<rect x="{a:.1f}" y="{b_:.1f}" width="{w*s:.1f}" height="{h*s:.1f}" rx="{rx*s:.1f}" fill="{fill}"{e}/>'
        w=lw-10; x=cx-w/2; f=f"url(#{ {A:'gt',K:'gf',G:'gm'}[f] })"; edge=f' stroke="{SH}" stroke-opacity=".7" stroke-width="{1.1*s:.2f}"'
        if k=='r':
            a,b_=px(cx,JY); q=8*s
            return bar(x,JY-5,w,10,4,f,edge)+f'<path d="M{a:.1f} {b_-q:.1f}l{q*1.5:.1f} {q:.1f}l{-q*1.5:.1f} {q:.1f}l{-q*1.5:.1f} {-q:.1f}Z" fill="#fff"/>'
        o=bar(x,JY-nh/2,w,nh,6,f,edge)+bar(x+4,JY-nh/2+2.5,w-8,4,2,SH,' opacity=".75"')+bar(x+6,JY+nh/2-4,w-12,2,1,"#0a1a26",' opacity=".28"')
        if k=='f': a,b_=px(cx,JY); o+=f'<path d="M{a-17*s:.1f} {b_-17*s:.1f}l{17*s:.1f} {-14*s:.1f}l{17*s:.1f} {14*s:.1f}" fill="none" stroke="{K}" stroke-width="{6*s:.1f}" stroke-linecap="round" stroke-linejoin="round"/><path d="M{a-13*s:.1f} {b_-18.5*s:.1f}l{13*s:.1f} {-10.5*s:.1f}l{13*s:.1f} {10.5*s:.1f}" fill="none" stroke="{SH}" stroke-width="{2*s:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
        return o
    times=[]
    def hit(cx,t,big):
        times.append(round(t+TR,2))
        if big:
            q=lw/89; ry=12 if phone else 14
            pt="".join(f'<path d="M0-5C3.2-3 3.2 2 0 5C-3.2 2-3.2-3 0-5Z" transform="translate({cx+x*q:.0f} {JY+y*q:.0f}) rotate({a})" fill="{c}"/>' for x,y,a,c in ((-34,-18,-32,A),(33,-20,28,RG),(-14,-29,-14,RG),(17,-27,22,A)))
            g=f'<path d="M{cx-lw/2:.0f} {JY}L{cx-lw*.32:.0f} {JY-bh}H{cx+lw*.32:.0f}L{cx+lw/2:.0f} {JY}Z" fill="url(#beam)"/><ellipse cx="{cx:.0f}" cy="{JY}" rx="{lw*.57:.0f}" ry="{ry}" fill="none" stroke="{RG}" stroke-width="2.4"/><ellipse cx="{cx:.0f}" cy="{JY}" rx="{lw*.42:.0f}" ry="{ry*.7:.1f}" fill="none" stroke="{A}" stroke-width="1.4"/>'+pt
        else: g=f'<path d="M{cx:.0f} {JY-24}l5 19l19 5l-19 5l-5 19l-5-19l-19-5l19-5Z" fill="{G}"/>'
        return f'<g class="ht" style="animation-delay:{t+TR:.2f}s;transform-origin:{cx:.0f}px {JY}px">{g}</g>'
    # a phrase scales at a constant rate, so every part of it crosses the line on time
    def phrase(d,pts,w,op,extra):
        end=pts[-1][0]; durs.add(end); L,R=[],[]
        def X(u):
            for (a,x),(b_,y) in zip(pts,pts[1:]):
                if u<=b_: q=(u-a)/(b_-a); return x+(y-x)*q*q*(3-2*q)
            return pts[-1][1]
        n=max(2,round(end/.06))
        for q in range(n+1):
            u=end*q/n; s=math.exp(-KE*u); y=VY+(JY-VY)*s; L.append(f"{VX+(X(u)-w/2-VX)*s:.1f} {y:.1f}"); R.append(f"{VX+(X(u)+w/2-VX)*s:.1f} {y:.1f}")
        return f'<g class="nt d{round(end*100)}" style="animation-delay:{d:.2f}s"><path d="M{"L".join(L)}L{"L".join(R[::-1])}Z" fill="{G}" opacity="{op}"/>{extra}</g>',X
    for t,k,l in song:
        d=t*beat
        if k in 'tf': notes+=f'<g class="nt d0" style="animation-delay:{d:.2f}s">{tile(cn(l),{"t":A,"f":K}[k],k)}</g>'; hits+=hit(cn(l),d,1); continue
        pts=[(a*beat,cn(b_)) for a,b_ in l] if k=='s' else [(0,cn(l[0])),(l[1]*beat,cn(l[0]))] if k=='h' else [(q*beat/2,cn(b_)) for q,b_ in enumerate(l)]
        end=pts[-1][0]; sc=lambda u:math.exp(-KE*u)
        ex=tile(pts[-1][1],*((K,'f') if k=='s' else (G,'t')),sc(end))+tile(pts[0][1],G,'t') if k in 'sh' else "".join(tile(x,G,'r',sc(u)) for u,x in pts[::-1])
        g,X=phrase(d,pts,lw*(.62 if k in 'sh' else .8),.5 if k in 'sh' else .26,ex); holds+=g
        if k in 'sh': hits+=hit(pts[0][1],d,1)+hit(pts[-1][1],d+end,1)+"".join(hit(X(q*.25),d+q*.25,0) for q in range(1,round(end/.25)))
        else: hits+="".join(hit(x,d+u,0) for u,x in pts)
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
    b=f'''<defs>{grad}
<linearGradient id="dn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset=".75" stop-color="{BG}" stop-opacity=".9"/><stop offset="1" stop-color="{BG}" stop-opacity=".96"/></linearGradient>
<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b2230" stop-opacity=".2"/><stop offset=".4" stop-color="#0b2230" stop-opacity=".88"/><stop offset="1" stop-color="#081721" stop-opacity=".96"/></linearGradient>
<linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.26" stop-color="{A2}"/><stop offset="0.78" stop-color="{B2}"/><stop offset="1" stop-color="{C}"/></linearGradient><linearGradient id="gm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.35" stop-color="{G}"/><stop offset="1" stop-color="#4fc9ad"/></linearGradient><linearGradient id="gf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SH}"/><stop offset="0.32" stop-color="{K2}"/><stop offset="1" stop-color="#eaa3b7"/></linearGradient><linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{A}"/></linearGradient><linearGradient id="rail" gradientUnits="userSpaceOnUse" x1="0" y1="{Y0}" x2="0" y2="{H}"><stop offset="0" stop-color="{A}" stop-opacity="0"/><stop offset="0.18" stop-color="{A}" stop-opacity="0.85"/><stop offset="1" stop-color="{A}" stop-opacity="0.95"/></linearGradient><linearGradient id="jb" gradientUnits="userSpaceOnUse" x1="{VX-W2}" y1="0" x2="{VX+W2}" y2="0"><stop offset="0" stop-color="{B}" stop-opacity="0.35"/><stop offset="0.12" stop-color="{RG}"/><stop offset="0.88" stop-color="{RG}"/><stop offset="1" stop-color="{B}" stop-opacity="0.35"/></linearGradient><radialGradient id="jl" gradientUnits="userSpaceOnUse" cx="{VX}" cy="{JY}" r="{W2*1.1:.0f}"><stop offset="0" stop-color="{A2}" stop-opacity=".26"/><stop offset=".5" stop-color="{B2}" stop-opacity=".09"/><stop offset="1" stop-color="{B2}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{A}" stop-opacity=".38"/><stop offset="1" stop-color="{A}" stop-opacity="0"/></linearGradient>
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
EQ=".e{transform-box:fill-box;transform-origin:50% 100%;animation:e 1.2s ease-in-out infinite alternate}@keyframes e{from{transform:scaleY(.25)}to{transform:scaleY(1)}}"
# light shapes that drift slowly behind the text: (kind, x, y, size, color, opacity)
def deco(W,H,g):
    o=""
    for i,(k,x,y,s,f,a) in enumerate(g):
        st=f'fill="none" stroke="{f}" stroke-width="{1.6/s:.2f}"' if k in ("to","ring") else f'fill="{f}"'
        d={"t":f'<path d="M0-10L9 6L-9 6Z" stroke-linejoin="round" {st}/>',"to":f'<path d="M0-10L9 6L-9 6Z" stroke-linejoin="round" {st}/>',"ring":f'<circle r="8" {st}/>',"dot":f'<circle r="4" {st}/>',"star":f'<path d="M0-10L2.2-2.2L10 0L2.2 2.2L0 10L-2.2 2.2L-10 0L-2.2-2.2Z" {st}/>'}[k]
        o+=f'<g transform="translate({x} {y}) scale({s}) rotate({(i*47)%90-30})" opacity="{a}"><g class="dc" style="animation-delay:-{i*2.3:.1f}s">{d}</g></g>'
    return f'<clipPath id="dc"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14"/></clipPath><g clip-path="url(#dc)">{o}</g>'
DC=".dc{animation:dc 9s ease-in-out infinite alternate}@keyframes dc{from{transform:translate(0,4px) rotate(-8deg)}to{transform:translate(0,-4px) rotate(14deg)}}"
# set list: one file per row so each row can be a link
S=[("Macro Event Lab","Who predicted the economy best, before the numbers were revised?","Python, DuckDB, React","macro-event-lab"),("Shrinkflation Detective","Finds packages that shrink while the price stays the same.","Python, Kafka, Spark","shrinkflation-detective"),("Ad Auction Interference Sim","Shows when an ad A/B test leads to the wrong launch.","Python, DuckDB, React","ad-auction-interference-sim"),("ChatRAG","Answers questions from company documents, with sources.","FastAPI, React, pgvector","chatRAG"),("HiddenCare","Tests who a diabetes screening model leaves out.","Python","HiddenCare"),("Shadow Rent Index","Shows how long official rent inflation trails market rents.","Python, TypeScript, React","shadow-rent-index")]
SW={'Python, DuckDB, React': 332.8, 'Python, Kafka, Spark': 298.5, 'FastAPI, React, pgvector': 354.6, 'Python': 103.0, 'Python, TypeScript, React': 369.3}  # widths at 32 px
rows=[]
D1=[[("t",596,64,2.4,B,.16),("ring",636,18,.7,P,.35)],[("to",604,20,1.1,A,.4),("dot",640,50,.8,K,.45)],[("ring",600,58,2,C,.4),("star",644,22,.7,P,.5)],[("t",612,6,2.2,C,.22),("to",586,48,.8,K,.4)],[("star",602,24,.8,A,.5),("t",642,62,1.9,B,.16)],[("dot",596,24,.8,K,.45),("ring",612,60,1.7,C,.35)]]
D2=[[("t",374,104,3,B,.16),("ring",366,26,.8,P,.35)],[("to",368,30,1.2,A,.4),("dot",378,96,.9,K,.45)],[("ring",382,100,2.4,C,.4),("star",364,28,.8,P,.5)],[("t",382,12,2.8,C,.22),("to",366,94,.9,K,.4)],[("star",368,30,.9,A,.5),("t",378,106,2.6,B,.16)],[("dot",366,30,.9,K,.45),("ring",382,100,2.2,C,.35)]]
for i,(n,d,s,r) in enumerate(S):
    eq=lambda x,y:"".join(f'<rect x="{x+q*8}" y="{y}" width="5" height="28" rx="2.5" fill="{[C,B,A,P][q]}" opacity=".16"/>' for q in range(4))+"".join(f'<rect class="e" style="animation-delay:-{random.uniform(0,1.4):.2f}s;animation-duration:{random.uniform(.9,1.5):.2f}s" x="{x+q*8}" y="{y}" width="5" height="28" rx="2.5" fill="{[C,B,A,P][q]}"/>' for q in range(4))
    save(f"rhythm-2-track{i+1}.svg",wrap(68,EQ+DC,f'<rect x=".5" y=".5" width="845" height="67" rx="12" fill="#0b1a24" stroke="#21394a"/>'+deco(846,68,D1[i])+eq(30,20)+T(84,30,n,18,INK,650)+T(84,52,d,14,SUB)+(lambda w:f'<rect x="{828-w:.1f}" y="20" width="{w:.1f}" height="28" rx="8" fill="#10293a" stroke="{B}" stroke-opacity=".45"/>'+T(round(828-w/2,1),39,s,13,A,500,'text-anchor="middle"'))(SW[s]*13/32+26),f"{n}. {d}"))
    L=textwrap.wrap(d,40); h=66+20*len(L)+14
    save(f"rhythm-2-track{i+1}-phone.svg",wrap(h,EQ+DC,f'<rect x=".5" y=".5" width="399" height="{h-1}" rx="14" fill="#0b1a24" stroke="#21394a"/>'+deco(400,h,D2[i])+eq(20,20)+T(66,34,n,20,INK,650)+"".join(T(66,58+20*q,z,15.5,"#b4c7d2") for q,z in enumerate(L))+T(66,62+20*len(L),s,14,A,500),f"{n}. {d}",400)); rows.append((i+1,r,n,d))
# skills: each group is a lane, each tool is a note on it
SK=[("Analyze",A,["Python","SQL","R","Pandas","Polars","DuckDB"]),("Model",P,["scikit-learn","LightGBM","Statsmodels","A/B testing"]),("Build",B,["FastAPI","React","TypeScript","PostgreSQL","Docker"]),("Show",K,["Power BI","Tableau","Plotly","Streamlit"])]
# text widths at 32 px
WID={'Python': 104.0, 'SQL': 57.0, 'R': 20.0, 'Pandas': 104.984375, 'Polars': 88.984375, 'DuckDB': 116.0, 'scikit-learn': 159.96875, 'LightGBM': 145.0, 'Statsmodels': 176.984375, 'A/B testing': 163.0, 'FastAPI': 107.984375, 'React': 80.984375, 'TypeScript': 152.96875, 'PostgreSQL': 168.984375, 'Docker': 102.984375, 'Power BI': 127.984375, 'Tableau': 114.953125, 'Plotly': 82.0, 'Streamlit': 130.984375, 'Portfolio': 127.0, 'LinkedIn': 123.984375}
tw=lambda s,z:WID[s]*z/32
def skills(phone):
    W,z,b,y=(400,15.5,"",18) if phone else (846,15,"",22); dl=0
    for n,f,ts in SK:
        x0=20 if phone else 150; x=x0
        if phone: b+=T(20,y+16,n,17,f,650); y+=30
        else: b+=T(30,y+21,n,17,f,650)
        for t in ts:
            w=tw(t,z)+30
            if x+w>W-18: x=x0; y+=42
            b+=f'<g class="s" style="animation-delay:{dl:.2f}s"><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="32" rx="9" fill="#10293a" stroke="#2a4c60"/><rect x="{x+8:.1f}" y="{y+27}" width="{w-16:.1f}" height="3" rx="1.5" fill="{f}"/>'+T(round(x+w/2,1),y+20.5,t,z,INK,600,'text-anchor="middle"')+"</g>"; x+=w+9; dl+=.05
        y+=50 if phone else 48
    h=y+(0 if phone else 6)
    b=f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="16" fill="#0a1a25" stroke="#21394a"/>'+deco(W,h,[("t",384,36,3.6,C,.2),("to",340,22,1,A,.4),("ring",376,250,1.6,B,.35),("star",352,h-34,.9,K,.5),("dot",384,150,.7,P,.4)] if phone else [("t",806,30,4,C,.2),("to",752,40,1.1,A,.4),("ring",800,h-40,1.9,B,.35),("star",744,h-52,.9,K,.5),("dot",770,92,.8,P,.4)])+b
    return wrap(h,DC+".s{animation:s .5s cubic-bezier(.2,.8,.2,1) backwards}@keyframes s{from{transform:translateY(-14px)}}",b,"Skills. "+" ".join(f"{n}: {', '.join(t)}." for n,_,t in SK),W)
for ph in (0,1): save("rhythm-4-skills"+"-phone"*ph+".svg",skills(ph))
flowers=lambda G:"".join(f'<g transform="translate({x} {y}) scale({s})"><g class="fl" style="animation-delay:-{i*.7:.1f}s">'+"".join(f'<path d="M0 0C-5-3-5.5-10 0-11.5C5.5-10 5-3 0 0Z" transform="rotate({72*q})" fill="{f}"/>' for q in range(5))+'<circle r="2.3" fill="#fff"/></g></g>' for i,(x,y,s,f) in enumerate(G))
FC=DC+".fl{animation:fl 6s ease-in-out infinite alternate}@keyframes fl{from{transform:rotate(-14deg)}to{transform:rotate(22deg)}}"
RA=f"All Perfect on rhythm games. {N['total']:,} contributions, {N['active']} active days, {N['streak']} day streak, {N['top']} on the best day."
# result screen
# numbers count up every 9 s, a README cannot tell when someone scrolls to the card
CY,ST,DT=9,26,.05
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
st=[(N['total'],"contributions"),(N["active"],"active days"),(N["streak"],"max combo, days"),(N["top"],"best day")]
b=f'<rect x=".5" y=".5" width="845" height="231" rx="16" fill="#0a1a25" stroke="#21394a"/>'
b+=deco(846,232,[("t",736,216,3.4,C,.2),("to",690,40,1.1,A,.4),("star",770,150,.9,K,.5),("ring",812,196,1.7,B,.35)])
b+=flowers([(800,36,2.4,B2),(764,24,1.4,A2),(822,78,1.5,C),(782,70,1,P)])
b+=title(30,62,40)[0]+T(30,92,"on rhythm games. My Python scripts still need a second try.",16,INK)
b+="".join(box(30+i*162,116,150,v,l,i) for i,(v,l) in enumerate(st))+T(30,212,"Off stage: violin, piano, composing, game dev, esports.",14,SUB)
save("rhythm-3-result.svg",wrap(232,FC+title(30,62,40)[1],b,RA))
b='<rect x=".5" y=".5" width="399" height="339" rx="16" fill="#0a1a25" stroke="#21394a"/>'+deco(400,340,[("t",384,318,3.2,C,.2),("star",338,96,.8,K,.5),("to",330,312,.8,A,.4)])+flowers([(364,30,2,B2),(334,20,1.2,A2),(380,64,1.3,C)])+title(20,58,36)[0]+T(20,88,"on rhythm games. My Python scripts",16,INK)+T(20,110,"still need a second try.",16,INK)
b+="".join(box(20+(i%2)*184,130+(i//2)*76,176,v,l,i,15) for i,(v,l) in enumerate(st))+T(20,302,"Off stage: violin, piano, composing,",15,"#b4c7d2")+T(20,322,"game dev, esports.",15,"#b4c7d2")
save("rhythm-3-result-phone.svg",wrap(340,FC+title(20,58,36)[1],b,RA,400))

# intro: a story dialogue box, name plate on top and text that wipes in
HI="Hi, I'm An. I'm a sophomore at UW-Madison studying Data Science and Economics. I like checking whether a number means what people think it means: an inflation report, a price on a shelf, the result of an A/B test."
def intro(phone):
    W,z,lh,x=(400,17,27,24) if phone else (846,18,30,34); top=22
    L=("Hi, I'm An. I'm a sophomore at|UW-Madison studying Data Science|and Economics.|I like checking whether a number means|what people think it means: an inflation|report, a price on a shelf, the result|of an A/B test." if phone else "Hi, I'm An. I'm a sophomore at UW-Madison studying Data Science and Economics.|I like checking whether a number means what people think it means:|an inflation report, a price on a shelf, the result of an A/B test.").split("|")
    assert " ".join(L)==HI; h=top+44+lh*len(L)+(30 if phone else 14)
    b=f'<defs><linearGradient id="g"><stop offset="0" stop-color="#0f2b3b"/><stop offset="1" stop-color="#0a1a25"/></linearGradient><linearGradient id="n"><stop offset="0" stop-color="{A2}"/><stop offset="1" stop-color="{B2}"/></linearGradient></defs>'
    b+=f'<rect x="1" y="{top}" width="{W-2}" height="{h-top-1}" rx="18" fill="url(#g)" stroke="#2f5a70" stroke-width="1.5"/><rect x="{x-6}" y="3" width="86" height="38" rx="12" fill="url(#n)"/>'
    b+=T(x+16,29,"An",20,"#06202c",750)+"".join(f'<rect class="v" style="animation-delay:-{q*.23:.2f}s" x="{x+48+q*7}" y="13" width="4" height="18" rx="2" fill="#06202c"/>' for q in range(3))
    b+=f'<g transform="translate(0 {top})">'+deco(W,h-top,[("t",380,150,3.6,B,.16),("to",366,30,1,A,.4),("star",330,h-top-26,.8,K,.5),("ring",386,84,1.1,P,.3)] if phone else [("t",800,34,4.4,B,.16),("to",724,26,1.1,A,.4),("star",770,88,.9,K,.55),("ring",700,112,1.8,C,.4),("dot",746,60,.7,P,.4)])+"</g>"
    gap=lambda q:10*(phone and q>=L.index("I like checking whether a number means")) if phone else 0
    for q,s in enumerate(L): b+=T(x,top+50+q*lh+gap(q),s,z,INK,500,f'class="w" style="animation-delay:{.2+q*.35:.2f}s"')
    b+=f'<path class="a" d="M{W-42} {h-26}h16l-8 10Z" fill="{A}"/>'
    c=".w{animation:w .55s linear backwards}@keyframes w{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}.a{animation:a .8s ease-in-out infinite alternate}@keyframes a{to{transform:translateY(5px)}}.v{transform-box:fill-box;transform-origin:50% 50%;animation:v .6s ease-in-out infinite alternate}@keyframes v{from{transform:scaleY(.35)}}"
    return wrap(h,c+DC,b,HI,W)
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
ALT="An Nguyen, Data Science and Economics at UW-Madison. A rhythm game stage with five lanes: Python, SQL, Data Science, Economics and machine learning."
readme=f"""{pic("rhythm-1-stage",ALT)}

{pic("rhythm-5-intro",HI)}

<a href="https://aansensei.dev">{btn("link-portfolio","Portfolio")}</a> <a href="https://www.linkedin.com/in/cao-thien-an-nguyen">{btn("link-linkedin","LinkedIn")}</a>

### Set list

"""+"\n".join(f'<a href="https://github.com/aansensei/{r}">{pic(f"rhythm-2-track{i}",f"{n}. {d}")}</a>' for i,r,n,d in rows)+f"""

### Skills

{pic("rhythm-4-skills","Skills. "+" ".join(f"{n}: {', '.join(t)}." for n,_,t in SK))}

### Result

{pic("rhythm-3-result",RA+" My Python scripts still need a second try. Off stage: violin, piano, composing, game dev, esports.")}

<sub>Character art: <a href="https://bsky.app/profile/acacia84847.bsky.social/post/3mog52wa76c2a">Kanade</a> by <a href="https://x.com/acacia84847">acacia (@acacia84847)</a>, cropped and animated for this page. Yoisaki Kanade is from Project Sekai. I do not own the art or the character.</sub>
"""
(ROOT/"README.md").write_text(readme,encoding="utf-8",newline="\n")
