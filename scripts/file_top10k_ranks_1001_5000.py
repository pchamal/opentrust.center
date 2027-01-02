#!/usr/bin/env python3
"""File rechecked ranks 1001-5000 trust pages into the register.

Reads the vetted shard, the live re-GET cache, and the current catalog.
Writes data/enriched.json, site/data/enriched.json, and
data/render/top10k-ranks-1001-5000.json. Run build_pages.py after this.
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

SHARD = Path("/cursor/stores/bot/opentrust-top10k/ranks-1001-5000.json")
if not SHARD.exists():
    SHARD = Path(
        "/cursor/stores/store-70bebdad-8638-4170-8680-eb5f75bd0cd6/"
        "opentrust-top10k/ranks-1001-5000.json"
    )
FETCH = Path("/tmp/top10k-fetch")
HTML = Path("/tmp/top10k-html")
ENRICHED = ROOT / "data" / "enriched.json"
SITE_ENRICHED = ROOT / "site" / "data" / "enriched.json"
RENDER = ROOT / "data" / "render" / "top10k-ranks-1001-5000.json"

KEEP = {
    "synology", "ionos", "strato-ag", "bitbucket", "verizon", "informa-techtarget",
    "okx", "wp-engine", "splashtop-inc", "threatlocker", "proton-ag", "infomaniak",
    "livechat", "prezi", "starbucks", "picsart", "veeam", "avg-technologies",
    "smallpdf-com", "foursquare", "appfolio", "general-motors",
    "qnap-systems", "prudential-financial", "telstra", "rediff-com",
    "belkin", "wolfram-research", "ziggo",
    "uservoice", "overdrive-inc", "wyze-labs", "xunlei", "esri",
    "cloudx", "therap", "medal", "the-freebsd-project", "pypi", "mindbox",
    "y-combinator", "privacymanager", "insider-one", "mintegral", "signal-messenger",
    "bunny-net", "themeisle", "home-assistant", "gameanalytics", "sonos",
    "generatepress", "owasp-foundation", "thomsonreuters", "ouraring", "evernote",
    "callrail", "opencode", "swishapps", "cern", "pantheonsite", "rokt", "twingate",
    "aniview", "modrinth", "axis", "razorpay", "joomla", "bitwarden", "sanity-io",
    "codeai", "tinder", "mariadb-org", "netbird", "ripe-network-coordination-center",
    "files-com", "dev-community", "feedly", "f5-inc", "rte-ie", "zeotap", "todoist",
    "coingecko", "expo", "atera", "domaintools", "ximalaya", "higgsfield",
    "kit", "plausible-analytics", "xe", "growthbook", "gohugo", "oray",
    "bynder", "libreoffice", "localytics", "alchemy",
    "salesmartly", "openoffice", "kubernetes", "sundaysky", "eclipse-foundation",
    "termly", "seek", "roche", "syncthing", "dji-official", "wufoo",
    "illuminate-education", "n8n", "niceincontact", "impact-com",
    "rebuyengine", "expressvpn", "arin", "netgate",
    "parentsquare", "webengage", "blueconic", "model-context-protocol",
    "gentoo", "kugou", "vecteezy", "gameforge", "janeapp",
    "bolt", "obsidian", "cal-com", "hudl",
    "granicus", "lifeaiot", "kiro", "ethereum-eth-blockchain-explorer", "genially",
    "helpshift", "magnit", "phpmyadmin", "amplify", "kucoin", "airbridge",
    "rust-lang", "kalshi", "bambuser", "beehiiv", "rhombus", "coda", "onepeloton",
    "tripo3d", "govee", "kayak", "pointclickcare", "4chan",
    "harmonicsecurity", "mintt-studio", "jivo", "manus", "prismic",
    "raptive", "attentivemobile",
    "intent-iq", "verisoul", "ahrefs", "geocomply", "sardine",
    "analytics-platform-matomo", "judge", "incognia", "simpli", "granola", "celtra",
    "kde", "wireshark",
}

SLUG_MAP = {
    "f5-inc": "f5",
}

DROP = {
    "eu-com": "Live page is NORALP compliance training, not .EU.COM.",
    "screener": "Screener guide page, not a company security page.",
    "shopsy": "Re-GET returned 529.",
    "letras": "Re-GET returned 403.",
    "marks-spencer": "M&S Bank consumer fraud advice.",
    "vmware": "Broadcom SOC page is a JS shell and does not name VMware.",
    "moodle": "Re-GET returned 403.",
    "buzzfeed": "BuzzFeed user/topic page named security.",
    "ex-co": "Re-GET returned 403 Cloudflare challenge.",
    "bigcommerce": "Re-GET returned 403.",
    "ssl-com": "SSL.com Trust Anchor podcast, not a trust center.",
    "kraken": "Kraken Compliance Hub is AML education, not a trust or security page.",
    "norton": "Norton antivirus product marketing.",
    "logitech": "Logitech product compliance certification search.",
    "thousandeyes": "Re-GET returned 403.",
    "cnil": "CNIL compliance landing page, not a company trust center.",
    "namepros": "Re-GET returned 403.",
    "symantec": "Broadcom vulnerability page is a JS shell.",
    "meituan": "Meituan SRC returned almost no readable content.",
    "american-express": "Merchant PCI page. Consumer security center stays unfiled.",
    "tawk-to": "tawk.to abuse report form, not a company security page.",
    "gallup-com": "Re-GET returned 403.",
    "fanduel": "FanDuel Trust and Safety is player integrity, not a security file.",
    "metamask": "MetaMask product safety marketing.",
    "beeline": "Re-GET failed TLS.",
    "earthlink": "Re-GET returned 403.",
    "n-able": "Re-GET returned 403.",
    "ey": "EY Trust insights hub, not a company trust center.",
    "polymarket": "Polymarket prediction-market listing named security.",
    "split": "Re-GET returned 403. Harness is already sourced.",
    "laravel": "Re-GET returned 403.",
    "heise-online": "heise security news section.",
    "java": "java.com Java security help, not a company security page.",
    "wetransfer": "Re-GET returned 403.",
    "simplisafe": "SimpliSafe home-security product lander.",
    "sakura": "security.sakura.ne.jp returned an empty shell.",
    "paysafecard": "PaysafeCard consumer payment marketing.",
    "ko-fi": "Re-GET returned 403.",
    "vanguard": "Vanguard consumer Security Center.",
    "harman": "Re-GET failed TLS certificate verification.",
    "newsbreak": "NewsBreak local news page for Security, Widefield.",
    "philips": "Philips security information hub has almost no company disclosure.",
    "adobelogin": "Re-GET returned 403.",
    "rspamd": "Rspamd product homepage titled Email Security System.",
    "go": "Go language security documentation.",
    "muse": "Meta Muse product privacy page.",
    "ts": "ts.net security page is Tailscale. PR 392 files Tailscale.",
    "panda-security": "WatchGuard GDPR statement. Privacy-only parent page.",
    "mntn": "Re-GET returned 403.",
    "gumroad": "compliance.gumroad.com is an unrelated consultancy.",
    "nokia": "Nokia network-security product marketing.",
    "parse-ly": "WordPress VIP page states SOC 2 covers VIP, not Parse.ly.",
    "ning": "NING community page named SECURITY.",
    "theregister": "The Register security news section.",
    "spacex": "spacex.com/trust returned a JS shell with no security text.",
    "ansa-it": "ANSACheck certification widget, not a trust center.",
    "bigo": "BIGO SRC returned a JS shell.",
    "consumer-reports": "Consumer Reports digital-security advice.",
    "bere": "BeReal user profile named security.",
    "optable": "Re-GET returned 403.",
    "narvar": "Re-GET returned 403.",
    "qualcomm": "Qualcomm Product Security is a JS shell.",
    "cancer": "Re-GET returned 403.",
    "360-total-security": "360 Total Security antivirus product page.",
    "bt-business-and-public-sector": "Re-GET returned 403.",
    "coca-cola": "Coca-Cola Data Trust Center is a privacy hub.",
    "smugmug": "SmugMug photo-security product marketing.",
    "razer-inc": "Razer AI QA Companion trust page, not Razer Inc.",
    "js": "compliance.js.org is a JS.ORG 302 shell.",
    "gitee": "Gitee user profile named compliance.",
    "tnw": "TNW security news section.",
    "opensuse": "SUSE Security Team blog.",
    "dreame": "security.dreame.tech returned a JS shell.",
    "penguinrandomhouse-com": "Penguin Random House MFA help page.",
    "krush-media": "Krush Media programmatic brand-safety marketing.",
    "honeywell-technologies": "Honeywell Buildings security product catalog.",
    "arlo": "Re-GET returned 403.",
    "wetter-com": "wetter.com corporate compliance and integrity page.",
    "urban-dictionary": "Urban Dictionary definition of security.",
    "over-blog": "Re-GET returned 429.",
    "dmca-protection-takedown-services": "DMCA.com compliance certificate lookup.",
    "trusteer": "Source is an IBM PDF.",
    "pcworld": "PCWorld security news and deals.",
    "thefreedictionary-com": "Re-GET returned 403.",
    "teacherspayteachers": "Teachers Pay Teachers marketplace page named security.",
    "tilda": "compliance.tilda.ws is an unrelated consultancy.",
    "mdr-de": "MDR corporate compliance and anti-corruption page.",
    "visual-capitalist": "Re-GET returned 403.",
    "citi": "Citibank Online login shell.",
    "g-ho-st": "ghost.org is Ghost, not G.ho.st.",
    "500px": "500px.com/trust returned an empty shell.",
    "computerworld": "Computerworld security news section.",
    "ms-now": "MS NOW news video about Sochi security.",
    "smile-io": "Re-GET returned 403.",
    "opensea": "OpenSea user profile named compliance.",
    "nous-research": "Re-GET returned 429.",
    "dr-web": "Dr.Web licenses and product certificates.",
    "pub": "PubNub is already sourced at https://pubnub.com/trust.",
    "withings": "Re-GET returned 403.",
    "luma": "Source is an app.vanta.com portal URL.",
    "anker-innovations": "Anker corporate compliance and anti-corruption page.",
    "super-r-dio-tupi": "News article about Security Compass.",
    "eufy": "eufy local-security product marketing.",
    "search-engine-journal": "Search Engine Journal news article.",
    "wn": "wn.com trust-center news page.",
    "etrade": "E*TRADE consumer Security Center.",
    "cna": "CNA security news section.",
    "sattamatka": "Satta Matka results page titled Trust Center.",
    "fujitsu-computer-products-of-america": "Source is a Fujitsu PDF.",
    "audiomack": "Audiomack listing named Security.",
    "reolink": "Reolink product privacy marketing.",
    "u-s-bancorp": "U.S. Bank consumer online-security advice.",
    "foreign-policy": "Foreign Policy security news channel.",
    "kaiser-permanente": "Re-GET returned 403.",
    "framer": "Source is an app.eu.vanta.com portal URL.",
    "zotero": "Zotero user profile named compliance.",
    "domino-s": "Source is a PDF on a third-party host.",
    "kbb-com": "Re-GET returned 403.",
    "zomato": "Re-GET returned 403.",
    "massive": "Re-GET returned 403.",
    "docs": "docs.rs crate page named compliance.",
    "homestead-technologies": "security.homestead.com is a hosted placeholder.",
    "medtronic": "Medtronic product-security page returned a browser error.",
    "univerzita-karlova": "Charles University homepage bounce from /trust.",
    "linkme": "Linkme user profile named security.",
    "emirates": "Re-GET timed out.",
    "prodigygame": "Re-GET returned 403.",
    "pbase": "pbase user gallery named security.",
    "wallpapers-com": "Wallpapers.com security wallpaper category.",
    "nerdwallet": "Re-GET returned 403.",
    "rainbird": "Rain Bird corporate compliance page.",
    "b-q": "B&Q consumer online-security advice.",
    "emarketer": "Re-GET returned 403.",
    "iata": "IATA aviation-security industry page.",
    "netcologne": "NetCologne corporate compliance page.",
    "idc": "Re-GET returned 403.",
    "cn-com": "security.cn.com is a domain-for-sale page.",
    "floxis": "Floxis GDPR/CCPA product compliance page.",
    "thinkific": "Thinkific YouTube security course marketing.",
    "apache-today": "Third-party Apache httpd security guide.",
    "uni-stuttgart": "University of Stuttgart corporate compliance page.",
    "reverbnation": "ReverbNation artist page named security.",
    "motorola": "Re-GET returned 403.",
    "appdynamics": "Splunk Protects page does not cover AppDynamics as the attested party.",
    "goldman-sachs-group": "Goldman Sachs consumer fraud-awareness page.",
    "paramount-tech": "Paramount page is a data-protection agreement.",
    "cio": "CIO.com security news section.",
    "clickadu-en": "Clickadu privacy policy.",
    "gcore": "gcore.com/security returned a bot-check shell.",
    "ihk": "IHK corporate compliance advice.",
    "b-o-thanh-ni-n": "Thanh Nien security news tag.",
    "aad": "AAD practice compliance and scope of practice.",
    "jigsaw-planet": "Jigsaw Planet page named security has almost no content.",
    "caterpillar": "security.cat.com redirected to a login wall.",
    "poder360": "Re-GET returned 403.",
    "blic-rs": "Blic security news tag.",
    "webpt": "WebPT clinic administration product page.",
    "nrich": "nrich.io/trust is password-gated.",
    "zyxel": "Source is a PDF and re-GET returned 202.",
    "classdojo": "Re-GET returned 403.",
    "goodnotes": "Re-GET returned 403.",
    "moengage": "Re-GET returned 403.",
    "iscorp": "Re-GET returned 403.",
    "acast": "Re-GET returned 403.",
    "redbubble": "Re-GET returned 403. URL is a shop listing.",
    "zebra-technologies": "Re-GET returned 406.",
    "nielsen": "nielsen.com/security has no readable security disclosure.",
    "flipsnack": "flipsnack.com/trust is a product landing page with no trust text.",
    "know-your-meme": "knowyourmeme.com/security is the meme encyclopedia, not a security file.",
    "sketchfab": "Sketchfab user profile named Security.",
    "wolt": "Wolt security path is a location picker with no security text.",
    "honeygain": "Honeygain product-safety marketing.",
    "mobolize": "Mobolize product security marketing.",
    "orangelogic": "Orange Logic DAM product marketing.",
    "netnod": "Netnod security-services product catalog.",
    "value-domain": "Value Domain SSL and site-security product catalog.",
    "blacknight-solutions": "Blacknight SSL and antivirus product catalog.",
    "ice": "ICE Privacy and Security Center is a privacy hub.",
    "larksuite": "Lark Trust Center returned a JS shell.",
    "vidiq": "vidIQ security path has no security disclosure.",
    "uniview": "Uniview URL is one dated security notice, not a company security file.",
    "db": "Deutsche Bank Security Hub is consumer fraud advice.",
    "phantom": "Phantom wallet product-security marketing.",
    "venmo": "Venmo consumer account-security advice.",
    "bitget": "Bitget compliance page is AML and KYC education.",
    "apnic": "APNIC community security resources, not an APNIC company file.",
    "controlup": "ControlUp security path is product marketing.",
    "turnitin": "Turnitin Trust Center is AI principles and privacy.",
    "loggly": "SolarWinds trust center does not name Loggly.",
    "proquest-dialog": "Clarivate page does not cover ProQuest Dialog. Clarivate is already sourced.",
    "quay": "Red Hat compliance page does not cover Quay as the attested party.",
    "barracuda-networks": "Already sourced as barracuda at https://trust.barracuda.com/.",
    "papercut": "HyperComply JS shell with no readable trust text.",
    "techsmith": "HyperComply JS shell with no readable trust text.",
    "powerschool": "PowerSchool security path returned an Incapsula bot-check shell.",
    "proximus": "Proximus /security bounced to an ICT product catalog.",
}

SKIP_MARKS = {"GDPR", "CCPA", "DORA", "NIS2", "PIPEDA", "LGPD"}
IN_PROGRESS = re.compile(
    r"in[- ]progress|pursuing|planned|coming soon|not yet|preparing for",
    re.I,
)
THIRD_PARTY = re.compile(
    r"data centers?|cloud service provider|both providers are certified|"
    r"aws.?s infrastructure|google cloud platform|cloudflare is|"
    r"with acronis|host(?:ed|ing) in iso|certified data centers|"
    r"stripe .{0,40}pci|covered by your own environment|"
    r"soc 2 compliant data centers|utilize soc 2 compliant|"
    r"third-party cloud|providers are certified",
    re.I,
)
PORTAL_HOST = re.compile(
    r"(vanta\.com|secureframe\.com|conveyor\.com|hypercomply\.com|sprinto\.com)",
    re.I,
)
DENY_MARKS = {
    "informa-techtarget": {"ISO 27001", "SOC 2"},
    "files-com": {"SOC 2 Type II", "HIPAA", "FedRAMP"},
    "qnap-systems": {"ISO 27001"},
    "kit": {"ISO 27001", "SOC 2"},
    "proton-ag": {"HIPAA"},
    "sanity-io": {"PCI DSS"},
    "esri": {"SOC 2"},
    "kiro": {"HIPAA"},
    "jivo": {"ISO 27001", "ISO 27017", "ISO 27018"},
    "privacymanager": {"ISO 27001", "Cyber Essentials"},
    "infomaniak": {"ISO 27001"},
    "therap": {"ISO 27001"},
    "prezi": {"HIPAA", "FedRAMP"},
    "wufoo": {"SOC 2", "SOC 2 Type II"},
    "tripo3d": {"SOC 2 Type II", "ISO 27001", "PCI DSS", "CSA STAR"},
    "swishapps": {"SOC 2 Type II"},
    "termly": {"SOC 2", "SOC 2 Type II"},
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
    return bool(PORTAL_HOST.search(host))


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
        keep.append(mark)
        if quote:
            quotes.append(quote)
    keep = apply_supersede(keep)
    quote = " ".join(dict.fromkeys(quotes))[:500]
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


def main() -> None:
    shard = load_json(SHARD, {})
    enr = load_json(ENRICHED, {})
    companies = list(enr.get("companies") or [])
    by_slug = {c["slug"]: c for c in companies if c.get("slug")}
    next_rank = max((c.get("rank") or 0) for c in companies) + 1

    filed = []
    dropped = []
    dedupe = []
    parents = []

    for row in shard.get("companies") or []:
        slug = row["slug"]
        rec = load_json(FETCH / f"{slug}.json", {})
        reason = DROP.get(slug)
        if slug not in KEEP or reason:
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": reason or default_drop_reason(slug, rec),
            })
            continue
        if not rec.get("ok") or rec.get("status") != 200 or rec.get("is_pdf"):
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": default_drop_reason(slug, rec),
            })
            continue

        file_slug = SLUG_MAP.get(slug, slug)
        existing = by_slug.get(file_slug)
        url = rec.get("final_url") or row.get("final_url") or row.get("trust_url")
        marks, quote = live_marks(slug, row, url)

        if existing and existing.get("found") and (existing.get("trust_url") or existing.get("final_url")):
            dropped.append({
                "company": row.get("name"),
                "slug": slug,
                "reason": f"Already sourced as `{file_slug}`.",
            })
            continue

        if slug == "f5-inc":
            dedupe.append("`f5-inc` / `ves.io` filled existing source-empty `f5`.")
        if slug != file_slug:
            action = "fill"
        elif existing:
            action = "fill"
        else:
            action = "new"

        if action == "fill":
            if not existing:
                dropped.append({
                    "company": row.get("name"),
                    "slug": slug,
                    "reason": f"Fill target `{file_slug}` is missing from the catalog.",
                })
                continue
            target = existing
            apply_page(
                target, url, marks, is_new=False,
                name=target.get("name") or row["name"],
                domain=target.get("domain") or row["domain"],
                slug=file_slug, rank=target.get("rank") or 0,
            )
        else:
            target = {}
            apply_page(
                target, url, marks, is_new=True,
                name=row["name"], domain=row["domain"],
                slug=file_slug, rank=next_rank,
            )
            next_rank += 1
            companies.append(target)
            by_slug[file_slug] = target

        note = ""
        if row.get("parent"):
            note = f"Parent host {row['parent']}."
            parents.append(
                f"{row['name']} (`{file_slug}`) source is on `{row['parent']}`."
            )
        if is_portal(row, url):
            note = (note + " Known portal. URL only. Marks unread.").strip()
        filed.append({
            "action": action,
            "company": target.get("name") or row["name"],
            "slug": file_slug,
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
        "shard": "ranks-1001-5000",
        "filed": filed,
        "counts": counts,
        "dropped": dropped,
        "dedupe": dedupe,
        "parents": parents,
    })
    missing = [
        c["slug"] for c in shard.get("companies") or []
        if c["slug"] not in KEEP and c["slug"] not in DROP
    ]
    print(json.dumps({
        "filed": len(filed),
        **counts,
        "dropped": len(dropped),
        "missing_decision": missing,
    }, indent=2))


if __name__ == "__main__":
    main()
