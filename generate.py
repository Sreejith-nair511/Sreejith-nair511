"""Draws ground-station.svg from your live GitHub data. Standard library only."""
import json, os, random, sys, datetime as dt
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

USER = "Sreejith-nair511"
NAME = "SREEJITH S"
TAGLINE = "Turning ideas into reality, one line of code at a time."
LAT, LON = 12.97, 77.59  # Bengaluru

QUERY = """query($u:String!){user(login:$u){id
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
  nodes{name stargazerCount primaryLanguage{name}}}}}"""
COMMITS = """query($u:String!,$id:ID!){user(login:$u){repositories(first:6,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
 nodes{name defaultBranchRef{target{... on Commit{history(first:2,author:{id:$id}){nodes{messageHeadline committedDate}}}}}}}}}"""

def get(url, body=None, headers={}):
    req = Request(url, data=json.dumps(body).encode() if body else None, headers=headers)
    return json.load(urlopen(req, timeout=30))

def gql(q, v):
    r = get("https://api.github.com/graphql", {"query": q, "variables": v},
            {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    if "errors" in r: sys.exit(r["errors"])
    return r["data"]["user"]

def live():
    u = gql(QUERY, {"u": USER})
    cal = u["contributionsCollection"]["contributionCalendar"]
    repos = u["repositories"]["nodes"]
    langs = {}
    for r in repos:
        if r["primaryLanguage"]:
            n = r["primaryLanguage"]["name"]; langs[n] = langs.get(n, 0) + 1
    log = []
    for r in gql(COMMITS, {"u": USER, "id": u["id"]})["repositories"]["nodes"]:
        ref = r["defaultBranchRef"]
        if ref:
            for c in ref["target"]["history"]["nodes"]:
                log.append((c["committedDate"], f'{r["name"]}: {c["messageHeadline"]}'))
    try:
        code = get(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current=weather_code")["current"]["weather_code"]
    except Exception:
        code = 0
    return dict(days=[d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]],
                total=cal["totalContributions"], stars=sum(r["stargazerCount"] for r in repos),
                langs=sorted(langs, key=langs.get, reverse=True)[:5],
                log=[m for _, m in sorted(log, reverse=True)[:5]], code=code)

def sample():
    random.seed(7)
    return dict(days=[random.choice([0,0,0,1,3,6]) for _ in range(364)], total=499, stars=119,
                langs=["Python","C#","JavaScript","TypeScript","C++"],
                log=["sample: your latest commits show here"]*3, code=61)

def streaks(days):
    best = run = 0
    for c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    cur = 0
    past = days if days and days[-1] else days[:-1]  # today may not have started
    for c in reversed(past):
        if not c: break
        cur += 1
    return cur, best

def text(x, y, s, size=14, fill="#e8f0ff", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'

def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'

def draw(d):
    random.seed(511)
    days = d["days"][-364:]
    weeks = [sum(days[i:i+7]) for i in range(0, len(days), 7)]
    peak = max(weeks + [1])
    pts = [(i*860/(len(weeks)-1), 390 - 130*(w/peak)**.7) for i, w in enumerate(weeks)]
    ridge = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x1,y1),(x2,y2) in zip(pts, pts[1:]):
        m = (x1+x2)/2
        ridge += f" C{m:.1f} {y1:.1f} {m:.1f} {y2:.1f} {x2:.1f} {y2:.1f}"
    n = max(len(d["log"]), 1)
    css = ('text{font-family:Segoe UI,Inter,Helvetica,Arial,sans-serif}.m{font-family:ui-monospace,Menlo,Consolas,monospace}'
           '.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.1}}'
           f'.tx{{opacity:0;animation:tx {n*4}s infinite both}}@keyframes tx{{0%{{opacity:0}}3%,{90//n}%{{opacity:1}}{100//n}%,100%{{opacity:0}}}}'
           '@media(prefers-reduced-motion:reduce){*{animation:none!important}.t0{opacity:1}}')
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="1808" viewBox="0 0 860 1808">',
         f'<style>{css}</style><defs>'
         '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#05070f"/><stop offset=".8" stop-color="#1b1a3d"/></linearGradient>'
         '<linearGradient id="gnd" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#3a2b4f"/><stop offset="1" stop-color="#0b0a16"/></linearGradient>'
         '<clipPath id="c"><rect width="860" height="1808" rx="18"/></clipPath></defs><g clip-path="url(#c)">',
         rect(0,0,860,1808,"url(#sky)")]
    for _ in range(80):
        o.append(f'<circle class="tw" cx="{random.randrange(860)}" cy="{random.randrange(260)}" r="{random.choice((.6,.9,1.3))}" fill="#fff" style="animation-delay:-{random.random()*4:.1f}s"/>')
    bold = 'font-weight="700"'
    o.append(text(36,62,"Sreejith S",40,"#fff",bold) + text(38,88,"Backend and AI engineer. Previously at ISRO, Samsung PRISM and Budh AI.",14,"#a9b0d6"))
    # relay satellite and incoming commit transmissions
    o.append('<g transform="translate(790 62)">' + rect(-26,-6,17,12,"#6fc3ff") + rect(9,-6,17,12,"#6fc3ff") + rect(-7,-9,14,18,"#ffb86b",'rx="3"'))
    for i in range(3):
        o.append(f'<circle r="14" fill="none" stroke="#7cf7d4"><animate attributeName="r" values="12;48" dur="3s" begin="{i}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="3s" begin="{i}s" repeatCount="indefinite"/></circle>')
    o.append('</g>' + text(38,132,"Incoming transmission",12,"#7cf7d4"))
    for i, m in enumerate(d["log"]):
        o.append(f'<g class="tx t{i}" style="animation-delay:{i*4}s">' + text(38,153,m[:70] + ("..." if len(m) > 70 else ""),14,"#e8ebff",'class="m"') + '</g>')
    # terrain: one point per week
    o.append(f'<path d="{ridge} L860 500 L0 500Z" fill="url(#gnd)"/><path d="{ridge}" fill="none" stroke="#ff9e6d" stroke-width="2.5"/>')
    bx, by = pts[weeks.index(max(weeks))]
    tx = min(max(bx, 90), 770)
    o.append(f'<path d="M{bx:.0f} {by:.0f}v-34l22 7-22 8" stroke="#fff" stroke-width="2" fill="#ff6b8a"/>'
             + text(tx, by-42, f"Busiest week: {max(weeks)}", 12, "#ffd0bd", 'text-anchor="middle"'))
    # rover follows the ridge
    wheel = lambda x: (f'<g transform="translate({x} -6)"><circle r="6" fill="#141226" stroke="#dfe4ff" stroke-width="2"/><path d="M-5 0H5M0-5V5" stroke="#dfe4ff">'
                       '<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="1s" repeatCount="indefinite"/></path></g>')
    o.append('<g>' + rect(-19,-22,38,12,"#eef1ff",'rx="4"') + rect(-17,-31,22,6,"#6fc3ff") + rect(9,-38,3,17,"#eef1ff") + rect(5,-43,11,7,"#ffb86b",'rx="2"')
             + wheel(-15) + wheel(0) + wheel(15)
             + f'<animateMotion dur="40s" repeatCount="indefinite" rotate="auto" path="{ridge}"/></g>')
    cur, best = streaks(d["days"])
    o.append(rect(20,412,820,70,"#0b0d1f",'rx="14" opacity=".85"'))
    for i, (v, label) in enumerate(((d["total"],"contributions this year"),(d["stars"],"stars earned"),(cur,"day current streak"),(best,"day best streak"))):
        o.append(text(48+i*205,447,v,28,"#fff",bold) + text(48+i*205,468,label,12,"#a9b0d6"))
    o.append(text(430,400,"The ground is my last 52 weeks of commits",12,"#c9b8e8",'text-anchor="middle"'))
    o.append(rect(0,498,860,1310,"#0b0a16") + text(20,522,"Achievements",18,"#fff",bold)
             + text(840,522,"Open to internships from January 2027",13,"#7cf7d4",'text-anchor="end"'))
    wins = (("Runner-up","Kognivera 2026, 400+ teams"),("Winner","GSSS National Hackathon"),("Winner","CIT Digital Symposium"),
            ("Round 3","ISRO IRoC-U 2026"),("Top 15","IndiaAI GenAI Challenge, IISc"),("4th place","VyuTech Hackathon, CMRIT"),
            ("2 papers","Accepted at ICAIHC and ICIDTSM"),("52","hackathons"),("430+","LeetCode and CodeChef problems"))
    for i, (head, sub) in enumerate(wins):
        x, y = 20+(i%3)*276, 536+(i//3)*72
        o.append(rect(x,y,268,62,"#15132b",'rx="10" stroke="#3a2f63"') + rect(x,y+14,3,34,"#ff9e6d",f'class="tw" style="animation-delay:{i*.4:.1f}s"')
                 + text(x+16,y+28,head,19,"#ffd0bd",bold) + text(x+16,y+48,sub,12,"#a9b0d6"))
    head = lambda y, t: o.append(text(20,y,t,18,"#fff",bold) + rect(20,y+10,36,3,"#ff9e6d"))
    head(790,"Experience")
    line = "M34 828V1158"
    o.append(f'<path d="{line}" stroke="#3a2f63" stroke-width="2"/><circle r="5" fill="#7cf7d4"><animateMotion dur="7s" repeatCount="indefinite" path="{line}"/></circle>')
    jobs = (("Samsung PRISM","Research Trainee","2025 to 2026","Automated shader conversion across game engines"),
            ("GirlScript Summer of Code","Contributor and Ambassador","2026","Open source: AI agents and backend tooling"),
            ("Budh AI","Software Engineering Intern","Apr to Jul 2026","Fallback framework: 10 modules, 12 recovery scenarios"),
            ("Roberon Technologies","Software Architect","Mar to Aug 2026","REST APIs and hardware and software simulation"),
            ("ISRO","Web and API Systems Intern","Oct 2025 to Feb 2026","Air quality surveillance and citizen notifications"),
            ("YantraYug","Drone Systems Intern","2023 to 2024","Embedded control and avionics for UAVs"))
    for i, (org, role, when, what) in enumerate(jobs):
        y = 838 + i*60
        o.append(f'<circle cx="34" cy="{y-5}" r="7" fill="#0b0a16" stroke="#ff9e6d" stroke-width="2"/>' + text(58,y,org,15,"#fff",bold)
                 + text(840,y,when,12,"#a9b0d6",'text-anchor="end"') + text(58,y+19,role+". "+what,12,"#c9cdea"))
    head(1210,"Projects")
    projects = (("Supply-chain security","SBOM, CVE matching, firmware checks","FastAPI, Node.js, Redis"),
                ("Data-consent marketplace","Policy evaluation with audit records","Next.js, Supabase, Algorand"),
                ("UAV navigation stack","Sensor fusion and path planning","ROS2, C++, OpenCV"),
                ("Hybrid retrieval engine","Metadata filters and vector search","Python, embeddings"),
                ("Video tamper detection","Spotting spoofed video streams","OpenCV, YOLO, optical flow"),
                ("Fraud detection","Transaction anomaly pipeline","XGBoost, Random Forest"))
    for i, (name, what, tools) in enumerate(projects):
        x, y = 20+(i%2)*414, 1236+(i//2)*86
        o.append(rect(x,y,406,76,"#15132b",'rx="12" stroke="#3a2f63"') + text(x+16,y+26,name,15,"#ffd0bd",bold)
                 + text(x+16,y+46,what,12,"#e8ebff") + text(x+16,y+64,tools,11,"#7cf7d4")
                 + f'<circle class="tw" cx="{x+386}" cy="{y+20}" r="4" fill="#7cf7d4" style="animation-delay:{i*.5}s"/>')
    head(1532,"Research")
    for i, (title, venue) in enumerate((("Privacy-Preserving Federated Learning for Clinical Sepsis Prediction","Accepted at ICAIHC 2026, NIT Raipur"),
                                        ("Predictive Digital Twin for GNSS-Denied UAV Navigation","Accepted at ICIDTSM 2026, presented at IIT Madras"))):
        y = 1570 + i*42
        o.append(text(20,y,title,13,"#fff") + text(20,y+17,venue,12,"#a9b0d6"))
    head(1666,"Skills")
    for i, (group, items) in enumerate((("Languages","Python, C++, C, Java, SQL, JavaScript, TypeScript, Kotlin"),
                                        ("Backend and data","FastAPI, Flask, Node.js, Next.js, React, PostgreSQL, Redis"),
                                        ("Cloud and security","Docker, Kubernetes, AWS, Azure, Terraform, Jenkins"),
                                        ("AI and robotics","XGBoost, Transformers, LLMs, OpenCV, YOLO, ROS2, PX4"))):
        y = 1702 + i*25
        o.append(text(20,y,group,13,"#ffd0bd",bold) + text(180,y,items,13,"#e8ebff"))
    return "".join(o) + "</g></svg>"

if __name__ == "__main__":
    data = sample() if "--sample" in sys.argv else live()
    open("preview.svg" if "--sample" in sys.argv else "ground-station.svg", "w").write(draw(data))
