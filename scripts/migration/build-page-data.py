#!/usr/bin/env python3
"""Turn the captured legacy pages (migration/content/*.json) into structured
page data for Astro (src/data/pages/*.json) and download the legacy images
they reference into src/assets/legacy/ so Astro can optimise them.

Legacy images are placeholders: the brand team will supply hi-res assets.
Re-run safely: existing image files are not downloaded again.

Usage: python3 scripts/migration/build-page-data.py
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "migration" / "content"
OUT = ROOT / "src" / "data" / "pages"
ASSETS = ROOT / "src" / "assets" / "legacy"
UA = "Mozilla/5.0 (compatible; cheers-migration/1.0)"

NOISE = {
    "beranda", "home", "see on instagram", "pelajari lebih lanjut", "learn more",
    "pelajari lagi", "explore more", "berlangganan sekarang", "subscribe now",
}


def asset_name(url: str) -> str:
    name = urllib.parse.unquote(urllib.parse.urlparse(url).path.rsplit("/", 1)[-1])
    stem, _, ext = name.rpartition(".")
    stem = re.sub(r"-[A-Za-z0-9_-]{8}$", "", stem)  # drop Vite hash suffix
    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    return f"{stem}.{ext.lower()}"


def fetch(url: str, group: str) -> str | None:
    """Download url into src/assets/legacy/<group>/; returns the path relative to src/assets."""
    if not url.startswith("http"):
        return None
    dest = ASSETS / group / asset_name(url)
    rel = dest.relative_to(ROOT / "src" / "assets").as_posix()
    if dest.exists() and dest.stat().st_size > 0:
        return rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                dest.write_bytes(r.read())
            time.sleep(0.4)
            return rel
        except Exception as e:  # noqa: BLE001 - report and retry
            print(f"  retry {attempt + 1} {url}: {e}", file=sys.stderr)
            time.sleep(3 * (attempt + 1))
    print(f"  FAILED {url}", file=sys.stderr)
    return None


def lines_of(text: str) -> list[str]:
    return [l.strip() for l in text.replace(" ", " ").splitlines() if l.strip()]


def is_eyebrow(line: str) -> bool:
    letters = re.sub(r"[^A-Za-z]", "", line)
    return len(line) <= 48 and letters.isupper() and len(letters) > 3


def is_heading(line: str) -> bool:
    return len(line) <= 70 and not re.search(r"[.!?:;,…”\"]$", line) and not line.startswith(("“", '"'))


def parse_sections(text: str, title: str) -> dict:
    ls = lines_of(text)
    # Drop the breadcrumb ("TITLE / Beranda / Title") at the top.
    while ls and (ls[0].lower() in NOISE or ls[0].lower() == title.lower()):
        ls.pop(0)
    lead: list[str] = []
    sections: list[dict] = []
    quote = None
    pending_eyebrow = None
    for line in ls:
        low = line.lower()
        if low in NOISE:
            continue
        if line.startswith(("“", '"')) and line.rstrip().endswith(("”", '"')) and len(line) < 220:
            quote = line.strip("“”\"")
            continue
        if is_eyebrow(line):
            pending_eyebrow = line
            continue
        if is_heading(line):
            sections.append({"eyebrow": pending_eyebrow, "heading": line, "body": []})
            pending_eyebrow = None
            continue
        (sections[-1]["body"] if sections else lead).append(line)
    # Headings with no body directly followed by another heading become a subheading of the next.
    merged: list[dict] = []
    for s in sections:
        if merged and not merged[-1]["body"] and not s["eyebrow"]:
            prev = merged.pop()
            s = {**s, "eyebrow": prev["eyebrow"] or prev["heading"]}
        merged.append(s)
    seen, unique = set(), []
    for s in merged:  # the legacy pages repeat some blocks verbatim
        key = (s["heading"], tuple(s["body"]))
        if key not in seen:
            seen.add(key)
            unique.append(s)
    return {"lead": lead, "sections": unique, "quote": quote}


def h1_of(src: dict, fallback: str) -> str:
    h2 = (src.get("h2") or [None])[0]
    title = src.get("title") or fallback
    return title if not h2 or h2.isupper() else h2


def legacy_page(slug: str, file: str, themes: dict | None = None) -> None:
    d = json.loads((SRC / f"{file}.json").read_text())
    images = [i for i in d["id"].get("images", []) if not i["src"].startswith("data:") and "logo-galon" not in i["src"]]
    by_alt = {}
    for img in images:
        by_alt.setdefault(img["alt"].strip().lower(), img)
    out = {"slug": slug, "legacyUrl": d["old_url"], "iframes": d["id"].get("iframes", []), "locales": {}}
    id_title = d["id"]["title"]
    hero = images[0] if images else None
    out["hero"] = {"src": fetch(hero["src"], slug), "w": hero["w"], "h": hero["h"]} if hero else None
    out["gallery"] = []
    for loc in ("id", "en"):
        src = d.get(loc) or {}
        parsed = parse_sections(src.get("text", ""), src.get("title") or id_title)
        out["locales"][loc] = {
            "title": src.get("title") or id_title,
            "description": src.get("description") or d["id"]["description"],
            "h1": h1_of(src, id_title),
            **parsed,
        }
    # Attach images to sections by matching the ID heading with the image alt text (legacy convention).
    id_sections = out["locales"]["id"]["sections"]
    used = {hero["src"]} if hero else set()
    for i, s in enumerate(id_sections):
        img = by_alt.get(s["heading"].lower())
        if img and img["src"] not in used:
            used.add(img["src"])
            ref = {"src": fetch(img["src"], slug), "w": img["w"], "h": img["h"]}
            for loc in ("id", "en"):
                secs = out["locales"][loc]["sections"]
                if i < len(secs):
                    secs[i]["image"] = ref
    for img in images:
        if img["src"] not in used:
            used.add(img["src"])
            out["gallery"].append({"src": fetch(img["src"], slug), "w": img["w"], "h": img["h"], "alt": img["alt"]})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"page {slug}: {len(id_sections)} sections, {len(out['gallery'])} gallery images")


def home() -> None:
    d = json.loads((SRC / "home.json").read_text())
    imgs = [i for i in d["id"]["images"] if i["src"].startswith("http")]
    slides = []
    for alt in ("Celebration of Life", "Cheers Alkaline", "Cheers Natural", "Cheers Galon"):
        pair = [i for i in imgs if i["alt"] == alt and "herosliders" in i["src"]]
        wide = next((i for i in pair if "23" in i["src"].rsplit("/", 1)[-1][:4]), None)
        tall = next((i for i in pair if i is not wide), None)
        slides.append({
            "label": alt,
            "wide": {"src": fetch(wide["src"], "home"), "w": wide["w"], "h": wide["h"]} if wide else None,
            "tall": {"src": fetch(tall["src"], "home"), "w": tall["w"], "h": tall["h"]} if tall else None,
        })
    testimonials = []
    text = d["id"]["text"]
    for img in [i for i in imgs if "testimonials" in i["src"]]:
        name = img["alt"]
        m = re.search(r"“([^”]+)”\s*\n" + re.escape(name) + r"\s*\n([^\n]+)", text)
        testimonials.append({
            "name": name,
            "role": m.group(2).strip().replace("&amp;", "&") if m else "",
            "quote": m.group(1).strip() if m else "",
            "photo": {"src": fetch(img["src"], "testimonials"), "w": img["w"], "h": img["h"]},
        })
    out = {"slides": slides, "testimonials": testimonials}
    (OUT / "home.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"home: {len(slides)} slides, {len(testimonials)} testimonials")


def products() -> None:
    path = ROOT / "src" / "data" / "products.json"
    items = json.loads(path.read_text())
    for p in items:
        unique = list(dict.fromkeys(p.get("legacyImages", [])))
        for i, v in enumerate(p["variants"]):
            if i < len(unique):
                v["image"] = fetch(unique[i], f"products/{p['slug']}")
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
    print("products: variant images attached")


def static_assets() -> None:
    for url, group in [
        ("https://www.saycheers.com/assets/logo-galon-BwU2TX2H.png", "brand"),
        ("https://www.saycheers.com/assets/tokopedia-DY2cA6y7.png", "brand"),
        ("https://www.saycheers.com/assets/shopee-w4xa_oCM.png", "brand"),
    ]:
        fetch(url, group)


if __name__ == "__main__":
    static_assets()
    legacy_page("brand-story", "brand-story")
    legacy_page("sustainability", "sustainability")
    legacy_page("celebration-of-life", "celebration-of-life")
    home()
    products()
