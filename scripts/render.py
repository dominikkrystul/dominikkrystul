"""Original editorial SVG profile artwork. Fonts are local, licensed WOFF subsets."""
import base64, datetime as dt, html, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = 840
P = {}
THEMES = {
    "dark": dict(bg="#101318", paper="#181D25", text="#E9EDF5", soft="#A3ADBC", muted="#A3ADBC", line="#2B3442", blue="#7598E8", pale="#405D91", tile="#414F65", side="#2B3545", other="#8795AB", levels=["#242A35","#2E426B","#405D91","#5E80CB","#92B0F6"]),
    "light": dict(bg="#F5F5F2", paper="#EBEDF1", text="#20242B", soft="#47505F", muted="#5B6473", line="#D2D6DF", blue="#3459A8", pale="#A5B6DA", tile="#C7D0E0", side="#9CAAC0", other="#7889A3", levels=["#E0E2E7","#C3CDE6","#92A8DB","#597DC6","#3459A8"]),
}
FONT_FILES = {
    "serif": ("Instrument Serif","normal",400,"serif-400.woff"),
    "italic": ("Instrument Serif","italic",400,"serif-italic.woff"),
    "sans": ("Geist","normal",400,"geist-400.woff"),
    "semibold": ("Geist","normal",600,"geist-600.woff"),
    "mono": ("Geist Mono","normal",400,"geistmono-400.woff"),
}
def esc(s): return html.escape(str(s),quote=True)
def font_face(keys):
    rules=[]
    for key in keys:
        fam,style,weight,file=FONT_FILES[key]
        payload=base64.b64encode((ROOT/"fonts"/file).read_bytes()).decode()
        rules.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};src:url(data:font/woff;base64,{payload}) format('woff')}}")
    return "".join(rules)

def text(x,y,value,size=18,color="text",face="sans",weight=400,anchor="start",extra=""):
    family={"sans":"Geist, Arial, sans-serif","serif":"Instrument Serif, Georgia, serif","mono":"Geist Mono, monospace"}[face]
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{P.get(color,color)}" {extra}>{esc(value)}</text>'
def rect(x,y,w,h,fill="paper",r=4,stroke=None,extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{P.get(fill,fill)}"'+(f' stroke="{P.get(stroke,stroke)}"' if stroke else "")+f' {extra}/>'
def path(d,color="line",sw=1,extra=""):
    return f'<path d="{d}" fill="none" stroke="{P.get(color,color)}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def polygon(pts,fill,extra=""):
    return f'<polygon points="{pts}" fill="{P.get(fill,fill)}" {extra}/>'
def dot(x,y,r,fill="blue",extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P.get(fill,fill)}" {extra}/>'
def arrow(x,y):
    return path(f"M{x} {y+10}l10 -10m-9 0h9v9","blue",1.3)
def heading(x,y,s,size=41):
    return text(x,y,s,size,face="serif")
def title_name(x,y,size):
    return f'<text x="{x}" y="{y}" font-family="Instrument Serif, Georgia, serif" font-size="{size}" fill="{P["text"]}">Dominik <tspan font-style="italic">Krystul</tspan></text>'

def base(title,h,body,desc,which=("serif","sans","semibold","mono"),surface=None):
    # The profile is an editorial page, not a row of bordered dashboard cards.
    # Only the hero owns a full background. Other sections integrate with GitHub.
    background = f'<rect width="{W}" height="{h}" fill="{P["bg"]}"/>' if surface=="hero" else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-labelledby="title description">
<title id="title">{esc(title)}</title><desc id="description">{esc(desc)}</desc>
<style>{font_face(which)}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.motionPacket{{display:none}}}}
</style>
{background}{body}</svg>'''
def neural_engine(x,y,scale=1):
    """Conceptual 3D neural lattice; two synchronized activation waves per revolution."""
    cx,cy=190,128
    radius=87;count=44;frames=24;duration=16
    vertices=[]
    for n in range(count):
        v=1-2*(n+.5)/count
        r=math.sqrt(max(0,1-v*v));az=n*math.pi*(3-math.sqrt(5))
        vertices.append((r*math.cos(az),v,r*math.sin(az)))
    edges=set()
    for i,p in enumerate(vertices):
        near=sorted((sum((p[k]-q[k])**2 for k in range(3)),j) for j,q in enumerate(vertices) if i!=j)[:4]
        for _,j in near:edges.add(tuple(sorted((i,j))))
    def project(p,angle):
        u,v,w=p
        X=u*math.cos(angle)+w*math.sin(angle);Z=-u*math.sin(angle)+w*math.cos(angle)
        tilt=.34;Y=v*math.cos(tilt)-Z*math.sin(tilt);Z=v*math.sin(tilt)+Z*math.cos(tilt)
        zoom=1/(1-.26*Z)
        return cx+radius*X*zoom,cy+radius*Y*zoom,Z
    samples=[[project(p,2*math.pi*k/frames) for p in vertices] for k in range(frames+1)]
    def activation(k,x):
        phase=.24+.39*max(0,min(1,(x-(cx-radius))/(2*radius)))
        q=((k/frames*2-phase+.5)%1)-.5
        return math.exp(-(q/.105)**2)
    css=[];edges_svg=[];nodes_svg=[]
    for idx,(i,j) in enumerate(sorted(edges)):
        rules=[];old=None
        for k,frame in enumerate(samples):
            x1,y1,z1=frame[i];x2,y2,z2=frame[j]
            ang=math.degrees(math.atan2(y2-y1,x2-x1))
            if old is not None:
                while ang-old>180:ang-=360
                while ang-old<-180:ang+=360
            old=ang
            length=math.hypot(x2-x1,y2-y1)/100
            active=activation(k,(x1+x2)/2)
            depth=((z1+z2)/2+1)/2
            alpha=.07+.46*depth**1.65+.43*active
            color=P["blue"] if active>.36 else P["other"]
            if k==0:first=(x1,y1,ang,length,alpha,color)
            rules.append(f"{k*100/frames:g}%{{transform:translate({x1:.2f}px,{y1:.2f}px) rotate({ang:.2f}deg) scaleX({length:.4f});opacity:{alpha:.3f};stroke:{color}}}")
        css.append(f'@keyframes edge{idx}{{{"".join(rules)}}}')
        x1,y1,ang,length,alpha,color=first
        edges_svg.append(f'<path d="M0 0H100" fill="none" stroke="{color}" stroke-width="1.15" vector-effect="non-scaling-stroke" transform="translate({x1:.2f} {y1:.2f}) rotate({ang:.2f}) scale({length:.4f} 1)" opacity="{alpha:.3f}" style="animation:edge{idx} {duration}s linear infinite"/>')
    for idx in range(count):
        rules=[]
        for k,frame in enumerate(samples):
            nx,ny,z=frame[idx]
            active=activation(k,nx);depth=(z+1)/2
            alpha=.23+.62*depth**1.25+.15*active
            s=.59+.84*depth+.16*active
            color=P["blue"] if active>.35 or idx%6==0 else P["muted"]
            if k==0:first=(nx,ny,s,alpha,color)
            rules.append(f"{k*100/frames:g}%{{transform:translate({nx:.2f}px,{ny:.2f}px) scale({s:.3f});opacity:{alpha:.3f};fill:{color}}}")
        css.append(f'@keyframes node{idx}{{{"".join(rules)}}}')
        nx,ny,s,alpha,color=first
        nodes_svg.append(f'<circle r="{2.7 if idx%6==0 else 2.15}" fill="{color}" stroke="{P["bg"]}" stroke-width=".45" transform="translate({nx:.2f} {ny:.2f}) scale({s:.3f})" opacity="{alpha:.3f}" style="animation:node{idx} {duration}s linear infinite"/>')
    a=[f'<g transform="translate({x} {y}) scale({scale})">']
    # Fine section contour; the computation, rather than a glow, provides the visual focus.
    a.append(f'<circle cx="{cx}" cy="{cy}" r="91" fill="none" stroke="{P["line"]}" stroke-width=".65" opacity=".65"/>')
    def route(d,name,start,end):
        css.append(f'@keyframes enginePacket{name}{{0%,{start:g}%{{stroke-dashoffset:100;opacity:0}}{start+2:g}%{{opacity:1}}{end:g}%{{stroke-dashoffset:0;opacity:1}}{end+2:g}%,100%{{stroke-dashoffset:0;opacity:0}}}}')
        return path(d,"pale",1.05,'opacity=".70"')+path(d,"blue",2.4,f'pathLength="100" stroke-dasharray="11 89" opacity="0" style="animation:enginePacket{name} 8s linear infinite"')
    for i,gy in enumerate((79,128,177)):
        a += [rect(2,gy-10,39,20,"paper",2,"line"),path(f"M10 {gy-3}h21m-21 6h{12+i*3}","muted",1.2)]
        d=f"M41 {gy}H58Q73 {gy} 83 {(gy+cy)/2:.2f}L{cx-81} {cy+(gy-cy)*.38:.2f}"
        a.append(route(d,f"In{i}",i*3,20+i*3))
        d=f"M{cx+81} {cy+(gy-cy)*.38:.2f}L297 {(gy+cy)/2:.2f}Q307 {gy} 320 {gy}H347"
        a.append(route(d,f"Out{i}",65+i*3,84+i*3))
        # Unboxed action marks, advanced by the outgoing signal.
        css.append(f'@keyframes action{i}{{0%,{64+i*3:g}%,100%{{opacity:.45}}{85+i*3:g}%,{91+i*3:g}%{{opacity:1}}}}')
        a.append(f'<g style="animation:action{i} 8s ease-in-out infinite">')
        if i==0:a.append(path(f"M351 {gy}l6 6 11 -12","blue",2.2))
        elif i==1:a += [rect(352,gy-8,14,16,"bg",1,"muted"),path(f"M355 {gy-3}h8m-8 5h6","blue",1.5)]
        else:a.append(path(f"M350 {gy}h20m-7 -6 7 6-7 6","blue",1.9))
        a.append("</g>")
    a.extend(edges_svg);a.extend(nodes_svg)
    a += ["</g>","<style>","".join(css),"@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"]
    return "".join(a)

def hero(mobile):
    if mobile:
        h=215
        a=[title_name(23,78,64),text(25,112,"Software Engineering student at HvA.",17,"soft"),
           text(25,139,"On exchange at HSLU in Switzerland.",17,"soft"),
           text(25,173,"Incoming AI & Automation Intern",17,"blue"),
           text(25,197,"at Shades by Eric Kuster.",17,"blue")]
    else:
        h=371
        a=[title_name(34,103,91),text(38,155,"Software Engineering student at HvA.",21,"soft"),
           text(38,184,"On exchange at HSLU in Switzerland.",21,"soft"),
           text(38,247,"Incoming AI & Automation Intern",20,"blue"),
           text(38,273,"at Shades by Eric Kuster.",20,"blue"),
           neural_engine(424,126,1.07)]
    return base("Dominik Krystul",h,"".join(a),"Software Engineering student at HvA. On exchange at HSLU in Switzerland. Incoming AI & Automation Intern at Shades by Eric Kuster."+("" if mobile else " Conceptual AI and automation engine: input data reaches a rotating neural network and is routed into workflow actions."),("serif","italic","sans","semibold"),surface="hero")

def activity(data,mobile):
    """A stable data graphic. Never animate real contribution intensity."""
    days=data["days"]
    total=sum(r["count"] for r in days)
    first=dt.date.fromisoformat(days[0]["date"])
    sunday=first-dt.timedelta(days=(first.weekday()+1)%7)
    if mobile:
        h=215;sx=23;pitch=7.15;sy=109;rh=10.05;cellw=6.15;cellh=8.5
        a=[heading(23,44,f"{total:,} contributions",36),text(24,68,"GitHub activity, past year",15,"soft"),text(24,86,f"Through {data['through']}",11.5,"muted",face="mono")]
    else:
        h=190;sx=35;pitch=14.45;sy=91;rh=11.0;cellw=12.65;cellh=10.1
        a=[heading(34,46,f"{total:,} contributions",43),text(36,65,"GitHub activity, past year",15,"soft"),
           text(805,43,f"Through {data['through']}",13,"muted",face="mono",anchor="end")]
    last_month=None
    for entry in days:
        day=dt.date.fromisoformat(entry["date"])
        week,dow=divmod((day-sunday).days,7)
        x=sx+week*pitch;y=sy+dow*rh
        level=entry["level"];color=P["levels"][level]
        a.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cellw}" height="{cellh}" rx="1.35" fill="{color}" data-level="{level}"><title>{entry["date"]}: {entry["count"]} contributions</title></rect>')
        if day.day<=7 and dow==0 and day.month!=last_month and week<51:
            if not mobile or day.month in (1,4,7,10):
                a.append(text(x,sy-7,day.strftime("%b"),10 if mobile else 11,"muted",face="mono"))
            last_month=day.month
    a.append(text(sx,h-12,"Public contributions",11.5,"muted"))
    lx=292 if mobile else 690
    for i,c in enumerate(P["levels"]):
        a.append(rect(lx+14*i,h-22,11,10,c,1.5))
    a.append(text(lx-5,h-13,"Less",11,"muted",anchor="end"))
    a.append(text(lx+74,h-13,"More",11,"muted"))
    return base("GitHub contribution activity",h,"".join(a),f"{total} public contributions over 365 days through {data['through']}. Source: GitHub public calendar.")


def escrow_lifecycle(w,mobile):
    """Illustrated successful approval path. No funds move on approval itself."""
    cx=w/2;left=45 if mobile else 95;right=w-left
    h=184
    y=71;vw=147 if mobile else 234;vx=cx-vw/2
    css=[];a=[]
    a += [text(left,16,"Client",13.5,"text",weight=600,anchor="middle"),
          text(cx,16,"Smart contract",13.5,"text",weight=600,anchor="middle"),
          text(right,16,"Provider",13.5,"text",weight=600,anchor="middle")]
    # The transaction routes terminate at one contract boundary.
    rails=((left+23,vx),(vx+vw,right-23))
    for x1,x2 in rails:
        a += [path(f"M{x1} {y}H{x2}","other",1.3,'opacity=".65"'),path(f"M{x1} {y+5}H{x2}","line",.9)]
    # Isometric ledger: records, locked balance and independently withdrawable claim.
    depth=11
    a += [polygon(f"{vx},29 {vx+depth},21 {vx+vw+depth},21 {vx+vw},29","tile",f'stroke="{P["other"]}" stroke-width=".8"'),
          polygon(f"{vx+vw},29 {vx+vw+depth},21 {vx+vw+depth},108 {vx+vw},116","side",f'stroke="{P["other"]}" stroke-width=".8"'),
          rect(vx,29,vw,87,"bg",2,"other"),
          text(vx+10,41,"Escrow ledger",11.4,"muted"),
          path(f"M{vx+8} 46H{vx+vw-8}M{vx+8} 63H{vx+vw-8}M{vx+8} 80H{vx+vw-8}M{vx+8} 97H{vx+vw-8}","line",.9)]
    rows=(("Terms",58),("Locked",75),("Deliverable",92),("Claimable",109))
    for label,gy in rows:
        a.append(text(vx+10,gy,label,12.5,"soft",weight=600))
    def eth(x,y,size=7,col="blue"):
        return polygon(f"{x},{y-size} {x+size*.58},{y} {x},{y+size*.33} {x-size*.58},{y}",col)+polygon(f"{x-size*.58},{y+size*.18} {x},{y+size*.50} {x+size*.58},{y+size*.18} {x},{y+size}",col)
    # The client signs terms; the provider supplies the deliverable digest.
    for x,kind in ((left,"client"),(right,"provider")):
        a += [rect(x-17,49,34,48,"tile",1.5,"other"),
              rect(x-20,44,34,48,"bg",1.5,"other"),
              path(f"M{x-13} 53h20m-20 8h15m-15 8h20","muted",1.15)]
        if kind=="client":a += [path(f"M{x-12} 82l5 -3 5 2 6 -4","blue",1.5)]
        else:a += [path(f"M{x-13} 81h20m-20 4h12","blue",1.1),dot(x+9,81,1.3,"blue")]
    # Terms are recorded at creation and marked accepted when the provider agrees.
    sx=vx+vw-19
    a += [path(f"M{sx-15} 53h10m-10 4h8","blue",1.2,'style="animation:escrowTerms 15.6s linear infinite"'),
          path(f"M{sx-2} 55l4 4 8 -8","blue",1.65,'style="animation:escrowAccept 15.6s linear infinite"'),
          f'<g style="animation:escrowLocked 15.6s linear infinite">{eth(sx,71,7)}</g>',
          path(f"M{sx-11} 86h19m-19 4h14","blue",1.25,'opacity="0" style="animation:escrowDeliver 15.6s linear infinite"'),
          f'<g opacity="0" style="animation:escrowClaim 15.6s linear infinite">{eth(sx,105,7)}</g>']
    css += [
        "@keyframes escrowTerms{0%,14%,100%{opacity:0}16%,99%{opacity:1}}",
        "@keyframes escrowAccept{0%,30%,100%{opacity:0}33%,99%{opacity:1}}",
        "@keyframes escrowLocked{0%,43%,100%{opacity:0}46%,78%{opacity:1}81%,99%{opacity:0}}",
        "@keyframes escrowDeliver{0%,61%,100%{opacity:0}65%,99%{opacity:1}}",
        "@keyframes escrowClaim{0%,78%,88%,100%{opacity:0}81%,85%{opacity:1}}"]
    stages=("Create","Accept","Fund","Submit","Approve","Withdraw")
    # Direction follows the ABI: client, provider, client, provider, client, provider withdrawal.
    for i,stage in enumerate(stages):
        sx,ex=(left+20,vx) if i in (0,2,4) else (right-20,vx+vw)
        if i==5:sx,ex=vx+vw,right-20
        start=i/6+.026;end=(i+1)/6-.026
        d=f"M{sx} {y}H{ex}"
        times=f"0;{start:.5f};{end:.5f};1"
        a.append(f'<g class="motionPacket" opacity="0" style="animation:escrowTx{i} 15.6s linear infinite">')
        if i in (2,5):a.append(eth(0,0,6))
        else:a.append(rect(-3.8,-2.8,7.6,5.6,"blue",1))
        a.append(f'<animateMotion path="{d}" dur="15.6s" repeatCount="indefinite" calcMode="linear" keyTimes="{times}" keyPoints="0;0;1;1"/></g>')
        css.append(f'@keyframes escrowTx{i}{{0%,{start*100:g}%{{opacity:0}}{start*100+2:g}%,{end*100:g}%{{opacity:1}}{end*100+2:g}%,100%{{opacity:0}}}}')
        inset=30 if mobile else 39
        x=inset+(w-2*inset)*i/5
        a += [dot(x,145,3.8,"other"),text(x,167,stage,11.8 if mobile else 14,"text",weight=600,anchor="middle")]
        css.append(f'@keyframes escrowStep{i}{{0%,{i*100/6:g}%{{opacity:0}}{i*100/6+1:g}%,{(i+1)*100/6-1:g}%{{opacity:1}}{(i+1)*100/6:g}%,100%{{opacity:0}}}}')
        a += [dot(x,145,5.5,"blue",f'opacity="{1 if i==2 else 0}" style="animation:escrowStep{i} 15.6s linear infinite"')]
    # Place the rail behind the step markers.
    a.insert(3,path(f"M{inset} 145H{w-inset}","other",1,'opacity=".55"'))
    a.append(text(w/2,130,"Illustrated approval path",11.3,"muted",anchor="middle"))
    a.append("<style>"+"".join(css)+"@media(prefers-reduced-motion:reduce){*{animation:none!important}.motionPacket{display:none}}</style>")
    return "".join(a)

def project(kind,mobile):
    assert kind=="accord"
    if mobile:
        h=357
        a=[heading(23,51,"Accord",44),text(24,78,"Business agreements with automated",16,"soft"),
           text(24,100,"escrow payments on Ethereum.",16,"soft"),text(24,123,"Solidity, React, Ethereum",12.5,"muted",face="mono"),
           arrow(383,21),f'<g transform="translate(22 141)">{escrow_lifecycle(376,True)}</g>',
           text(24,342,"Approval credits the provider. Withdrawal transfers funds.",12,"soft")]
    else:
        h=323
        a=[heading(34,54,"Accord",53),
           text(36,83,"Business agreements with automated escrow payments on Ethereum.",17.5,"soft"),
           text(782,47,"Solidity, React, Ethereum",13,"muted",face="mono",anchor="end"),arrow(797,35),
           f'<g transform="translate(34 106)">{escrow_lifecycle(772,False)}</g>',
           text(36,308,"Approval credits the provider. Withdrawal transfers funds.",13.5,"soft")]
    return base("Accord",h,"".join(a),"Accord: a decentralized platform for programmable business agreements and escrow payments. Illustrated approval path: client creates agreement, provider accepts matching terms, client funds the exact amount, provider submits deliverable hash, client approves and credits the provider's claim, provider withdraws. Not a live transaction.")

TECH_MARKS=json.loads((ROOT/"scripts/technology_marks.json").read_text())

def tech_mark(key,size):
    source=TECH_MARKS[key];dark=P["bg"]==THEMES["dark"]["bg"]
    colors=source["colors"][:]
    if dark:
        if key=="react":colors=["#65C9E0"]*len(colors)
        if key=="solidity":colors=["#C4CDD9"]*len(colors)
        if key=="vuedotjs":colors[0]="#7892AB"
        if key=="java":colors=["#6EA8DF" if c=="#0074BD" else "#ED716B" for c in colors]
        if key=="nodedotjs":colors=["#78BB65"]*len(colors)
    elif key=="nodedotjs":colors=["#45803B"]*len(colors)
    if key=="python" and dark:colors[0]="#649DCE"
    transforms=source.get("transforms",[""]*len(source["paths"]))
    body=""
    # The letter cutouts in the original JS and TS marks have their own contrasting ink.
    if key in ("javascript","typescript"):
        body=f'<rect x="1" y="1" width="22" height="22" rx="1" fill="{("#252525" if key=="javascript" else "#FFFFFF")}"/>'
    for d,c,t in zip(source["paths"],colors,transforms):
        body+=f'<path d="{esc(d)}" fill="{c}"'+(f' transform="{esc(t)}"' if t else '')+'/>'
    return f'<svg x="{-size/2:.2f}" y="{-size/2:.2f}" width="{size}" height="{size}" viewBox="{source["viewBox"]}">{body}</svg>'

def technologies(mobile):
    """The marks drift along distinct orbital arcs while packets travel around the full rings.
    Labels remain tied to each mark, and projected depth changes scale without crossing lanes."""
    h=424 if mobile else 328
    cx,cy=(210,232) if mobile else (446,183)
    outer=(157,140) if mobile else (294,99)
    inner=(80,65) if mobile else (151,46)
    mid=((outer[0]+inner[0])/2,(outer[1]+inner[1])/2)
    a=[heading(23 if mobile else 34,50 if mobile else 57,"Technologies",42 if mobile else 48)]
    css=['@keyframes techOrbitFlow{to{stroke-dashoffset:-100}}',
         '.orbitFlow{stroke-dasharray:3 97;animation:techOrbitFlow 12s linear infinite}',
         '@keyframes techLinkFlow{0%{stroke-dashoffset:100;opacity:0}12%{opacity:.9}80%{opacity:.9}100%{stroke-dashoffset:0;opacity:0}}']
    def ellipse(rx,ry):
        return f"M{cx+rx:.2f} {cy}a{rx:.2f} {ry:.2f} 0 1 1 {-2*rx:.2f} 0a{rx:.2f} {ry:.2f} 0 1 1 {2*rx:.2f} 0"
    for i,(rx,ry) in enumerate((outer,mid,inner)):
        d=ellipse(rx,ry)
        a += [path(d,"line",.95 if i!=1 else .7, 'opacity=".85"' if i!=1 else 'stroke-dasharray="2 6" opacity=".7"')]
        a += [path(d,"blue",1.9 if i!=1 else 1.2,f'pathLength="100" class="orbitFlow" style="animation-duration:{11+i*5}s;animation-delay:-{i*4.4}s" opacity=".7"')]
        a.append(f'<circle r="{2.7 if i!=1 else 2.0}" fill="{P["blue"]}" class="motionPacket"><animateMotion path="{d}" dur="{19+i*7}s" begin="-{i*5.4+2:g}s" repeatCount="indefinite"/></circle>')
    outer_tech=[("javascript","JavaScript",0),("solidity","Solidity",60),("java","Java",120),("python","Python",180),("typescript","TypeScript",240),("git","Git",300)]
    inner_tech=[("nodedotjs","Node.js",90),("vuedotjs","Vue.js",210),("react","React",330)]
    nodes={}
    for ring,items in ((outer,outer_tech),(inner,inner_tech)):
        for key,label,angle in items:
            t=math.radians(angle)
            nodes[key]=(cx+ring[0]*math.cos(t),cy+ring[1]*math.sin(t))
    # The connections reflect technologies used together, not a dependency chart.
    pairs=[("javascript","nodedotjs"),("typescript","vuedotjs"),("typescript","react"),("solidity","react"),("java","vuedotjs")]
    for i,(s,e) in enumerate(pairs):
        x1,y1=nodes[s];x2,y2=nodes[e]
        mx=(x1+x2)/2;my=(y1+y2)/2
        d=f"M{x1:.2f} {y1:.2f}Q{mx+(cy-my)*.12:.2f} {my+(cx-mx)*.08:.2f} {x2:.2f} {y2:.2f}"
        a += [path(d,"pale",.9,'opacity=".55"'),path(d,"blue",1.7,f'pathLength="100" stroke-dasharray="8 92" style="animation:techLinkFlow {5.4+i*.7:.1f}s linear infinite;animation-delay:-{i*1.6:.1f}s" opacity=".55"')]
    for n,(ring,items) in enumerate(((outer,outer_tech),(inner,inner_tech))):
        for i,(key,label,angle) in enumerate(items):
            nominal=math.radians(angle)
            tangent=math.hypot(ring[0]*math.sin(nominal),ring[1]*math.cos(nominal))
            amplitude=min(math.radians(4.2 if mobile else 6.0),(12 if mobile else 15)/max(1,tangent))
            phase=i*.49+n*.83
            period=12+2*((i+n*2)%4)
            rules=[]
            for k in range(17):
                theta=nominal+amplitude*math.sin(2*math.pi*k/16+phase)
                x=cx+ring[0]*math.cos(theta);y=cy+ring[1]*math.sin(theta)
                depth=(math.sin(theta)+1)/2
                zoom=.94+.13*depth
                rules.append(f"{k*6.25:g}%{{transform:translate({x:.2f}px,{y:.2f}px) scale({zoom:.4f});opacity:{.90+.10*depth:.3f}}}")
                if not k: first=(x,y,zoom)
            css.append(f'@keyframes techNode{key}{{{"".join(rules)}}}')
            x,y,z=first
            radius=16 if mobile else 19
            size=26 if mobile else 30
            # Logo discs mask the orbit crossing, but text remains unboxed.
            a.append(f'<g data-technology="{key}" transform="translate({x:.2f} {y:.2f}) scale({z:.4f})" style="animation:techNode{key} {period}s linear infinite">')
            a.append(f'<circle r="{radius}" fill="{P["bg"]}"/>')
            a.append(tech_mark(key,size))
            a.append(text(0,radius+17,label,14 if mobile else 15,"text",weight=600,anchor="middle",extra=f'stroke="{P["bg"]}" stroke-width="4" paint-order="stroke fill" stroke-linejoin="round"'))
            a.append("</g>")
    a.append("<style>"+"".join(css)+"@media(prefers-reduced-motion:reduce){*{animation:none!important}.motionPacket{display:none}}</style>")
    return base("Technologies",h,"".join(a),"Technologies used in projects and coursework: Python, Java, TypeScript, JavaScript, Solidity, React, Vue.js, Node.js and Git. The orbital illustration uses recognizable brand marks in their characteristic colors.")

def ai_interest_art():
    """Conceptual token-to-context processing, with causal attention across a small token sequence."""
    a=[];css=[]
    # Five token rows, embedding bands, attention connections, processing and output.
    ys=[47,66,85,104,123]
    def anim(name,start,hold,end):
        css.append(f"@keyframes {name}{{0%,{start:g}%,100%{{opacity:.12}}{hold:g}%{{opacity:1}}{end:g}%{{opacity:.12}}}}")
        return f'style="animation:{name} 9s linear infinite"'
    # Input glyphs are abstract tokens, not text or model claims.
    for i,y in enumerate(ys):
        a += [rect(8,y-5,18,10,"paper",1.4,"other"),path(f"M12 {y}h{6+(i%3)*3}","muted",1.1),
              path(f"M26 {y}H39","line",.9),
              path(f"M26 {y}H39","blue",1.65,f'opacity=".35" {anim(f"tfInput{i}",i*2,9+i*2,17+i*2)}')]
        for j in range(3):
            a.append(rect(40+j*5.2,y-5,3.8,10,"pale" if (i+j)%3==0 else "tile",.55))
        a.append(rect(40,y-5,14.2,10,"blue",.65,extra=f'opacity=".12" {anim(f"tfEmb{i}",9+i,18+i,31+i)}'))
    # Attention: each output token can attend to itself and earlier tokens.
    # Fine curved links are drawn between the embedding and context columns.
    for i,y in enumerate(ys):
        for j in range(i+1):
            yy=ys[j];d=f"M56 {yy} C76 {yy},86 {y},111 {y}"
            a.append(path(d,"other",.8,'opacity=".28"'))
            if (i+j)%2==0 or i==j:
                start=22+i*3+j*.9
                a.append(path(d,"blue",1.5,f'opacity=".16" {anim(f"tfAttention{i}x{j}",start,start+5,start+12)}'))
    for i,y in enumerate(ys):
        a.append(dot(111,y,2.4,"blue",f'opacity=".5" {anim(f"tfContext{i}",34+i*2,45+i*2,59+i*2)}'))
        a.append(path(f"M114 {y}H128","line",.9))
    # Two narrow processing planes share the same token axis.
    for x in (132,158):
        a += [polygon(f"{x},36 {x+12},30 {x+12},134 {x},140","side",f'stroke="{P["other"]}" stroke-width=".75"'),
              rect(x-4,36,12,104,"paper",1.2,"other")]
        for i,y in enumerate(ys):
            a.append(rect(x-1,y-4,6,8,"tile",1))
            a.append(rect(x-1,y-4,6,8,"blue",1,extra=f'opacity=".18" {anim(f"tfLayer{x}x{i}",47+(x-132)*.31+i,57+(x-132)*.31+i,70+(x-132)*.31+i)}'))
    for i,y in enumerate(ys):
        for x1,x2 in ((140,154),(166,191)):
            d=f"M{x1} {y}H{x2}"
            a += [path(d,"line",.85),path(d,"blue",1.6,f'opacity="0" {anim(f"tfFlow{x1}x{i}",54+(x1-140)*.54+i,61+(x1-140)*.54+i,68+(x1-140)*.54+i)}')]
        # A compact output representation retains its token position.
        for j in range(3):
            a.append(rect(191+j*5.8,y-5,4.2,10,"tile" if j!=1 else "pale",.7))
            a.append(rect(191+j*5.8,y-5,4.2,10,"blue",.7,extra=f'opacity=".12" {anim(f"tfOutput{i}x{j}",76+i+j,84+i+j,94+i+j)}'))
    return "".join(a),"".join(css)

def iso_slab(x,y,rx,ry,depth,top="paper",edge="line"):
    pts=(f"{x-rx},{y} {x},{y+ry} {x},{y+ry+depth} {x-rx},{y+depth}",
         f"{x},{y+ry} {x+rx},{y} {x+rx},{y+depth} {x},{y+ry+depth}",
         f"{x},{y-ry} {x+rx},{y} {x},{y+ry} {x-rx},{y}")
    return "".join(polygon(p,c,f'stroke="{P[edge]}" stroke-width=".85" stroke-linejoin="round"') for p,c in zip(pts,("side","tile",top)))

def automation_interest_art():
    # Physical modules and etched traces on an isometric base.
    a=[polygon("15,92 120,34 222,91 117,153","paper",f'fill-opacity=".38" stroke="{P["line"]}" stroke-width=".9"'),
       path("M15 92L117 153 222 91","line",1.2)]
    traces=[("M37 99L69 81 99 97",0,.22),
            ("M99 97L135 76 164 92",.37,.59),
            ("M164 92L186 79",.61,.78),
            ("M164 92L188 107",.64,.84)]
    css=[]
    for i,(d,start,end) in enumerate(traces):
        a += [path(d,"pale",2.3),path(d,"bg",.65)]
        # A visible packet and a short illuminated track share one cycle.
        css.append(f'@keyframes autoTrack{i}{{0%,{start*100:g}%{{stroke-dashoffset:100;opacity:0}}{start*100+2:g}%{{opacity:1}}{end*100:g}%{{stroke-dashoffset:0;opacity:1}}{end*100+2:g}%,100%{{stroke-dashoffset:0;opacity:0}}}}')
        a.append(path(d,"blue",2.35,f'pathLength="100" stroke-dasharray="16 84" opacity="0" style="animation:autoTrack{i} 8s linear infinite"'))
        # SMIL is confined to packet motion; reduced motion uses static assets.
        times=[0,start,end,1] if start else [0,end,1]
        points=[0,0,1,1] if start else [0,1,1]
        a.append(f'<circle r="2.7" fill="{P["blue"]}" opacity="0" class="motionPacket" style="animation:autoDot{i} 8s linear infinite"><animateMotion path="{d}" dur="8s" repeatCount="indefinite" calcMode="linear" keyTimes="{";".join(f"{t:g}" for t in times)}" keyPoints="{";".join(map(str,points))}"/></circle>')
        css.append(f'@keyframes autoDot{i}{{0%,{start*100:g}%{{opacity:0}}{start*100+2:g}%,{end*100:g}%{{opacity:1}}{end*100+2:g}%,100%{{opacity:0}}}}')
    # Four small machines in a coherent isometric perspective.
    for x,y,rx,ry,kind in ((37,88,22,12,"in"),(104,77,32,18,"cpu"),(189,66,21,11,"out"),(189,108,21,11,"out2")):
        a.append(iso_slab(x,y,rx,ry,kind=="cpu" and 14 or 10,"bg","other"))
        if kind=="in":
            a += [polygon(f"{x-10},{y} {x},{y-5.5} {x+10},{y} {x},{y+5.5}","pale"),
                  path(f"M{x-5} {y-2}l8 4m-3 -7 8 4","blue",1.3)]
        elif kind=="cpu":
            a.append(iso_slab(x,y-4,17,9,6,"tile","other"))
            a.append(path(f"M{x-8} {y+10}l8 4 8 -4M{x-3} {y+9}l3 2 3 -2","muted",.9))
            for k in (-1,0,1):
                a += [path(f"M{x-16+k*6} {y-3+k*3}l-9 5M{x+16+k*6} {y-3-k*3}l9 5","blue",1.05)]
            a += [polygon(f"{x},{y-11} {x+10},{y-5} {x},{y+1} {x-10},{y-5}","blue",'opacity=".46" class="autoCPU"'),
                  path(f"M{x-4} {y-5}l3 2 6 -4","bg",1.1)]
        elif kind=="out":
            a += [path(f"M{x-9} {y}l7 4 12 -9","blue",2,'class="autoOut"')]
        else:
            a += [polygon(f"{x-9},{y} {x},{y-6} {x+9},{y} {x},{y+6}","pale"),
                  path(f"M{x-3} {y-2}l6 3","blue",1.2,'class="autoOut"')]
    css += ['@keyframes autoCPU{0%,19%,39%,100%{opacity:.3}24%,34%{opacity:1}}',
            '.autoCPU{animation:autoCPU 8s ease-in-out infinite}',
            '@keyframes autoOutput{0%,71%,100%{opacity:.45}78%,91%{opacity:1}}',
            '.autoOut{animation:autoOutput 8s ease-in-out infinite}',
            '@media(prefers-reduced-motion:reduce){.motionPacket{display:none}}']
    return "".join(a),"".join(css)

def engineering_interest_art():
    # The service, interface, and data planes share one projected vertical axis.
    a=[]
    cx=116;rx=77;ry=31
    for x in (cx-rx+10,cx,cx+rx-10):
        y1=53 if x!=cx else 32;y2=139 if x!=cx else 154
        a.append(path(f"M{x} {y1}V{y2}","pale",.85,'stroke-dasharray="2 5" opacity=".6"'))
    css=["@keyframes archTop{0%,100%{transform:translateY(7px)}38%,64%{transform:translateY(-13px)}}",
         "@keyframes archMiddle{0%,100%{transform:translateY(2px)}38%,64%{transform:translateY(-4px)}}",
         "@keyframes archBase{0%,100%{transform:translateY(-4px)}38%,64%{transform:translateY(8px)}}",
         "@keyframes archSignal{0%,30%,100%{stroke-dashoffset:100;opacity:0}39%{opacity:1}68%{stroke-dashoffset:0;opacity:1}77%{opacity:0}}"]
    for name,y,klass in (("data",127,"Base"),("service",89,"Middle"),("interface",51,"Top")):
        a.append(f'<g style="animation:arch{klass} 10s cubic-bezier(.45,.02,.55,.98) infinite">')
        a.append(iso_slab(cx,y,rx,ry,8,"paper","other"))
        if name=="data":
            # Multiple storage segments, drawn as low cylinders.
            for x in (84,116,148):
                a.append(f'<path d="M{x-10} {y-3}v8a10 4 0 0 0 20 0v-8" fill="{P["tile"]}" stroke="{P["other"]}" stroke-width=".8"/>')
                a.append(f'<ellipse cx="{x}" cy="{y-3}" rx="10" ry="4" fill="{P["paper"]}" stroke="{P["blue"]}" stroke-width=".8"/>')
        elif name=="service":
            for j,x in enumerate((83,116,149)):
                a.append(iso_slab(x,y-1,12,6,5,"tile","other"))
                a.append(path(f"M{x-4} {y-2}l4 -2 4 2","muted",.8))
                if j<2:a.append(path(f"M{x+12} {y-1}h9","blue",1.2))
            a.append(path(f"M{cx} {y-16}v7M{cx} {y+9}v8","blue",.9))
        else:
            # Browser-style interface outline mapped onto the top plane.
            a += [polygon(f"{cx},{y-22} {cx+53},{y} {cx},{y+22} {cx-53},{y}","paper",f'stroke="{P["pale"]}" stroke-width=".85"'),
                  path(f"M{cx-44} {y-4}L{cx+9} {y-25+5}","blue",1.05),
                  polygon(f"{cx-17},{y-12} {cx+7},{y-2} {cx-12},{y+6} {cx-36},{y-4}","tile"),
                  path(f"M{cx+3} {y-8}l23 10m-29 -6 21 9m-29 -5 16 7","muted",1.2)]
        a.append("</g>")
    for x in (cx-60,cx+60):
        d=f"M{x} 47V145"
        a += [path(d,"blue",1.55,'pathLength="100" stroke-dasharray="8 92" opacity="0" style="animation:archSignal 10s linear infinite"')]
    return "".join(a),"".join(css)

def interests(mobile):
    items=[
        ("Artificial Intelligence",("LLMs, AI agents and","machine learning."),ai_interest_art),
        ("Process Automation",("Business workflows and","system integration."),automation_interest_art),
        ("Software Engineering",("Application development","and system architecture."),engineering_interest_art)
    ]
    h=566 if mobile else 380
    a=[heading(23 if mobile else 34,49 if mobile else 51,"Areas of interest",42 if mobile else 48)]
    css=[]
    for i,(label,lines,art) in enumerate(items):
        body,rules=art();css.append(rules)
        if mobile:
            y=76+i*160
            a.append(f'<g transform="translate(17 {y+6}) scale(.79)">{body}</g>')
            x=216
            first,second=label.rsplit(" ",1)
            a += [text(x,y+47,first,19,"text",weight=600),text(x,y+70,second,19,"text",weight=600),
                  text(x,y+97,lines[0],14.5,"soft"),text(x,y+116,lines[1],14.5,"soft")]
            if i<2:a.append(path(f"M24 {y+150}H396","line",.75,'opacity=".8"'))
        elif i==0:
            # One dominant interest, with two smaller technical studies to its right.
            a.append(f'<g transform="translate(38 80) scale(1.43)">{body}</g>')
            a += [text(36,305,label,23,"text",weight=600),text(36,330,"LLMs, AI agents and machine learning.",16,"soft")]
        else:
            y=73+(i-1)*153
            a.append(f'<g transform="translate(423 {y+3}) scale(.78)">{body}</g>')
            first,second=label.rsplit(" ",1)
            a += [text(621,y+42,first,19,"text",weight=600),text(621,y+65,second,19,"text",weight=600),
                  text(621,y+90,lines[0],14.5,"soft"),text(621,y+109,lines[1],14.5,"soft")]
            if i==1:a.append(path(f"M433 {y+145}H806","line",.75))
    a.append("<style>"+"".join(css)+"@media(prefers-reduced-motion:reduce){*{animation:none!important}.motionPacket{display:none}}</style>")
    return base("Areas of interest",h,"".join(a),"Conceptual visualizations of technical interests: Artificial Intelligence (LLMs, AI agents and machine learning), with token embeddings, causal attention and contextual output representations; Process Automation (business workflows and system integration); Software Engineering (application development and system architecture). These are illustrations, not deployed systems.")

ORG_MARKS=json.loads((ROOT/"scripts/organization_marks.json").read_text())

def org_mark(key,x,y,w,h):
    theme="dark" if P["bg"]==THEMES["dark"]["bg"] else "light"
    mark=ORG_MARKS[key]
    if key=="hva":
        fill="#FFFFFF" if theme=="dark" else "#20242B"
        paths="".join(f'<path d="{esc(d)}" fill="{fill}"/>' for d in mark["paths"])
        return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{mark["viewBox"]}" aria-hidden="true">{paths}</svg>'
    v=mark[theme]
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{v["png"]}" aria-hidden="true"/>'

def journey(mobile):
    """Editorial chronology. An open marker distinguishes the upcoming internship."""
    if mobile:
        h=414
        a=[heading(23,49,"Education & experience",39)]
        a += [path("M29 91V190","line",1.25),path("M29 190V316","other",1.2,'stroke-dasharray="3 6"'),
              dot(29,91,4.2,"muted"),dot(29,190,4.5,"blue"),
              f'<circle cx="29" cy="316" r="5.2" fill="{P["bg"]}" stroke="{P["blue"]}" stroke-width="1.5"/>']
        a += [text(49,87,"Current degree",12,"muted",face="mono"),
              text(49,111,"Software Engineering",21,weight=600),
              text(49,134,"Amsterdam University of Applied",15,"soft"),
              text(49,155,"Sciences (HvA), Netherlands",15,"soft"),
              text(49,186,"Sep 2026 to Feb 2027",12,"muted",face="mono"),
              text(49,210,"Exchange semester",21,weight=600),
              text(49,233,"Lucerne University of Applied Sciences",15,"soft"),
              text(49,254,"and Arts (HSLU)",15,"soft"),
              text(49,275,"Rotkreuz, Switzerland",14,"soft"),
              text(49,312,"Starts Feb 2027",12,"blue",face="mono"),
              text(49,337,"AI & Automation Intern",21,weight=600),
              text(49,361,"Shades by Eric Kuster, Amsterdam",15,"soft"),
              text(49,382,"AI tools and business process automation",14,"soft")]
    else:
        h=327
        a=[heading(34,50,"Education & experience",48)]
        # Date and status sit on a separate editorial rail, not in cards.
        a += [path("M211 93V167","line",1.3),path("M211 167V263","other",1.1,'stroke-dasharray="3 6"'),
              dot(211,93,4.2,"muted"),dot(211,167,4.8,"blue"),
              f'<circle cx="211" cy="263" r="5.4" fill="{P["bg"]}" stroke="{P["blue"]}" stroke-width="1.55"/>',
              path("M231 145H805","line",.75),path("M231 241H805","line",.75)]
        a += [text(36,96,"Current degree",13,"muted",face="mono"),
              text(232,100,"Software Engineering",21,weight=600),
              text(232,124,"Amsterdam University of Applied Sciences (HvA), Netherlands",15.5,"soft"),
              text(36,169,"Sep 2026 to Feb 2027",12.5,"muted",face="mono"),
              text(232,175,"Exchange semester",21,weight=600),
              text(232,199,"Lucerne University of Applied Sciences and Arts (HSLU)",15.5,"soft"),
              text(232,220,"Rotkreuz, Switzerland",14,"muted"),
              text(36,265,"Starts Feb 2027",13,"blue",face="mono"),
              text(232,270,"AI & Automation Intern",21,weight=600),
              text(232,294,"Shades by Eric Kuster, Amsterdam",16,"soft"),
              text(232,315,"AI tools and business process automation",14.5,"soft")]
    if mobile:
        a += [org_mark("hva",274,71,116,24),org_mark("hslu",276,171,114,25),org_mark("shades",315,281,75,35)]
    else:
        a += [org_mark("hva",683,78,122,26),org_mark("hslu",683,153,122,27),org_mark("shades",725,248,80,40)]
    return base("Education & experience",h,"".join(a),"Software Engineering at Amsterdam University of Applied Sciences (HvA). Exchange at HSLU, September 2026 to February 2027. Incoming AI & Automation Intern at Shades by Eric Kuster in Amsterdam, starting February 2027. Areas of interest: AI tools and business process automation.")


def main():
    global P,W
    data=json.loads((ROOT/"data/activity.json").read_text())
    for theme,palette in THEMES.items():
        P=palette
        for mobile in (False,True):
            W=420 if mobile else 840
            cards={"hero":hero(mobile),"activity":activity(data,mobile),"accord":project("accord",mobile),"technologies":technologies(mobile),"interests":interests(mobile),"journey":journey(mobile)}
            if mobile:
                cards["engine"]=base("Conceptual AI and automation engine",227,neural_engine(23,0,1.0),"Input data reaches a rotating neural network and is routed into workflow actions.",("serif","sans","semibold"),surface="hero")
            for name,svg in cards.items():
                stem=f"{name}-{theme}"+("-mobile" if mobile else "")
                (ROOT/"assets"/f"{stem}.svg").write_text(svg)
                static=re.sub(r"animation(?:-[a-z-]+)?:[^;}\"]+;?", "", svg)
                static=re.sub(r"@keyframes [A-Za-z0-9]+\{(?:[^{}]*\{[^{}]*\})+\}", "", static)
                static=re.sub(r'<circle[^>]*class="motionPacket"[^>]*>.*?</circle>', "", static)
                static=re.sub(r'<g[^>]*class="motionPacket"[^>]*>.*?</g>', "", static)
                (ROOT/"assets"/f"{stem}-static.svg").write_text(static)
    (ROOT/"assets"/"engine-desktop-placeholder.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="840" height="1" viewBox="0 0 840 1" aria-hidden="true"/>')
    print("Rendered self-contained SVGs, including responsive hero continuation.")
if __name__=="__main__":main()
