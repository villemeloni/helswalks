#!/usr/bin/env python3
"""Yhdistää data/kohteet.json-tiedoston kohteet Wikidataan ja mittaa kattavuuden.

Wikidatassa monella Helsingin kirkolla, museolla, rakennuksella ja taideteoksella on
vapaaehtoisten valitsema kuva (P18) ja oma kuvakansio Wikimedia Commonsissa (P373).
Kohde yhdistetään Wikidataan kerran nimen (tai osoitteen) ja sijainnin perusteella,
ja yhteys tallennetaan kohteelle kenttään "wikidata". Sovellus hakee sen avulla
selaimessa kuvat, jotka esittävät juuri tätä kohdetta, lisenssitietoineen Commonsista.

    python3 tools/link_wikidata.py                       # hakee Wikidatasta
    python3 tools/link_wikidata.py --sparql-json tulos.json   # testaus tallennetulla vastauksella

Tulos (kattavuustaulukko ja esimerkkejä yhdistämisistä) tulostetaan ja GitHub
Actionsissa myös ajon yhteenvetosivulle. Vain Pythonin vakiokirjasto.
"""
import argparse, json, math, os, re, sys, time, unicodedata, urllib.parse, urllib.request
from collections import defaultdict

UA = "HelsWalks-data/1.0 (https://github.com/villemeloni/helswalks; avoimen datan kokeilu)"
SPARQL = "https://query.wikidata.org/sparql"
WIKI = "https://fi.wikipedia.org/w/api.php"
TYPES = {"taide": "Taideteokset", "museo": "Museot", "kirkko": "Kirkot", "rakennus": "Rakennukset"}
# Suurin sallittu etäisyys Wikidatan koordinaatista (m). Museot ja kirkot ovat isoja,
# ja niiden koordinaatti voi olla eri kohdassa rakennusta.
MAX_D = {"taide": 150, "museo": 300, "kirkko": 300, "rakennus": 120}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def query(bbox):
    minx, miny, maxx, maxy = bbox
    # Vain kohteet, joilla on kuva tai Commons-kansio: muista ei ole kuvien kannalta hyötyä.
    q = f"""
SELECT ?item ?coord ?img ?cat ?l ?ll ?addr ?wp WHERE {{
  SERVICE wikibase:box {{
    ?item wdt:P625 ?coord .
    bd:serviceParam wikibase:cornerSouthWest "Point({minx} {miny})"^^geo:wktLiteral .
    bd:serviceParam wikibase:cornerNorthEast "Point({maxx} {maxy})"^^geo:wktLiteral .
  }}
  OPTIONAL {{ ?item wdt:P18 ?img }}
  OPTIONAL {{ ?item wdt:P373 ?cat }}
  OPTIONAL {{ ?wpa schema:about ?item ; schema:isPartOf <https://fi.wikipedia.org/> ; schema:name ?wp }}
  FILTER(BOUND(?img) || BOUND(?cat) || BOUND(?wp))
  # kaupunginosat ja muut alueet (asukasluku) eivät ole kohteita, vaikka nimi osuisi
  FILTER NOT EXISTS {{ ?item wdt:P1082 [] }}
  OPTIONAL {{ ?item rdfs:label ?l . FILTER(LANG(?l) IN ("fi", "sv", "en", "mul")) BIND(LANG(?l) AS ?ll) }}
  OPTIONAL {{ ?item wdt:P6375 ?addr }}
}}"""
    data = urllib.parse.urlencode({"query": q}).encode()
    for i in range(3):
        try:
            req = urllib.request.Request(SPARQL, data=data, headers={
                "User-Agent": UA, "Accept": "application/sparql-results+json",
                "Content-Type": "application/x-www-form-urlencoded"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            log(f"  Wikidata-haku epäonnistui ({i + 1}/3): {e}")
            time.sleep(10 * (i + 1))
    raise RuntimeError("Wikidata ei vastannut")


def parse_point(wkt):
    m = re.match(r"\s*Point\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s*\)", wkt or "")
    return (float(m.group(2)), float(m.group(1))) if m else None  # lat, lon


def items_from(res):
    items = {}
    for b in res["results"]["bindings"]:
        qid = b["item"]["value"].rsplit("/", 1)[-1]
        it = items.setdefault(qid, {"id": qid, "coords": set(), "labels": set(), "lab": {}, "img": None, "cat": None, "addr": set(), "wp": None})
        pt = parse_point(b.get("coord", {}).get("value"))
        if pt:
            it["coords"].add(pt)
        if "l" in b:
            it["labels"].add(b["l"]["value"])
            it["lab"][b.get("ll", {}).get("value") or b["l"].get("xml:lang", "")] = b["l"]["value"]
        if "wp" in b and not it["wp"]:
            it["wp"] = b["wp"]["value"]
        if "addr" in b:
            it["addr"].add(b["addr"]["value"])
        if "img" in b and not it["img"]:
            it["img"] = urllib.parse.unquote(b["img"]["value"].rsplit("/", 1)[-1])
        if "cat" in b and not it["cat"]:
            it["cat"] = b["cat"]["value"]
    return list(items.values())


def norm(s):
    s = unicodedata.normalize("NFC", str(s or "")).lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^\wåäöéü ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_addr(s):
    # "Unioninkatu 29, Senaatintori" -> "unioninkatu 29"; "Pohjoisesplanadi 11-13" -> "pohjoisesplanadi 11"
    m = re.match(r"\s*([^\d,]+?)\s*(\d+)\s*([a-zA-Z](?![a-zA-Z]))?", str(s or ""))
    return f"{norm(m.group(1))} {m.group(2)}{(m.group(3) or '').lower()}" if m else None


def same_addr(a, b):
    """Sama katu ja numero. Kirjain saa puuttua toiselta (1 ~ 1a), mutta eri kirjaimet (3a, 3b) eivät käy."""
    if not a or not b:
        return False
    if a == b:
        return True
    ka, kb = a.rstrip("abcdefghijklmnopqrstuvwxyz"), b.rstrip("abcdefghijklmnopqrstuvwxyz")
    return ka == kb and (ka == a or kb == b)


def display_name(it):
    """Kohteen nimi suomeksi: Wikipedia-artikkelin otsikko (ilman tarkennetta), muuten nimi fi/mul/sv."""
    if it.get("wp"):
        return re.sub(r"\s*\(.*?\)\s*$", "", it["wp"])
    for lang in ("fi", "mul", "sv"):
        if it["lab"].get(lang):
            return it["lab"][lang]
    return None


def first_paragraphs(text, limit=900):
    """Johdannon alku: kokonaisia kappaleita ja lauseita enintään limit merkkiä."""
    text = re.sub(r"[ \t]+", " ", text or "").strip()
    out = ""
    for para in [x.strip() for x in text.split("\n") if x.strip()]:
        if len(out) + len(para) + 1 <= limit:
            out = (out + "\n" + para).strip()
            continue
        if not out:  # ensimmäinen kappale on liian pitkä: katkaistaan lauseen rajalta
            for sent in re.split(r"(?<=[.!?])\s+(?=[A-ZÅÄÖ0-9])", para):
                if len(out) + len(sent) + 1 > limit:
                    break
                out = (out + " " + sent).strip()
        break
    return out


def wiki_intros(titles):
    """Suomenkielisen Wikipedian artikkelien johdannot (selkoteksti). Palauttaa {otsikko: teksti}."""
    out, titles = {}, sorted(set(titles))
    for i in range(0, len(titles), 20):
        chunk = titles[i:i + 20]
        q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": "2", "prop": "extracts",
                                    "exintro": "1", "explaintext": "1", "exlimit": "20", "redirects": "1",
                                    "titles": "|".join(chunk)})
        req = urllib.request.Request(WIKI + "?" + q, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)["query"]
        back = {}
        for k in ("normalized", "redirects"):
            for m in d.get(k, []):
                back[m["to"]] = back.get(m["from"], m["from"])
        for pg in d.get("pages", []):
            t = first_paragraphs(pg.get("extract"))
            if t:
                out[back.get(pg["title"], pg["title"])] = t
        time.sleep(0.5)
    return out


def meters(a, b):
    dx = (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0]))
    dy = (a[0] - b[0]) * 110540
    return math.hypot(dx, dy)


def name_score(names, labels):
    """2 = sama nimi, 1 = nimi sisältyy toiseen (vähintään 8 merkkiä), 0 = ei."""
    best = 0
    for n in names:
        for l in labels:
            if not n or not l:
                continue
            if n == l:
                return 2
            short, long_ = sorted((n, l), key=len)
            # numerot (osoitteen talonumero) täsmättävä: "Albertinkatu 23" ei ole katu "Albertinkatu"
            if set(re.findall(r"\d+", n)) - set(re.findall(r"\d+", l)):
                continue
            if len(short) >= 8 and re.search(r"\b" + re.escape(short) + r"\b", long_):
                best = 1
    return best


def match(p, grid):
    names = {norm(x) for x in re.split(r"\s+/\s+", p["name"])} - {""}
    addrs = {a for a in (norm_addr(x) for x in [p.get("address") or ""] + (
        [p["name"]] if p["type"] == "rakennus" else [])) if a}
    here = (p["lat"], p["lon"])
    gx, gy = int(p["lon"] / 0.005), int(p["lat"] / 0.005)
    best = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for it in grid.get((gx + dx, gy + dy), ()):
                d = min(meters(here, c) for c in it["coords"])
                if d > MAX_D[p["type"]]:
                    continue
                labels = {norm(l) for l in it["labels"]}
                s = name_score(names, labels)
                # lyhyt nimi (esim. "Karhu") hyväksytään vain aivan vierestä
                if s == 2 and min(len(n) for n in names) < 8 and d > 60:
                    s = 0
                # rakennukset, museot ja kirkot: osoite Wikidatan osoitekentästä (P6375).
                # Ei taideteoksille: samassa osoitteessa oleva rakennus ei ole teos.
                if not s and p["type"] != "taide" and addrs and d <= 60 and any(same_addr(x, norm_addr(y)) for x in addrs for y in it["addr"]):
                    s = 1.5
                if not s:
                    continue
                key = (-s, d)
                if not best or key < best[0]:
                    best = (key, it, d, s)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/kohteet.json")
    ap.add_argument("--sparql-json", help="valmiiksi tallennettu SPARQL-vastaus (testaukseen)")
    a = ap.parse_args()

    data = json.load(open(a.data, encoding="utf-8"))
    pois = data["pois"]
    if a.sparql_json:
        res = json.load(open(a.sparql_json, encoding="utf-8"))
    else:
        log("Haetaan Wikidatasta alueen kohteet, joilla on kuva tai Commons-kansio…")
        res = query(data["area"]["bbox"])
    items = [it for it in items_from(res) if it["coords"]]
    log(f"  {len(items)} Wikidata-kohdetta")

    grid = defaultdict(list)
    for it in items:
        for lat, lon in it["coords"]:
            cell = (int(lon / 0.005), int(lat / 0.005))
            if it not in grid[cell]:
                grid[cell].append(it)

    stats = {t: {"n": 0, "wd": 0, "img": 0, "cat": 0, "wiki": 0} for t in TYPES}
    examples = []
    old_wiki = {}
    for p in pois:
        if (p.get("wikidata") or {}).get("wiki"):
            old_wiki[p["wikidata"].get("wiki", {}).get("title")] = p["wikidata"]["wiki"]["text"]
        p.pop("wikidata", None)
        p["links"] = [l for l in p.get("links", []) if l.get("label") != "Wikidata"]
        st = stats[p["type"]]
        st["n"] += 1
        m = match(p, grid)
        if not m:
            continue
        _, it, d, s = m
        wd = {"id": it["id"]}
        if it["img"]:
            wd["image"] = it["img"]
        if it["cat"]:
            wd["commons"] = it["cat"]
        if display_name(it):
            wd["label"] = display_name(it)
        if it["wp"]:
            wd["wiki"] = {"title": it["wp"]}
        p["wikidata"] = wd
        p["links"].append({"label": "Wikidata", "url": "https://www.wikidata.org/wiki/" + it["id"]})
        st["wd"] += 1
        st["img"] += bool(it["img"])
        st["cat"] += bool(it["cat"])
        label = sorted(it["labels"], key=len)[0] if it["labels"] else it["id"]
        examples.append((p["type"], p["name"], label, it["id"], round(d), "nimi" if s == 2 else "osoite" if s == 1.5 else "osa nimestä"))

    # Wikipedia-johdannot (lähde näytetään sovelluksessa). Jos haku ei onnistu, aiemmat tekstit säilyvät.
    titles = [p["wikidata"]["wiki"]["title"] for p in pois if (p.get("wikidata") or {}).get("wiki")]
    try:
        intros = wiki_intros(titles) if titles else {}
    except Exception as e:  # noqa: BLE001
        log(f"  Wikipedia-haku epäonnistui: {e}")
        intros = old_wiki
    for p in pois:
        w = (p.get("wikidata") or {}).get("wiki")
        if w:
            if intros.get(w["title"]):
                w["text"] = intros[w["title"]]
                stats[p["type"]]["wiki"] += 1
            else:
                p["wikidata"].pop("wiki")

    data.setdefault("status", {})["wikidata"] = "ok"
    with open(a.data, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    tot = {k: sum(s[k] for s in stats.values()) for k in ("n", "wd", "img", "cat", "wiki")}
    pct = lambda x, n: f"{x} ({round(100 * x / n) if n else 0} %)"
    lines = ["## Wikidata-yhdistäminen", "",
             f"Wikidatasta löytyi alueelta {len(items)} kohdetta, joilla on kuva, Commons-kansio tai Wikipedia-artikkeli.", "",
             "| Tyyppi | Kohteita | Yhdistetty Wikidataan | Kuva (P18) | Commons-kansio | Wikipedia-teksti |",
             "|---|---|---|---|---|---|"]
    for t, name in TYPES.items():
        s = stats[t]
        lines.append(f"| {name} | {s['n']} | {pct(s['wd'], s['n'])} | {pct(s['img'], s['n'])} | {pct(s['cat'], s['n'])} | {pct(s['wiki'], s['n'])} |")
    lines.append(f"| **Yhteensä** | {tot['n']} | {pct(tot['wd'], tot['n'])} | {pct(tot['img'], tot['n'])} | {pct(tot['cat'], tot['n'])} | {pct(tot['wiki'], tot['n'])} |")
    lines += ["", "### Esimerkkejä yhdistämisistä (tarkista, että osuvat oikein)", "",
              "| Tyyppi | Kohde | Wikidata | Etäisyys | Peruste |", "|---|---|---|---|---|"]
    # osa-nimi- ja osoiteosumat ovat epävarmimpia, joten ne näytetään ensin
    examples.sort(key=lambda e: (e[5] == "nimi", e[0]))
    for t, n, l, q, d, why in examples[:40]:
        lines.append(f"| {TYPES[t]} | {n} | [{l}](https://www.wikidata.org/wiki/{q}) | {d} m | {why} |")
    report = "\n".join(lines)
    print(report)
    print("\nKaikki muut kuin täsmälliset nimiosumat:")
    for t, n, l, q, d, why in examples:
        if why != "nimi":
            print(f"  {TYPES[t]}: {n} -> {l} ({q}, {d} m, {why})")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report + "\n")


if __name__ == "__main__":
    main()
