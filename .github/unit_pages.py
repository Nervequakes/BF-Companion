"""The website's plain pages, made by the Website workflow from the files in the release's APK.
Usage: python unit_pages.py <site dir> <base url>

u/<id>      a unit's share link (what the share button gives): its title, description and picture show in a chat's link
            preview (Discord, WhatsApp, X), and it opens the unit's page in the guide at once.
unit/<id>   item/<id>   boss/<id>   a page for search engines, which can't see the guide's own pages (everything after
            a # is one page to them): the same facts as plain text, with a button that opens the full page. unit/, item/
            and boss/ list them all; sitemap.xml and robots.txt tell search engines about them."""
import html, json, os, re, sys

SITE, BASE = sys.argv[1], sys.argv[2].rstrip("/")


def data(name, default=None):
    path = os.path.join(SITE, "data", *name.split("/"))
    if default is not None and not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


esc = lambda t: html.escape(str(t), quote=True)
num = lambda n: f"{n:,}" if isinstance(n, int) else str(n)
cut = lambda t, n: t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,.;&") + "…"
have = lambda path: os.path.exists(os.path.join(SITE, *path.split("/")))
U, D, S, I, R, B, T = data("units.json"), data("details.json"), data("usrc.json"), data("items.json"), data("recipes.json"), data("bosses.json"), data("tags.json")


def gate_twins():
    """Gates with the same name get the units only they have added, as on the page (gateTwins)."""
    by = {}
    for g, v in S.get("g", {}).items():
        by.setdefault(v[0], []).append(g)
    for gs in by.values():
        if len(gs) < 2:
            continue
        has = [[(U[i][0], y[1], len(x["g"]), U[i][1]) for i, x in S["u"].items() if i in U for y in x.get("g") or [] if str(y[0]) == g] for g in gs]
        for k, g in enumerate(gs):
            other = {x[0] for j, l in enumerate(has) if j != k for x in l}
            own = list(dict.fromkeys(x[0] for x in sorted((x for x in has[k] if x[2] < 4 and x[0] not in other), key=lambda x: (-x[1], -x[3], x[0]))))[:3]
            S["g"][g][0] += f" ({', '.join(sorted(own)) or f'{len(has[k])} units'})"


gate_twins()
EVO = {i: data(f"w/{i}.json", {}).get("evo") or {} for i in U}

# ---------------- share links ----------------
SHARE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · BF Companion</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website"><meta property="og:site_name" content="BF Companion">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}/u/{id}"><meta property="og:image" content="{base}/{image}">
<meta name="twitter:card" content="summary"><meta name="theme-color" content="#161922">
<link rel="canonical" href="{base}/unit/{id}">
<meta http-equiv="refresh" content="0; url=/#/unit/{id}">
<script>location.replace("/#/unit/{id}")</script>
</head><body style="background:#0b0a14;color:#fff;font:16px Arial,sans-serif;padding:24px">
<a href="/#/unit/{id}" style="color:#ffd45c">{title} on BF Companion</a>
</body></html>
"""

# ---------------- plain pages ----------------
CSS = """:root{--bg:#fff;--box:#f8f9fa;--head:#eaecf0;--line:#a2a9b1;--text:#202122;--dim:#54595d;--link:#36c;--th:#ffd441;--tht:#000}
.night{--bg:#101418;--box:#191d22;--head:#27292d;--line:#54595d;--text:#eaecf0;--dim:#a2a9b1;--link:#88a3e8;--th:#6b5310;--tht:#fff;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:#72777d url(/static/bf_bg.jpg) center/cover fixed;color:var(--text);font:15px/1.55 "Segoe UI",Lato,"Noto Sans","Helvetica Neue",Helvetica,sans-serif}
.night body{background-image:linear-gradient(rgba(0,0,0,.6),rgba(0,0,0,.6)),url(/static/bf_bg.jpg)}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
header{background:var(--bg);border-bottom:5px solid #e3ab2f}
header div{max-width:1000px;margin:auto;padding:10px 16px;display:flex;flex-wrap:wrap;gap:4px 18px;align-items:baseline}
header b{font:400 21px "Linux Libertine","Times New Roman",Times,serif;font-variant:small-caps}header b a{color:var(--text)}
main{max-width:1000px;margin:0 auto 40px;padding:8px 20px 28px;background:var(--bg)}
h1,h2{font-family:"Linux Libertine","Times New Roman",Times,serif;font-weight:400;line-height:1.25}
h1{font-size:30px;margin:14px 0 14px;padding-bottom:4px;border-bottom:4px solid #36c}h2{font-size:23px;margin:26px 0 10px;padding-bottom:3px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:16px 0 2px}p{margin:4px 0 10px}ul{margin:4px 0 10px;padding-left:22px}li{margin:3px 0}
.open{display:inline-block;margin:0 0 16px;padding:9px 18px;background:#36c;color:#fff;font-weight:600;border-radius:2px}.open:hover{background:#2a4b8d;text-decoration:none}
.top{display:flex;flex-wrap:wrap;gap:16px 28px;align-items:flex-start}.art{width:300px;max-width:100%;height:auto}.icon{width:96px;height:96px;object-fit:contain}
table{border-collapse:collapse;flex:1 1 320px;max-width:560px;background:var(--box)}th,td{border:1px solid var(--line);padding:5px 10px;text-align:left;vertical-align:top}
th{background:var(--head);width:32%}thead th{background:var(--th);color:var(--tht);text-align:center;width:auto}
.wide{max-width:none;width:100%}.scroll{overflow-x:auto}.dim{color:var(--dim);font-size:13.5px}.all{columns:260px;padding-left:18px}
@media(max-width:600px){main{padding:4px 12px 24px}h1{font-size:26px}}
"""
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}/{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="BF Companion">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}/{path}"><meta property="og:image" content="{base}/{image}">
<meta name="twitter:card" content="summary"><link rel="icon" href="/static/icon-192.png">
<script>try{{if(JSON.parse(localStorage.getItem("bf.night")))document.documentElement.className="night"}}catch(e){{}}</script>
<link rel="stylesheet" href="/static/pages.css">
</head><body>
<header><div><b><a href="/">BF Companion</a></b> <a href="/unit/">Units</a> <a href="/item/">Spheres and items</a> <a href="/boss/">Bosses</a></div></header>
<main><h1>{h1}</h1>
{body}
<p class="dim">BF Companion is a fan-made guide to Brave Frontier Revived, not affiliated with gumi or the BF Revive team.</p>
</main></body></html>
"""
urls, size = [], 0


def write(path, text):
    global size
    full = os.path.join(SITE, *path.split("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    size += len(text.encode("utf-8"))


def page(path, title, desc, image, h1, body):
    """path is the address: unit/861008 (the file unit/861008.html), or unit/ (unit/index.html)."""
    write(path + ("index.html" if path.endswith("/") else ".html"),
          PAGE.format(title=esc(title), desc=esc(desc), base=BASE, path=path, image=image, h1=esc(h1), body=body))
    urls.append(path)


def pick(*paths):
    return next((p for p in paths if have(p)), "static/icon-512.png")


uname = lambda i: f"{U[i][0]}{' (Omni)' if U[i][1] == 8 else ''}"
ulink = lambda i: f'<a href="/unit/{i}">{esc(uname(i))}</a>'
ilink = lambda i: f'<a href="/item/{i}">{esc(I[i]["name"])}</a>' if i in I and I[i].get("name") else f"Item {esc(i)}"
def effect(s):
    """A sphere's effect with the small slips in the game's text put right (as fxTidy in the page)."""
    s = re.sub(r"\)\((PvP modes only\))\)", r" (\1)", s.replace("effectss", "effects"))
    s = re.sub(r"\b\d{5,}\b", lambda m: f"{int(m[0]):,}", re.sub(r"\b(\d+)k\b", r"\1,000", s))
    return re.sub(r" {2,}", " ", re.sub(r",(?=[A-Za-z])", ", ", s)).strip()


def missing(i):
    """What keeps a recipe from being made: {why: [materials Revived doesn't give]}, down to the parts of its parts (the page's blockHtml)."""
    out = {}

    def walk(x, up):
        for m, _ in R[x][1]:
            s = I.get(m) or {}
            if s.get("ok"):
                continue
            if m in R and m not in up:
                walk(m, up + [m])
                continue
            why = ("only from Grand Quest X, which isn't live in Revived yet" if s.get("gqx")
                   else f"only from Raid Class {' and '.join(str(c) for c in sorted({c for _, c in s['later']}))} raids, which don't work in Revived yet" if s.get("later")
                   else "a raid boss drop that isn't confirmed in Revived yet" if s.get("boss")
                   else f"only from {esc(s['off'][0].split(' › ')[0])}, which isn't open in Revived" if s.get("off") else "no known way to get it in Revived right now")
            if m not in out.setdefault(why, []):
                out[why].append(m)
    if i in R:
        walk(i, [i])
    return out


def both(L):
    return " and ".join([", ".join(L[:-1]), L[-1]]) if len(L) > 1 else L[0]


bullets = lambda L: "<ul>" + "".join(f"<li>{x}</li>" for x in L) + "</ul>" if L else ""
table = lambda rows, head: f"<table><thead><tr><th colspan=\"2\">{head}</th></tr></thead><tbody>" + "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows if v) + "</tbody></table>"


def some(L, n, what):
    """The first n of a list of lines, and how many more the full page has."""
    return L[:n] + ([f'<span class="dim">and {len(L) - n} more {what} on the full page</span>'] if len(L) > n else [])


def quest(m):
    x = S["m"].get(str(m)) or [f"Quest {m}", 0]
    p = S["p"][x[1]]
    return f"{p} › {x[0]}" if p else x[0]


def run_pct(c):  # a capture's chance in one run, as the guide's runPct
    return c[2] * (1 - (1 - c[1] / 100) ** c[3])


short = lambda v: f"{v:.0f}" if v >= 10 else f"{v:.1f}".rstrip("0").rstrip(".") if v >= .1 else "under 0.1"


def unit_ways(i):
    """[(heading, [lines])]: how Revived gives a unit, as on its page in the guide."""
    s, out = S["u"].get(i) or {}, []
    if s.get("g"):
        rows = [f"{esc((S['g'].get(str(g)) or [f'Gate {g}'])[0])}: {p}% per pull" for g, p in s["g"]]
        out.append(("Summon gates", some(rows, 8, "gates") + ['<span class="dim">Some gates are open only in certain weeks: the full page has the dates.</span>']))
    if s.get("c"):
        best = {}
        for c in s["c"]:
            best[quest(c[0])] = max(best.get(quest(c[0]), 0), run_pct(c))
        out.append(("Capture", some([f"{esc(q)}: {short(v)}% per run" for q, v in sorted(best.items(), key=lambda x: -x[1])], 10, "quests")))
    if s.get("r"):
        out.append(("Clear reward", some(list(dict.fromkeys(f"{esc(quest(m))}, {'first clear' if first == 1 else 'every clear'}" for m, first, n in s["r"])), 10, "quests")))
    if s.get("s"):
        out.append(("Event shop", some([f"{num(price)} {esc(S['t'].get(str(t), 'event tokens'))}{f' for {n}' if n > 1 else ''}, buy up to {most}" for t, price, most, n in s["s"]], 6, "offers")))
    if s.get("q"):
        out.append(("Raid", [f"Reward for reaching Raid Class {c}{f' ×{n}' if n > 1 else ''}" for c, n in s["q"]]))
    if D.get(i, {}).get("modes"):
        out.append(("Rewards", some([esc(m) for m in D[i]["modes"]], 10, "rewards")))
    return out


def off_note(paths):
    """Only quests nobody can enter in Revived give it (notlive.py)."""
    many = len(paths) > 1
    return f"<p>Not in Revived now: only {'these quests give' if many else 'this quest gives'} it, and Revived doesn't have {'them' if many else 'it'} open.</p>" + bullets([esc(p) for p in paths])


def unit_get(i):
    ways = unit_ways(i)
    if ways:
        return "".join(f"<h3>{h}</h3>{bullets(L)}" for h, L in ways)
    if (D.get(i) or {}).get("gqx"):
        return "<p>Not possible in Revived yet: only Grand Quest X gives it, and that isn't live in Revived yet.</p>"
    f, seen = EVO[i].get("from"), set()
    while f in U and f not in seen:
        if unit_ways(f):
            return f"<p>Get {ulink(f)} and evolve it: this form isn't given directly in Revived right now.</p>"
        seen.add(f)
        f = EVO[f].get("from")
    if (S["u"].get(i) or {}).get("x"):
        return off_note(S["u"][i]["x"])
    return "<p>No way to get it in Revived right now.</p>"


def unit_page(i, u):
    name, rarity, element, cost = u[:4]
    hp, atk, df, rec = u[8:12]
    stars, d = "Omni" if rarity == 8 else f"{rarity}★", D.get(i) or {}
    lead = d.get("leader") or {}
    facts = f"{stars} {element} unit, cost {cost}. Max HP {hp:,}, ATK {atk:,}, DEF {df:,}, REC {rec:,}."
    image = pick(f"thumbs/a/{i}.webp", f"thumbs/u/{i}.webp")
    write(f"u/{i}.html", SHARE.format(title=esc(name), desc=esc(f"{facts} Skills, SP builds and where to get it in Brave Frontier Revived."), base=BASE, id=i, image=image))
    roles = ", ".join(esc(T["labels"][r]) for r in T["units"].get(i) or {} if r in T["labels"])
    evo = EVO[i]
    rows = [("Rarity", stars), ("Element", element), ("Cost", cost), ("Max HP", num(hp)), ("Max ATK", num(atk)), ("Max DEF", num(df)), ("Max REC", num(rec)), ("Roles", roles),
            ("Evolves from", ulink(evo["from"]) if evo.get("from") in U else ""), ("Evolves into", ulink(evo["into"]) if evo.get("into") in U else "")]
    skills = []
    if lead.get("desc"):
        skills.append(f"<h3>Leader Skill: {esc(lead.get('name') or '')}</h3><p>{esc(lead['desc'])}</p>")
    if d.get("extra"):
        skills.append(f"<h3>Extra Skill</h3><p>{esc(d['extra'])}</p>")
    for k in d.get("skills") or []:
        more = ", ".join(x for x in (f"{k['hits']} hits" if k.get("hits") else "", f"costs {k['bc']} BC" if k.get("bc") else "") if x)
        skills.append(f"<h3>{esc(k['label'])}: {esc(k.get('name') or '')}</h3><p>{esc(k.get('desc') or '')}{f' <span class=dim>({more})</span>' if more else ''}</p>")
    page(f"unit/{i}", f"{uname(i)}: skills, stats and how to get it · Brave Frontier Revived", cut(f"{facts} {'Leader Skill: ' + lead['desc'] if lead.get('desc') else ''}".strip(), 300), image, uname(i),
         f'<a class="open" href="/#/unit/{i}">Open the full page{": SP builds, spheres, tier and sprites" if rarity > 6 else ""}</a><div class="top"><img class="{"art" if "/a/" in image else "icon"}" src="/{image}" alt="{esc(name)}">{table(rows, "General information")}</div>'
         + (f"<h2>Skills</h2>{''.join(skills)}" if skills else "") + f"<h2>How to get {esc(name)}</h2>{unit_get(i)}")


REVIVED = {"Drops", "Clear reward", "Shop", "Raid", "Arena", "Achievement", "Craft", "Frontier", "Grand Quest", "Gift", "Daily Tasks"}  # as the guide's
used = {}
for made, (_, mats) in R.items():
    for m, n in mats:
        used.setdefault(m, []).append((made, n))


def item_page(i, x):
    name, kind = x["name"], f"{x['type']}{'' if x['type'] == 'LS Sphere' else ' sphere'}" if x.get("type") else "Item"
    ways = []
    for g in x.get("get") or []:
        if g["kind"] not in REVIVED:
            continue
        if g.get("drops"):
            best, total = {}, g.get("total") or len(g["drops"])
            for d in g["drops"]:  # a quest once, with its best chance
                best.setdefault(d["p"], f"{esc(d['p'])}: {d['c']:g}% per {'hit' if d.get('w') == 'hit' else 'kill'}{' (boss)' if d.get('b') else ''}")
            ways.append(f"<b>Drops</b> in {num(total)} quest{'s' if total != 1 else ''}, {'the best of them' if total > 10 else 'best first'}:" + bullets(list(best.values())[:10]))
        else:
            ways.append(f"<b>{esc(g['kind'])}</b>: {esc(g.get('text') or '')}")
    if ways:
        get = bullets(some(ways, 25, "ways"))
    elif x.get("later"):
        get = f"<p>Not possible in Revived yet: only Raid Class {' and '.join(str(c) for c in sorted({c for _, c in x['later']}))} raids give it, and those don't work in Revived yet.</p>"
    elif x.get("gqx"):
        get = "<p>Not possible in Revived yet: only Grand Quest X gives it, and that isn't live in Revived yet.</p>"
    elif x.get("boss"):
        get = "<p>A raid boss drop that isn't confirmed in Revived yet.</p>"
    elif x.get("cr") == 0 and i in R:
        get = "<p>It can be crafted, but not in Revived yet. What's missing:</p>" + bullets([f"{both([ilink(m) for m in L])}: {w}" for w, L in missing(i).items()])
    elif x.get("off"):
        get = off_note(x["off"])
    else:
        get = "<p>No way to get it in Revived right now.</p>"
    rows = [("Type", esc(kind)), ("Rarity", f"{x['rarity']}★" if x.get("rarity") else ""), ("In Revived", "Yes, you can get it" if x.get("ok") else "Not right now")]
    image, body = pick(f"thumbs/i/{i}.webp"), ""
    if x.get("desc"):
        body += f"<h2>Effect</h2><p>{esc(effect(x['desc']))}</p>"
    body += f"<h2>How to get {esc(name)}</h2>{get}"
    if i in R:
        body += f"<h2>Materials to craft it</h2>{bullets([f'{num(n)}× {ilink(m)}' for m, n in R[i][1]])}" + (f"<p>Costs {num(R[i][0])} Karma.</p>" if R[i][0] else "")
    if used.get(i):
        body += f"<h2>Used to craft</h2>{bullets(some([f'{ilink(m)}: needs {num(n)}' for m, n in used[i]], 60, 'things'))}"
    page(f"item/{i}", f"{name}: effect and how to get it · Brave Frontier Revived", cut(f"{kind}{', ' + str(x['rarity']) + '★' if x.get('rarity') else ''}. {effect(x.get('desc') or '')}".strip(), 300), image, name,
         f'<a class="open" href="/#/item/{i}">Open the full page{": crafting plan and where to farm" if i in R else ""}</a><div class="top"><img class="icon" src="/{image}" alt="{esc(name)}">{table(rows, "General information")}</div>{body}')


slug = lambda i: i if i.isalnum() else re.sub(r"[^a-z0-9]+", "-", i.split(":", 1)[-1].lower()).strip("-")  # "0:Beiorg's Shadow": a boss without a unit


def boss_page(i, b):
    from urllib.parse import quote
    fights = B["a"].get(i) or []
    top, name = fights[0] if fights else [0, 0, b[3], 0, 0], b[0]
    image = pick(f"thumbs/u/{b[4]}.webp" if b[4] else f"static/boss/{b[6]}.webp" if b[6:] else "")
    rows = [("Element", esc(b[1])), ("HP", num(top[2] or b[3])), ("ATK", num(top[3]) if top[3] else ""), ("DEF", num(top[4]) if top[4] else ""), ("Quests", len(fights) or ""), ("Also known as", esc(b[5])), ("Unit", ulink(b[4]) if b[4] in U else "")]
    lines = list(dict.fromkeys((B["q"].get(f[0]) or [f"Quest {f[0]}"])[0] + f"\n{num(f[2])}\n{num(f[3])}\n{num(f[4])}" for f in fights))
    body = ""
    if lines:
        body = '<h2>Where you fight it</h2><div class="scroll"><table class="wide"><thead><tr><th>Quest</th><th>HP</th><th>ATK</th><th>DEF</th></tr></thead><tbody>' + "".join(
            "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in l.split("\n")) + "</tr>" for l in lines[:40]) + "</tbody></table></div>" + (f'<p class="dim">And {len(lines) - 40} more on the full page.</p>' if len(lines) > 40 else "")
    resists = fights[0][7] if fights and len(fights[0]) > 7 else ""
    if resists:
        body += f"<h2>Ailment resistance</h2><p>{'Immune to all ailments.' if all(r.endswith('100%') for r in resists.split(', ')) else esc(resists[0].upper() + resists[1:]) + '.'}</p>"
    where = f" Fought in {len(lines)} quest{'s' if len(lines) != 1 else ''}, such as {lines[0].split(chr(10))[0]}." if lines else ""
    page(f"boss/{slug(i)}", f"{name} (boss): stats and where to fight it · Brave Frontier Revived", cut(f"{b[1]} boss with {num(top[2] or b[3])} HP in Brave Frontier Revived.{where}".strip(), 300), image, name,
         f'<a class="open" href="/#/boss/{quote(i, safe="")}">Open the full page: its moves, AI and drops</a><div class="top"><img class="icon" src="/{image}" alt="{esc(name)}">{table(rows, "General information")}</div>{body}')


def main():
    units = {i: u for i, u in U.items() if u[0]}
    items = {i: x for i, x in I.items() if x.get("name")}
    bosses = B["b"]
    assert len({slug(i) for i in bosses}) == len(bosses), "two bosses with one address"
    for i, u in units.items():
        unit_page(i, u)
    for i, x in items.items():
        item_page(i, x)
    for i, b in bosses.items():
        boss_page(i, b)
    lists = (("unit", "Units", units, lambda i, u: ulink(i), lambda i, u: (-u[1], u[0].lower())),
             ("item", "Spheres and items", items, lambda i, x: ilink(i), lambda i, x: (-(x.get("ok") or 0), x["name"].lower())),
             ("boss", "Bosses", bosses, lambda i, b: f'<a href="/boss/{slug(i)}">{esc(b[0])}</a>', lambda i, b: b[0].lower()))
    for path, what, L, link, order in lists:
        page(f"{path}/", f"All {what[0].lower() + what[1:]} · Brave Frontier Revived", f"All {len(L):,} {what.lower()} in BF Companion, the fan-made guide to Brave Frontier Revived.", "static/icon-512.png", f"All {what[0].lower() + what[1:]}",
             f'<a class="open" href="/#/{dict(unit="units", item="spheres", boss="bosses")[path]}">Search and filter them in the guide</a><ul class="all">' + "".join(f"<li>{link(i, x)}</li>" for i, x in sorted(L.items(), key=lambda p: order(*p))) + "</ul>")
    write("static/pages.css", CSS)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}/{p}</loc></url>\n" for p in ["", *urls]) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    assert len(urls) == len(set(urls)) < 50000
    print(f"{len(units)} unit, {len(items)} item and {len(bosses)} boss pages, {len(units)} share links, {size / 1e6:.1f} MB")


main()
