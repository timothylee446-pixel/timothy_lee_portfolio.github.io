import html, re, hashlib, os

# Pages are built on the taste-skill kit in assets/ (system.css, motion, layout); site.css holds the page CSS.
# Deal (taste-skill 2.5.1): kind service · hero film (photograph, no play control: no film of the hero subject) ·
# nav-mega · footer-columns · close-type · rhythm dark-band · buttons tonal · mark stack ·
# palette flour-terracotta · type schibsted · moment picture-develops on the About portrait.

SITE = "Timothy Lee"
EMAIL = "lee.tim@northeastern.edu"
# Umami Cloud analytics (dashboard at cloud.umami.is). data-domains keeps local previews from being counted.
ANALYTICS = '<script defer src="https://cloud.umami.is/script.js" data-website-id="2ed9bc1a-4ee3-46d4-aca5-d03093c6ba17" data-domains="timothylee446-pixel.github.io"></script>'
LINKEDIN = "https://www.linkedin.com/in/timothy-lee-6a5a56290/"
MAIN_ACTION = "Email Timothy"
MAILTO = f"mailto:{EMAIL}"

# Projects still in progress show "Ongoing" beside their title on cards and in their page's facts.
ONGOING = {"cas"}
ONGOING_BADGE = ""   # kept for the content section below; status shows in the page facts instead

# (slug, title, summary, tags, thumbnail)
PROJECTS = [
 ("cas","CAS","Contamination-aware sampling robot that takes water samples, then cleans and verifies its own sampling tool.",["Robotics","Fluid systems","Patent pending"],"cas-cad.jpg"),
 ("vtol","VTOL","Quadcopter VTOL UAV with an FEA-validated wing structure.",["Aircraft","FEA","SolidWorks"],"vtol-hero.jpg"),
 ("hexacopter","Hexacopter","Drone frame for a 20 lb payload, plus a modular tool-changing system.",["Drones","Mechanisms","Vibration"],"hexa-hero.jpg"),
 ("pneumatic-gripper","Pneumatic Gripper","Soft robotic gripper for a drone, funded by a $1,500 PEAK grant.",["Soft robotics","Molding","Research"],"gripper-hero.jpg"),
 ("assistive-powder-board","Assistive Powder Board","Low-cost powder board that motivates children in wheelchairs to do physical therapy.",["Client work","Woodworking","Sensors"],"powder-hero.jpg"),
 ("whistle-controlled-decorations","Whistle Controlled Decorations","Arduino circuit that switches a light strip when I whistle.",["Arduino","IR","Circuits"],"whistle-hero.jpg"),
 ("gravity-gambit-game","Gravity Gambit","Two-player plinko and target game with automatic scoring.",["Laser cutting","AutoCAD","Teamwork"],"gambit-hero.jpg"),
 ("chess-set","Chess Set","SolidWorks chess set themed on famous buildings.",["SolidWorks","Surfacing"],"chess-hero-1.jpg"),
]
BIG = PROJECTS[:4]      # drones and robots: tiles on the dark band
SMALL = PROJECTS[4:]    # client work and side projects: the peek list
# Card pictures that differ from the page's cover (a real build photo reads better than an FEA plot).
CARD_IMG = {"pneumatic-gripper":"gripper-final-1.jpg"}
# One short label per side project, shown at the right of its row.
ROW_LINE = {"assistive-powder-board":"Low-cost physical therapy board for children in wheelchairs.","whistle-controlled-decorations":"Arduino circuit that switches my lights when I whistle.","gravity-gambit-game":"Two-player plinko and target game that scores itself.","chess-set":"SolidWorks chess set modeled on famous buildings."}
ROW_LABEL = {"assistive-powder-board":"Client project","whistle-controlled-decorations":"Arduino","gravity-gambit-game":"Team build","chess-set":"SolidWorks"}

# (slug, company, role, summary, tags, logo)
EXPERIENCE = [
 ("notch","Notch","Mechanical engineering co-op","Replaced brittle radomes, automated a paint process, and built a ventilated fume enclosure.",["Composites","CNC","G-code","Fusion 360"],"notch-logo.jpg"),
 ("sharkninja","SharkNinja","Mechanical engineering co-op","A patented airflow component headed for 500,000 units, Tesla-valve nozzle research, and test development.",["DFM","Fluids","Testing","Patent"],"sharkninja-logo.jpg"),
]

def ver(path):
    """A short content hash, so browsers never pair a new page with an old cached stylesheet."""
    return hashlib.sha1(open(path,"rb").read()).hexdigest()[:8]

FONTS = "https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..700&display=swap"
ROOT = """:root {
  --p-bg: #f6f1e7; --p-surface: #ebe3d4; --p-ink: #2b241e; --p-muted: #6a5f54;
  --p-accent: #a3472b; --p-accent-ink: #ffffff; --p-action: #a3472b; --p-action-ink: #ffffff;
  --p-inv-bg: #2b241e; --p-inv-surface: #37302a; --p-inv-ink: #f6f1e7; --p-inv-muted: #a29c94;
  --p-inv-accent: #f6f1e7; --p-inv-accent-ink: #2b241e; --p-inv-action: #f6f1e7; --p-inv-action-ink: #2b241e;
  --font-display: "Schibsted Grotesk", system-ui, sans-serif;
  --font-text: "Schibsted Grotesk", system-ui, sans-serif;
  --display-weight: 400;
  --display-tracking: -0.035em;
  --display-tracking-xl: -0.042em;
  --ly-scale: 0.98;
}"""
KIT_CSS = ["assets/system.css","assets/ui/cards.css","assets/motion/motion.css","assets/backgrounds/backgrounds.css","assets/layout/layout.css","assets/icons/icon.css"]

PENDING = ' data-pending="Awaiting confidentiality approval"'
ARROW = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'

def esc(s): return html.escape(s, quote=True)

# Text wrapped in [brackets] is a note to self ("[Caption]", "[Text: ...]"). It renders hidden and only shows in draft mode.
def is_draft(s): return bool(s) and s.startswith("[") and s.endswith("]")

def slugify(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")

# pending=True marks media waiting on approval: until the file is added, the live site shows a labeled placeholder instead of hiding it.
def fig_html(name, cap, pending=False):
    cap = "" if is_draft(cap) else cap
    capel = f"<figcaption>{esc(cap)}</figcaption>" if cap else ""
    return f'<figure><img src="images/{name}" alt="{esc(cap)}" loading="lazy" data-name="{name}"{PENDING if pending else ""}>{capel}</figure>'

def render_blocks(blocks, pending=False):
    out=[]; run=[]
    def flush():
        if len(run)==1: out.append(run[0])
        elif run: out.append(f'<div class="gallery g{min(len(run),3)}">'+"".join(run)+"</div>")
        run.clear()
    for b in blocks:
        k=b[0]
        if k=="fig":
            run.append(fig_html(b[1], b[2] if len(b)>2 else "", pending)); continue
        if k=="figw":  # a figure that always gets its own full-width row, for detailed images like tables
            flush(); out.append(fig_html(b[1], b[2] if len(b)>2 else "", pending).replace("<figure>","<figure class=\"wide\">",1)); continue
        if k=="loop":
            cap = b[2] if len(b)>2 else ""
            capel = f"<figcaption>{esc(cap)}</figcaption>" if cap else ""
            run.append(f'<figure class="loop"><video autoplay muted loop playsinline preload="metadata" src="videos/{b[1]}" data-name="{b[1]}" aria-label="{esc(cap)}"></video>{capel}</figure>'); continue
        flush()
        if k=="h2": out.append(f'<h2 id="{slugify(b[1])}">{esc(b[1])}</h2>')
        elif k=="h3": out.append(f"<h3>{esc(b[1])}</h3>")
        elif k=="p": out.append(f'<p class="draft">{esc(b[1])}</p>' if is_draft(b[1]) else f"<p>{esc(b[1])}</p>")
        elif k=="ul": out.append("<ul>"+"".join(f"<li>{esc(i)}</li>" for i in b[1])+"</ul>")
        elif k=="ol": out.append("<ol>"+"".join(f"<li>{esc(i)}</li>" for i in b[1])+"</ol>")
        elif k=="video":
            cap = b[2] if len(b)>2 and not is_draft(b[2]) else ""
            capel = f"<figcaption>{esc(cap)}</figcaption>" if cap else ""
            out.append(f'<figure class="media"><video controls preload="metadata" src="videos/{b[1]}" data-name="{b[1]}"{PENDING if pending else ""}></video>{capel}</figure>')
        elif k=="yt":
            draft = ' draft' if b[1]=="VIDEO_ID" else ''
            out.append(f'<figure class="embed{draft}"><iframe src="https://www.youtube.com/embed/{b[1]}" title="{esc(b[2])}" loading="lazy" allowfullscreen></iframe><figcaption>{esc(b[2])}</figcaption></figure>')
        elif k=="link":
            out.append(f'<p><a class="link" href="{b[1]}">{esc(b[2])}</a></p>')
    flush()
    return "\n".join(out)


# ---- images: width/height from the file, a small copy in images/sm/ for big files, lazy unless asked
try:
    from PIL import Image as _PIL
except ImportError:
    _PIL = None
def _dims(name):
    if not _PIL: return None
    try: return _PIL.open(f"images/{name}").size
    except Exception: return None
def _small(name, w=480):
    """Writes images/sm/<name> at w px wide once; returns its path, or None when the file is small already."""
    d = _dims(name)
    if not d or d[0] <= w*1.25: return None
    os.makedirs("images/sm", exist_ok=True)
    out = f"images/sm/{name}"
    if not os.path.exists(out):
        im = _PIL.open(f"images/{name}"); im = im.convert("RGB") if im.mode not in ("RGB","L") else im
        im.resize((w, round(d[1]*w/d[0])), _PIL.LANCZOS).save(out, quality=82, optimize=True)
    return out
def img(name, alt="", cls="", sizes="100vw", lazy=True, extra="", small=480):
    d = _dims(name); sm = _small(name, small)
    a = f' class="{cls}"' if cls else ""
    wh = f' width="{d[0]}" height="{d[1]}"' if d else ""
    ss = f' srcset="{sm} {small}w, images/{name} {d[0]}w" sizes="{sizes}"' if sm and d else ""
    lz = ' loading="lazy"' if lazy is True else (' loading="eager"' if lazy == "eager" else ' fetchpriority="high"')
    return f'<img{a} src="images/{name}"{ss} alt="{esc(alt)}"{wh}{lz}{extra}>'

def card_img(slug, thumb): return CARD_IMG.get(slug, thumb)

def nav_html(home, current):
    """nav-mega: Projects opens a panel with the two project groups and one picture card."""
    p = "" if home else "index.html"
    def cur(key): return ' aria-current="page"' if (not home and key==current) else ""
    col = lambda label, items: (f'<div class="menu-col span-3"><p class="t-label">{label}</p>' +
        "".join(f'<a href="{s}.html">{esc(t)}<span>{esc(ROW_LABEL.get(s, tg[0]))}</span></a>' for s,t,_,tg,_ in items) + '</div>')
    return f"""<header class="nav">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Skip to content</a>
    <a class="nav__logo" href="{p or '#top'}"><span class="mark" data-mark="stack" aria-hidden="true"></span>{SITE}</a>
    <nav class="nav__links" aria-label="Main">
      <div class="nav__item"><a class="nav__link" href="{p}#experience"{cur('work')}>Experience</a></div>
      <div class="nav__item">
        <a class="nav__link" href="{p}#projects"{cur('projects')}>Projects <svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        <div class="nav__menu">
          <div class="wrap grid">
            {col("Drones and robots", BIG)}
            {col("Client work and side projects", SMALL)}
            <a class="menu-card span-3 start-10" href="pneumatic-gripper.html">
              <div class="panel">{img("gripper-final-2.jpg","Gear-driven hub of the soft gripper in CAD","frame__img","300px",small=320)}</div>
              <span class="t-card">Pneumatic Gripper</span>
              <span class="t-small muted">Funded by a $1,500 PEAK grant</span>
            </a>
          </div>
        </div>
      </div>
      <div class="nav__item"><a class="nav__link" href="{p}#about">About</a></div>
    </nav>
    <div class="nav__actions">
      <a class="btn btn--primary" href="{MAILTO}">{MAIN_ACTION}</a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>
  </div>
</header>"""

def footer_html(home):
    p = "" if home else "index.html"
    return f"""<footer class="footer closing" id="contact" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--type">
      <div class="section-head">
        <h2 id="close-h">Get in touch with Timothy</h2>
        <p>Email reaches me at Northeastern. LinkedIn works too.</p>
      </div>
      <a class="btn btn--primary btn--xl btn--wide" href="{MAILTO}">{MAIN_ACTION}{ARROW}</a>
    </div>
    <div class="closing__links">
      <div class="grid">
        <div class="span-4 stack-4">
          <a class="nav__logo" href="{p or '#top'}"><span class="mark" data-mark="stack" aria-hidden="true"></span>{SITE}</a>
          <p class="footer__lede">Mechanical engineering at Northeastern</p>
        </div>
        <div class="span-2 footer__col"><h3>Experience</h3><ul><li><a href="notch.html">Notch</a></li><li><a href="sharkninja.html">SharkNinja</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Projects</h3><ul><li><a href="{p}#projects">Drones and robots</a></li><li><a href="{p}#builds">Side projects</a></li></ul></div>
        <div class="span-2 footer__col"><h3>About</h3><ul><li><a href="{p}#about">About me</a></li><li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li></ul></div>
        <div class="span-2 footer__col"><h3>Contact</h3><ul><li><a href="{MAILTO}">Email</a></li><li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li></ul></div>
      </div>
      <div class="footer__legal">
        <span>&copy; 2026 {SITE}</span>
        <div class="socials"></div>
      </div>
    </div>
  </div>
</footer>"""

def page(fname, title, desc, body, current, home=False, moment=False):
    css = "".join(f'<link rel="stylesheet" href="{c}?v={ver(c)}">\n' for c in KIT_CSS)
    mo = ""
    if moment:
        mo = ("<script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>\n"
              '<link rel="modulepreload" href="assets/moments/moments.js"><link rel="modulepreload" href="assets/moments/lib.js">\n'
              '<link rel="modulepreload" href="assets/moments/picture-develops/moment.js">\n')
    doc = f"""<!DOCTYPE html>
<html lang="en" data-type="service" data-radius="soft" data-buttons="tonal" data-motion{' data-page="article"' if not home else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#f6f1e7">
<meta name="site-kind" content="other">
<meta name="page-type" content="service">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS}" rel="stylesheet">
{css}<style>
{ROOT}
</style>
<link rel="stylesheet" href="site.css?v={ver('site.css')}">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<script src="assets/backgrounds/backgrounds.js"></script>
{mo}{ANALYTICS}
</head>
<body>
<!-- type: service
     deal: hero film (photograph), nav nav-mega, close close-type, footer footer-columns, rhythm dark-band, buttons tonal, mark stack, grounds none
     moments: picture-develops on the About portrait -->
{nav_html(home, current)}
<main id="top">
{body}
</main>
{footer_html(home)}
<script type="module" src="assets/system.js?v={ver('assets/system.js')}"></script>
<script type="module" src="assets/motion/motion.js?v={ver('assets/motion/motion.js')}"></script>
<script type="module" src="assets/layout/layout.js?v={ver('assets/layout/layout.js')}"></script>
<script src="site.js?v={ver('site.js')}"></script>
</body>
</html>
"""
    open(fname,"w",encoding="utf-8",newline="\n").write(doc)

def tags_text(tags): return esc(" · ".join(tags))

def project_page(slug,title,summary,meta,blocks,kicker,back,current,thumb=None,prev=None,nxt=None,pending=False):
    back = (back[0].replace("#work","#experience").replace("projects.html","index.html#projects"), back[1])
    blocks=list(blocks)
    cover=""
    if blocks and blocks[0][0]=="fig" and blocks[0][1]==thumb:
        cap = blocks[0][2] if len(blocks[0])>2 else ""
        cover = fig_html(thumb, cap).replace("<figure>","<figure class=\"cover\">",1).replace(" loading=\"lazy\"","",1)
        blocks=blocks[1:]
    metahtml = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k,v in meta)
    h2s=[b[1] for b in blocks if b[0]=="h2"]
    toc = ""
    if len(h2s)>=2:
        toc = '<aside class="toc" aria-label="On this page"><p class="toc-h">On this page</p><ol>'+"".join(f'<li><a href="#{slugify(h)}">{esc(h)}</a></li>' for h in h2s)+"</ol></aside>"
    pager=""
    if prev or nxt:
        def pl(cls,label,p):
            return f'<a class="{cls}" href="{p[0]}.html"><span>{label}</span><strong>{esc(p[1])}</strong></a>' if p else '<span></span>'
        pager = f'<nav class="pager" aria-label="More work">{pl("prev","Previous",prev)}{pl("next","Next",nxt)}</nav>'
    body = f"""<article class="article">
<div class="wrap">
<header class="art-head">
<a class="back" href="{back[0]}">{esc(back[1])}</a>
<p class="art-kicker">{kicker}</p>
<h1>{esc(title)}</h1>
<p class="art-lede">{esc(summary)}</p>
<dl class="art-meta">{metahtml}</dl>
</header>
{cover}
<div class="art-body{' has-toc' if toc else ''}">
{toc}
<div class="prose">
{render_blocks(blocks, pending)}
</div>
</div>
{pager}
</div>
</article>"""
    page(f"{slug}.html", f"{title}: {summary.split('.')[0][:70]} | {SITE}", summary, body, current)


# ---------------- content ----------------
P = {}

P["cas"]=("CAS","A contamination-aware sampling robot that takes water samples, then cleans its sampling tool and verifies that it is clean.",
 [("Status","Ongoing"),("Type","Venture group project"),("IP","Patent pending"),("Skills","Part specification, materials, research, CAD, 3D printing")],
 [("fig","cas-cad.jpg","CAD of the CAS system"),
  ("p","CAS (contamination-aware sampling) is a venture group project with a patent pending. The objective is a robot that takes water samples, then cleans the sampling tool and verifies that it is clean before the next sample."),
  ("p","The system has three main parts:"),
  ("ul",["A central robot arm","A sample rack","A decontamination station"]),
  ("h2","Decontamination station"),
  ("p","The decontamination station cleans the sampling tool after each sample and checks that it is clean."),
  ("p","[Text: the challenges of designing the decontamination station]"),
  ("figw","cas-decon-diagram.jpg","Fluid system control diagram"),
  ("figw","cas-bom.png","Order BOM for the decontamination station"),
 ])

P["vtol"]=("VTOL","Create a quadcopter VTOL (vertical take-off and landing) UAV.",
 [("Status","Fabrication ongoing"),("Tools","SolidWorks CAD and FEA"),("Materials","Aero PLA, woven carbon fiber tubes")],
 [("fig","vtol-hero.jpg","The VTOL airframe"),
  ("h2","Skeleton reference model"),
  ("h3","Internal fuselage"),
  ("p","Optimized for strength and weight. The main body is printed from lightweight aero PLA and strengthened with woven carbon fiber tubes."),
  ("fig","vtol-fuselage-1.jpg",""),("fig","vtol-fuselage-2.jpg",""),("fig","vtol-fuselage-3.jpg",""),("fig","vtol-fuselage-4.jpg",""),
  ("h3","Horizontal stabilizer"),
  ("fig","vtol-stabilizer.jpg",""),
  ("h2","Wing simulations"),
  ("p","The wings must hold the lifting force without fracturing or deforming and losing their airfoil shape. I considered loading cases for normal flight, climbing, and sharp banking. Lifting force per wing is the G load times the predicted plane mass (3062 g). All studies used SolidWorks FEA."),
  ("h3","Empty wing (baseline)"),
  ("p","With no inner ribs and no added mass, the simulation fails at the 3G loading case."),
  ("fig","vtol-wing-baseline.jpg","1G loading case"),
  ("h3","Wing v1"),
  ("p","Variably spaced inner ribs maintain the structural integrity of the wing, at a cost of 43.47 g added mass per wing."),
  ("fig","vtol-wing-v1-1g.jpg","1G loading case"),
  ("fig","vtol-wing-v1-6g.jpg","6G loading case"),
  ("fig","vtol-wing-v1-9g.jpg","9G loading case (6G with a 1.5 safety factor). No issues at any prescribed loading case."),
 ])

P["hexacopter"]=("Hexacopter","Create a hexacopter drone frame that can support a 20 lb dynamic payload, optimized for weight, stiffness, and strength.",
 [("My contribution","All CAD shown is mine unless noted"),("Current mass","670 g, without the modular tool-changing system"),("Materials","PLA, nylon, steel, carbon fiber")],
 [("fig","hexa-hero.jpg","Reference scale: 5 cm side length"),
  ("p","Skills used: CAD, 3D printing, iterative design, part sourcing, BOM management, leadership, interdisciplinary teamwork, and project management."),
  ("h2","Version 1.0"),
  ("fig","hexa-v10-1.jpg",""),("fig","hexa-v10-2.jpg",""),
  ("h2","Version 1.1"),
  ("fig","hexa-v11-1.jpg",""),("fig","hexa-v11-2.jpg",""),("fig","hexa-v11-3.jpg",""),("fig","hexa-v11-4.jpg",""),("fig","hexa-v11-5.jpg",""),
  ("h3","Rotating arm"),
  ("p","Rotating the arms to change their angle can help stability and maneuverability. I made several iterations of a gear that holds set positions. The gears lock together on both sides of the bracket and are held in place by a bolt."),
  ("fig","hexa-gear-v1.jpg","Version 1"),("fig","hexa-gear-v2.jpg","Version 2"),("fig","hexa-gear-v3.jpg","Version 3"),
  ("h2","Version 1.2"),
  ("p","An assembly containing real parts: airframe, battery, Pixhawk, and Raspberry Pi."),
  ("fig","hexa-v12.jpg",""),
  ("h2","Version 1.3"),
  ("p","This model is filled with hardware and includes a custom bracket that holds the airframes together, optimized with SolidWorks simulation."),
  ("fig","hexa-v13-1.jpg",""),("fig","hexa-v13-2.jpg",""),
  ("h3","Assembly"),
  ("p","I cut the carbon fiber tubes with PPE and a steel Dremel wheel."),
  ("fig","hexa-assembly-1.jpg",""),("fig","hexa-assembly-2.jpg",""),
  ("h2","Modular tool-changing system"),
  ("p","I did not design this version of the system, but I made the mounts for the motors and the PCB."),
  ("fig","hexa-motor-mount.jpg","Motor mount"),("fig","hexa-pcb-mount.jpg","PCB mount"),
  ("h3","Toolchanger v3 (not my design)"),
  ("p","Design requirements:"),
  ("ol",["Push balls to lock the tool and drone couplers together.","Connect a barrel jack for data transfer."]),
  ("fig","hexa-tc3-unlocked.jpg","Unlocked position"),
  ("fig","hexa-tc3-locked.jpg","Locked position"),
  ("p","This system has several problems:"),
  ("ul",["Unnecessarily high complexity","Very difficult to assemble","Heavy","Little tolerance for error when aligning the couplers","Needs three pins for a higher data rate","Susceptible to impacts and vibration"]),
  ("video","mtc_lock_test.mp4","Locking: balls push out into the outer coupler (outer coupler removed for viewing)"),
  ("video","mtc_retract_test.mp4","Unlocking: balls retract and release the outer coupler (outer coupler removed for viewing)"),
  ("h2","Fourth iteration (my design)"),
  ("p","Objective: redesign the system to fix the weaknesses of the prior version."),
  ("fig","hexa-tc4-1.jpg","Fewer parts, reduced complexity"),
  ("fig","hexa-tc4-2.jpg","Coupler geometry leaves more room for alignment error"),
  ("fig","hexa-tc4-3.jpg","The cam platform is shaped to work with two motor assemblies instead of three"),
  ("fig","hexa-tc4-4.jpg","Three barrel jacks for data"),
  ("h3","Error adjustment"),
  ("ul",["The square couplers absorb rotational error.","Contact forces at the edges align the outer coupler to the inner one.","The funnel shape of the couplers absorbs translational error."]),
  ("fig","hexa-tc4-error.jpg",""),
  ("h3","Two-motor assembly"),
  ("ul",["Three points are needed to define a plane and keep the platform level.","Two motors alone are not enough: the platform can tilt along the axis between them.","Curved walls keep the platform from tilting more than a degree.","The three plane-defining points are the two motors and the contact walls."]),
  ("fig","hexa-tc4-motors.jpg",""),
  ("h3","Three barrel jacks"),
  ("p","TPU cone nuts (brown) screw down between walls and squeeze the barrel jacks (bronze) to hold them in place."),
  ("fig","hexa-tc4-jacks.jpg",""),
  ("h3","No magnets"),
  ("p","The differently shaped platform forces the locking balls into place and lets them fall back passively when unlocking, so magnets are no longer needed. Tolerances still need adjusting."),
  ("h2","Vibration study: motor mount"),
  ("fig","hexa-vib-mount.jpg","A simple clamping motor mount I designed for our motors"),
  ("p","The parts are modeled as isotropic. The bolts are locally bonded to the parts and the clamping face is a fixed geometry. The motors spin at about 14,000 rpm at hover, so I ran the study around the 250 Hz range. The first four modes are shown below."),
  ("fig","hexa-vib-1.jpg","Mode 1: 202.73 Hz"),
  ("fig","hexa-vib-2.jpg","Mode 2: 262.42 Hz"),
  ("fig","hexa-vib-3.jpg","Mode 3: 356.4 Hz"),
  ("fig","hexa-vib-4.jpg","Mode 4: 1726.1 Hz"),
  ("p","The first two modes sit closest to the propeller operating range, so I redesigned the mount around them."),
 ])

P["pneumatic-gripper"]=("Pneumatic Gripper","A soft robotic end-effector for a drone that can pick up many different object shapes.",
 [("Funding","Northeastern PEAK research grant ($1,500)"),("My contribution","Everything except the pump and valve breadboard"),("Material","30A silicone")],
 [("fig","gripper-hero.jpg",""),
  ("p","Soft robotics is a developing field in which air pumps inflate a shape so that it actuates under different pressures. Skills used: researching, writing a research proposal, making molds, iterative design, pumps and valves, and material science."),
  ("h2","Theory"),
  ("p","One side of each finger has bellows that inflate under higher internal pressure while the other side stays the same length. That makes the finger curl."),
  ("fig","gripper-theory-1.jpg","A basic inflatable gripper in action"),
  ("fig","gripper-theory-2.jpg",""),
  ("h2","First iteration"),
  ("p","As a proof of concept we used a four-finger mold sourced online that came as a single part. We printed the mold, degassed the silicone in a vacuum chamber, and poured it. To test strength, we rigged the gripper against a scale and inflated a single finger with a manual pump. The fingers inflated asymmetrically, so we moved to another model."),
  ("fig","gripper-v1-1.jpg",""),("fig","gripper-v1-2.jpg",""),("fig","gripper-v1-3.jpg",""),
  ("h2","Second iteration"),
  ("p","The second model, also sourced online and cast the same way, had three fingers instead of four. It showed the same asymmetry. Next we tried casting individual fingers and joining them to a central hub. Most online models are closed source, so I designed the mold myself."),
  ("fig","gripper-v2-inspiration.jpg","The inspiration"),
  ("fig","gripper-v2-mold.jpg","Mold shells and core"),
  ("fig","gripper-v2-printed.jpg","Printed pieces"),
  ("fig","gripper-v2-cast.jpg",""),
  ("yt","cd79CXBYNtk","Gripper test video 1"),
  ("yt","jf_uEUaGd-g","Gripper test video 2"),
  ("h2","First functional gripper"),
  ("p","After several iterations and many castings, this was the first functional gripper."),
  ("fig","gripper-final-1.jpg",""),
  ("fig","gripper-final-2.jpg","The variable grip geometry system uses involute gears to switch between X-shaped and H-shaped grip configurations, so it can hold different object geometries."),
  ("link","https://www.youtube.com/shorts/UY0K_xbwRZg","Watch the variable grip geometry demonstration"),
 ])

P["assistive-powder-board"]=("Assistive Powder Board","A low-cost powder board designed to motivate young users to do their physical therapy exercises.",
 [("Type","Client project"),("Skills","Designing for a client, woodworking with power tools, electronics assembly, construction")],
 [("fig","powder-hero.jpg",""),
  ("h2","What is a powder board?"),
  ("p","A powder board is an exercise table that physical therapists use to help patients rehabilitate and improve leg mobility. Wheelchair users are common users. Sitting all day is unhealthy for them, and moving their legs as much as they can is extremely beneficial."),
  ("h2","If powder boards exist, what's the problem?"),
  ("p","They are expensive. These simple boards cost anywhere from $300 to $6,000. Physical therapy is also difficult and boring, especially for our target user: children in wheelchairs."),
  ("fig","powder-problem.jpg",""),
  ("h2","The solution"),
  ("p","A custom powder board that is cheap and rewarding to use. Our first idea was a skateboard-like object with lights, satisfying sounds, and songs that activate when it detects movement. The patient would rest a leg on it and roll it back and forth."),
  ("fig","powder-idea.jpg",""),
  ("h3","First concept design"),
  ("fig","powder-concept.jpg",""),
  ("h3","Meeting our client"),
  ("p","After consulting our client online, we chose a different solution: a table with holes for infrared sensors and an omnidirectional skate, like a traditional powder board."),
  ("fig","powder-poc.jpg","Proof of concept"),
  ("fig","powder-wood.jpg","Woodworking the board"),
  ("fig","powder-wiring.jpg","Wiring the board"),
  ("h3","Final demonstration"),
  ("video","final_demo.mp4",""),
 ])

P["whistle-controlled-decorations"]=("Whistle Controlled Decorations","Turn off my lights from bed by whistling, with no remote and no controller.",
 [("Skills","Wiring circuits, reading and transmitting IR signals, Arduino libraries"),("Status","Working prototype")],
 [("fig","whistle-hero.jpg",""),
  ("h2","Objective"),
  ("p","My lamps are not near my bed, so I have to get up to turn them off before sleeping. I wanted to switch them off without getting up and without a remote or other controller. I'm good at whistling, so the idea was to control the lights by whistling."),
  ("h2","Components"),
  ("fig","whistle-mic.jpg","Microphone"),("fig","whistle-irrx.jpg","IR receiver"),("fig","whistle-irled.jpg","IR LED"),("fig","whistle-strip.jpg","LED strip"),
  ("p","I pointed the light strip's remote at the receiver circuit and recorded the hex values for power and several colors. Then I built the transmitter circuit, with match frequencies spaced 300 Hz apart, to send those commands."),
  ("fig","whistle-circuit.jpg",""),
  ("video","light_test_1.mp4","First test"),
  ("h2","Next steps"),
  ("ol",["Add a capacitor to smooth the input signal and avoid accidental triggering.","Adjust the code so inputs are more distinct, which allows more commands."]),
 ])

P["gravity-gambit-game"]=("Gravity Gambit","Design a two-player, 1v1 game. My small team designed three iterations.",
 [("My contribution","All CAD, laser cutting, the point trigger and collection system, and most of the large physical assembly"),("Skills","AutoCAD, laser cutting, teamwork")],
 [("fig","gambit-hero.jpg","The board detects balls thrown into the holes, counts the points automatically, and shows them on an LCD screen inset into the board."),
  ("p","I drew the CAD files for both the plinko board and the target board, laser cut the parts, designed the point trigger and collection system, and assembled most of the large parts."),
  ("fig","gambit-2.jpg",""),("fig","gambit-3.jpg",""),("fig","gambit-4.jpg",""),("fig","gambit-5.jpg",""),
 ])

P["chess-set"]=("Chess Set","A custom chess set themed on famous buildings, built as an exercise in SolidWorks CAD.",
 [("Tool","SolidWorks"),("Theme","Famous buildings")],
 [("fig","chess-hero-1.jpg",""),("fig","chess-hero-2.jpg",""),
  ("h3","Taipei 101: King"),("fig","chess-king.jpg",""),
  ("h3","Prudential Tower: Queen"),("fig","chess-queen.jpg",""),
  ("h3","One WTC: Bishop"),("fig","chess-bishop.jpg",""),
  ("h3","Empire State Building: Knight"),("fig","chess-knight.jpg",""),
  ("h3","Burj Khalifa: Rook"),("fig","chess-rook.jpg",""),
  ("h3","Leaning Tower of Pisa: Pawn"),
 ])


for i,(slug,title,summ,tags,thumb) in enumerate(PROJECTS):
    t,s,meta,blocks = P[slug]
    prev = PROJECTS[i-1][:2] if i>0 else None
    nxt = PROJECTS[i+1][:2] if i<len(PROJECTS)-1 else None
    project_page(slug,t,s,meta,blocks,esc(" · ".join(tags))+(ONGOING_BADGE if slug in ONGOING else ""),
                 ("projects.html","All projects"),"projects",thumb,prev,nxt)

# ---- Notch
notch_meta=[("Role","Mechanical engineering co-op"),("Tools","SolidWorks, Fusion 360, CNC machining, G-code, 3D printing"),("Focus","Radomes, automated painting, fume enclosure")]
notch_blocks=[
 ("p","Three projects from my co-op at Notch."),
 ("h2","Automated paint application with a CNC spray gantry"),
 ("p","I automated a proprietary paint application process by building a CNC spray gantry and writing custom G-code to drive the paint gun. The project combined mechanical, electrical, and software design to produce consistent coats for a performance-sensitive application."),
 ("fig","notch-gantry-1.jpg","An early version of the spray gantry"),
 ("p","The gantry is built from an HVLP spray gun mounted on a commercial laser engraver. Air for the gun comes from a compressor, passes through a solenoid valve and a regulator, and then enters the gun."),
 ("fig","notch-gantry-2.jpg","The engraver's motherboard"),
 ("p","Controlling the spray with G-code is the best approach, and that means controlling the air through G-code too. To do that, I used a DMM to test different ports and G-code commands on the board, looking for one that gave a high/low output, which is what a solenoid needs. I found a working port that responds to mist coolant commands, and I built a driver circuit on it to switch the solenoid valve."),
 ("fig","notch-gantry-3.jpg","A spray pattern drawn in Fusion 360"),
 ("fig","notch-gantry-4.jpg","The Python script that processes the G-code"),
 ("p","Any pattern drawn in Fusion 360 can be turned into G-code, but that G-code has to be processed specifically for the spray gantry. I wrote a Python script that, among other things, wraps the spindle commands in coolant commands so the G-code switches the air on and off and applies the paint correctly."),
 ("fig","notch-gantry-5.jpg","Universal G-code Sender (UGS)"),
 ("p","After I send the G-code with UGS, the gantry goes to work."),
 ("yt","VIDEO_ID","The gantry applying a coat"),
 ("video","notch-gantry-video-2.mp4","[Caption]"),
 ("p","[Text: coating results and consistency]"),
 ("h2","Glass-fiber-reinforced polyurethane radomes"),
 ("p","I replaced brittle 3D-printed radomes with glass-fiber-reinforced polyurethane radomes by designing and 3D-printing the molds in SolidWorks. The new radomes are now on production units and survive 10 ft drops that shattered the previous version."),
 ("fig","notch-radome-1.jpg","A glass-fiber-reinforced polyurethane radome"),
 ("p","The previous radomes were 3D printed. We optimized them to be as strong and good looking as possible, but even with specialty filaments and extremely fine print resolution they were severely limited."),
 ("fig","notch-radome-2.jpg","Mold with PLA outer halves and a soft TPU inner shell"),
 ("p","The new radomes are cast in 3D-printed molds. The outer halves are hard, made from PLA. The inner shell is soft TPU with a rigid skeleton, so the mold comes apart easily after casting. The soft TPU part also leaves threaded inserts in the radome, which are used to mount the antenna inside."),
 ("fig","notch-radome-3.jpg","Mold with a vapor-smoothed ASA inner jacket"),
 ("p","This type of mold has a vapor-smoothed ASA inner jacket that leaves the cast radome with a smooth finish that needs no post-processing. On previous versions, sanding out the layer lines left by the molds took a lot of time and effort."),
 ("fig","notch-radome-4.jpg","[Caption]"),
 ("p","[Text: drop testing and results]"),
 ("fig","notch-radome-5.jpg","[Caption]"),
 ("p","[Text: the radomes on production units]"),
 ("h2","Ventilated fume enclosure with active exhaust"),
 ("p","I enabled the automated coating process to run safely in-house by designing a ventilated fume enclosure with active exhaust in Fusion 360 and CNC-machining parts of it."),
 ("fig","notch-fume-1.jpg","CAD model of the full fume enclosure"),
 ("p","The enclosure frame is made from 8020, with polycarbonate panels cut to fit in the sides. 3D-printed clamps hold each panel in place and squeeze themselves tight when the sheet is inserted. A plastic cover is velcroed onto the front and sides to give access to the spray gantry."),
 ("fig","notch-fume-2.jpg","The control board and exhaust fan"),
 ("p","To ventilate the toxic fumes, I printed custom brackets that hold an exhaust fan in place and connected it to foil ducting that carries the fumes out through the window. To protect the board from the spray, I made another custom bracket that mounts the board and solenoid driver outside the enclosure."),
 ("fig","notch-fume-3.jpg","The complete enclosure"),
]
project_page("notch","Notch",EXPERIENCE[0][3],notch_meta,notch_blocks,"Co-op · Mechanical engineering",
             ("index.html#work","All work"),"work",None,None,("sharkninja","SharkNinja"),pending=True)

# ---- SharkNinja
sn_meta=[("Role","Mechanical engineering co-op"),("Focus","Corded vacuums"),("Note","Unreleased product details are under NDA")]
sn_blocks=[
 ("loop","sn-transformer-transformation.mp4","The Shark PowerDetect Transformer, released in June 2026"),
 ("p","I worked on several projects at SharkNinja. One major project was a new type of vacuum, the Shark Transformer, which released in June 2026. Another was improving vacuum nozzle technology."),
 ("loop","sn-transformer-reveal.mp4",""),("loop","sn-transformer-versatility.mp4",""),("loop","sn-transformer-cleaningpower.mp4",""),
 ("link","https://www.sharkninja.com/shark-powerdetect-transformer-upright-vacuum/LX5000.html","See the Transformer on sharkninja.com"),
 ("p","Along the way I learned to design for manufacture (DFM) for plastic injection molding, navigate a PLM, use basic electrical test equipment, work in a laboratory, run provided tests and create my own, collect highly accurate data, present to leadership, and analyze and debug complex fluid and mechanical systems."),
 ("h2","Improved suction"),
 ("p","The goal was to improve suction while the vacuum is in use."),
 ("p","When our team received the first off-tool build, we saw several problems, and loss of suction force was the root cause. I designed and prototyped a component that changes the behavior of the internal airflow and drastically reduced the loss. I pressure tested it inside the unit and iterated several times."),
 ("fig","sn-suction-chart.jpg","Suction % as debris enters the system. Orange: legacy design. Blue: my design."),
 ("p","Steel molds have been cut to produce the component at mass-production scale for a projected initial 500,000 units. The patent is still being processed."),
 ("h2","Castellation design for reverse cleaning"),
 ("p","I designed castellations to improve reverse cleaning, a requirement for vacuums in the EU that is likely to reach the US. A current solution is an articulating squeegee that flips up to let debris through on the backstroke. A common problem is that the brushroll shoots debris out the back during that backstroke."),
 ("video","LA490_spitting.mp4","Articulating squeegee (current design): severe debris spitting"),
 ("video","coil_14.1_spitting.mp4","Coiled castellations (my design): debris spitting highly mitigated"),
 ("p","The castellations are based on Tesla valves, which let flow pass much more easily in one direction than the other. In the video, the castellations create vortexes that keep debris from shooting out the back of the nozzle."),
 ("fig","sn-castellation-1.jpg",""),
 ("fig","sn-castellation-2.jpg",""),
 ("video","LA490_hf.mp4","Hard floor, current design: some debris spitting"),
 ("video","coil_14.1_hf.mp4","Hard floor, my design: much less debris spitting"),
 ("p","Hard floor results looked extremely promising. Last, I tested cleanability with sand spread over thick carpet (my own tests, not equivalent to third-party testing standards). Cleanability scores dropped too much. I concluded the castellations made the nozzle ride up on the carpet and lose suction, so I dropped the project."),
 ("fig","sn-carpet-1.jpg",""),("fig","sn-carpet-2.jpg",""),
 ("video","carpet_test_recording.mp4",""),
 ("h2","Valve door design"),
 ("p","I designed valve doors for a vacuum. Criteria:"),
 ("ul",["Don't stick out","Robust","No sliding contact that could wear down the seal"]),
 ("h2","Pressure and current testing"),
 ("p","One cleaning cycle needed a high pressure delta to work, but the motor ramp-up tripped home circuit breakers. I tested different cycle programs that lowered peak current while keeping a high pressure delta."),
 ("fig","sn-pressure-1.jpg","The newer program shows a much lower pressure delta."),
 ("p","Using an oscilloscope and a pressure sensor, I compared the old working program (orange, top) with the new failing one (blue, bottom)."),
 ("fig","sn-pressure-2.jpg",""),("fig","sn-pressure-3.jpg",""),
]
project_page("sharkninja","SharkNinja co-op","Corded vacuum design and testing: a patented airflow component, nozzle research, and test development.",sn_meta,sn_blocks,
             "Co-op · Mechanical engineering",("index.html#work","All work"),"work",None,("notch","Notch"),("vtol","Projects: VTOL"))


# ---- shared pieces for the home and project index
def xp_row(slug,co,role,summ,tags,logo):
    return (f'<li><a class="rows__name" href="{slug}.html">{esc(co)}</a>{img(logo, co+" logo", "xp-logo rows__value", "96px", small=192)}'
            f'<span class="xp-role">{esc(role)}</span><p>{esc(summ)}</p><a class="link" href="{slug}.html">Read the {esc(co)} case study</a></li>')

def proj_row(s,t,d,tg,th):
    status = '<span class="proj-row__status">Ongoing</span>' if s in ONGOING else ""
    return (f'<li><a class="proj-row" href="{s}.html"><span class="proj-row__text"><span class="proj-row__head"><h3>{esc(t)}</h3>{status}</span><span class="proj-row__d">{esc(d)}</span></span>'
            f'<span class="proj-row__media">{img(card_img(s,th), "", "", "(max-width: 639px) 96px, 160px", small=320)}</span></a></li>')

def big_tile(s,t,d,tg,th):
    status = '<span class="tile__price">Ongoing</span>' if s in ONGOING else ""
    return (f'<a class="tile span-3" href="{s}.html"><div class="tile__media">{img(card_img(s,th), "", "", "(max-width: 639px) 50vw, 302px")}</div>'
            f'<div class="tile__head"><h3>{esc(t)}</h3>{status}</div><p>{esc(d)}</p></a>')

# ---- projects index
page("projects.html","Projects: drones, robots and side builds | Timothy Lee","Eight mechanical engineering projects by Timothy Lee: drones, a soft gripper, a sampling robot, and builds for clients and for fun.",
 f"""<div class="list"><div class="wrap">
  <div class="section-head"><h1 id="list-h">Projects</h1><p>Drones, soft robots, assistive devices, and a few things built for fun. Each one went through CAD, a prototype, and more than one redesign.</p></div>
  <div class="grid tiles">{"".join(big_tile(*p) for p in PROJECTS)}</div>
</div></div>""","projects")

# ---- home
rows = "".join(
  f'<li data-peek-to="{s}"><a class="rows__name" href="{s}.html">{esc(t)}</a><p>{esc(ROW_LINE[s])}</p><span class="rows__value">{esc(ROW_LABEL[s])}</span></li>'
  for s,t,d,tg,th in SMALL)
peek_imgs = "".join(
  img(th, t, "frame__img", "(max-width: 1023px) 100vw, 628px", lazy=True, extra=f' data-peek-for="{s}"'+(" hidden" if i else ""), small=640)
  for i,(s,t,d,tg,th) in enumerate(SMALL))

xp_rows = "".join(xp_row(*e) for e in EXPERIENCE)
FEATURE = PROJECTS[3]   # the soft gripper: a real photograph, shown large
feature = (f'<a class="tile span-6 start-7" href="{FEATURE[0]}.html"><div class="tile__media">{img(card_img(FEATURE[0],FEATURE[4]), "", "", "(max-width: 1023px) 100vw, 628px")}</div>'
           f'<div class="tile__head"><h3>{esc(FEATURE[1])}</h3><span class="tile__price">$1,500 PEAK grant</span></div><p>Soft robotic gripper for a drone, cast in 30A silicone from molds I designed.</p></a>')
proj_rows = "".join(proj_row(*p) for p in PROJECTS[:3])

home = f"""<section class="hero hero--film" data-enter aria-labelledby="hero-h">
  <div class="wrap"><div class="hero-text hero__in">
    <div class="hero__media hero__fill">
      {img("hexa-assembly-1.jpg","Hexacopter frame on a lab bench, assembled with its motors, landing legs and flight electronics","","(max-width: 639px) 100vw, 1280px",lazy=False,extra=' style="--ly-pos: 50% 45%; --ly-pos-phone: 50% 30%"',small=100000)}
      <div class="hero__over">
        <div>
          <h1 id="hero-h">Timothy Lee, mechanical engineer</h1>
          <p class="hero__lead">Third-year mechanical engineering student at Northeastern. I design and build drones, soft robots and vacuum parts. Steel molds are cut for my SharkNinja airflow part, projected at 500,000 units.</p>
          <div class="btn-row"><a class="btn btn--primary" href="{MAILTO}">{MAIN_ACTION}{ARROW}</a><a class="btn btn--secondary" href="#projects">See the projects</a></div>
        </div>
      </div>
    </div>
  </div></div>
</section>

<section class="section" id="experience" aria-labelledby="xp-h">
  <div class="wrap">
    <div class="section-head"><h2 id="xp-h">Co-ops at Notch and SharkNinja</h2><p>Two mechanical engineering co-ops, each written up as a case study.</p></div>
    <div class="grid grid--top">
      <ul class="rows xp-rows span-6">{xp_rows}</ul>
      <div class="frame frame--photo xp-photo span-6 start-7">{img("sn-castellation-2.jpg","Castellated vacuum nozzle prototype clamped in a test rig at SharkNinja","frame__img","(max-width: 1023px) 100vw, 628px")}</div>
    </div>
  </div>
</section>

<section class="section ground-inverse" id="projects" aria-labelledby="projects-h">
  <div class="wrap">
    <div class="section-head section-head--split"><div><h2 id="projects-h">Drones and robots built at Northeastern</h2><p>Two aircraft, a sampling robot with a patent pending, and a soft gripper cast in silicone.</p></div><a class="link" href="projects.html">See all projects</a></div>
    <div class="grid grid--top">
      <ul class="proj-rows span-6">{proj_rows}</ul>
      {feature}
    </div>
  </div>
</section>

<section class="section" id="builds" aria-labelledby="builds-h">
  <div class="wrap">
    <div class="section-head"><h2 id="builds-h">Client work and side projects</h2><p>A powder board for a physical therapy client, and three builds from class and home.</p></div>
    <div class="grid grid--top" data-peek>
      <ul class="rows span-6">{rows}</ul>
      <div class="frame frame--photo frame--fill span-6 start-7">{peek_imgs}</div>
    </div>
  </div>
</section>

<section class="section" id="about" aria-labelledby="about-h">
  <div class="wrap grid grid--top">
    <div class="span-6">
      <div class="section-head"><h2 id="about-h">About Timothy</h2><p>Third-year mechanical engineering student at Northeastern University, from Boston.</p></div>
      <div class="about-copy">
        <p>At school I'm in AerospaceNU and Rev, an entrepreneurship club. Outside class I hike, camp, travel and play spikeball and table tennis. Next I want to learn as much as I can in industry, then start a tech company.</p>
      </div>
      <ul class="rows rows--spec">
        <li><span class="rows__name">Tools</span><span class="rows__value">SolidWorks, Fusion 360, FEA, AutoCAD</span></li>
        <li><span class="rows__name">Shop</span><span class="rows__value">3D printing, CNC, laser cutting</span></li>
        <li><span class="rows__name">Code</span><span class="rows__value">Python, Arduino, G-code</span></li>
      </ul>
    </div>
    <figure class="develop span-6 start-7" data-moment="picture-develops">{img("me.jpg","Timothy Lee standing on a rocky summit under a clear blue sky","","(max-width: 1023px) 100vw, 628px",small=640)}</figure>
  </div>
</section>"""
page("index.html","Timothy Lee: mechanical engineering student at Northeastern University",
     "Portfolio of Timothy Lee, a mechanical engineering student at Northeastern: drones, soft robots, and co-ops at SharkNinja and Notch.",
     home,"home",home=True,moment=True)

open("favicon.svg","w",encoding="utf-8",newline="\n").write(
 '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#2b241e"/>'
 '<g fill="#f6f1e7" transform="translate(3.6 3.6) scale(.7)"><rect x="2" y="2.5" width="20" height="5.5" rx="2.75"/><rect x="2" y="9.25" width="14" height="5.5" rx="2.75"/><rect x="2" y="16" width="8" height="5.5" rx="2.75"/></g></svg>\n')
print("built")
