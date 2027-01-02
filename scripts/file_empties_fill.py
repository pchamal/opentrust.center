#!/usr/bin/env python3
"""File rechecked source-empty trust pages outside the Tranco top 10,000.

Reads the vetted empties-fill shard, the live re-GET cache, and the current
catalog. Writes data/enriched.json, site/data/enriched.json, and
data/render/empties-fill.json. Run build_pages.py after this.

Every filed row is a fill of an existing source-empty slug. The cited public
source URL stays on the file. Marks are filed only when the row quote names
the hold and the live page still names it. Known-portal pages are URL-only.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from marks import apply_supersede  # noqa: E402
from merge_render import rescore  # noqa: E402
from verify_empty_files import page_kind  # noqa: E402

SHARD = Path("/cursor/stores/bot/opentrust-top10k/empties-fill.json")
if not SHARD.exists():
    SHARD = Path(
        "/cursor/stores/store-70bebdad-8638-4170-8680-eb5f75bd0cd6/"
        "opentrust-top10k/empties-fill.json"
    )
FETCH = Path("/tmp/empties-fetch")
HTML = Path("/tmp/empties-html")
ENRICHED = ROOT / "data" / "enriched.json"
SITE_ENRICHED = ROOT / "site" / "data" / "enriched.json"
RENDER = ROOT / "data" / "render" / "empties-fill.json"

DROP = {
    "ltx": "Re-GET returned 403 Cloudflare challenge.",
    "24slides": "Re-GET returned 403 security verification wall.",
    "act-on": "Re-GET returned 403 Cloudflare challenge.",
    "akeneo": "Re-GET returned 403 Cloudflare challenge.",
    "alida": "Re-GET returned 403 Cloudflare challenge.",
    "allego": "Re-GET returned 403 Cloudflare challenge.",
    "aprimo": "Re-GET returned 403 Cloudflare challenge.",
    "black-duck-software": "Re-GET returned 403 Cloudflare challenge.",
    "blackpoint-cyber": "Re-GET returned 403 Cloudflare challenge.",
    "cantaloupe-inc": "Re-GET returned 403 Cloudflare challenge.",
    "catalant": "Re-GET returned 403 Cloudflare challenge.",
    "ccc-intelligent-solutions": "Re-GET returned 403 Cloudflare challenge.",
    "devrev": "Re-GET returned 403 Cloudflare challenge.",
    "escholar": "Re-GET returned 403 Cloudflare challenge.",
    "glow": "Re-GET returned 403 Cloudflare challenge.",
    "hacken": "Re-GET returned 403 Cloudflare challenge.",
    "highspot": "Re-GET returned 403 Cloudflare challenge.",
    "iconics": "Re-GET returned 403 Cloudflare challenge.",
    "intapp": "Re-GET returned 403 Cloudflare challenge.",
    "kayako": "Re-GET returned 403 Cloudflare challenge.",
    "keka": "Re-GET returned 403 Cloudflare challenge.",
    "lancedb": "Re-GET returned 403 Cloudflare challenge.",
    "livetiles": "Re-GET returned 403 Cloudflare challenge.",
    "mentimeter": "Re-GET returned 403 Cloudflare challenge.",
    "micro1": "Re-GET returned 403 Cloudflare challenge.",
    "pandora-fms": "Re-GET returned 403 Cloudflare challenge.",
    "pathguide-technologies": "Re-GET returned 403 Cloudflare challenge.",
    "printcomm": "Re-GET returned 403 Cloudflare challenge.",
    "procure-ai": "Re-GET returned 403 Cloudflare challenge.",
    "redwood-software": "Re-GET returned 403 Cloudflare challenge.",
    "resco": "Re-GET returned 403.",
    "securonix": "Re-GET returned 403 Cloudflare challenge.",
    "seekda": "Re-GET returned 403 Cloudflare challenge.",
    "supermoney": "Re-GET returned 403 Cloudflare challenge.",
    "thetaray": "Re-GET returned 403 Cloudflare challenge.",
    "vectra-ai": "Re-GET returned 403 Cloudflare challenge.",
    "windsurf": "Re-GET returned 403 Cloudflare challenge.",
    "cyngn": "Re-GET returned 403 Cloudflare challenge.",
    "ameriprise-financial": "Ameriprise Privacy, Security and Fraud Center is consumer scam advice.",
    "lloyd-s-list-intelligence": "trust.lloydslistintelligence.com is an UpGuard Trust Center.",
    "iboss": "iboss compliance path returned a JS shell with no security text.",
    "oneplus": "security.oneplus.com returned a JS shell with no security text.",
    "bluespice": "BlueSpice helpdesk wiki, not a company trust or security file.",
    "josh-ai": "josh.ai/trust bounced to the product homepage.",
    "waystar": "Waystar Conveyor portal asks for a work email before any trust text.",
    "eway": "Eway security and fraud protection is payment product marketing.",
    "freetrade": "Freetrade keeping-you-safe is consumer account-safety advice.",
    "n26": "N26 Security is consumer banking advice.",
    "kuda-bank": "Kuda Security is consumer account-safety advice.",
    "northern-trust": "Northern Trust Security Center is client account-safety advice.",
    "t-rowe-price": "T. Rowe Price Online Security Measures is consumer login advice.",
    "truist-financial": "Truist fraud and security is consumer secure-banking advice.",
    "sendwave": "Sendwave Security is consumer transfer-safety advice.",
    "xoom": "Xoom online security and privacy is consumer account advice.",
    "webmoney": "WebMoney Security is consumer purse-safety advice.",
    "marq": "Marq product page. ISO 27001 on the page is the AWS host.",
    "arbitersports": "Arbiter Registration data-security page is product marketing.",
    "generalist-ai": "Generalist security path has almost no company disclosure.",
    "ingenu": "Ingenu RPMA security is product marketing.",
    "peloton-technology": "Peloton PlatoonPro security is product marketing.",
    "explo": "Explo security path has almost no company disclosure.",
    "integral-ad-science": "IAS trust center landing is media-quality marketing and news.",
}

SKIP_MARKS = {"GDPR", "CCPA", "DORA", "NIS2", "PIPEDA", "LGPD", "EU-US DPF"}
IN_PROGRESS = re.compile(
    r"in[- ]progress|pursuing|planned|coming soon|not yet|preparing for|"
    r"underway|in process|does not currently hold|working toward",
    re.I,
)
THIRD_PARTY = re.compile(
    r"data centers?|cloud service provider|both providers are certified|"
    r"aws.?s infrastructure|google cloud platform|cloudflare is|"
    r"with acronis|host(?:ed|ing) in iso|certified data centers|"
    r"stripe .{0,40}pci|pci dss \(via stripe\)|covered by your own environment|"
    r"soc 2 compliant data centers|utilize soc 2 compliant|"
    r"third-party cloud|providers are certified|our data center provider|"
    r"aws maintains|hosting facilities|cloud provider is certified|"
    r"stripe also|payment platforms|based on the iso 27001",
    re.I,
)
PORTAL_HOST = re.compile(
    r"(vanta\.com|secureframe\.com|conveyor\.com|hypercomply\.com|sprinto\.com|"
    r"safebase\.io|drata\.com)",
    re.I,
)
DENY_MARKS = {
    "consensys": {"SOC 2 Type II"},
    "jobvite": {"SOC 2 Type II", "ISO 27001", "PCI DSS"},
    "myob": {"ISO 27001", "PCI DSS"},
    "qoria": {"ISO 27001", "PCI DSS"},
    "phorest": {"PCI DSS"},
    "tradeshift": {"ISO 27001"},
    "rightscale": {"SOC 1"},
    "zipbooks": {"PCI DSS"},
    "fromerica": {"CSA STAR"},
    "mass-analytics": {"CSA STAR"},
    "perspectum": {"HIPAA"},
}


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text())


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def is_portal(row: dict, url: str) -> bool:
    if (row.get("classification") or "") == "managed_portal":
        return True
    host = re.sub(r"^https?://", "", url or "").split("/", 1)[0].lower()
    html_path = HTML / f"{row.get('slug')}.html"
    html = html_path.read_text(errors="replace") if html_path.exists() else ""
    if PORTAL_HOST.search(host) or PORTAL_HOST.search(html[:8000]):
        return True
    return False


def norm_blob(text: str) -> str:
    text = (text or "").lower()
    text = text.replace("iso/iec", "iso").replace("iso ", "iso ")
    text = re.sub(r"iso[\s/_-]*", "iso ", text)
    text = re.sub(r"soc[\s/_-]*", "soc ", text)
    text = re.sub(r"pci[\s/_-]*dss", "pci dss", text)
    return text


def quote_marks(row: dict) -> list[tuple[str, str]]:
    out = []
    seen = set()
    for item in row.get("mark_evidence") or []:
        mark = (item.get("mark") or "").strip()
        quote = (item.get("quote") or "").strip()
        if not mark or mark in seen:
            continue
        seen.add(mark)
        out.append((mark, quote))
    if not out:
        for mark in row.get("certs") or []:
            if mark and mark not in seen:
                seen.add(mark)
                out.append((mark, ""))
    return out


def live_marks(slug: str, row: dict, url: str) -> tuple[list[str], str]:
    if is_portal(row, url):
        return [], ""
    html_path = HTML / f"{slug}.html"
    txt_path = HTML / f"{slug}.txt"
    html = html_path.read_text(errors="replace") if html_path.exists() else ""
    text = txt_path.read_text(errors="replace") if txt_path.exists() else ""
    blob = norm_blob(f"{text} {html}")
    keep = []
    quotes = []
    denied = DENY_MARKS.get(slug) or set()
    for mark, quote in quote_marks(row):
        if mark in SKIP_MARKS or mark in denied:
            continue
        if quote and IN_PROGRESS.search(quote):
            qblob = norm_blob(quote)
            mark_at = qblob.find(norm_blob(mark))
            prog = IN_PROGRESS.search(qblob)
            mark_end = mark_at + len(norm_blob(mark))
            if mark_at < 0 or (prog and 0 <= prog.start() - mark_end < 20):
                continue
        if quote and THIRD_PARTY.search(quote):
            continue
        token = norm_blob(mark).replace(" type ii", "").replace(" type i", "")
        token = token.replace(" type 2", "").replace(" type 1", "")
        if norm_blob(mark) not in blob and token not in blob:
            continue
        window_ok = False
        needle = norm_blob(mark) if norm_blob(mark) in blob else token
        start = 0
        while True:
            idx = blob.find(needle, start)
            if idx < 0:
                break
            window = blob[max(0, idx - 80): idx + 80]
            bad = bool(IN_PROGRESS.search(window) or THIRD_PARTY.search(window))
            if "?" in window and "certified" not in window and "compliant" not in window:
                bad = True
            if not bad:
                window_ok = True
                break
            start = idx + len(needle)
        if not window_ok:
            continue
        keep.append(mark)
        if quote:
            quotes.append(quote)
    upgraded = []
    for mark in keep:
        if mark == "SOC 1" and re.search(r"soc\s*1(?:\s*/\s*2)?\s*type\s*(?:ii|2)", blob):
            mark = "SOC 1 Type II"
        if mark == "SOC 2" and re.search(r"soc\s*2\s*\(?\s*type\s*(?:ii|2)|soc\s*ii\s*type\s*2", blob):
            mark = "SOC 2 Type II"
        upgraded.append(mark)
    keep = apply_supersede(upgraded)
    quote = " ".join(dict.fromkeys(quotes))[:500]
    quote = quote.replace("\u2014", ", ").replace("\u2013", "-")
    return keep, quote


def summary_for(marks: list[str]) -> str:
    if not marks:
        return "Official page on file."
    return "Official page on file. Marks cited from public HTML: " + ", ".join(marks) + "."


def apply_page(row: dict, url: str, marks: list[str]) -> None:
    kind = page_kind(url)
    row["found"] = True
    row["trust_url"] = url
    row["final_url"] = url
    row["vendor"] = row.get("vendor") or "unknown"
    links = dict(row.get("links") or {})
    links[kind] = url
    row["links"] = links
    if marks:
        row["certs"] = apply_supersede(list(row.get("certs") or []) + marks)
    row["summary"] = summary_for(row.get("certs") or [])
    if not row.get("source"):
        row["source"] = url
    rescore(row)


def default_drop_reason(rec: dict) -> str:
    if rec.get("is_pdf"):
        return "Source is a PDF."
    status = rec.get("status") or 0
    if status != 200:
        err = rec.get("error") or f"HTTP {status}"
        return f"Re-GET returned {status or err}."
    if (rec.get("text_len") or 0) < 80:
        return "200 JS shell with no security text."
    return "Live page is not a first-party or known-portal trust or security file."


def known_portal_ok(row: dict, rec: dict) -> bool:
    title = (rec.get("title") or "").lower()
    if rec.get("status") != 200:
        return False
    if "trust center" in title or "trust centre" in title:
        return True
    if (row.get("classification") or "") == "managed_portal" and rec.get("text_len", 0) >= 16:
        html_path = HTML / f"{row['slug']}.html"
        html = html_path.read_text(errors="replace") if html_path.exists() else ""
        return "trust center" in html.lower() or "trust centre" in html.lower()
    return False


def privacy_only(existing: dict) -> bool:
    links = existing.get("links") or {}
    if existing.get("found") or existing.get("trust_url") or existing.get("final_url"):
        return False
    keys = {k for k, v in links.items() if v}
    return bool(keys) and keys <= {"privacy"}


def already_sourced(existing: dict) -> bool:
    if not existing:
        return False
    if existing.get("found") and (existing.get("trust_url") or existing.get("final_url")):
        return True
    links = existing.get("links") or {}
    for key, url in links.items():
        if key != "privacy" and url:
            return True
    return False


def main() -> None:
    shard = load_json(SHARD, {})
    enr = load_json(ENRICHED, {})
    companies = list(enr.get("companies") or [])
    by_slug = {c["slug"]: c for c in companies if c.get("slug")}

    filed = []
    dropped = []
    dedupe = [
        "Every shard row is a fill of an existing source-empty slug.",
        "No empties-fill slug overlapped a ranks 5001-10000 filing on the open PR 394 branch.",
        "Fill rows keep the catalog domain already on file.",
        "Privacy-only links on tanla-platforms, ai-media, gmi-cloud, and cyngn stay. cyngn dropped on the live re-GET.",
    ]
    parents = []

    for row in shard.get("companies") or []:
        slug = row["slug"]
        rec = load_json(FETCH / f"{slug}.json", {})
        reason = DROP.get(slug)
        if reason:
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": reason,
            })
            continue
        portal_ok = known_portal_ok(row, rec)
        if not rec.get("ok") or rec.get("status") != 200 or rec.get("is_pdf"):
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": default_drop_reason(rec),
            })
            continue
        if (rec.get("text_len") or 0) < 80 and not portal_ok:
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": default_drop_reason(rec),
            })
            continue

        existing = by_slug.get(slug)
        if not existing:
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": f"Fill target `{slug}` is missing from the catalog.",
            })
            continue
        if already_sourced(existing) and not privacy_only(existing):
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": f"Already sourced as `{slug}`.",
            })
            continue

        url = row.get("source") or row.get("trust_url") or rec.get("final_url")
        marks, quote = live_marks(slug, row, url)
        apply_page(existing, url, marks)

        note = ""
        if row.get("parent"):
            note = f"Parent host {row['parent']}."
            parents.append(
                f"{row['name']} (`{slug}`) source is on `{row['parent']}`."
            )
        if is_portal(row, url):
            note = (note + " Known portal. URL only. Marks unread.").strip()
            marks = []
            quote = ""
        filed.append({
            "action": "fill",
            "company": existing.get("name") or row["name"],
            "slug": slug,
            "source_url": url,
            "marks": marks,
            "quote": quote,
            "note": note,
        })

    enr["companies"] = companies
    write_json(ENRICHED, enr)
    write_json(SITE_ENRICHED, enr)

    counts = {
        "new": 0,
        "fill": len(filed),
    }
    write_json(RENDER, {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "shard": "empties-fill",
        "filed": filed,
        "counts": counts,
        "dropped": dropped,
        "dedupe": dedupe,
        "parents": parents,
    })
    missing = [
        c["slug"] for c in shard.get("companies") or []
        if c["slug"] not in {x["slug"] for x in filed} and c["slug"] not in DROP
    ]
    print(json.dumps({
        "filed": len(filed),
        **counts,
        "dropped": len(dropped),
        "missing_decision": missing,
        "marks": {x["slug"]: x["marks"] for x in filed if x["marks"]},
    }, indent=2))


if __name__ == "__main__":
    main()
