#!/usr/bin/env python3
"""File rechecked ranks 5001-10000 trust pages into the register.

Reads the vetted shard, the live re-GET cache, and the current catalog.
Writes data/enriched.json, site/data/enriched.json, and
data/render/top10k-ranks-5001-10000.json. Run build_pages.py after this.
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

SHARD = Path("/cursor/stores/bot/opentrust-top10k/ranks-5001-10000.json")
if not SHARD.exists():
    SHARD = Path(
        "/cursor/stores/store-70bebdad-8638-4170-8680-eb5f75bd0cd6/"
        "opentrust-top10k/ranks-5001-10000.json"
    )
FETCH = Path("/tmp/top10k-fetch")
HTML = Path("/tmp/top10k-html")
ENRICHED = ROOT / "data" / "enriched.json"
SITE_ENRICHED = ROOT / "site" / "data" / "enriched.json"
RENDER = ROOT / "data" / "render" / "top10k-ranks-5001-10000.json"

DROP = {
    "vidyard": "Re-GET returned 403 Cloudflare challenge.",
    "pixai": "Re-GET returned 403.",
    "carvana": "Re-GET returned 403 Cloudflare challenge.",
    "bell-aliant": "Bell Support security and privacy is consumer scam advice.",
    "titan": "Re-GET returned 429.",
    "phonepe": "PhonePe Trust and Safety is consumer fraud advice.",
    "hyros": "Re-GET returned 403 Cloudflare challenge.",
    "keplr": "Keplr wallet recovery-phrase FAQ, not a company security file.",
    "arm": "Re-GET returned 403 Access Denied.",
    "bluecore": "Re-GET returned 403 Cloudflare challenge.",
    "interpals": "InterPals security path has almost no company disclosure.",
    "dimensions": "Re-GET returned 403. Digital Science is already sourced.",
    "merrill-lynch": "Merrill consumer How We Protect You page.",
    "talent-com": "Re-GET returned 403 Cloudflare block.",
    "articulate": "Re-GET returned 403 Cloudflare challenge.",
    "jobber": "Re-GET returned 403 Cloudflare challenge.",
    "sbicard": "Re-GET failed TLS.",
    "schneider-electric": "Resource Advisor product flipbook, not a Schneider Electric trust file.",
    "lansweeper": "Re-GET returned 403 human-verification challenge.",
    "infoq": "InfoQ Trust is a news topic listing.",
    "nuance-communications": "Microsoft Learn SpeechKit admin docs. Access note says authorization is required.",
    "tgoyemek": "Trendyol Go shopping page with consumer safety tips.",
    "fravega": "Fravega shopping search for security products.",
    "devin": "Devin Security product marketing.",
    "telenor": "Telenor VDP returned a JS shell.",
    "mist": "Re-GET returned 403 Cloudflare challenge.",
    "halara": "Re-GET returned 403.",
    "agencybloc": "Re-GET returned 403 WAF block.",
    "eagle-eye-networks": "trust.eagleeyenetworks.com opened a camera VMS demo login.",
    "learnosity": "Re-GET returned 403 Cloudflare challenge.",
    "rockwell-automation": "Re-GET returned 403 Access Denied.",
    "purchasely": "Re-GET returned 403 Cloudflare challenge.",
    "vlex": "vlex.com/security is the Clio Vincent page. Clio is already sourced.",
    "heap": "Re-GET returned 403 Cloudflare challenge.",
    "hsbc-technology-india": "HSBC India consumer Security Centre.",
    "stocrm": "Re-GET failed TLS.",
    "bixberry": "Bixberry product privacy marketing.",
    "pacvue": "Re-GET returned 403 Cloudflare challenge.",
    "route": "trust.route.com returned a loading shell.",
    "national-association-of-realtors": "NAR member education toolkit, not a company trust file.",
    "hikvision": "Re-GET returned a captcha challenge with no readable content.",
    "muckrack": "Re-GET returned 403 Cloudflare challenge.",
    "sharechat": "security.sharechat.com returned a JS shell.",
    "ally": "Ally consumer Security Center.",
    "bring-a-trailer": "Bring a Trailer customer scam guidance.",
    "whop": "Whop user community page named Security.",
    "cambium-networks": "Re-GET returned 403 Cloudflare challenge.",
    "cibc": "CIBC consumer privacy and security hub.",
    "asapp": "Re-GET returned 403 Cloudflare challenge.",
    "portswigger": "Re-GET returned 403 Cloudflare challenge.",
    "tidio": "Re-GET returned 403 Cloudflare challenge.",
    "webshare": "Webshare compliance policy is acceptable-use, not a security file.",
    "tatum": "Re-GET returned 403 Cloudflare challenge.",
    "cash": "Cash App Security is consumer fraud and account-safety advice.",
    "facepunch": "Facepunch security path has almost no company disclosure.",
    "simply-com": "Simply.com Trust Center is a DPA and privacy hub.",
    "nordpass": "trust.nordpass.com returned a JS shell with no security text.",
    "vesync-store": "security.vesync.com returned a JS shell with no security text.",
    "vibe": "trust.vibe.co returned a JS shell with no security text.",
    "olo": "Re-GET returned 403 Cloudflare challenge.",
}

SKIP_MARKS = {"GDPR", "CCPA", "DORA", "NIS2", "PIPEDA", "LGPD", "EU-US DPF"}
IN_PROGRESS = re.compile(
    r"in[- ]progress|pursuing|planned|coming soon|not yet|preparing for|"
    r"underway|in process|does not currently hold",
    re.I,
)
THIRD_PARTY = re.compile(
    r"data centers?|cloud service provider|both providers are certified|"
    r"aws.?s infrastructure|google cloud platform|cloudflare is|"
    r"with acronis|host(?:ed|ing) in iso|certified data centers|"
    r"stripe .{0,40}pci|pci dss \(via stripe\)|covered by your own environment|"
    r"soc 2 compliant data centers|utilize soc 2 compliant|"
    r"third-party cloud|providers are certified|our data center provider|"
    r"linode/akamai and aws|facilities are compliant|"
    r"critical vendors are required|iso 27001 data centers|"
    r"riversand technologies",
    re.I,
)
PORTAL_HOST = re.compile(
    r"(vanta\.com|secureframe\.com|conveyor\.com|hypercomply\.com|sprinto\.com)",
    re.I,
)
DENY_MARKS = {
    "stamped": {"SOC 2", "ISO 27001", "PCI DSS"},
    "loilonote": {"ISO 27001", "ISO 27017", "ISO 27018"},
    "intermedia": {"SOC 1", "SOC 1 Type II", "SOC 2", "SOC 2 Type II", "SOC 3", "HIPAA"},
    "survicate": {"ISO 42001", "HIPAA", "PCI DSS"},
    "teachable": {"SOC 2 Type I", "ISO 27001"},
    "adapty": {"ISO 27001"},
    "pingdom-com": {"HIPAA"},
    "betterstack": {"ISO 27001", "HIPAA"},
    "bugfender": {"HIPAA", "CSA STAR"},
    "convertio": {"ISO 27001"},
    "groups": {"SOC 2 Type II"},
    "staffbase": {"SOC 2", "SOC 2 Type II"},
    "superops": {
        "SOC 1", "SOC 3", "ISO 27017", "ISO 27018", "PCI DSS", "FedRAMP",
    },
    "earn": {"SOC 3", "ISO 42001", "HIPAA", "PCI DSS"},
    "fujifilm": {"ISO 27001"},
    "shoplazza": {"ISO 27001"},
    "telkomsel": {"ISO 27001"},
    "frame-io": {"ISO 27001"},
    "airdroid": {"HIPAA"},
    "syndigo": {"ISO 27001"},
    "spiceworks-inc": {"SOC 2"},
    "eyefinity": {"HIPAA"},
    "centene": {"HIPAA"},
    "abbott-laboratories": {"ISO 27001", "HIPAA"},
}
QUOTE_OVERRIDE = {
    "teachable": "Teachable SOC 2 Type II accreditation.",
    "superops": "Sensitive data is handled with SOC II Type 2, GDPR, ISO 27001, and HIPAA compliance.",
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
            continue
        if quote and THIRD_PARTY.search(quote):
            continue
        token = norm_blob(mark).replace(" type ii", "").replace(" type i", "")
        token = token.replace(" type 2", "").replace(" type 1", "")
        if norm_blob(mark) not in blob and token not in blob:
            continue
        # Keep the mark when any live window is a hold, not a nearby third-party mention.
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
    quote = QUOTE_OVERRIDE.get(slug) or " ".join(dict.fromkeys(quotes))[:500]
    quote = quote.replace("\u2014", ", ").replace("\u2013", "-")
    return keep, quote


def summary_for(marks: list[str]) -> str:
    if not marks:
        return "Official page on file."
    return "Official page on file. Marks cited from public HTML: " + ", ".join(marks) + "."


def apply_page(
    row: dict,
    url: str,
    marks: list[str],
    *,
    is_new: bool,
    name: str,
    domain: str,
    slug: str,
    rank: int,
) -> None:
    kind = page_kind(url)
    if is_new:
        row.clear()
        row.update({
            "rank": rank,
            "name": name,
            "slug": slug,
            "domain": domain,
            "found": True,
            "trust_url": url,
            "final_url": url,
            "vendor": "unknown",
            "title": "",
            "probed": 1,
            "source": url,
            "summary": summary_for(marks),
            "list": "tranco-top-10k",
            "certs": list(marks),
            "links": {kind: url},
            "subprocessors": [],
        })
    else:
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


def default_drop_reason(slug: str, rec: dict) -> str:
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


def main() -> None:
    shard = load_json(SHARD, {})
    enr = load_json(ENRICHED, {})
    companies = list(enr.get("companies") or [])
    by_slug = {c["slug"]: c for c in companies if c.get("slug")}
    next_rank = max((c.get("rank") or 0) for c in companies) + 1

    filed = []
    dropped = []
    dedupe = [
        "No ranks 5001-10000 slug, domain, or name overlapped the ranks 1-1000 or 1001-5000 shards.",
        "`bell-aliant` dropped. Live page is consumer scam advice. Source-empty `bell-aliant` and `bell-canada` stay unchanged.",
        "`everpure` filled existing source-empty `everpure` on `purestorage.com`.",
        "`vlex` dropped. Live page is Clio Vincent security. `clio` is already sourced.",
        "`dimensions` dropped on 403. `digital-science` is already sourced at the same URL.",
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
                "reason": default_drop_reason(slug, rec),
            })
            continue
        if (rec.get("text_len") or 0) < 80 and not portal_ok:
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": default_drop_reason(slug, rec),
            })
            continue

        existing = by_slug.get(slug)
        url = rec.get("final_url") or row.get("final_url") or row.get("trust_url")
        marks, quote = live_marks(slug, row, url)

        if existing and existing.get("found") and (existing.get("trust_url") or existing.get("final_url")):
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": f"Already sourced as `{slug}`.",
            })
            continue

        if existing:
            action = "fill"
        else:
            action = "new"

        if action == "fill":
            target = existing
            apply_page(
                target, url, marks, is_new=False,
                name=target.get("name") or row["name"],
                domain=target.get("domain") or row["domain"],
                slug=slug, rank=target.get("rank") or 0,
            )
        else:
            target = {}
            apply_page(
                target, url, marks, is_new=True,
                name=row["name"], domain=row["domain"],
                slug=slug, rank=next_rank,
            )
            next_rank += 1
            companies.append(target)
            by_slug[slug] = target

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
            "action": action,
            "company": target.get("name") or row["name"],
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
        "new": sum(1 for x in filed if x["action"] == "new"),
        "fill": sum(1 for x in filed if x["action"] == "fill"),
    }
    write_json(RENDER, {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "shard": "ranks-5001-10000",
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
