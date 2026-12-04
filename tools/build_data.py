#!/usr/bin/env python3
"""Hakee HelsWalks-sovelluksen kohteet avoimista rajapinnoista ja tallentaa ne
tiedostoon data/kohteet.json. Ajetaan käsin tai GitHub Actionsissa:

    python3 tools/build_data.py                 # oletusalue Kaivopuisto–Kruununhaka
    python3 tools/build_data.py --no-finna      # ilman Finnan kuvia

Lähteet (kaikki avointa dataa):
  * Helsingin palvelukartta (api.hel.fi/servicemap): julkiset taideteokset (HAM),
    museot ja kirkot.
  * Helsingin karttapalvelu (kartta.hel.fi WFS, avoindata): asemakaavoissa
    suojellut rakennukset ja rakennusrekisterin tiedot (valmistumisvuosi ym.).
  * Finna (api.finna.fi): historialliset valokuvat, vain avoimilla lisensseillä.

Skripti käyttää vain Pythonin vakiokirjastoa. Mitään faktaa ei keksitä:
jokainen teksti on lähteestä sellaisenaan, ja lähde tallennetaan sen viereen.
"""
import argparse, json, math, re, sys, time, urllib.parse, urllib.request
from datetime import date

AREAS = {
    "kaivopuisto-kruununhaka": {
        "name": "Kaivopuisto–Kruununhaka",
        "bbox": [24.935, 60.152, 24.965, 60.175],  # minLon, minLat, maxLon, maxLat
    },
    "helsinki": {
        "name": "Helsinki",
        "bbox": [24.78, 60.10, 25.27, 60.30],
    },
}

UA = "HelsWalks-data/1.0 (avoimen datan kokeilu)"
SM = "https://api.hel.fi/servicemap/v2"
WFS = "https://kartta.hel.fi/ws/geoserver/avoindata/wfs"
FINNA = "https://api.finna.fi/v1/search"

SM_LICENSE = "CC BY 4.0"
HKI_LICENSE = "CC BY 4.0"
# Finnan kuvista hyväksytään vain nämä (vapaa käyttö tai käyttö tekijä mainiten).
OPEN_IMAGE_LICENSES = ("PDM", "CC0", "CC BY 4.0", "CC BY-SA 4.0", "CC BY 3.0", "CC BY-SA 3.0")


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def get_json(url, params=None, tries=3):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params, doseq=True)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            log(f"  virhe ({i + 1}/{tries}) {url[:120]}: {e}")
            time.sleep(2 * (i + 1))
    raise RuntimeError("Haku epäonnistui: " + url)


def fi(d):
    if not d:
        return None
    return d.get("fi") or d.get("en") or d.get("sv")


def slug(s):
    """Pysyvä tunniste osoitteesta, esim. 'Liisankatu 1 a' -> 'liisankatu-1-a'."""
    s = str(s).lower().translate(str.maketrans("åäöé", "aaoe"))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def round6(x):
    return round(x, 6)


# ---------------------------------------------------------------- Palvelukartta
def servicemap_units(service, bbox):
    url = f"{SM}/unit/"
    params = {"service": service, "municipality": "helsinki", "bbox": ",".join(map(str, bbox)), "bbox_srid": 4326, "page_size": 500}
    out = []
    data = get_json(url, params)
    while True:
        out += data["results"]
        if not data.get("next"):
            break
        data = get_json(data["next"])
    return out


ERA_TAGS = [(1899, "1800-luku ja vanhemmat"), (1939, "1900–1939"), (1999, "1940–1999"), (9999, "2000-luku")]


def era(year):
    if not year:
        return None
    for limit, tag in ERA_TAGS:
        if year <= limit:
            return tag


def open_license(perm):
    """Palvelukartan kuvan käyttöoikeus avoimena lisenssinä (lyhenne, URL), tai None.
    Hyväksytään CC0, CC BY ja CC BY-SA. Esim. 'Location only' ja NC/ND-lisenssit hylätään."""
    p = (perm or "").strip()
    if re.search(r"\b(NC|ND)\b|non-?commercial|no ?deriv", p, re.I):
        return None
    if re.search(r"\bCC0\b|zero|public domain", p, re.I):
        return "CC0", "https://creativecommons.org/publicdomain/zero/1.0/deed.fi"
    m = re.search(r"(?:creative commons|cc)\s*(BY(?:-SA)?)\s*(\d\.\d)", p, re.I)
    if m:
        kind, ver = m.group(1).upper(), m.group(2)
        return f"CC {kind} {ver}", f"https://creativecommons.org/licenses/{kind.lower()}/{ver}/deed.fi"
    return None


def servicemap_photos(u, url, lat, lon):
    """Palvelukartan kuvat (extra.kaupunkialusta.*), vain avoimella lisenssillä."""
    e = u.get("extra") or {}
    split = lambda k: [x.strip() for x in str(e.get(k) or "").split("\n")]
    urls, perms, srcs, caps = (split("kaupunkialusta." + k) for k in ("photoUrl", "photoPermission", "photoSource", "photoFi"))
    out = []
    for i, img in enumerate(urls):
        lic = open_license(perms[i] if i < len(perms) else "")
        src = (srcs[i] if i < len(srcs) else "") or ""
        # Lähdekentässä voi olla tarkempi lisenssi (esim. "...Share Alike 4.0... Attribution: X"): sitä noudatetaan.
        src_lic = open_license(re.sub(r"attribution-share ?alike", "BY-SA", src, flags=re.I).replace("Creative Commons Attribution", "CC BY"))
        if src_lic:
            lic = src_lic
            m = re.search(r"Attribution:\s*(.+)$", src)
            src = m.group(1).strip() if m else src
        if not img.startswith("https://") or not lic:
            continue
        out.append({
            "source": "Palvelukartta", "lat": lat, "lon": lon, "title": (caps[i] if i < len(caps) else "") or fi(u["name"]),
            "year": None, "author": src or None, "organisation": None,
            "license": lic[0], "licenseUrl": lic[1], "terms": None, "image": img, "record": url, "fromSource": True,
        })
    return out


SM_TERMS_URL = "https://www.hel.fi/palvelukarttaws/restpages/"
SM_ART_TERMS = ("Palvelukartan rajapinnan käyttöehdot: veistosten ja julkisen taiteen pisteiden "
                "valokuvia ei voi käyttää kaupallisiin tarkoituksiin.")


def art_photo(u, url, lat, lon):
    """Taideteoksen pääkuva palvelukartasta (HAM). Rajapinnan käyttöehtojen mukaan vain
    ei-kaupalliseen käyttöön, joten kuva merkitään kentällä nonCommercial: True."""
    img = u.get("picture_url") or ""
    if not img.startswith("https://"):
        return None
    cap = re.sub(r"\s+", " ", fi(u.get("picture_caption")) or "").strip()
    # "Taiteilija: Teos, 2023. Kuva: HAM/Kuvaaja." -> otsikko ja kuvaaja erikseen
    m = re.search(r"©?\s*Kuva:\s*(.+?)\.?$", cap)
    author = m.group(1).strip() if m else "HAM Helsingin taidemuseo"
    title = cap[:m.start()].strip(" ./;,") if m else cap
    return {
        "source": "Palvelukartta", "lat": lat, "lon": lon, "title": title or fi(u["name"]),
        "year": None, "author": author, "organisation": None,
        "license": "Vain ei-kaupallinen käyttö", "licenseUrl": SM_TERMS_URL, "terms": SM_ART_TERMS,
        "image": img, "record": url, "fromSource": True, "nonCommercial": True,
    }


def public_art(bbox):
    units = servicemap_units(767, bbox)
    pois = []
    for u in units:
        loc = u.get("location")
        addr = fi(u.get("street_address")) or ""
        if not loc or "kaikkialla" in addr.lower():
            continue
        lon, lat = loc["coordinates"]
        conns = [fi(c.get("name")) or "" for c in u.get("connections", [])]
        year = artist = None
        extra = []
        for c in conns:
            m = re.match(r"Julkistettu (\d{4})", c)
            if m:
                year = int(m.group(1))
            elif c.startswith("Taiteilija"):
                artist = re.sub(r"^Taiteilijat? ", "", c)
            elif c and not c.startswith("©"):
                extra.append(c)
        name = fi(u["name"])
        desc = (fi(u.get("description")) or "").strip()
        tags = ["Julkinen taide"]
        low = (name + " " + desc).lower()
        if re.search(r"muistomerk|muistolaat|muistoreliefi", low):
            tags.append("Muistomerkit")
        if re.search(r"veisto|patsa|reliefi|pronssi", low):
            tags.append("Veistokset")
        if era(year):
            tags.append(era(year))
        url = f"https://palvelukartta.hel.fi/fi/unit/{u['id']}"
        photos = servicemap_photos(u, url, round6(lat), round6(lon))
        ap = art_photo(u, url, round6(lat), round6(lon))
        if ap and not photos:
            photos.append(ap)
        facts = []
        line = ", ".join(x for x in [artist and f"Taiteilija: {artist}", year and f"julkistettu {year}"] if x)
        if line:
            facts.append({"text": line + ".", "source": "palvelukartta"})
        if desc:
            facts.append({"text": desc, "source": "palvelukartta"})
        pois.append({
            "id": f"art-{u['id']}", "type": "taide", "name": name, "lat": round6(lat), "lon": round6(lon),
            "address": addr or None, "year": year, "artist": artist, "tags": tags, "facts": facts,
            "links": [{"label": "Katso kuva palvelukartassa" if u.get("picture_url") and not photos else "Palvelukartta", "url": url}],
            "photos": photos,
            "sources": {"palvelukartta": {"name": "Helsingin palvelukartta / HAM Helsingin taidemuseo", "url": url, "license": SM_LICENSE}},
        })
    log(f"Julkinen taide: {len(pois)}")
    return pois


def places(bbox, service, kind, tag):
    pois = []
    for u in servicemap_units(service, bbox):
        loc = u.get("location")
        if not loc:
            continue
        lon, lat = loc["coordinates"]
        url = f"https://palvelukartta.hel.fi/fi/unit/{u['id']}"
        desc = (fi(u.get("description")) or fi(u.get("short_description")) or "").strip()
        pois.append({
            "id": f"{kind}-{u['id']}", "type": kind, "name": fi(u["name"]), "lat": round6(lat), "lon": round6(lon),
            "address": fi(u.get("street_address")), "year": None, "tags": [tag], "vtj_prt": u.get("vtj_prt"),
            "facts": [{"text": desc, "source": "palvelukartta"}] if desc else [],
            "links": [{"label": "Katso kuva palvelukartassa" if u.get("picture_url") else "Palvelukartta", "url": url}] + ([{"label": "Kotisivu", "url": fi(u.get("www"))}] if fi(u.get("www")) else []),
            "photos": servicemap_photos(u, url, round6(lat), round6(lon)),
            "sources": {"palvelukartta": {"name": "Helsingin palvelukartta", "url": url, "license": SM_LICENSE}},
        })
    # Sama paikka voi olla palvelukartassa useana yksikkönä (esim. "Kallion kirkko" ja
    # "Kallion kirkon torni"): pidetään lyhytnimisin, jos toinen on alle 40 m päässä.
    pois.sort(key=lambda p: len(p["name"]))
    kept = []
    for p in pois:
        if not any(dist_m(p["lat"], p["lon"], k["lat"], k["lon"]) < 40 for k in kept):
            kept.append(p)
    log(f"{tag}: {len(kept)} (yhdistetty {len(pois) - len(kept)} päällekkäistä)")
    return kept


# ---------------------------------------------------------------- Rakennukset
def wfs(layer, bbox):
    params = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": f"avoindata:{layer}",
              "outputFormat": "application/json", "srsName": "EPSG:4326",
              "bbox": ",".join(map(str, bbox)) + ",EPSG:4326"}
    return get_json(WFS, params)["features"]


def point_in_ring(x, y, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-15) + xi:
            inside = not inside
        j = i
    return inside


def outer_rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [p[0] for p in geom["coordinates"]]
    return []


def buildings(bbox):
    prot = wfs("Asemakaavoissa_suojellut_rakennukset_alue", bbox)
    reg = wfs("Rakennukset_piste_rekisteritiedot", bbox)
    log(f"Suojellut rakennusalueet: {len(prot)}, rekisteripisteet: {len(reg)}")
    regpts = [(f["geometry"]["coordinates"][0], f["geometry"]["coordinates"][1], f["properties"]) for f in reg if f.get("geometry")]
    # Ruudukkoindeksi (n. 50 m ruudut), jotta koko Helsingin aineiston yhdistäminen on nopeaa
    G = 0.001
    grid = {}
    for rp in regpts:
        grid.setdefault((int(rp[0] / G), int(rp[1] / G)), []).append(rp)

    def candidates(ring):
        xs = [c[0] for c in ring]
        ys = [c[1] for c in ring]
        for gx in range(int(min(xs) / G), int(max(xs) / G) + 1):
            for gy in range(int(min(ys) / G), int(max(ys) / G) + 1):
                yield from grid.get((gx, gy), [])
    by_key = {}
    for f in prot:
        p = f["properties"]
        rings = outer_rings(f["geometry"] or {"type": "x"})
        if not rings:
            continue
        ring = max(rings, key=len)
        cx = sum(c[0] for c in ring) / len(ring)
        cy = sum(c[1] for c in ring) / len(ring)
        r = next((rp for rr in rings for (x, y, rp) in candidates(rr) if point_in_ring(x, y, rr)), None)
        addr = p.get("osoite") or (r and f"{r.get('katunimi_suomi')} {r.get('osoitenumero') or ''}".strip())
        key = addr or p.get("pys_raknro") or str(f.get("id"))
        if key in by_key:
            continue
        year = None
        if r and r.get("c_valmpvm"):
            year = int(r["c_valmpvm"][:4])
        expl = "".join(p.get(k) or "" for k in ["kaavaselitys", "kaavaselitys2", "kaavaselitys3", "kaavaselitys4", "kaavaselitys5", "kaavaselitys6"]).strip()
        expl = re.sub(r"\s+", " ", expl)
        mark = p.get("s_merk")
        facts = []
        basics = []
        if year:
            basics.append(f"valmistunut {year}")
        if r and r.get("i_kerrlkm"):
            basics.append(f"kerroksia {r['i_kerrlkm']}")
        if basics:
            facts.append({"text": "Rakennus " + ", ".join(basics) + ".", "source": "rakennusrekisteri"})
        if mark:
            t = f"Asemakaavan suojelumerkintä {mark}"
            t += f", kaava {p.get('kaava')}" if p.get("kaava") else ""
            facts.append({"text": t + (f": {expl}" if expl else "."), "source": "asemakaava"})
        tags = ["Rakennusperintö"]
        if era(year):
            tags.append(era(year))
        sources = {"asemakaava": {"name": "Helsingin kaupunki: asemakaavoissa suojellut rakennukset", "url": "https://kartta.hel.fi/", "license": HKI_LICENSE}}
        if r:
            sources["rakennusrekisteri"] = {"name": "Helsingin kaupunki: rakennusrekisteri (rakennukset, pisteet)", "url": "https://kartta.hel.fi/", "license": HKI_LICENSE}
        by_key[key] = {
            "id": "bld-" + slug(key), "type": "rakennus",
            "name": addr or "Suojeltu rakennus", "lat": round6(cy), "lon": round6(cx), "address": addr, "year": year,
            "vtj_prt": r and r.get("c_vtj_prt"), "protection": mark, "tags": tags, "facts": facts,
            "links": [{"label": "Kaupungin karttapalvelu", "url": f"https://kartta.hel.fi/?setlanguage=fi&e={r['i_ekoord']}&n={r['i_nkoord']}&r=2" if r and r.get("i_ekoord") else "https://kartta.hel.fi/"}],
            "sources": sources,
        }
    pois = list(by_key.values())
    log(f"Suojellut rakennukset (osoitteittain): {len(pois)}")
    return pois


def merge_named_buildings(named, blds):
    """Jos museo tai kirkko on samassa rakennuksessa (sama pysyvä rakennustunnus),
    liitetään rakennustiedot sen yhteyteen eikä rakennusta näytetä erikseen."""
    by_prt = {b["vtj_prt"]: b for b in blds if b.get("vtj_prt")}
    used = set()
    for n in named:
        b = by_prt.get(n.get("vtj_prt"))
        if not b:
            continue
        used.add(b["id"])
        n["facts"] += b["facts"]
        n["sources"].update(b["sources"])
        n["year"] = n["year"] or b["year"]
        n["protection"] = b.get("protection")
        for t in b["tags"]:
            if t not in n["tags"]:
                n["tags"].append(t)
    return [b for b in blds if b["id"] not in used]


# ---------------------------------------------------------------- Finna
def license_ok(lic):
    lic = (lic or "").strip()
    return any(lic == ok or lic.startswith(ok + " ") for ok in OPEN_IMAGE_LICENSES)


def parse_point(s):
    m = re.match(r"POINT\s*\(\s*([-\d.]+)\s+([-\d.]+)\s*\)", s or "")
    return (float(m.group(1)), float(m.group(2))) if m else None


def finna_photos(bbox):
    minx, miny, maxx, maxy = bbox
    photos, page = [], 1
    fields = ["id", "title", "year", "images", "imageRights", "geoLocations", "nonPresenterAuthors", "buildings", "subjects"]
    while page <= 20:
        params = {
            "lookfor": "", "type": "AllFields", "limit": 100, "page": page, "lng": "fi",
            "filter[]": [f'location_geo:"IsWithin(ENVELOPE({minx},{maxx},{maxy},{miny}))"', '~format:"0/Image/"'],
            "field[]": fields,
        }
        data = get_json(FINNA, params)
        recs = data.get("records", [])
        if page == 1:
            log(f"Finna: osumia {data.get('resultCount')}")
        for r in recs:
            rights = r.get("imageRights") or {}
            lic = rights.get("copyright")
            if not r.get("images") or not license_ok(lic):
                continue
            pts = [parse_point(g) for g in r.get("geoLocations", [])]
            pts = [p for p in pts if p and minx <= p[0] <= maxx and miny <= p[1] <= maxy]
            if not pts:  # vain pistemäiset sijainnit kelpaavat (aluerajaus on liian epätarkka)
                continue
            authors = [a.get("name") for a in r.get("nonPresenterAuthors", []) if a.get("name")]
            org = (r.get("buildings") or [{}])[0].get("translated")
            img = r["images"][0]
            photos.append({
                "lon": round6(pts[0][0]), "lat": round6(pts[0][1]), "title": r.get("title"), "year": r.get("year"),
                "author": ", ".join(authors) or None, "organisation": org, "license": lic,
                "image": "https://api.finna.fi" + img if img.startswith("/") else img,
                "record": f"https://www.finna.fi/Record/{urllib.parse.quote(r['id'])}",
            })
        if len(recs) < 100:
            break
        page += 1
        time.sleep(0.5)
    log(f"Finna: avoimesti lisensoituja, pistesijainnillisia kuvia {len(photos)}")
    return photos


def dist_m(a_lat, a_lon, b_lat, b_lon):
    kx = 111320 * math.cos(math.radians((a_lat + b_lat) / 2))
    return math.hypot((a_lon - b_lon) * kx, (a_lat - b_lat) * 110540)


def attach_photos(pois, photos, max_m=40, per_poi=3):
    n = 0
    for ph in photos:
        best = min(pois, key=lambda p: dist_m(p["lat"], p["lon"], ph["lat"], ph["lon"]), default=None)
        if not best or dist_m(best["lat"], best["lon"], ph["lat"], ph["lon"]) > max_m:
            continue
        lst = best.setdefault("photos", [])
        if len(lst) < per_poi:
            lst.append(ph)
            n += 1
            if "Vanhat valokuvat" not in best["tags"]:
                best["tags"].append("Vanhat valokuvat")
            best["sources"]["finna"] = {"name": "Finna.fi", "url": "https://www.finna.fi/", "license": "kuvakohtainen, ks. kuva"}
    log(f"Finna-kuvia liitetty kohteisiin: {n}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--area", default="helsinki", choices=AREAS)
    ap.add_argument("--out", default="data/kohteet.json")
    ap.add_argument("--no-finna", action="store_true")
    ap.add_argument("--buildings-before", type=int, default=1900,
                    help="suojelluista rakennuksista otetaan mukaan vain ennen tätä vuotta valmistuneet (0 = kaikki)")
    ap.add_argument("--keep-photos", action="store_true", help="jos Finna ei vastaa, säilytä aiemman tiedoston kuvat")
    a = ap.parse_args()
    area = AREAS[a.area]
    bbox = area["bbox"]

    art = public_art(bbox)
    museums = places(bbox, 961, "museo", "Museot")
    churches = places(bbox, 314, "kirkko", "Kirkot")
    blds = buildings(bbox)
    blds = merge_named_buildings(museums + churches, blds)
    if a.buildings_before:
        blds = [b for b in blds if b["year"] and b["year"] < a.buildings_before]
        log(f"Rakennuksia valmistunut ennen vuotta {a.buildings_before}: {len(blds)}")
    pois = art + museums + churches + blds

    status = {"finna": "ohitettu"}
    if not a.no_finna:
        try:
            attach_photos(pois, finna_photos(bbox))
            status["finna"] = "ok"
        except Exception as e:  # noqa: BLE001
            log(f"Finna-haku epäonnistui: {e}")
            status["finna"] = "epäonnistui"
            if a.keep_photos:
                try:
                    old = {p["id"]: p for p in json.load(open(a.out, encoding="utf-8"))["pois"]}
                    for p in pois:
                        o = old.get(p["id"])
                        if o and o.get("photos"):
                            p["photos"] = p.get("photos", []) + [x for x in o["photos"] if x.get("source") != "Palvelukartta"]
                            p["tags"].append("Vanhat valokuvat")
                            p["sources"]["finna"] = o["sources"].get("finna")
                except FileNotFoundError:
                    pass

    # Säilytetään aiempi Wikidata-yhdistäminen (tools/link_wikidata.py), jos sitä ei ajeta uudelleen.
    try:
        old = {p["id"]: p for p in json.load(open(a.out, encoding="utf-8"))["pois"]}
        for p in pois:
            o = old.get(p["id"])
            if o and o.get("wikidata"):
                p["wikidata"] = o["wikidata"]
                p["links"] = p.get("links", []) + [l for l in o.get("links", []) if l.get("label") == "Wikidata"]
    except (FileNotFoundError, KeyError, ValueError):
        pass

    for p in pois:
        p.pop("vtj_prt", None)
        if not p.get("photos"):
            p.pop("photos", None)
    pois.sort(key=lambda p: p["id"])
    out = {
        "generated": date.today().isoformat(), "area": area, "status": status,
        "tags": ["Julkinen taide", "Veistokset", "Muistomerkit", "Rakennusperintö", "Museot", "Kirkot", "Vanhat valokuvat"] + [t for _, t in ERA_TAGS],
        "pois": pois,
    }
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    log(f"Valmis: {len(pois)} kohdetta -> {a.out}")


if __name__ == "__main__":
    main()
