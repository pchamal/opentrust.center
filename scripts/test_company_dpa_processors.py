#!/usr/bin/env python3
"""DPA and named subprocessors follow stored first-party URLs. Dates are not processors."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from enrich import cell_text, looks_like_date_name, match_processor  # noqa: E402

PUBLIC = ROOT / "site" / "data.json"
ENRICHED = ROOT / "site" / "data" / "enriched.json"
WIRES = ROOT / "site" / "data" / "subprocessors.json"
REPORT = ROOT / "data" / "render" / "company-dpa-processors.json"


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(f"fail: {msg}")


def instrument_url(row: dict, key: str) -> str:
    rec = (row.get("instruments") or {}).get(key) or {}
    if isinstance(rec, dict):
        return (rec.get("url") or "").strip()
    return str(rec or "").strip()


def main() -> int:
    public = json.loads(PUBLIC.read_text())
    enr = json.loads(ENRICHED.read_text())
    wires = json.loads(WIRES.read_text())
    report = json.loads(REPORT.read_text())
    by_pub = {c["slug"]: c for c in public["companies"]}
    by_enr = {c["slug"]: c for c in enr["companies"]}

    check(looks_like_date_name("01 April 2025"), "01 April 2025 is a date")
    check(looks_like_date_name("29 April 2026"), "29 April 2026 is a date")
    check(looks_like_date_name("Date of change"), "Date of change is a date")
    check(looks_like_date_name("Date"), "Date header is a date")
    check(not looks_like_date_name("Amazon Web Services"), "AWS is not a date")
    check(cell_text("Google Inc. UPDATED") == "Google Inc", "CMS UPDATED badge is not the published name")
    check(match_processor("Twilio Segment")[0] == "segment", "Twilio Segment is Segment, not Twilio")
    check(match_processor("Twilio")[0] == "twilio", "Twilio alone stays Twilio")

    check(
        instrument_url(by_pub["swan"], "dpa") == "https://www.getswan.com/legal/dpa",
        "swan DPA is first-party HTML",
    )
    check((by_pub["swan"].get("file") or {}).get("dpa") == 20, "swan DPA prints")
    check((by_pub["swan"].get("file") or {}).get("years") == 20, "swan years print")
    check(by_pub["swan"].get("found") is False, "swan Official page stays open")
    check(not (by_pub["swan"].get("processors") or []), "swan Notion list stays unread")
    check((by_pub["swan"].get("file") or {}).get("subprocessors") in (0, False, None), "swan processors stay open")
    swan_html = (ROOT / "site" / "c" / "swan.html").read_text(encoding="utf-8")
    check("https://www.getswan.com/legal/dpa" in swan_html, "swan dossier cites the DPA")
    check("notion.site" not in swan_html, "swan dossier does not file the Notion processor shell")
    check(
        instrument_url(by_pub["84codes-cloudamqp"], "dpa")
        == "https://www.cloudamqp.com/legal/terms_of_service.html#data-processing-agreement",
        "cloudamqp DPA is the first-party ToS exhibit",
    )
    check((by_pub["84codes-cloudamqp"].get("file") or {}).get("dpa") == 20, "cloudamqp DPA prints")
    check(
        by_pub["84codes-cloudamqp"].get("trust_url")
        == "https://www.cloudamqp.com/legal/security_and_compliance.html",
        "cloudamqp Official page stays first-party security",
    )
    check(not (by_pub["84codes-cloudamqp"].get("processors") or []), "cloudamqp DPA annex headers stay unread")
    check(
        (by_pub["84codes-cloudamqp"].get("file") or {}).get("subprocessors") in (0, False, None),
        "cloudamqp processors stay open",
    )
    check(by_pub["84codes-cloudamqp"].get("founded_year") in (None, 0, False), "cloudamqp launched-in year stays open")
    ca_html = (ROOT / "site" / "c" / "84codes-cloudamqp.html").read_text(encoding="utf-8")
    check("<h1>CloudAMQP</h1>" in ca_html, "cloudamqp dossier is its own file")
    check(
        "https://www.cloudamqp.com/legal/terms_of_service.html#data-processing-agreement" in ca_html,
        "cloudamqp dossier cites the DPA exhibit",
    )
    check("trust.84codes.com" not in ca_html, "cloudamqp dossier does not file the portal as Official page")
    check(
        instrument_url(by_pub["loops"], "dpa") == "https://loops.so/dpa",
        "loops DPA is first-party HTML",
    )
    check((by_pub["loops"].get("file") or {}).get("dpa") == 20, "loops DPA prints")
    check(by_pub["loops"].get("found") is False, "loops Official page stays open")
    check(not (by_pub["loops"].get("processors") or []), "loops named processors stay open")
    check((by_pub["loops"].get("file") or {}).get("subprocessors") in (0, False, None), "loops processors stay open")
    check(by_pub["loops"].get("founded_year") in (None, 0, False), "loops years stay open")
    loops_html = (ROOT / "site" / "c" / "loops.html").read_text(encoding="utf-8")
    check("<h1>Loops</h1>" in loops_html, "loops dossier is its own file")
    check("https://loops.so/dpa" in loops_html, "loops dossier cites the DPA")
    check("Official page · not on file" in loops_html, "loops Official page stays open")
    check(
        instrument_url(by_pub["coralogix"], "dpa")
        == "https://coralogix.com/data-processing-agreement/",
        "coralogix DPA is first-party HTML",
    )
    check((by_pub["coralogix"].get("file") or {}).get("dpa") == 20, "coralogix DPA prints")
    check(by_pub["coralogix"].get("found") is False, "coralogix SafeBase portal is not Official page")
    check(not by_pub["coralogix"].get("trust_url"), "coralogix portal is not the Official page URL")
    check(
        ((by_pub["coralogix"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.coralogix.com",
        "coralogix trust instrument keeps the portal URL as a link",
    )
    check(not (by_pub["coralogix"].get("certs") or []), "coralogix footer chips stay unread")
    check((by_pub["coralogix"].get("file") or {}).get("marks") in (0, False, None), "coralogix marks stay open")

    for row in public["companies"]:
        for proc in row.get("processors") or []:
            name = proc.get("name") if isinstance(proc, dict) else proc
            check(not looks_like_date_name(name), f"public processor date {row['slug']} {name}")
            pid = (proc.get("id") if isinstance(proc, dict) else "") or ""
            check(not looks_like_date_name(pid), f"public processor id date {row['slug']} {pid}")

    for edge in wires.get("edges") or []:
        check(not looks_like_date_name(edge.get("to") or ""), f"edge to date {edge}")
        check(not looks_like_date_name(edge.get("evidence") or ""), f"edge evidence date {edge}")

    for rec in report.get("dpa_filed") or []:
        slug, url = rec["slug"], rec["url"]
        pub = by_pub[slug]
        stored = (by_enr[slug].get("links") or {}).get("dpa")
        check(stored == url, f"{slug} stored DPA {stored} != {url}")
        check(instrument_url(pub, "dpa") == url, f"{slug} dossier DPA {instrument_url(pub, 'dpa')} != {url}")
        check((pub.get("file") or {}).get("dpa") in (True, 20), f"{slug} file.dpa not filled")
        html = (ROOT / "site" / "c" / f"{slug}.html").read_text(encoding="utf-8")
        check(url in html, f"{slug} dossier missing DPA URL")

    for rec in report.get("subprocessors_filed") or []:
        slug, url = rec["slug"], rec["url"]
        pub = by_pub[slug]
        stored = (by_enr[slug].get("links") or {}).get("subprocessors")
        check(stored == url, f"{slug} stored list {stored} != {url}")
        check(instrument_url(pub, "subprocessors") == url, f"{slug} instrument list != stored")
        names = [p.get("name") for p in (pub.get("processors") or [])]
        check(names, f"{slug} named processors empty")
        check(all(not looks_like_date_name(n) for n in names), f"{slug} dated processor {names}")
        check(all(n in names for n in rec["names"] if not looks_like_date_name(n)), f"{slug} missing published name {names}")
        check((pub.get("file") or {}).get("subprocessors") in (True, 20), f"{slug} file.subprocessors not filled")
        html = (ROOT / "site" / "c" / f"{slug}.html").read_text(encoding="utf-8")
        check(url in html, f"{slug} dossier missing list URL")

    for rec in report.get("stayed_open") or []:
        pub = by_pub[rec["slug"]]
        if rec["rule"] == "dpa":
            check(not instrument_url(pub, "dpa"), f"{rec['slug']} DPA should stay open")
            check(not (pub.get("file") or {}).get("dpa"), f"{rec['slug']} file.dpa filled without a URL")
        if rec["rule"] == "subprocessors":
            check(not (pub.get("processors") or []), f"{rec['slug']} invented processors")
            # A stored list URL with no printed names is dotted 10, not invented names.

    # Bind: a stored DPA or list URL fills the glyph. Display host may drop :443.
    for row in public["companies"]:
        slug = row["slug"]
        enr_row = by_enr.get(slug) or {}
        links = enr_row.get("links") or {}
        if links.get("dpa"):
            check((row.get("file") or {}).get("dpa") in (True, 20), f"{slug} stored DPA did not fill glyph")
            check(bool(instrument_url(row, "dpa")), f"{slug} stored DPA has no instrument URL")
        if links.get("subprocessors"):
            check(
                (row.get("file") or {}).get("subprocessors") in (True, 10, 20),
                f"{slug} stored subprocessors URL did not fill glyph",
            )

    zoom = (ROOT / "site" / "c" / "zoom.html").read_text(encoding="utf-8")
    check("01 April 2025" not in zoom, "zoom still has no date processors")
    check("Amazon Web Services" in zoom, "zoom still names AWS")
    graph_html = (ROOT / "site" / "graph.html").read_text(encoding="utf-8")
    check('data-sort="risk"' not in graph_html, "list dropped Concentration risk sort")
    check('>Concentration</button>' not in graph_html, "list dropped Concentration column")

    # Prior fill stays: Photoroom printed appendix (PR 132).
    check(
        instrument_url(by_pub["photoroom"], "dpa")
        == "https://www.photoroom.com/legal/data-processing-agreement",
        "photoroom DPA stays the stored first-party agreement",
    )
    pr_names = [p.get("name") for p in (by_pub["photoroom"].get("processors") or [])]
    check("Amazon Web Services (AWS)" in pr_names, "photoroom names Amazon Web Services (AWS)")
    check("Cloudflare Inc" in pr_names, "photoroom names Cloudflare Inc")
    check(
        "Google LLC (Google Cloud, Firebase, Workspace)" in pr_names,
        "photoroom names Google LLC",
    )
    check("Intercom" in pr_names, "photoroom names Intercom")
    check(len(pr_names) == 4, f"photoroom printed appendix has 4 names, got {len(pr_names)}")
    check(
        instrument_url(by_pub["photoroom"], "subprocessors")
        == "https://www.photoroom.com/legal/data-processing-agreement",
        "photoroom list URL stays the printed appendix",
    )
    check((by_pub["photoroom"].get("file") or {}).get("subprocessors") == 20, "photoroom list printed")

    any_names = [p.get("name") for p in (by_pub["anysphere"].get("processors") or [])]
    check(len(any_names) == 17, f"anysphere existing 17 names stay, got {len(any_names)}")
    check(instrument_url(by_pub["anysphere"], "dpa") == "https://cursor.com/terms/dpa", "anysphere DPA stays")

    # Protected prior fills stay.
    check(
        instrument_url(by_pub["ex-libris-group"], "dpa")
        == "https://knowledge.exlibrisgroup.com/Cross-Product/Security/GDPR/03GDPR_Data_Processing_Addendum",
        "ex-libris-group DPA stays",
    )
    check(
        instrument_url(by_pub["altus-group"], "dpa")
        == "https://www.altusgroup.com/downloads/legal/gdpr/data-processing-addendum.pdf",
        "altus-group DPA stays",
    )
    check(len(by_pub["altus-group"].get("processors") or []) == 17, "altus-group 17 names stay")
    check(not instrument_url(by_pub["faculty"], "dpa"), "faculty DPA stays open")

    # PR 149 fills stay.
    check(instrument_url(by_pub["navan"], "dpa") == "https://navan.com/dpa", "navan dossier DPA stays")
    check(len(by_pub["navan"].get("processors") or []) == 4, "navan existing 4 names stay")
    check(instrument_url(by_pub["vercel"], "dpa") == "https://vercel.com/legal/dpa", "vercel dossier DPA stays")
    check(len(by_pub["vercel"].get("processors") or []) == 14, "vercel existing 14 names stay")
    check(
        instrument_url(by_pub["backblaze"], "dpa")
        == "https://www.backblaze.com/company/policy/dpa-for-uk-residents",
        "backblaze dossier DPA stays",
    )
    check(not (by_pub["backblaze"].get("processors") or []), "backblaze named processors stay open")
    check(
        "itemUid=c4223a81-5840-4e11-ac9f-2b812794a67e"
        in (instrument_url(by_pub["1password"], "dpa") or ""),
        "1password portal-catalog DPA stays",
    )
    check(len(by_pub["1password"].get("processors") or []) == 1, "1password existing name stays")
    check(
        "itemUid=" in (instrument_url(by_pub["twilio"], "dpa") or ""),
        "twilio portal-catalog DPA stays",
    )
    check(len(by_pub["twilio"].get("processors") or []) == 19, "twilio existing 19 names stay")
    check(
        "itemUid=" in (instrument_url(by_pub["dialpad"], "dpa") or ""),
        "dialpad portal-catalog DPA stays",
    )
    check(len(by_pub["dialpad"].get("processors") or []) == 1, "dialpad existing name stays")

    # This increment: Completeness fill on on-file companies with open
    # instruments. TrustArc Trust Center list prints names. Trust Center
    # chrome is not Official page. First-party Completeness on TrustArc
    # is not open (/security 404; /privacy and /data-processing-addendum
    # bounce to the Trust Center; the Trust Center DPA URL is a policies
    # shell, not a printed DPA). GDPR/CCPA-as-rights unread. Portal
    # chrome is never Official page. Parent-list redirects stay unread.
    # Fern stays silent. springserve stays aliased onto magnite.
    # Osano Official page stays open (portal already dropped).
    expected_batch = [
        "trustarc",
    ]
    check(report.get("batch") == expected_batch, "batch is the on-file Completeness queue")
    filed_dpa = {r["slug"]: r for r in (report.get("dpa_filed") or [])}
    check(not filed_dpa, f"no new DPA links filed, got {sorted(filed_dpa)}")
    filed_sub = {r["slug"]: r for r in (report.get("subprocessors_filed") or [])}
    check(set(filed_sub) == {"trustarc"}, f"named-processor lists filed, got {sorted(filed_sub)}")
    stayed = {r["slug"] for r in (report.get("stayed_open") or [])}
    stayed_dpa = {r["slug"] for r in (report.get("stayed_open") or []) if r.get("rule") == "dpa"}
    stayed_sub = {r["slug"] for r in (report.get("stayed_open") or []) if r.get("rule") == "subprocessors"}
    check("trustarc" not in stayed_sub, "TrustArc named list was filed")
    check("trustarc" in stayed_dpa, "TrustArc Trust Center DPA shell stayed open")
    check("cookieyes" not in stayed_sub, "prior CookieYes named list stay is not this report")
    check("osano" not in stayed_sub, "prior Osano list stay is not this report")
    check("queue-it" not in stayed_dpa, "prior Queue-it DPA stay is not this report")
    check("neuroflash" not in stayed_dpa, "prior Neuroflash DPA stay is not this report")
    check("statsig" not in filed_sub, "Statsig Amplitude parent list was not filed")
    check("yandex" not in stayed_dpa, "prior Yandex DPA stay is not this report")
    check("ip-info" not in stayed_dpa, "prior IPinfo DPA stay is not this report")
    check("mezmo" not in stayed_dpa, "prior Mezmo DPA stay is not this report")
    check(len(report.get("stayed_open") or []) == 1, f"1 open DPA/subprocessors slot, got {len(report.get('stayed_open') or [])}")
    check(len(stayed_dpa) == 1, f"1 DPA slot stayed open, got {len(stayed_dpa)}")
    check(len(stayed_sub) == 0, f"0 subprocessors slots stayed open, got {len(stayed_sub)}")
    # Prior-cut review drops stay unread.
    check("dpa" not in ((by_enr["zillow"].get("links") or {})), "Zillow links.dpa stays off the Legal AB listing shell")
    check(not instrument_url(by_pub["zillow"], "dpa"), "Zillow DPA stays open")
    check("dpa" not in ((by_enr["xunlei"].get("links") or {})), "Xunlei links.dpa stays off the homepage 200")
    check(not instrument_url(by_pub["xunlei"], "dpa"), "Xunlei DPA stays open")
    check("dpa" not in ((by_enr["zspace"].get("links") or {})), "zSpace links.dpa stays off the empty-title GTM shell")
    check(not instrument_url(by_pub["zspace"], "dpa"), "zSpace DPA stays open")
    check("dpa" not in ((by_enr["zuken"].get("links") or {})), "Zuken links.dpa stays off the homepage bounce")
    check(not instrument_url(by_pub["zuken"], "dpa"), "Zuken DPA stays open")
    check("dpa" not in ((by_enr["vroom-com"].get("links") or {})), "Vroom links.dpa stays off the 404 probes")
    check(not instrument_url(by_pub["vroom-com"], "dpa"), "Vroom DPA stays open")
    check("dpa" not in ((by_enr["wipro"].get("links") or {})), "Wipro links.dpa stays off the 404 probes")
    check(not instrument_url(by_pub["wipro"], "dpa"), "Wipro DPA stays open")
    check("subprocessors" not in ((by_enr["yandex"].get("links") or {})), "Yandex DPA §6 is not a named list")
    check(not (by_pub["yandex"].get("processors") or []), "Yandex names no processors")
    # Prior-cut review drops stay unread.
    check("dpa" not in ((by_enr["twitter"].get("links") or {})), "Twitter links.dpa stays off the @dpa X profile")
    check(not instrument_url(by_pub["twitter"], "dpa"), "Twitter DPA stays open")
    check("dpa" not in ((by_enr["sysco"].get("links") or {})), "Sysco links.dpa stays off the Next.js shell")
    check(not instrument_url(by_pub["sysco"], "dpa"), "Sysco DPA stays open")
    check("dpa" not in ((by_enr["simulations-plus"].get("links") or {})), "Simulations Plus links.dpa stays off the vendor-facing PDF")
    check(not instrument_url(by_pub["simulations-plus"], "dpa"), "Simulations Plus DPA stays open")
    check("dpa" not in ((by_enr["spotify"].get("links") or {})), "Spotify links.dpa stays off the Oh no error page")
    check(not (by_pub["verimatrix"].get("processors") and any(
        (p.get("name") if isinstance(p, dict) else p) in {
            "AdRoll", "Google Ads", "Google Analytics", "OneTrust", "Jazz HR", "Semrush",
        }
        for p in (by_pub["verimatrix"].get("processors") or [])
    )), "Verimatrix does not file the website-visitor vendor table")
    # Prior-cut review drops stay unread.
    check("dpa" not in ((by_enr["live-nation-entertainment"].get("links") or {})), "Live Nation links.dpa stays off the Next.js shell")
    check(not instrument_url(by_pub["live-nation-entertainment"], "dpa"), "Live Nation DPA stays open")
    check(
        "subprocessors" not in ((by_enr["hca-healthcare"].get("links") or {})),
        "HCA links.subprocessors stays off the privacy-policy appendix",
    )
    check(not (by_pub["hca-healthcare"].get("processors") or []), "HCA names no website privacy-appendix vendors")
    check(not (by_pub["resend"].get("processors") or []), "Resend named list stays unread")
    check(not (by_pub["superhuman"].get("processors") or []), "Superhuman named list stays unread")
    check("dpa" not in ((by_enr["svix"].get("links") or {})), "Svix links.dpa stays off the 404 probes")
    check("dpa" not in ((by_enr["grubhub"].get("links") or {})), "Grubhub links.dpa stays off the same-title SPA")
    check("dpa" not in ((by_enr["jfrog"].get("links") or {})), "JFrog links.dpa stays off the AWS WAF 202 probes")
    check("dpa" not in ((by_enr["informatica"].get("links") or {})), "Informatica links.dpa stays off the homepage bounce")
    check("dpa" not in ((by_enr["netflix"].get("links") or {})), "Netflix links.dpa stays off the NotFound probes")
    # Prior-cut review drops stay unread.
    check("dpa" not in ((by_enr["netcore-cloud"].get("links") or {})), "Netcore Cloud links.dpa stays off the SafeBase portal")
    check(not instrument_url(by_pub["netcore-cloud"], "dpa"), "Netcore Cloud DPA stays open")
    check(
        "subprocessors" not in ((by_enr["netcore-cloud"].get("links") or {})),
        "Netcore Cloud links.subprocessors stays off the SafeBase itemUid catalog",
    )
    check(not (by_pub["netcore-cloud"].get("processors") or []), "Netcore Cloud names no portal processors")
    check("dpa" not in ((by_enr["church-and-dwight"].get("links") or {})), "Church & Dwight links.dpa stays off the same-title SPA")
    check(not instrument_url(by_pub["church-and-dwight"], "dpa"), "Church & Dwight DPA stays open")
    check("dpa" not in ((by_enr["cognizant"].get("links") or {})), "Cognizant links.dpa stays off the homepage bounce")
    check(not instrument_url(by_pub["cognizant"], "dpa"), "Cognizant DPA stays open")
    check(
        "dpa" not in ((by_enr["cognizant-technology-solutions"].get("links") or {})),
        "Cognizant Technology Solutions links.dpa stays off the same homepage bounce",
    )
    check("dpa" not in ((by_enr["copart"].get("links") or {})), "Copart links.dpa stays off the same-title SPA")
    check(not instrument_url(by_pub["copart"], "dpa"), "Copart DPA stays open")
    check("dpa" not in ((by_enr["energy-transfer-partners"].get("links") or {})), "Energy Transfer links.dpa stays off the same-title SPA")
    check("dpa" not in ((by_enr["fedex"].get("links") or {})), "FedEx links.dpa stays off the same-title SPA")
    check(not instrument_url(by_pub["fedex"], "dpa"), "FedEx DPA stays open")
    check("dpa" not in ((by_enr["epic-games"].get("links") or {})), "Epic Games links.dpa stays off the 403 probes")
    check("dpa" not in ((by_enr["flex-ltd"].get("links") or {})), "Flex links.dpa stays off the distributed-power-architecture glossary")
    check(not instrument_url(by_pub["flex-ltd"], "dpa"), "Flex DPA stays open")
    check("dpa" not in ((by_enr["comfort-systems-usa"].get("links") or {})), "Comfort Systems links.dpa stays off the HTTP 202 probes")
    # Prior-cut review drops stay unread.
    check("dpa" not in ((by_enr["hcl-tech"].get("links") or {})), "HCL links.dpa stays off the SaaS PDF")
    check(not instrument_url(by_pub["hcl-tech"], "dpa"), "HCL DPA stays open")
    check("dpa" not in ((by_enr["luma-ai"].get("links") or {})), "Luma links.dpa stays off the lumalabs.ai host")
    check(not instrument_url(by_pub["luma-ai"], "dpa"), "Luma DPA stays open")
    check("dpa" not in ((by_enr["black-diamond-development"].get("links") or {})), "Black Diamond links.dpa stays off the same-title SPA")
    check(not instrument_url(by_pub["black-diamond-development"], "dpa"), "Black Diamond DPA stays open")
    check("dpa" not in ((by_enr["tokenx"].get("links") or {})), "TokenX links.dpa stays off the same-title SPA")
    check(not instrument_url(by_pub["tokenx"], "dpa"), "TokenX DPA stays open")
    check("dpa" not in ((by_enr["beyond"].get("links") or {})), "Beyond links.dpa stays off the same-title retail SPA")
    check(not instrument_url(by_pub["beyond"], "dpa"), "Beyond DPA stays open")
    check("dpa" not in ((by_enr["charles-schwab-corporation"].get("links") or {})), "Schwab links.dpa stays off the same-title SPA")
    check("dpa" not in ((by_enr["replicate"].get("links") or {})), "Replicate links.dpa stays off the enterprise sales page")
    check("dpa" not in ((by_enr["keycdn"].get("links") or {})), "KeyCDN links.dpa stays off the support-request GDPR page")
    check("dpa" not in ((by_enr["name-com"].get("links") or {})), "Name.com links.dpa stays off the reseller PDF")
    check("dpa" not in ((by_enr["support-zebra"].get("links") or {})), "SupportZebra links.dpa stays off the same-title blog bounce")
    check(not instrument_url(by_pub["support-zebra"], "dpa"), "SupportZebra DPA stays open")
    check("dpa" not in ((by_enr["softwarex"].get("links") or {})), "SoftwareX links.dpa stays off the Wix JS-shell")
    check(not instrument_url(by_pub["softwarex"], "dpa"), "SoftwareX DPA stays open")
    check("subprocessors" not in ((by_enr["softwarex"].get("links") or {})), "SoftwareX links.subprocessors stays off the Wix JS-shell")
    check("dpa" not in ((by_enr["telegram"].get("links") or {})), "Telegram links.dpa stays off the same-title homepage")
    check(not instrument_url(by_pub["telegram"], "dpa"), "Telegram DPA stays open")
    check("dpa" not in ((by_enr["skyhigh-security"].get("links") or {})), "Skyhigh links.dpa stays off the legal-notices hub")
    check("dpa" not in ((by_enr["softserve"].get("links") or {})), "SoftServe links.dpa stays off the 302 Loading shell")
    check("dpa" not in ((by_enr["surveylab"].get("links") or {})), "SurveyLab links.dpa stays off the homepage bounce")
    check("dpa" not in ((by_enr["e-core"].get("links") or {})), "e-Core links.dpa stays off the homepage bounce")
    check("dpa" not in ((by_enr["concentrix"].get("links") or {})), "Concentrix links.dpa stays off the homepage bounce")
    check(not instrument_url(by_pub["tropic"], "dpa"), "Tropic DPA stays open")
    check("dpa" not in ((by_enr["nodedata"].get("links") or {})), "Nodedata links.dpa stays off the SvelteKit 404")
    check(not instrument_url(by_pub["nodedata"], "dpa"), "Nodedata DPA stays open")
    check("dpa" not in ((by_enr["reversing-labs"].get("links") or {})), "ReversingLabs links.dpa stays off the Next.js shell")
    check(not instrument_url(by_pub["reversing-labs"], "dpa"), "ReversingLabs DPA stays open")
    check("dpa" not in ((by_enr["onespan"].get("links") or {})), "OneSpan links.dpa stays off the PDF / privacy-center bounce")
    check("dpa" not in ((by_enr["rogo"].get("links") or {})), "Rogo links.dpa stays off the Framer JS-shell")
    check("dpa" not in ((by_enr["leaseweb-global"].get("links") or {})), "Leaseweb links.dpa stays off the JS config shell")
    check("dpa" not in ((by_enr["humans-and"].get("links") or {})), "Humans& links.dpa stays off the same-title SPA")
    check("dpa" not in ((by_enr["chargebee"].get("links") or {})), "Chargebee links.dpa stays off the Nuxt JS-shell")
    check(not instrument_url(by_pub["chargebee"], "dpa"), "Chargebee DPA stays open")
    check("dpa" not in ((by_enr["aha"].get("links") or {})), "Aha! links.dpa stays off the 404 probes")
    check(not instrument_url(by_pub["aha"], "dpa"), "Aha! DPA stays open")
    check("dpa" not in ((by_enr["discord"].get("links") or {})), "Discord links.dpa stays off the privacy-policy bounce")
    check("subprocessors" not in ((by_enr["ada"].get("links") or {})), "Ada links.subprocessors stays off the SafeBase portal")
    check("unbounce" not in expected_batch, "Unbounce is not retried")
    check("subprocessors" not in ((by_enr["unbounce"].get("links") or {})), "Unbounce links.subprocessors stays off the CSS-grid page")
    check(not (by_pub["unbounce"].get("processors") or []), "Unbounce names no CSS-grid processors")
    check(
        "subprocessors" not in ((by_enr["link-mobility"].get("links") or {})),
        "LINK Mobility links.subprocessors stays off the PDF catalog",
    )
    check("dpa" not in ((by_enr["e2open"].get("links") or {})), "E2open links.dpa stays off the WiseTech parent page")
    check("inkeep" not in expected_batch, "Inkeep is not retried")
    check("dpa" not in ((by_enr["inkeep"].get("links") or {})), "Inkeep links.dpa stays off the PDF")
    check("dpa" not in ((by_enr["kyndryl"].get("links") or {})), "Kyndryl links.dpa stays off the PDF")
    check(
        "dpa" not in ((by_enr["kyndryl-holdings"].get("links") or {})),
        "Kyndryl Holdings links.dpa stays off the parent PDF",
    )
    check("browserbase" not in {r["slug"] for r in (report.get("dpa_filed") or [])}, "Browserbase DPA was not filed")
    check(
        "dpa" not in ((by_enr["browserbase"].get("links") or {})),
        "Browserbase links.dpa stays off the sign-in wall",
    )
    check(
        "dpa" not in ((by_enr["tableau"].get("links") or {})),
        "Tableau links.dpa stays off the Salesforce parent PDF",
    )
    check(
        "dpa" not in ((by_enr["panther-labs"].get("links") or {})),
        "Panther links.dpa stays off the Framer JS-shell",
    )
    check("neon" not in filed_sub, "Neon is not a filed named-processor list")
    check(not (by_pub["neon"].get("processors") or []), "Neon names no processors")
    check(
        "subprocessors" not in ((by_enr["neon"].get("links") or {})),
        "Neon links.subprocessors stays off the Databricks parent-company list",
    )
    check("smarsh" not in filed_sub, "Smarsh Cloudflare 403 list was not filed")
    check(not (by_pub["smarsh"].get("processors") or []), "Smarsh names no processors")
    check((by_pub["smarsh"].get("file") or {}).get("subprocessors") == 10, "Smarsh list URL stays dotted, names unread")
    check(
        (by_enr["smarsh"].get("links") or {}).get("subprocessors")
        == "https://www.smarsh.com/subprocessors",
        "Smarsh stored list URL stays, names stay unread",
    )
    check("dpa" not in ((by_enr["kombo-technologies"].get("links") or {})), "Kombo links.dpa stays off the PDF wrapper")
    check(
        "subprocessors" not in ((by_enr["litmus"].get("links") or {})),
        "Litmus links.subprocessors stays off the Validity parent-company list",
    )
    check(not (by_pub["viatel"].get("processors") or []), "Viatel PDF-only list stays unread")

    for slug in stayed_sub:
        pub = by_pub[slug]
        check(not (pub.get("processors") or []), f"{slug} named processors stay open")

    # Prior cut: Completeness fills. First-party HTML only. Parent-company
    # Amplitude list stays unread. GDPR/CCPA-as-rights stay unread.
    check(
        instrument_url(by_pub["datafold"], "dpa")
        == "https://www.datafold.com/data-processing-agreement/",
        "datafold DPA is first-party HTML",
    )
    check((by_pub["datafold"].get("file") or {}).get("dpa") == 20, "datafold DPA prints")
    check(
        instrument_url(by_pub["fingerprintjs"], "dpa")
        == "https://docs.fingerprint.com/docs/dpa-gdpr",
        "fingerprintjs DPA is first-party docs HTML",
    )
    check((by_pub["fingerprintjs"].get("file") or {}).get("dpa") == 20, "fingerprintjs DPA prints")
    check(
        instrument_url(by_pub["vespa-ai"], "dpa")
        == "https://vespa.ai/data-processing-agreement/",
        "vespa-ai DPA is first-party HTML",
    )
    check(
        instrument_url(by_pub["wochit"], "dpa")
        == "https://www.wochit.com/data-processing-agreement/",
        "wochit DPA is first-party HTML",
    )
    check((by_pub["wochit"].get("file") or {}).get("dpa") == 20, "wochit DPA prints")
    check(
        instrument_url(by_pub["planhat"], "subprocessors")
        == "https://www.planhat.com/legal/subprocessor-disclosure",
        "planhat named list is first-party HTML",
    )
    check(
        instrument_url(by_pub["timescale"], "subprocessors")
        == "https://www.tigerdata.com/legal/subprocessors",
        "timescale named list is Tiger Data first-party HTML",
    )
    check(
        instrument_url(by_pub["transcend"], "subprocessors")
        == "https://docs.transcend.io/docs/articles/security/transcends-subprocessors",
        "transcend named list is first-party docs HTML",
    )
    check(
        instrument_url(by_pub["pipedream"], "subprocessors")
        == "https://pipedream.com/docs/subprocessors",
        "pipedream named list is first-party docs HTML",
    )
    check(
        instrument_url(by_pub["forsta-as"], "subprocessors")
        == "https://legal.forsta.com/legal/forsta-sub-processor-list/",
        "forsta-as named list is first-party HTML",
    )
    check(
        instrument_url(by_pub["vespa-ai"], "subprocessors")
        == "https://vespa.ai/service-providers/",
        "vespa-ai named list is first-party HTML",
    )
    planhat_slugs = [p.get("slug") for p in (by_pub["planhat"].get("processors") or [])]
    check("google" in planhat_slugs, "planhat Google Cloud lands on Google")
    check("mongodb" in planhat_slugs, "planhat names MongoDB")
    ts_slugs = [p.get("slug") for p in (by_pub["timescale"].get("processors") or [])]
    check("amazon-web-services" in ts_slugs, "timescale AWS lands on amazon-web-services")
    check("atlassian" in ts_slugs, "timescale OpsGenie lands on Atlassian")
    check("gemini" not in ts_slugs, "timescale Gemini is not a second Google dossier")
    forsta_slugs = [p.get("slug") for p in (by_pub["forsta-as"].get("processors") or [])]
    check("amazon-web-services" in forsta_slugs, "forsta Amazon.com, Inc lands on AWS")
    check("speechmatics" in forsta_slugs, "forsta Cantab Research lands on Speechmatics")
    check("amazon-com" not in forsta_slugs, "forsta does not invent a second Amazon dossier")
    check("arctic-wolf" in forsta_slugs, "forsta Arctic Wolf Networks lands on Arctic Wolf")
    check("wowza" in forsta_slugs, "forsta Wowza Media Systems lands on Wowza")
    check("arctic-wolf-networks" not in forsta_slugs, "forsta does not invent a second Arctic Wolf dossier")
    check("wowza-media-systems" not in forsta_slugs, "forsta does not invent a second Wowza dossier")
    check("liveperson" in forsta_slugs, "forsta Voicebase lands on LivePerson")
    check("front" in forsta_slugs, "forsta FrontApp lands on Front")
    pd_slugs = [p.get("slug") for p in (by_pub["pipedream"].get("processors") or [])]
    check("google" in pd_slugs, "pipedream GCP/Looker land on Google")
    check("looker" not in pd_slugs, "pipedream does not invent a second Looker dossier")
    check("redis" in pd_slugs, "pipedream Redis Labs lands on Redis")
    vespa_slugs = [p.get("slug") for p in (by_pub["vespa-ai"].get("processors") or [])]
    check("amazon-web-services" in vespa_slugs, "vespa AWS lands on amazon-web-services")
    check("grafana-labs" in vespa_slugs, "vespa Grafana lands on Grafana Labs")
    check(
        (by_enr["statsig"].get("links") or {}).get("subprocessors") != "https://amplitude.com/subprocessor-list",
        "Statsig links.subprocessors stays off Amplitude's parent list",
    )
    check(not (by_pub["statsig"].get("processors") or []), "Statsig names no Amplitude-parent processors")
    check("dpa" not in ((by_enr["statsig"].get("links") or {})), "Statsig DPA stays open")
    check("GDPR" not in (by_pub["datafold"].get("certs") or []), "datafold GDPR is not a mark")
    check("CCPA" not in (by_pub["vespa-ai"].get("certs") or []), "vespa-ai CCPA is not a mark")
    datafold_html = (ROOT / "site" / "c" / "datafold.html").read_text(encoding="utf-8")
    check("<h1>Datafold</h1>" in datafold_html, "datafold dossier is its own file")
    check("https://www.datafold.com/data-processing-agreement/" in datafold_html, "datafold dossier cites the DPA")
    check("vanta" not in datafold_html.lower(), "datafold dossier names no portal vendor")
    planhat_html = (ROOT / "site" / "c" / "planhat.html").read_text(encoding="utf-8")
    check("https://www.planhat.com/legal/subprocessor-disclosure" in planhat_html, "planhat dossier cites the named list")
    check("safebase" not in planhat_html.lower(), "planhat dossier names no portal vendor")
    ts_html = (ROOT / "site" / "c" / "timescale.html").read_text(encoding="utf-8")
    check("https://www.tigerdata.com/legal/subprocessors" in ts_html, "timescale dossier cites the Tiger Data named list")
    statsig_html = (ROOT / "site" / "c" / "statsig.html").read_text(encoding="utf-8")
    check("amplitude.com/subprocessor-list" not in statsig_html, "statsig dossier does not cite Amplitude's parent list")

    # This cut: first-party Completeness DPA on IPinfo. Named list probes
    # 404. SignalWire /policies/dpa 302s to the login wall. Warmly /
    # HirePort / SignalWire portal chrome is never Official page.
    # Forsta Arctic Wolf Networks / Wowza Media Systems alias onto the
    # existing register rows. GDPR/CCPA-as-rights stay unread.
    check(
        instrument_url(by_pub["ip-info"], "dpa")
        == "https://ipinfo.io/data-processing-agreement",
        "ip-info DPA is first-party HTML",
    )
    check((by_pub["ip-info"].get("file") or {}).get("dpa") == 20, "ip-info DPA prints")
    check(not (by_pub["ip-info"].get("processors") or []), "ip-info named list stays unread")
    check((by_pub["ip-info"].get("file") or {}).get("subprocessors") in (0, False, None), "ip-info processors stay open")
    check(by_pub["ip-info"].get("found") is False, "ip-info Official page stays open")
    check(not by_pub["ip-info"].get("trust_url"), "ip-info has no invented Official page")
    check("GDPR" not in (by_pub["ip-info"].get("certs") or []), "ip-info GDPR is not a mark")
    check("CCPA" not in (by_pub["ip-info"].get("certs") or []), "ip-info CCPA is not a mark")
    check("dpa" not in ((by_enr["signalwire"].get("links") or {})), "SignalWire links.dpa stays off the login wall")
    check(not instrument_url(by_pub["signalwire"], "dpa"), "SignalWire DPA stays open")
    check(not by_pub["warmly-ai"].get("trust_url"), "warmly portal is not the Official page URL")
    check(not by_pub["hireport-nl"].get("trust_url"), "hireport portal is not the Official page URL")
    check(not by_pub["signalwire"].get("trust_url"), "signalwire portal is not the Official page URL")
    ipinfo_html = (ROOT / "site" / "c" / "ip-info.html").read_text(encoding="utf-8")
    check("<h1>IPinfo</h1>" in ipinfo_html, "ip-info dossier is its own file")
    check("https://ipinfo.io/data-processing-agreement" in ipinfo_html, "ip-info dossier cites the DPA")
    check("Official page · not on file" in ipinfo_html, "ip-info Official page stays open")
    check("vanta" not in ipinfo_html.lower(), "ip-info dossier names no portal vendor")
    check("safebase" not in ipinfo_html.lower(), "ip-info dossier names no portal vendor")
    check('rel="noopener noreferrer"' in ipinfo_html, "ip-info outbound links use noopener")
    forsta_html = (ROOT / "site" / "c" / "forsta-as.html").read_text(encoding="utf-8")
    check("./arctic-wolf.html\">Arctic Wolf Networks Inc" in forsta_html, "forsta Arctic Wolf lands on the Arctic Wolf dossier")
    check("./wowza.html\">Wowza Media Systems, LLC" in forsta_html, "forsta Wowza lands on the Wowza dossier")
    check("../graph.html#p=arctic-wolf-networks" not in forsta_html, "forsta Arctic Wolf is no longer a leftover map node")
    check("../graph.html#p=wowza-media-systems" not in forsta_html, "forsta Wowza is no longer a leftover map node")

    # This cut: first-party Completeness DPAs on Mezmo, OOPSpam, and Zamzar.
    # JumpCloud /security is Official page and prints SOC 2 Type II / ISO 27001.
    # GDPR/CCPA-as-rights stay unread. Tremendous DPA is now the published
    # first-party addendum. Explo /security is a Webflow shell — not Official
    # page. JumpCloud customer DPA is a PDF — unread. Fern stays silent on
    # buildwithfern.com. Basefarm→Orange and Observe→Snowflake parent
    # redirects stay unread. Portal chrome is never Official page.
    check(
        instrument_url(by_pub["mezmo"], "dpa") == "https://www.mezmo.com/dpa",
        "mezmo DPA is first-party HTML",
    )
    check((by_pub["mezmo"].get("file") or {}).get("dpa") == 20, "mezmo DPA prints")
    check(by_pub["mezmo"].get("found") is False, "mezmo Official page stays open")
    check(not (by_pub["mezmo"].get("processors") or []), "mezmo named list stays unread")
    check("GDPR" not in (by_pub["mezmo"].get("certs") or []), "mezmo GDPR is not a mark")
    check("CCPA" not in (by_pub["mezmo"].get("certs") or []), "mezmo CCPA is not a mark")
    check(
        instrument_url(by_pub["oopspam"], "dpa") == "https://www.oopspam.com/dpa",
        "oopspam DPA is first-party HTML",
    )
    check((by_pub["oopspam"].get("file") or {}).get("dpa") == 20, "oopspam DPA prints")
    check(by_pub["oopspam"].get("found") is False, "oopspam Official page stays open")
    check(not (by_pub["oopspam"].get("processors") or []), "oopspam named list stays unread")
    check(
        instrument_url(by_pub["zamzar"], "dpa") == "https://www.zamzar.com/dpa/",
        "zamzar DPA is first-party HTML",
    )
    check((by_pub["zamzar"].get("file") or {}).get("dpa") == 20, "zamzar DPA prints")
    check(by_pub["zamzar"].get("found") is False, "zamzar Official page stays open")
    check(
        instrument_url(by_pub["tremendous"], "dpa") == "https://www.tremendous.com/data-processing-addendum/",
        "tremendous DPA is the published addendum",
    )
    check((by_pub["tremendous"].get("file") or {}).get("dpa") == 20, "tremendous DPA prints")
    check(by_pub["jumpcloud-iam"].get("found") is True, "jumpcloud Official page is on file")
    check(
        by_pub["jumpcloud-iam"].get("trust_url") == "https://jumpcloud.com/security",
        "jumpcloud Official page is first-party security",
    )
    check("SOC 2 Type II" in (by_pub["jumpcloud-iam"].get("certs") or []), "jumpcloud files SOC 2 Type II")
    check("ISO 27001" in (by_pub["jumpcloud-iam"].get("certs") or []), "jumpcloud files ISO 27001")
    check("GDPR" not in (by_pub["jumpcloud-iam"].get("certs") or []), "jumpcloud GDPR is not a mark")
    check("CCPA" not in (by_pub["jumpcloud-iam"].get("certs") or []), "jumpcloud CCPA is not a mark")
    check(not instrument_url(by_pub["jumpcloud-iam"], "dpa"), "jumpcloud PDF DPA stays open")
    check(by_pub["explo"].get("found") is False, "explo Webflow security shell is not Official page")
    check(by_pub["fern"].get("found") is False, "fern Official page stays open")
    check(by_pub["fern"]["domain"] == "buildwithfern.com", "fern stays the silent buildwithfern.com file")
    check("springserve" not in by_pub, "springserve stays aliased onto magnite")
    check("dpa" not in ((by_enr["observe"].get("links") or {})), "Observe DPA stays off the Snowflake parent legal hub")
    check("dpa" not in ((by_enr["basefarm-as"].get("links") or {})), "Basefarm DPA stays off the Orange parent homepage")
    mezmo_html = (ROOT / "site" / "c" / "mezmo.html").read_text(encoding="utf-8")
    check("<h1>Mezmo</h1>" in mezmo_html, "mezmo dossier is its own file")
    check("https://www.mezmo.com/dpa" in mezmo_html, "mezmo dossier cites the DPA")
    check("Official page · not on file" in mezmo_html, "mezmo Official page stays open")
    check("vanta" not in mezmo_html.lower(), "mezmo dossier names no portal vendor")
    check("safebase" not in mezmo_html.lower(), "mezmo dossier names no portal vendor")
    oop_html = (ROOT / "site" / "c" / "oopspam.html").read_text(encoding="utf-8")
    check("<h1>OOPSpam</h1>" in oop_html, "oopspam dossier is its own file")
    check("https://www.oopspam.com/dpa" in oop_html, "oopspam dossier cites the DPA")
    check("Official page · not on file" in oop_html, "oopspam Official page stays open")
    zamzar_html = (ROOT / "site" / "c" / "zamzar.html").read_text(encoding="utf-8")
    check("<h1>Zamzar</h1>" in zamzar_html, "zamzar dossier is its own file")
    check("https://www.zamzar.com/dpa/" in zamzar_html, "zamzar dossier cites the DPA")
    check("Official page · not on file" in zamzar_html, "zamzar Official page stays open")
    jc_html = (ROOT / "site" / "c" / "jumpcloud-iam.html").read_text(encoding="utf-8")
    check("<h1>JumpCloud IAM</h1>" in jc_html, "jumpcloud dossier is its own file")
    check("https://jumpcloud.com/security" in jc_html, "jumpcloud dossier cites first-party security")
    check("vanta" not in jc_html.lower(), "jumpcloud dossier names no portal vendor")
    check("safebase" not in jc_html.lower(), "jumpcloud dossier names no portal vendor")
    fern_html = (ROOT / "site" / "c" / "fern.html").read_text(encoding="utf-8")
    check("<h1>Fern</h1>" in fern_html, "fern dossier is its own file")
    check("Official page · not on file" in fern_html, "fern Official page stays open")
    check("buildwithfern.com" in fern_html, "fern dossier keeps the expand domain")

    # This cut: Completeness fill on expand-hour found companies.
    # Queue-it /trust-center/security is Official page and prints ISO 27001 /
    # 27017 / 27018. First-party DPA and named list. Neuroflash Vanta and
    # Roboflow SafeBase chrome are not Official page. Surfshark
    # /trust-center stays Official page. GDPR/CCPA-as-rights stay unread.
    # Hydrolix is on file at hydrolix.io. Portal chrome is never Official
    # page. Fern stays silent on buildwithfern.com.
    check(
        instrument_url(by_pub["queue-it"], "dpa")
        == "https://queue-it.com/data-processing-agreement",
        "queue-it DPA is first-party HTML",
    )
    check((by_pub["queue-it"].get("file") or {}).get("dpa") == 20, "queue-it DPA prints")
    check(
        instrument_url(by_pub["queue-it"], "subprocessors")
        == "https://queue-it.com/data-processing-agreement-sub-processors",
        "queue-it named list is first-party HTML",
    )
    check((by_pub["queue-it"].get("file") or {}).get("subprocessors") == 20, "queue-it list printed")
    check(by_pub["queue-it"].get("found") is True, "queue-it Official page is on file")
    check(
        by_pub["queue-it"].get("trust_url") == "https://queue-it.com/trust-center/security/",
        "queue-it Official page is first-party security",
    )
    check("ISO 27001" in (by_pub["queue-it"].get("certs") or []), "queue-it files ISO 27001")
    check("ISO 27017" in (by_pub["queue-it"].get("certs") or []), "queue-it files ISO 27017")
    check("ISO 27018" in (by_pub["queue-it"].get("certs") or []), "queue-it files ISO 27018")
    check("GDPR" not in (by_pub["queue-it"].get("certs") or []), "queue-it GDPR is not a mark")
    check("CCPA" not in (by_pub["queue-it"].get("certs") or []), "queue-it CCPA is not a mark")
    qi_slugs = [p.get("slug") for p in (by_pub["queue-it"].get("processors") or [])]
    check("amazon-web-services" in qi_slugs, "queue-it AWS lands on amazon-web-services")
    check("datadog" in qi_slugs, "queue-it names Datadog")
    check("intercom" in qi_slugs, "queue-it names Intercom")
    check("twilio" in qi_slugs, "queue-it Twilio SendGrid lands on Twilio")
    check(by_pub["hydrolix"]["domain"] == "hydrolix.io", "hydrolix is the hydrolix.io dossier")
    check("hydrolix" in qi_slugs, "queue-it Hydrolix lands on hydrolix")
    check("aws" not in qi_slugs, "queue-it does not invent a second AWS dossier")
    check(by_pub["neuroflash"].get("found") is False, "neuroflash Vanta portal is not Official page")
    check(not by_pub["neuroflash"].get("trust_url"), "neuroflash portal is not the Official page URL")
    check(
        ((by_pub["neuroflash"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.neuroflash.com",
        "neuroflash trust instrument keeps the portal URL as a link",
    )
    check("GDPR" not in (by_pub["neuroflash"].get("certs") or []), "neuroflash GDPR is not a mark")
    check("CCPA" not in (by_pub["neuroflash"].get("certs") or []), "neuroflash CCPA is not a mark")
    check(not (by_pub["neuroflash"].get("processors") or []), "neuroflash named list stays unread")
    check(not instrument_url(by_pub["neuroflash"], "dpa"), "neuroflash DPA stays open")
    check(by_pub["roboflow"].get("found") is False, "roboflow SafeBase portal is not Official page")
    check(not by_pub["roboflow"].get("trust_url"), "roboflow portal is not the Official page URL")
    check(
        ((by_pub["roboflow"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://security.roboflow.com",
        "roboflow trust instrument keeps the portal URL as a link",
    )
    check(not instrument_url(by_pub["roboflow"], "dpa"), "roboflow DPA stays open")
    check(not (by_pub["roboflow"].get("processors") or []), "roboflow named list stays unread")
    check(by_pub["surfshark-vpn"].get("found") is True, "surfshark Official page is on file")
    check(
        by_pub["surfshark-vpn"].get("trust_url") == "https://surfshark.com/trust-center",
        "surfshark Official page is first-party trust-center",
    )
    check("GDPR" not in (by_pub["surfshark-vpn"].get("certs") or []), "surfshark GDPR is not a mark")
    check("CCPA" not in (by_pub["surfshark-vpn"].get("certs") or []), "surfshark CCPA is not a mark")
    check(not instrument_url(by_pub["surfshark-vpn"], "dpa"), "surfshark DPA stays open")
    check(not (by_pub["surfshark-vpn"].get("processors") or []), "surfshark named list stays unread")
    qi_html = (ROOT / "site" / "c" / "queue-it.html").read_text(encoding="utf-8")
    check("<h1>Queue-it</h1>" in qi_html, "queue-it dossier is its own file")
    check("https://queue-it.com/data-processing-agreement" in qi_html, "queue-it dossier cites the DPA")
    check(
        "https://queue-it.com/data-processing-agreement-sub-processors" in qi_html,
        "queue-it dossier cites the named list",
    )
    check("https://queue-it.com/trust-center/security/" in qi_html, "queue-it dossier cites first-party security")
    check("vanta" not in qi_html.lower(), "queue-it dossier names no portal vendor")
    check("safebase" not in qi_html.lower(), "queue-it dossier names no portal vendor")
    check('rel="noopener noreferrer"' in qi_html, "queue-it outbound links use noopener")
    nf_html = (ROOT / "site" / "c" / "neuroflash.html").read_text(encoding="utf-8")
    check("<h1>Neuroflash</h1>" in nf_html, "neuroflash dossier is its own file")
    check("Official page · not on file" in nf_html, "neuroflash Official page stays open")
    check("vanta" not in nf_html.lower(), "neuroflash dossier names no portal vendor")
    rf_html = (ROOT / "site" / "c" / "roboflow.html").read_text(encoding="utf-8")
    check("<h1>Roboflow</h1>" in rf_html, "roboflow dossier is its own file")
    check("Official page · not on file" in rf_html, "roboflow Official page stays open")
    check("safebase" not in rf_html.lower(), "roboflow dossier names no portal vendor")
    ss_html = (ROOT / "site" / "c" / "surfshark-vpn.html").read_text(encoding="utf-8")
    check("<h1>Surfshark VPN</h1>" in ss_html, "surfshark dossier is its own file")
    check("https://surfshark.com/trust-center" in ss_html, "surfshark dossier cites first-party trust-center")
    check("vanta" not in ss_html.lower(), "surfshark dossier names no portal vendor")
    check("safebase" not in ss_html.lower(), "surfshark dossier names no portal vendor")

    # This cut: Completeness fill on on-file companies. CookieYes first-party
    # /sub-processors-list/ prints 20 names. Digital Ocean lands on
    # DigitalOcean. Gsuite (Google Workspace) lands on Google. SendGrid
    # lands on Twilio. Hotjar lands on Contentsquare. Official page stays
    # open. GDPR/CCPA-as-rights stay unread. List-page footer marks stay
    # unread. Osano Vanta chrome is not Official page. First-party
    # Completeness on Osano is not open. Fern stays silent.
    check(
        instrument_url(by_pub["cookieyes"], "dpa") == "https://www.cookieyes.com/dpa/",
        "cookieyes DPA stays first-party HTML",
    )
    check((by_pub["cookieyes"].get("file") or {}).get("dpa") == 20, "cookieyes DPA prints")
    check(
        instrument_url(by_pub["cookieyes"], "subprocessors")
        == "https://www.cookieyes.com/sub-processors-list/",
        "cookieyes named list is first-party HTML",
    )
    check((by_pub["cookieyes"].get("file") or {}).get("subprocessors") == 20, "cookieyes list printed")
    check(
        instrument_url(by_pub["cookieyes"], "privacy")
        == "https://www.cookieyes.com/privacy-policy/",
        "cookieyes privacy is first-party HTML",
    )
    check(by_pub["cookieyes"].get("found") is False, "cookieyes Official page stays open")
    check(not by_pub["cookieyes"].get("trust_url"), "cookieyes has no invented Official page")
    check("GDPR" not in (by_pub["cookieyes"].get("certs") or []), "cookieyes GDPR is not a mark")
    check("CCPA" not in (by_pub["cookieyes"].get("certs") or []), "cookieyes CCPA is not a mark")
    check("ISO 27001" not in (by_pub["cookieyes"].get("certs") or []), "cookieyes list-page ISO stays unread")
    check("HIPAA" not in (by_pub["cookieyes"].get("certs") or []), "cookieyes list-page HIPAA stays unread")
    cy_slugs = [p.get("slug") for p in (by_pub["cookieyes"].get("processors") or [])]
    cy_names = [p.get("name") for p in (by_pub["cookieyes"].get("processors") or [])]
    check("digitalocean" in cy_slugs, "cookieyes Digital Ocean lands on digitalocean")
    check("google" in cy_slugs, "cookieyes Gsuite / Analytics land on google")
    check("twilio" in cy_slugs, "cookieyes SendGrid lands on Twilio")
    check("contentsquare" in cy_slugs, "cookieyes Hotjar lands on Contentsquare")
    check("amazon-web-services" in cy_slugs, "cookieyes AWS lands on amazon-web-services")
    check("microsoft" in cy_slugs, "cookieyes Microsoft Clarity lands on microsoft")
    check("sendgrid" not in cy_slugs, "cookieyes does not invent a SendGrid dossier")
    check("digital-ocean" not in cy_slugs, "cookieyes does not invent a Digital Ocean dossier")
    check("gsuite-google-workspace" not in cy_slugs, "cookieyes does not invent a G Suite dossier")
    check("Mozilor Technologies Pvt Ltd" in cy_names, "cookieyes names Mozilor")
    check("Lemlist" in cy_names, "cookieyes names Lemlist")
    check("Cloudways Ltd" in cy_names, "cookieyes names Cloudways")
    check("lemlist" in by_pub, "lemlist is the filed CookieYes leftover")
    check("lemlist" in cy_slugs, "cookieyes Lemlist lands on lemlist")
    check("cloudways" not in by_pub, "cloudways is not a second DigitalOcean dossier")
    check("cloudways" not in cy_slugs, "cookieyes Cloudways lands on digitalocean")
    check("mozilor-technologies-pvt" not in by_pub, "mozilor leftover does not invent a dossier")
    check(by_pub["osano"].get("found") is False, "osano Vanta portal is not Official page")
    check(not by_pub["osano"].get("trust_url"), "osano portal is not the Official page URL")
    check(
        ((by_pub["osano"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.osano.com",
        "osano trust instrument keeps the portal URL as a link",
    )
    check(
        instrument_url(by_pub["osano"], "dpa") == "https://osano.trusthub.com/dpa",
        "osano portal DPA stays on file",
    )
    check((by_pub["osano"].get("file") or {}).get("dpa") == 20, "osano DPA prints")
    check(not (by_pub["osano"].get("processors") or []), "osano Vanta names stay unread")
    check((by_pub["osano"].get("file") or {}).get("subprocessors") == 10, "osano list URL stays dotted")
    check("GDPR" not in (by_pub["osano"].get("certs") or []), "osano GDPR is not a mark")
    check("CCPA" not in (by_pub["osano"].get("certs") or []), "osano CCPA is not a mark")
    check(by_pub["fern"].get("found") is False, "fern Official page stays open")
    check(by_pub["fern"]["domain"] == "buildwithfern.com", "fern stays the silent buildwithfern.com file")
    check("springserve" not in by_pub, "springserve stays aliased onto magnite")
    cy_html = (ROOT / "site" / "c" / "cookieyes.html").read_text(encoding="utf-8")
    check("<h1>CookieYes</h1>" in cy_html, "cookieyes dossier is its own file")
    check("https://www.cookieyes.com/dpa/" in cy_html, "cookieyes dossier cites the DPA")
    check("https://www.cookieyes.com/sub-processors-list/" in cy_html, "cookieyes dossier cites the named list")
    check("https://www.cookieyes.com/privacy-policy/" in cy_html, "cookieyes dossier cites first-party privacy")
    check("Official page · not on file" in cy_html, "cookieyes Official page stays open")
    check("vanta" not in cy_html.lower(), "cookieyes dossier names no portal vendor")
    check("safebase" not in cy_html.lower(), "cookieyes dossier names no portal vendor")
    os_html = (ROOT / "site" / "c" / "osano.html").read_text(encoding="utf-8")
    check("<h1>Osano</h1>" in os_html, "osano dossier is its own file")
    check("Official page · not on file" in os_html, "osano Official page stays open")
    check("https://trust.osano.com" in os_html, "osano dossier cites the portal as an instrument URL")
    check("vanta" not in os_html.lower(), "osano dossier names no portal vendor")
    check("safebase" not in os_html.lower(), "osano dossier names no portal vendor")

    # This cut: Completeness fill on TrustArc. Trust Center list prints
    # five names. AWS / Mailgun / Microsoft / Salesforce / Workato land
    # on existing files. Trust Center chrome is not Official page.
    # First-party /security 404s. Privacy and DPA paths bounce to the
    # Trust Center. The Trust Center DPA URL is a policies shell, not a
    # printed DPA. GDPR/CCPA-as-rights and portal SOC 2 stay unread.
    # Osano Official page stays open (portal already dropped).
    check(
        instrument_url(by_pub["trustarc"], "subprocessors")
        == "https://trust.trustarc.com/en-US/policies/sub-processors-and-affiliates",
        "trustarc named list is the Trust Center HTML table",
    )
    check((by_pub["trustarc"].get("file") or {}).get("subprocessors") == 20, "trustarc list printed")
    check(instrument_url(by_pub["trustarc"], "dpa") == "", "trustarc Trust Center DPA shell stays unread")
    check((by_pub["trustarc"].get("file") or {}).get("dpa") in (0, False, None), "trustarc DPA stays open")
    check(by_pub["trustarc"].get("found") is False, "trustarc Trust Center portal is not Official page")
    check(not by_pub["trustarc"].get("trust_url"), "trustarc portal is not the Official page URL")
    check(
        ((by_pub["trustarc"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.trustarc.com",
        "trustarc trust instrument keeps the portal URL as a link",
    )
    check(
        instrument_url(by_pub["trustarc"], "privacy")
        == "https://trust.trustarc.com/en-US/policies/trustarc-privacy-notice",
        "trustarc privacy stays the Trust Center notice",
    )
    check("GDPR" not in (by_pub["trustarc"].get("certs") or []), "trustarc GDPR is not a mark")
    check("CCPA" not in (by_pub["trustarc"].get("certs") or []), "trustarc CCPA is not a mark")
    check("SOC 2 Type II" not in (by_pub["trustarc"].get("certs") or []), "trustarc portal SOC 2 stays unread")
    check("ISO 27001" not in (by_pub["trustarc"].get("certs") or []), "trustarc ISO stays unread")
    ta_slugs = [p.get("slug") for p in (by_pub["trustarc"].get("processors") or [])]
    ta_names = [p.get("name") for p in (by_pub["trustarc"].get("processors") or [])]
    check("amazon-web-services" in ta_slugs, "trustarc AWS lands on amazon-web-services")
    check("mailgun" in ta_slugs, "trustarc Mailgun Technologies lands on mailgun")
    check("microsoft" in ta_slugs, "trustarc Microsoft lands on microsoft")
    check("salesforce" in ta_slugs, "trustarc Salesforce.com lands on salesforce")
    check("workato" in ta_slugs, "trustarc Workato lands on workato")
    check("aws" not in ta_slugs, "trustarc does not invent an AWS leftover")
    check("mailgun-technologies" not in ta_slugs, "trustarc does not invent a Mailgun leftover")
    check("salesforce-com" not in ta_slugs, "trustarc does not invent a Salesforce.com leftover")
    check("Amazon Web Services" in ta_names, "trustarc names Amazon Web Services")
    check("Workato, Inc" in ta_names, "trustarc names Workato")
    ta_html = (ROOT / "site" / "c" / "trustarc.html").read_text(encoding="utf-8")
    check("<h1>TrustArc Inc</h1>" in ta_html, "trustarc dossier is its own file")
    check("Official page · not on file" in ta_html, "trustarc Official page stays open")
    check("https://trust.trustarc.com" in ta_html, "trustarc dossier cites the portal as an instrument URL")
    check(
        "https://trust.trustarc.com/en-US/policies/sub-processors-and-affiliates" in ta_html,
        "trustarc dossier cites the named list",
    )
    check("vanta" not in ta_html.lower(), "trustarc dossier names no portal vendor")
    check("safebase" not in ta_html.lower(), "trustarc dossier names no portal vendor")

    from file_company_dpa_processors import PRIOR_ATTEMPTED, select_batch
    for slug in expected_batch:
        check(slug in PRIOR_ATTEMPTED, f"{slug} is on the next-increment skip list")
    leftover = select_batch(list(public["companies"]), by_enr)
    leftover_slugs = {r["slug"] for r in leftover}
    check(not leftover_slugs & set(expected_batch), f"this batch is not retried, got {leftover_slugs & set(expected_batch)}")
    for slug in (
        "navan", "vercel", "backblaze", "1password", "peak", "translated",
        "anaplan", "sarvam-ai", "salesloft", "verint-systems", "thoughtspot",
        "uniphore", "arkose-labs", "clazar", "cognition-ai",
        "sam-labs", "apideck", "client-success", "84codes-cloudamqp",
        "heygen", "modal", "surveysparrow", "coralogix",
        "help-scout", "lastpass", "recurly-com", "segment",
        "lob-com", "productboard", "dash0", "temporal", "neon", "smarsh",
        "panther-labs", "plume", "contentsquare", "uploadcare",
        "browserbase", "tableau", "accurx", "inkeep", "kyndryl",
        "data-zoo", "hightouch", "plivo", "smartrecruiters", "sms-magic",
        "cloudinary", "langfuse",
        "artie", "discourse", "pluralsight", "brightcove",
        "kombo-technologies", "litmus",
        "unbounce", "e2open", "krea", "boltz", "link-mobility", "arsys",
        "ask-ai", "sublime-security", "monetate", "protiviti",
        "telesign", "alphasights", "scoro", "absolute-security", "crowdin",
        "chargebee", "discord", "ada", "bugsnag",
        "exoscale", "hiddenlayer", "aha",
        "nodedata", "reversing-labs", "onespan", "rogo", "humans-and",
        "leaseweb-global", "immunify360", "invoiceexpress",
        "support-zebra", "softwarex", "telegram", "skyhigh-security",
        "softserve", "surveylab", "e-core", "concentrix", "tropic",
        "hcl-tech", "luma-ai", "black-diamond-development", "tokenx",
        "beyond", "charles-schwab-corporation", "replicate", "keycdn",
        "name-com",
        "netcore-cloud", "church-and-dwight", "cognizant", "copart",
        "fedex", "epic-games", "flex-ltd", "energy-transfer-partners",
        "resend", "superhuman", "svix", "live-nation-entertainment",
        "hca-healthcare", "grubhub", "jfrog", "informatica", "netflix",
        "nutanix",
        "twitter", "sysco", "simulations-plus", "spotify",
        "phillips-66", "synopsys", "verimatrix", "vitec-software",
        "vroom-com", "wipro", "xunlei", "yandex", "zillow", "zspace", "zuken",
        "planhat", "rev", "timescale", "jitsu", "smartcat-platform", "transcend",
        "ckeditor", "serpapi", "magnite", "opswat", "chili-piper", "fingerprintjs",
        "whereby", "formspree", "status-io", "dagster", "statsig",
        "contrast-security", "wochit", "chargehound", "churnkey", "ndm-global",
        "rb2b", "last9", "headwayapp", "jitterbit", "meilisearch", "vespa-ai",
        "pipedream", "stigg", "tandem-health", "adeptid", "cardinal-path",
        "cielo", "cloudorizon", "converteo-sas", "datafold", "dare-to-change",
        "firetext-communications", "forsta-as",
        "frequency-networks", "intech-solution", "ip-info",
        "j-labs-spoika-z-ograniczona-odpowiedzialnoscia", "keen-io",
        "polar-signals", "rare-patient-voice", "atoms-retex", "tq-solutions",
        "the-udder-group-t-a-udder", "warmly-ai",
        "vroom-consultancy-worldofwork", "xfive", "zilker-trail-consulting",
        "zipdx", "hireport-nl", "signalwire",
        "mezmo", "oopspam", "tremendous", "zamzar", "jumpcloud-iam", "wowza",
        "pandadoc", "zenlayer", "observe", "explo", "castlabs", "servers-com",
        "icinga", "docdelta", "baxter-planning-systems", "datapacket",
        "media-connect",
    ):
        check(slug in PRIOR_ATTEMPTED, f"{slug} leftover walk stays on the skip list")
        check(slug not in leftover_slugs, f"{slug} leftover is not retried")

    for slug, rec in filed_dpa.items():
        html = (ROOT / "site" / "c" / f"{slug}.html").read_text(encoding="utf-8")
        check(rec["url"] in html, f"{slug} dossier cites the DPA URL")
        check('rel="noopener noreferrer"' in html, f"{slug} outbound links use noopener")
    for slug, rec in filed_sub.items():
        html = (ROOT / "site" / "c" / f"{slug}.html").read_text(encoding="utf-8")
        check(rec["url"] in html, f"{slug} dossier cites the list URL")
        check('rel="noopener noreferrer"' in html, f"{slug} outbound links use noopener")
    # This cut: first-party Completeness DPA on Yandex. Section 6 names
    # affiliates / third-party subprocessors with no printed organization
    # table. Zillow /legal/dpa is a JS real-estate listing shell. Xunlei
    # well-known DPA paths return the Chinese homepage. zSpace /dpa is an
    # empty-title GTM shell. Zuken homepage-bounces. Vroom and Wipro DPA
    # probes 404. Do not invent domains. No new aliases.
    check(
        instrument_url(by_pub["yandex"], "dpa")
        == "https://yandex.com/legal/dpa/en/",
        "yandex DPA is first-party HTML",
    )
    check((by_pub["yandex"].get("file") or {}).get("dpa") == 20, "yandex DPA prints")
    check(not (by_pub["yandex"].get("processors") or []), "yandex named list stays unread")
    check((by_pub["yandex"].get("file") or {}).get("subprocessors") in (0, False, None), "yandex processors stay open")
    yandex_html = (ROOT / "site" / "c" / "yandex.html").read_text(encoding="utf-8")
    check("https://yandex.com/legal/dpa/en/" in yandex_html, "yandex dossier cites the DPA")
    check('rel="noopener noreferrer"' in yandex_html, "yandex outbound links use noopener")
    # Prior cut: first-party Completeness DPA on Synopsys. Named list on
    # Verimatrix from the printed product subprocessor table only.
    # Website-visitor / CRM vendor tables (AdRoll, Google Ads, OneTrust)
    # stay unread. Twitter /dpa is the @dpa X profile. Sysco
    # /legal/data-processing-addendum is a Next.js empty shell.
    # Simulations Plus is a vendor-facing PDF resource card. Spotify
    # legal DPA is an Oh no error page. Dataiku SAS / Grafana /
    # Pager Duty alias onto existing files. FluentD, Icinga,
    # Jscrambler, and Streamsets stay leftover graph nodes. Do not
    # invent domains.
    check(
        instrument_url(by_pub["synopsys"], "dpa")
        == "https://www.synopsys.com/company/legal/dpa-supplement.html",
        "synopsys DPA is first-party HTML",
    )
    check((by_pub["synopsys"].get("file") or {}).get("dpa") == 20, "synopsys DPA prints")
    check(not (by_pub["synopsys"].get("processors") or []), "synopsys named list stays unread")
    check(
        instrument_url(by_pub["verimatrix"], "subprocessors")
        == "https://www.verimatrix.com/sub-processors/",
        "verimatrix list URL is first-party HTML",
    )
    check((by_pub["verimatrix"].get("file") or {}).get("subprocessors") == 20, "verimatrix processors print")
    vx_names = [p.get("name") for p in (by_pub["verimatrix"].get("processors") or [])]
    vx_slugs = [p.get("slug") for p in (by_pub["verimatrix"].get("processors") or [])]
    check(len(vx_names) == 14, f"verimatrix printed 14 product subprocessors, got {len(vx_names)}")
    check("Amazon Web Services" in vx_names, "verimatrix names AWS")
    check("Dataiku SAS" in vx_names, "verimatrix names Dataiku SAS")
    check("Elasticsearch (including Kabana)" in vx_names, "verimatrix names Elasticsearch")
    check("Looker" in vx_names, "verimatrix names Looker")
    check("OpsGenie" in vx_names, "verimatrix names OpsGenie")
    check("Pager Duty" in vx_names, "verimatrix names Pager Duty")
    check("AdRoll" not in vx_names, "verimatrix does not name website-visitor AdRoll")
    check("OneTrust" not in vx_names, "verimatrix does not name website-visitor OneTrust")
    check("amazon-web-services" in vx_slugs, "verimatrix AWS uses the Amazon Web Services file")
    check("dataiku" in vx_slugs, "verimatrix Dataiku SAS uses the Dataiku file")
    check("grafana-labs" in vx_slugs, "verimatrix Grafana uses the Grafana Labs file")
    check("google" in vx_slugs, "verimatrix Looker uses the Google file")
    check("atlassian" in vx_slugs, "verimatrix OpsGenie uses the Atlassian file")
    check("pagerduty" in vx_slugs, "verimatrix Pager Duty uses the PagerDuty file")
    check("dataiku-sas" not in by_pub, "verimatrix does not invent a Dataiku SAS dossier")
    check("grafana" not in by_pub, "verimatrix does not invent a Grafana dossier")
    check("pager-duty" not in by_pub, "verimatrix does not invent a Pager Duty dossier")
    # Expand hour 9063bca9bc filed silent first-party leftovers for
    # Fluentd / Jscrambler / Icinga. Keep those rows. StreamSets is IBM
    # (streamsets.com 301s to IBM StreamSets) — do not keep the silent dossier.
    check("fluentd" in by_pub, "fluentd is the expand-hour silent file")
    check(by_pub["fluentd"].get("domain") == "fluentd.org", "fluentd keeps fluentd.org")
    check(by_pub["fluentd"].get("found") is False, "fluentd Official page stays open")
    check("icinga" in by_pub, "icinga is the expand-hour silent file")
    check(by_pub["icinga"].get("domain") == "icinga.com", "icinga keeps icinga.com")
    check(by_pub["icinga"].get("found") is False, "icinga Official page stays open")
    check("jscrambler" in by_pub, "jscrambler is the expand-hour silent file")
    check(by_pub["jscrambler"].get("domain") == "jscrambler.com", "jscrambler keeps jscrambler.com")
    check(by_pub["jscrambler"].get("found") is False, "jscrambler Official page stays open")
    check("streamsets" not in by_pub, "streamsets is not a second IBM dossier")
    # Prior cut: first-party Completeness DPA + named list on Nutanix.
    # Live Nation /dpa is a Next.js shell (empty title, no printed DPA body).
    # HCA appendix is a privacy-policy website vendor list (title “Arrow Right”).
    # Resend markdown/JS list and Superhuman JS list stay unread. Svix DPA
    # probes 404. Grubhub /dpa is a same-title SPA. JFrog AWS WAF 202.
    # Informatica homepage bounce. Netflix NotFound. Cardtronics USA aliases
    # onto NCR Voyix. Accenture International aliases onto Accenture.
    # Flash Global Logistics is the named-processor-gap expand file
    # (flashglobal.com). Baxter Planning Systems is now the named-by-1
    # expand file (baxterplanning.com). Do not alias Baxter Planning
    # onto Baxter International.
    check(
        instrument_url(by_pub["nutanix"], "dpa")
        == "https://www.nutanix.com/legal/data-processing-addendum",
        "nutanix DPA is first-party HTML",
    )
    check((by_pub["nutanix"].get("file") or {}).get("dpa") == 20, "nutanix DPA prints")
    check(
        instrument_url(by_pub["nutanix"], "subprocessors")
        == "https://www.nutanix.com/trust/subprocessors",
        "nutanix list URL is first-party HTML",
    )
    check((by_pub["nutanix"].get("file") or {}).get("subprocessors") == 20, "nutanix processors print")
    nx_names = [p.get("name") for p in (by_pub["nutanix"].get("processors") or [])]
    nx_slugs = [p.get("slug") for p in (by_pub["nutanix"].get("processors") or [])]
    check(len(nx_names) == 19, f"nutanix printed 19 named processors, got {len(nx_names)}")
    check("Amazon Web Services, Inc" in nx_names, "nutanix names AWS")
    check("Intercom, Inc" in nx_names, "nutanix names Intercom")
    check("Twilio Inc" in nx_names, "nutanix names Twilio")
    check("Google Cloud Provider" in nx_names, "nutanix names Google Cloud Provider")
    check("Google LLC" in nx_names, "nutanix names Google LLC")
    check("Google Gemini" in nx_names, "nutanix names Google Gemini")
    check("Cardtronics USA, Inc" in nx_names, "nutanix names Cardtronics USA")
    check("Accenture International Limited" in nx_names, "nutanix names Accenture International")
    check("Flash Global Logistics, Inc" in nx_names, "nutanix names Flash Global Logistics")
    check("Baxter Planning Systems, Inc" in nx_names, "nutanix names Baxter Planning Systems")
    check("amazon-web-services" in nx_slugs, "nutanix AWS uses the Amazon Web Services file")
    check("intercom" in nx_slugs, "nutanix Intercom uses the Intercom file")
    check("twilio" in nx_slugs, "nutanix Twilio uses the Twilio file")
    check("google" in nx_slugs, "nutanix Google Cloud / Gemini uses the Google file")
    check("ncr-voyix" in nx_slugs, "nutanix Cardtronics USA uses the NCR Voyix file")
    check("accenture" in nx_slugs, "nutanix Accenture International uses the Accenture file")
    check("cardtronics-usa" not in by_pub, "nutanix does not invent a Cardtronics dossier")
    check("accenture-international" not in by_pub, "nutanix does not invent an Accenture International dossier")
    check("baxter-planning-systems" in by_pub, "nutanix Baxter Planning uses the named-processor-gap file")
    check(by_pub["baxter-planning-systems"].get("domain") == "baxterplanning.com", "baxter-planning-systems keeps the expand domain")
    check("flash-global-logistics" in by_pub, "nutanix Flash Global Logistics uses the named-processor-gap file")
    check(by_pub["flash-global-logistics"].get("domain") == "flashglobal.com", "flash-global-logistics keeps the expand domain")
    check("baxter-international" not in nx_slugs, "nutanix does not alias Baxter Planning onto Baxter International")
    # Prior cut: open is the honest result. Netcore Cloud SafeBase
    # itemUid catalog, Church & Dwight / Copart / Energy Transfer /
    # FedEx same-title SPA shells, Cognizant homepage bounce, Epic
    # Games 403s, Flex distributed-power-architecture glossary, and
    # Comfort Systems HTTP 202 probes stay unread.
    # Prior cut: open is the honest result. HCL SaaS DPA is PDF-only.
    # Luma's printed DPA is on lumalabs.ai, not the on-file luma.ai host.
    # Black Diamond / TokenX / Beyond / Schwab same-title SPA shells,
    # Replicate enterprise-sales DPA, KeyCDN support-request GDPR page,
    # and Name.com reseller PDF stay unread.
    # Prior cut: open is the honest result. SupportZebra same-title WordPress
    # blog bounce, SoftwareX Wix/Parastorage JS-shell, Telegram same-title
    # homepage, SoftServe 302 Loading shell, Skyhigh legal-notices hub,
    # SurveyLab / e-Core / Concentrix homepage bounces stay unread. Tropic
    # already has a named list; DPA probes 404.
    # Prior cut: first-party Completeness DPA on Imunify360 and InvoiceXpress.
    # Nodedata /dpa is a SvelteKit soft-404. ReversingLabs /data-processing-
    # addendum is a Next.js marketing shell. OneSpan PDF / privacy-center,
    # Rogo Framer shell, Leaseweb JS config shell, and Humans& same-title
    # SPA stay unread. Imunify360 DPA annex table is not a cited list URL.
    check(
        instrument_url(by_pub["immunify360"], "dpa")
        == "https://imunify360.com/legal/data-processing-addendum/",
        "immunify360 DPA is first-party HTML",
    )
    check((by_pub["immunify360"].get("file") or {}).get("dpa") == 20, "immunify360 DPA prints")
    check(not (by_pub["immunify360"].get("processors") or []), "immunify360 named list stays unread")
    check((by_pub["immunify360"].get("file") or {}).get("subprocessors") in (0, False, None), "immunify360 processors stay open")
    check(
        instrument_url(by_pub["invoiceexpress"], "dpa")
        == "https://invoicexpress.com/data-processing-terms/",
        "invoiceexpress DPA is first-party HTML",
    )
    check((by_pub["invoiceexpress"].get("file") or {}).get("dpa") == 20, "invoiceexpress DPA prints")
    check(not (by_pub["invoiceexpress"].get("processors") or []), "invoiceexpress named list stays unread")
    check((by_pub["invoiceexpress"].get("file") or {}).get("subprocessors") in (0, False, None), "invoiceexpress processors stay open")
    # Prior cut: first-party Completeness DPA on Exoscale and HiddenLayer.
    # Aha! first-party HTML table. Chargebee Nuxt JS-shell titled DPA stays
    # unread. Discord /privacy/dpa is the privacy policy. Ada SafeBase
    # catalog stays unread. Bugsnag /legal/dpa parent-bounces to SmartBear.
    # Functional Software aliases onto Sentry. O+ZWSP+penAI aliases onto
    # OpenAI. Duo Security aliases onto Cisco. Rocket Science Group already
    # lands on Mailchimp. OOPSpam and Pipedream stay leftover graph nodes.
    check(
        instrument_url(by_pub["exoscale"], "dpa") == "https://www.exoscale.com/dpa/",
        "exoscale DPA is first-party HTML",
    )
    check((by_pub["exoscale"].get("file") or {}).get("dpa") == 20, "exoscale DPA prints")
    check(not (by_pub["exoscale"].get("processors") or []), "exoscale named list stays unread")
    check((by_pub["exoscale"].get("file") or {}).get("subprocessors") in (0, False, None), "exoscale processors stay open")
    check(
        instrument_url(by_pub["hiddenlayer"], "dpa") == "https://www.hiddenlayer.com/dpa",
        "hiddenlayer DPA is first-party HTML",
    )
    check((by_pub["hiddenlayer"].get("file") or {}).get("dpa") == 20, "hiddenlayer DPA prints")
    check(not (by_pub["hiddenlayer"].get("processors") or []), "hiddenlayer named list stays unread")
    check((by_pub["hiddenlayer"].get("file") or {}).get("subprocessors") in (0, False, None), "hiddenlayer processors stay open")
    aha_names = [p.get("name") for p in (by_pub["aha"].get("processors") or [])]
    aha_slugs = [p.get("slug") for p in (by_pub["aha"].get("processors") or [])]
    check(
        instrument_url(by_pub["aha"], "subprocessors")
        == "https://www.aha.io/legal/subprocessors",
        "aha list URL is first-party HTML",
    )
    check((by_pub["aha"].get("file") or {}).get("subprocessors") == 20, "aha processors print")
    check(len(aha_names) == 14, f"aha printed 14 named processors, got {len(aha_names)}")
    check("Amazon Web Services, Inc" in aha_names, "aha names AWS")
    check("Functional Software, Inc" in aha_names, "aha names Functional Software")
    check("Duo Security, Inc" in aha_names, "aha names Duo Security")
    check("The Rocket Science Group, LLC" in aha_names, "aha names Rocket Science Group")
    check("amazon-web-services" in aha_slugs, "aha AWS uses the Amazon Web Services file")
    check("sentry" in aha_slugs, "aha Functional Software uses the Sentry file")
    check("cisco" in aha_slugs, "aha Duo Security uses the Cisco file")
    check("openai" in aha_slugs, "aha OpenAI uses the OpenAI file")
    check("mailchimp" in aha_slugs, "aha Rocket Science Group uses the Mailchimp file")
    check("oopspam" in by_pub, "aha OOPSpam uses the named-processor-gap file")
    check(by_pub["oopspam"].get("domain") == "oopspam.com", "oopspam official domain is oopspam.com")
    check("pipedream" in by_pub, "aha Pipedream uses the named-processor-gap file")
    check(by_pub["pipedream"].get("domain") == "pipedream.com", "pipedream official domain is pipedream.com")
    check("o-penai" not in by_pub, "aha does not invent an o-penai dossier")
    check("duo-security" not in by_pub, "aha does not invent a Duo Security dossier")
    check("functional-software" not in by_pub, "aha does not invent a Functional Software dossier")
    # Prior cut: first-party Completeness DPA on Absolute Security and
    # AlphaSights. AlphaSights and Scoro first-party HTML tables. Crowdin
    # privacy-policy glossary (Client / User / Visitor) stays unread. Gemini
    # aliases onto Google. ZipDX / PlanHat / Squadcast stay leftover graph
    # nodes. Scoro DPA homepage-bounce stays open.
    check(
        instrument_url(by_pub["absolute-security"], "dpa")
        == "https://www.absolute.com/company/legal/data-processing-addendum",
        "absolute-security DPA is first-party HTML",
    )
    check((by_pub["absolute-security"].get("file") or {}).get("dpa") == 20, "absolute-security DPA prints")
    check(not (by_pub["absolute-security"].get("processors") or []), "absolute-security named list stays unread")
    check((by_pub["absolute-security"].get("file") or {}).get("subprocessors") in (0, False, None), "absolute-security processors stay open")
    check(
        instrument_url(by_pub["alphasights"], "dpa") == "https://www.alphasights.com/dpa/",
        "alphasights DPA is first-party HTML",
    )
    check((by_pub["alphasights"].get("file") or {}).get("dpa") == 20, "alphasights DPA prints")
    as_names = [p.get("name") for p in (by_pub["alphasights"].get("processors") or [])]
    as_slugs = [p.get("slug") for p in (by_pub["alphasights"].get("processors") or [])]
    check(
        instrument_url(by_pub["alphasights"], "subprocessors")
        == "https://www.alphasights.com/sub-processors/",
        "alphasights list URL is first-party HTML",
    )
    check((by_pub["alphasights"].get("file") or {}).get("subprocessors") == 20, "alphasights processors print")
    check(len(as_names) == 18, f"alphasights printed 18 named processors, got {len(as_names)}")
    check("Amazon Web Services" in as_names, "alphasights names AWS")
    check("Twilio Inc" in as_names, "alphasights names Twilio")
    check("Zoom Video Communications, Inc" in as_names, "alphasights names Zoom")
    check("Google Cloud EMEA Limited" in as_names, "alphasights names Google Cloud EMEA")
    check("amazon-web-services" in as_slugs, "alphasights AWS uses the Amazon Web Services file")
    check("twilio" in as_slugs, "alphasights Twilio uses the Twilio file")
    check("zoom" in as_slugs, "alphasights Zoom uses the Zoom file")
    check("google" in as_slugs, "alphasights Google Cloud EMEA uses the Google file")
    check("zipdx" in by_pub, "alphasights ZipDX uses the named-processor-gap file")
    check(by_pub["zipdx"].get("domain") == "zipdx.info", "zipdx official domain is zipdx.info")
    check(
        instrument_url(by_pub["scoro"], "subprocessors")
        == "https://www.scoro.com/subprocessor-list/",
        "scoro list URL is first-party HTML",
    )
    check((by_pub["scoro"].get("file") or {}).get("subprocessors") == 20, "scoro processors print")
    sc_names = [p.get("name") for p in (by_pub["scoro"].get("processors") or [])]
    sc_slugs = [p.get("slug") for p in (by_pub["scoro"].get("processors") or [])]
    check(len(sc_names) == 15, f"scoro printed 15 named processors, got {len(sc_names)}")
    check("Amazon Web Services" in sc_names, "scoro names AWS")
    check("Gemini" in sc_names, "scoro names Gemini")
    check("Google Cloud Platform" in sc_names, "scoro names Google Cloud Platform")
    check("Google Workspace" in sc_names, "scoro names Google Workspace")
    check("Hetzner" in sc_names, "scoro names Hetzner")
    check("amazon-web-services" in sc_slugs, "scoro AWS uses the Amazon Web Services file")
    check("google" in sc_slugs, "scoro Gemini / GCP / Workspace use the Google file")
    check("hetzner-online" in sc_slugs, "scoro Hetzner uses the Hetzner Online file")
    check("planhat" in by_pub, "scoro PlanHat uses the named-processor-gap file")
    check(by_pub["planhat"].get("domain") == "planhat.com", "planhat official domain is planhat.com")
    check("squadcast" not in by_pub, "scoro does not invent a Squadcast dossier")
    check("solarwinds" in sc_slugs, "scoro Squadcast uses the SolarWinds file")
    check("gemini" not in by_pub, "scoro does not invent a Gemini dossier")
    # Prior cut: first-party Completeness DPA on strongDM. Koala first-party
    # HTML list. SendGrid aliases onto Twilio. Mode aliases onto ThoughtSpot.
    # Kombo PDF-download DPA and Litmus→Validity parent list stay open.
    check(
        instrument_url(by_pub["strongdm"], "dpa")
        == "https://www.strongdm.com/legal/data-processing-agreement",
        "strongdm DPA is first-party HTML",
    )
    check((by_pub["strongdm"].get("file") or {}).get("dpa") == 20, "strongdm DPA prints")
    check(not (by_pub["strongdm"].get("processors") or []), "strongdm SafeBase list stays unread")
    koala_names = [p.get("name") for p in (by_pub["konfetti-koala"].get("processors") or [])]
    koala_slugs = [p.get("slug") for p in (by_pub["konfetti-koala"].get("processors") or [])]
    check(
        instrument_url(by_pub["konfetti-koala"], "subprocessors")
        == "https://getkoala.com/legal/subprocessors",
        "konfetti-koala list URL is first-party HTML",
    )
    check((by_pub["konfetti-koala"].get("file") or {}).get("subprocessors") == 20, "konfetti-koala processors print")
    check(len(koala_names) == 4, f"konfetti-koala printed 4 named processors, got {len(koala_names)}")
    check("Amazon Web Services" in koala_names, "konfetti-koala names AWS")
    check("Cloudflare" in koala_names, "konfetti-koala names Cloudflare")
    check("SendGrid" in koala_names, "konfetti-koala names SendGrid")
    check("Mode" in koala_names, "konfetti-koala names Mode")
    check("amazon-web-services" in koala_slugs, "konfetti-koala AWS uses the Amazon Web Services file")
    check("cloudflare" in koala_slugs, "konfetti-koala Cloudflare uses the Cloudflare file")
    check("twilio" in koala_slugs, "konfetti-koala SendGrid uses the Twilio file")
    check("thoughtspot" in koala_slugs, "konfetti-koala Mode uses the ThoughtSpot file")
    check("mode" not in by_pub, "konfetti-koala does not invent a Mode dossier")
    koala_html = (ROOT / "site" / "c" / "konfetti-koala.html").read_text(encoding="utf-8")
    check("./thoughtspot.html\">Mode" in koala_html, "konfetti-koala Mode cross-links to ThoughtSpot")
    check("clearbit" not in by_pub, "Help Scout does not invent a Clearbit dossier")
    hs_slugs = [p.get("slug") for p in (by_pub["help-scout"].get("processors") or [])]
    check("hubspot" in hs_slugs, "help-scout Clearbit uses the HubSpot file")
    help_html = (ROOT / "site" / "c" / "help-scout.html").read_text(encoding="utf-8")
    check("./hubspot.html\">Clearbit" in help_html, "help-scout Clearbit cross-links to HubSpot")
    check("dpa" not in ((by_enr["kombo-technologies"].get("links") or {})), "Kombo PDF DPA stays off file")
    check(not (by_pub["litmus"].get("processors") or []), "Litmus names no parent-company processors")
    # Prior cut: first-party Completeness DPA on Artie, Discourse, Pluralsight.
    # Brightcove first-party HTML list. Bending Spoons parent-affiliate row
    # stays unread. Cloudfront / Elastic Search / Google Ad Manager alias
    # onto existing register slugs. PDF DPA and CSS-grid / JS-shell lists
    # stay open.
    check(
        instrument_url(by_pub["artie"], "dpa")
        == "https://www.artie.com/docs/legal/data-processing-addendum",
        "artie DPA is first-party HTML",
    )
    check((by_pub["artie"].get("file") or {}).get("dpa") == 20, "artie DPA prints")
    check(not (by_pub["artie"].get("processors") or []), "artie portal list stays unread")
    check(
        instrument_url(by_pub["discourse"], "dpa")
        == "https://www.discourse.org/data-processing-addendum",
        "discourse DPA is first-party HTML",
    )
    check((by_pub["discourse"].get("file") or {}).get("dpa") == 20, "discourse DPA prints")
    check(
        instrument_url(by_pub["pluralsight"], "dpa") == "https://www.pluralsight.com/terms/dpa",
        "pluralsight DPA is first-party HTML",
    )
    check((by_pub["pluralsight"].get("file") or {}).get("dpa") == 20, "pluralsight DPA prints")
    check(not (by_pub["pluralsight"].get("processors") or []), "pluralsight JS-shell list stays unread")
    bc_names = [p.get("name") for p in (by_pub["brightcove"].get("processors") or [])]
    bc_slugs = [p.get("slug") for p in (by_pub["brightcove"].get("processors") or [])]
    check(
        instrument_url(by_pub["brightcove"], "subprocessors")
        == "https://www.brightcove.com/legal/services-subprocessors",
        "brightcove list URL is first-party HTML",
    )
    check((by_pub["brightcove"].get("file") or {}).get("subprocessors") == 20, "brightcove processors print")
    check(len(bc_names) == 31, f"brightcove printed 31 named processors, got {len(bc_names)}")
    check("Amazon Web Services" in bc_names, "brightcove names AWS")
    check("Cloudfront" in bc_names, "brightcove names Cloudfront")
    check("Elastic Search" in bc_names, "brightcove names Elastic Search")
    check("Google Ad Manager" in bc_names, "brightcove names Google Ad Manager")
    check("Google Cloud Platform" in bc_names, "brightcove names Google Cloud Platform")
    check("MessageBird (Pusher)" in bc_names, "brightcove names MessageBird (Pusher)")
    check("Bending Spoons and its affiliates" not in bc_names, "brightcove parent-affiliate stays off file")
    check("amazon-web-services" in bc_slugs, "brightcove Cloudfront uses the Amazon Web Services file")
    check("elastic" in bc_slugs, "brightcove Elastic Search uses the Elastic file")
    check("google" in bc_slugs, "brightcove Google Ad Manager uses the Google file")
    check("messagebird" in bc_slugs, "brightcove MessageBird uses the MessageBird file")
    check("mongodb" in bc_slugs, "brightcove MongoDB / Atlas uses the MongoDB file")
    check("openai" in bc_slugs, "brightcove OpenAI Ireland uses the OpenAI file")
    check("castlabs" in by_pub, "brightcove CastLabs uses the named-processor-gap file")
    check(by_pub["castlabs"].get("domain") == "castlabs.com", "castlabs official domain is castlabs.com")
    check("keen-io" in by_pub, "brightcove Keen.io uses the named-processor-gap file")
    check(by_pub["keen-io"].get("domain") == "keen.io", "keen-io official domain is keen.io")
    check("last9" in by_pub, "brightcove Last9 uses the named-processor-gap file")
    check(by_pub["last9"].get("domain") == "last9.io", "last9 official domain is last9.io")
    check(by_pub["wowza"].get("domain") == "wowza.com", "brightcove Wowza uses the existing Wowza file")
    check("pigeonlab" not in by_pub, "brightcove does not invent a PigeonLab dossier")
    check("bending-spoons-and-its-affiliates" not in by_pub, "brightcove does not invent a Bending Spoons affiliates dossier")
    # Prior cut: first-party HTML lists. Combined / unnamed / parent / PDF rows
    # stay unread. Same-company leftovers alias onto existing register slugs.
    datazoo_names = [p.get("name") for p in (by_pub["data-zoo"].get("processors") or [])]
    datazoo_slugs = [p.get("slug") for p in (by_pub["data-zoo"].get("processors") or [])]
    check(
        instrument_url(by_pub["data-zoo"], "subprocessors")
        == "https://datazoo.com/policy/data-sub-processor-list",
        "data-zoo list URL is the first-party policy page",
    )
    check((by_pub["data-zoo"].get("file") or {}).get("subprocessors") == 20, "data-zoo processors print")
    check(len(datazoo_names) == 16, f"data-zoo printed 16 named processors, got {len(datazoo_names)}")
    check("Aha!" in datazoo_names, "data-zoo names Aha!")
    check("Google Cloud Platform" in datazoo_names, "data-zoo names Google Cloud Platform")
    check("Microsoft Office" in datazoo_names, "data-zoo names Microsoft Office")
    check("Vanta" not in datazoo_names, "data-zoo portal vendor Vanta stays off file")
    check("google" in datazoo_slugs, "data-zoo GCP uses the Google file")
    check("microsoft" in datazoo_slugs, "data-zoo Microsoft Office uses the Microsoft file")
    check("sentry" in datazoo_slugs, "data-zoo Sentry uses the Sentry file")
    check(by_pub["crushftp"].get("domain") == "crushftp.com", "data-zoo CrushFTP uses the existing CrushFTP file")
    check("voyager" not in by_pub, "voyager is not a second Voyager dossier")
    check("voyager" not in by_enr, "voyager is not a second Voyager dossier")
    check("voyager-internet" in by_pub, "data-zoo Voyager uses the Voyager Internet file")
    check(by_pub["voyager-internet"].get("domain") == "voyager.nz", "voyager-internet official domain is voyager.nz")
    check(
        by_pub["employment-hero"].get("domain") == "employmenthero.com",
        "data-zoo Employment Hero uses the existing Employment Hero file",
    )
    ht_names = [p.get("name") for p in (by_pub["hightouch"].get("processors") or [])]
    ht_slugs = [p.get("slug") for p in (by_pub["hightouch"].get("processors") or [])]
    check(
        instrument_url(by_pub["hightouch"], "subprocessors") == "https://hightouch.com/subprocessors",
        "hightouch list URL is first-party HTML",
    )
    check((by_pub["hightouch"].get("file") or {}).get("subprocessors") == 20, "hightouch processors print")
    check(len(ht_names) == 14, f"hightouch printed 14 named processors, got {len(ht_names)}")
    check("Amazon Web Services, Inc" in ht_names, "hightouch names AWS")
    check("HotJar, Ltd" in ht_names, "hightouch names HotJar")
    check("amazon-web-services" in ht_slugs, "hightouch AWS uses the Amazon Web Services file")
    check("contentsquare" in ht_slugs, "hightouch HotJar uses the Contentsquare file")
    check("chili-piper" in by_pub, "hightouch Chili Piper uses the named-processor-gap file")
    check(by_pub["chili-piper"].get("domain") == "chilipiper.com", "chili-piper keeps the expand domain")
    plivo_names = [p.get("name") for p in (by_pub["plivo"].get("processors") or [])]
    plivo_slugs = [p.get("slug") for p in (by_pub["plivo"].get("processors") or [])]
    check(
        instrument_url(by_pub["plivo"], "subprocessors") == "https://www.plivo.com/legal/subprocessors/",
        "plivo list URL is first-party HTML",
    )
    check((by_pub["plivo"].get("file") or {}).get("subprocessors") == 20, "plivo processors print")
    check(len(plivo_names) == 31, f"plivo printed 31 named processors, got {len(plivo_names)}")
    check("Open AI" in plivo_names, "plivo names Open AI")
    check("openai" in plivo_slugs, "plivo Open AI uses the OpenAI file")
    check("linkedin" in plivo_slugs, "plivo LinkedIn Sales Navigator uses the LinkedIn file")
    check("Grok, Perplexity" not in plivo_names, "plivo combined Grok/Perplexity stays off file")
    check("PunHub" not in plivo_names, "plivo PunHub stays off file")
    check("punhub" not in by_pub, "plivo does not invent a PunHub dossier")
    sr_names = [p.get("name") for p in (by_pub["smartrecruiters"].get("processors") or [])]
    sr_slugs = [p.get("slug") for p in (by_pub["smartrecruiters"].get("processors") or [])]
    check(
        instrument_url(by_pub["smartrecruiters"], "subprocessors")
        == "https://www.smartrecruiters.com/legal/subprocessors/",
        "smartrecruiters list URL is first-party HTML",
    )
    check((by_pub["smartrecruiters"].get("file") or {}).get("subprocessors") == 20, "smartrecruiters processors print")
    check(len(sr_names) == 41, f"smartrecruiters printed 41 named processors, got {len(sr_names)}")
    check("SendGrid Inc" in sr_names, "smartrecruiters names SendGrid")
    check("twilio" in sr_slugs, "smartrecruiters SendGrid uses the Twilio file")
    check("microsoft" in sr_slugs, "smartrecruiters Microsoft Ireland uses the Microsoft file")
    check("deepl" in sr_slugs, "smartrecruiters DeepL SE uses the DeepL file")
    check("dispatch" in sr_slugs, "smartrecruiters Dispatch uses the filed Dispatch Integration row")
    check(
        by_pub["dispatch"]["name"] == "Dispatch Integration",
        "smartrecruiters Dispatch dossier is Dispatch Integration",
    )
    sms_names = [p.get("name") for p in (by_pub["sms-magic"].get("processors") or [])]
    sms_slugs = [p.get("slug") for p in (by_pub["sms-magic"].get("processors") or [])]
    check(
        instrument_url(by_pub["sms-magic"], "subprocessors")
        == "https://trust.sms-magic.com/subprocessors/",
        "sms-magic list URL is the first-party trust page",
    )
    check((by_pub["sms-magic"].get("file") or {}).get("subprocessors") == 20, "sms-magic processors print")
    check(len(sms_names) == 17, f"sms-magic printed 17 named processors, got {len(sms_names)}")
    check("Fresh Desk" in sms_names, "sms-magic names Fresh Desk")
    check("Pardot" in sms_names, "sms-magic names Pardot")
    check("Quick Books" in sms_names, "sms-magic names Quick Books")
    check("freshworks" in sms_slugs, "sms-magic Fresh Desk uses the Freshworks file")
    check("salesforce" in sms_slugs, "sms-magic Pardot uses the Salesforce file")
    check("intuit" in sms_slugs, "sms-magic Quick Books uses the Intuit file")
    check("Telecom Partners (Aus)" not in sms_names, "sms-magic unnamed telecom rows stay off file")
    check("match-my-email" in by_pub, "sms-magic Match My Email uses the named-processor-gap file")
    check(by_pub["match-my-email"].get("domain") == "matchmyemail.com", "match-my-email official domain is matchmyemail.com")
    check("aircall" in by_pub, "sms-magic Aircall uses the aircall.io file")
    check(by_pub["aircall"]["domain"] == "aircall.io", "aircall official domain is aircall.io")
    check(by_enr["aircall"]["domain"] == "aircall.io", "aircall enriched domain is aircall.io")
    check("aircall.se" not in (by_pub["aircall"].get("domain") or ""), "aircall.se stays rejected")
    # Prior cut: Accurx first-party support-article table. DPA annex headings
    # stay unread. Azure / SendGrid / TeamViewer UK alias onto existing rows.
    accurx_names = [p.get("name") for p in (by_pub["accurx"].get("processors") or [])]
    accurx_slugs = [p.get("slug") for p in (by_pub["accurx"].get("processors") or [])]
    check(
        instrument_url(by_pub["accurx"], "subprocessors")
        == "https://support.accurx.com/en/articles/768787-privacy-security-accurx-sub-processors",
        "accurx list URL is the first-party support article",
    )
    check((by_pub["accurx"].get("file") or {}).get("subprocessors") == 20, "accurx processors print")
    check(len(accurx_names) == 13, f"accurx printed 13 named processors, got {len(accurx_names)}")
    check("Tandem Health AB" in accurx_names, "accurx names Tandem Health AB")
    check("Microsoft Azure" in accurx_names, "accurx names Microsoft Azure")
    check("Sendgrid Inc" in accurx_names, "accurx names Sendgrid Inc")
    check("TeamViewer UK Ltd" in accurx_names, "accurx names TeamViewer UK Ltd")
    check("Service category" not in accurx_names, "accurx DPA Service category stays off file")
    check("Security Measure" not in accurx_names, "accurx DPA Security Measure stays off file")
    check("Core Services" not in accurx_names, "accurx DPA Core Services stays off file")
    check("microsoft" in accurx_slugs, "accurx Azure uses the Microsoft file")
    check("twilio" in accurx_slugs, "accurx Sendgrid uses the Twilio file")
    check("teamviewer" in accurx_slugs, "accurx TeamViewer UK uses the TeamViewer file")
    check("intercom" in accurx_slugs, "accurx Intercom uses the Intercom file")
    check("google" in accurx_slugs, "accurx Google LLC uses the Google file")
    check("tandem-health" in by_pub, "accurx Tandem Health uses the named-processor-gap file")
    check(by_pub["tandem-health"].get("domain") == "tandemhealth.ai", "tandem-health official domain is tandemhealth.ai")
    check("whereby" in by_pub, "accurx Whereby uses the named-processor-gap file")
    check(by_pub["whereby"].get("domain") == "whereby.com", "whereby official domain is whereby.com")
    check("aircall-sas" not in by_pub, "accurx does not invent an Aircall dossier")
    accurx_html = (ROOT / "site" / "c" / "accurx.html").read_text(encoding="utf-8")
    check(
        "https://support.accurx.com/en/articles/768787-privacy-security-accurx-sub-processors" in accurx_html,
        "accurx dossier cites the support-article list",
    )
    check("./microsoft.html" in accurx_html, "accurx Azure cross-links to Microsoft")
    check("./twilio.html" in accurx_html, "accurx Sendgrid cross-links to Twilio")
    check("./teamviewer.html" in accurx_html, "accurx TeamViewer UK cross-links to TeamViewer")
    check("Service category" not in accurx_html, "accurx dossier does not print DPA Service category")
    check("Security Measure" not in accurx_html, "accurx dossier does not print DPA Security Measure")
    # PR 269 filings stay on file. Browserbase / Tableau review drops stay unread.
    check(len(by_pub["contentsquare"].get("processors") or []) == 24, "contentsquare 24 names stay")
    check(len(by_pub["uploadcare"].get("processors") or []) == 25, "uploadcare 25 names stay")
    check(len(by_pub["lob-com"].get("processors") or []) == 37, "lob-com 37 names print")
    check((by_pub["lob-com"].get("file") or {}).get("subprocessors") == 20, "lob-com processors print")
    check(len(by_pub["productboard"].get("processors") or []) == 15, "productboard 15 names print")
    check((by_pub["productboard"].get("file") or {}).get("subprocessors") == 20, "productboard processors print")
    check(not (by_pub["smarsh"].get("processors") or []), "smarsh named processors stay unread")
    check((by_pub["smarsh"].get("file") or {}).get("subprocessors") == 10, "smarsh Completeness is not bumped")
    lob_html = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check("./mailchimp.html" in lob_html, "lob Rocket Science Group cross-links to Mailchimp")
    check("./shutterfly.html" in lob_html, "lob Shutterfly cross-links to Shutterfly")
    pb_html = (ROOT / "site" / "c" / "productboard.html").read_text(encoding="utf-8")
    check("./twilio.html" in pb_html, "productboard SendGrid cross-links to Twilio")
    check("./foundry-labs.html" in pb_html, "productboard FoundryLabs cross-links to Foundry Labs")
    check("./google.html" in pb_html, "productboard Google Vertex AI cross-links to Google")
    sm_html = (ROOT / "site" / "c" / "smarsh.html").read_text(encoding="utf-8")
    check("Named processors filed from a first-party list" not in sm_html, "smarsh clerk line is not a named-list fill")
    check("410 Terry Ave" not in sm_html, "smarsh does not print the unread Cloudflare-wall names")
    cloud_html = (ROOT / "site" / "c" / "84codes-cloudamqp.html").read_text(encoding="utf-8")
    check(">Topic<" not in cloud_html, "CloudAMQP does not print DPA Topic as a processor")
    check("Retention period" not in cloud_html, "CloudAMQP does not print Retention period")
    # PR 267 filings stay on file. LastPass / Recurly / Segment review drops stay unread.
    check(len(by_pub["help-scout"].get("processors") or []) == 20, "help-scout 20 names stay")
    check(len(by_pub["shortcut-software"].get("processors") or []) == 33, "shortcut 33 names stay")
    check(len(by_pub["wingify"].get("processors") or []) == 6, "wingify 6 names stay")
    check(len(by_pub["wrike"].get("processors") or []) == 21, "wrike 21 names stay")
    check("dpa" not in ((by_enr["lastpass"].get("links") or {})), "LastPass JS-shell DPA stays off file")
    check("dpa" not in ((by_enr["recurly-com"].get("links") or {})), "Recurly Marketo PDF DPA stays off file")
    check(not (by_pub["segment"].get("processors") or []), "Segment names no processors")
    check(
        (by_enr["segment"].get("links") or {}).get("subprocessors")
        == "https://www.twilio.com/en-us/legal/sub-processors",
        "Segment stored list URL stays the Twilio page, names stay unread",
    )
    help_html = (ROOT / "site" / "c" / "help-scout.html").read_text(encoding="utf-8")
    check("./pusher.html" in help_html, "help-scout Pusher.io cross-links to Pusher")
    check("./fivetran.html" in help_html, "help-scout Census cross-links to Fivetran")
    short_html = (ROOT / "site" / "c" / "shortcut-software.html").read_text(encoding="utf-8")
    check("./ketch.html" in short_html, "shortcut Ketch Kloud cross-links to Ketch")
    check("./plain.html" in short_html, "shortcut Not Just Tickets cross-links to Plain")
    wrike_html = (ROOT / "site" / "c" / "wrike.html").read_text(encoding="utf-8")
    check("./maestroqa.html" in wrike_html, "wrike Adtrib/MaestroQA cross-links to MaestroQA")
    check("./ada.html" in wrike_html, "wrike Ada Support cross-links to Ada")
    # PR 266 filings stay on file. Modal / SurveySparrow DPA annex drops stay unread.
    check(len(by_pub["coralogix"].get("processors") or []) == 13, "coralogix 13 names stay")
    check(len(by_pub["lambdatest"].get("processors") or []) == 34, "lambdatest 34 names stay")
    check(len(by_pub["postmark"].get("processors") or []) == 2, "postmark 2 names stay")
    check(len(by_pub["turbopuffer"].get("processors") or []) == 17, "turbopuffer 17 names stay")
    check(not (by_pub["modal"].get("processors") or []), "Modal names no processors")
    check(
        "subprocessors" not in ((by_enr["modal"].get("links") or {})),
        "Modal links.subprocessors stays off the DPA URL",
    )
    check(not (by_pub["surveysparrow"].get("processors") or []), "SurveySparrow names no processors")
    check(
        (by_enr["surveysparrow"].get("links") or {}).get("dpa") == "https://surveysparrow.com/legal/dpa/",
        "SurveySparrow DPA stays on file",
    )
    check(
        "subprocessors" not in ((by_enr["surveysparrow"].get("links") or {})),
        "SurveySparrow links.subprocessors stays off the DPA URL",
    )
    # PR 265 filings stay on file. CloudAMQP DPA annex drop stays unread.
    check(len(by_pub["apideck"].get("processors") or []) == 11, "apideck 11 names stay")
    check("fathom-analytics" in by_pub, "apideck Fathom Analytics uses the usefathom.com file")
    check(by_pub["fathom-analytics"]["domain"] == "usefathom.com", "fathom-analytics official domain is usefathom.com")
    check(by_enr["fathom-analytics"]["domain"] == "usefathom.com", "fathom-analytics enriched domain is usefathom.com")
    check("fathom.video" not in (by_pub["fathom-analytics"].get("domain") or ""), "fathom.video stays rejected")
    check(len(by_pub["client-success"].get("processors") or []) == 10, "client-success 10 names stay")
    check(len(by_pub["forethought-technologies"].get("processors") or []) == 21, "forethought 21 names stay")
    check(len(by_pub["jasper-ai"].get("processors") or []) == 31, "jasper 31 names stay")
    check("maxio" in by_pub, "jasper Maxio uses the maxio.com file")
    check(by_pub["maxio"]["domain"] == "maxio.com", "maxio official domain is maxio.com")
    check(by_enr["maxio"]["domain"] == "maxio.com", "maxio enriched domain is maxio.com")
    check("maxionwheels.com" not in (by_pub["maxio"].get("domain") or ""), "maxionwheels.com stays rejected")
    leftover_nodes = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug, domain, bad_domain in (
        ("maxio", "maxio.com", "maxionwheels.com"),
        ("aircall", "aircall.io", "aircall.se"),
        ("fathom-analytics", "usefathom.com", "fathom.video"),
    ):
        node = leftover_nodes.get(slug) or {}
        check(node, f"{slug} graph node stays")
        check(node.get("domain") == domain, f"{slug} graph domain is {domain}, got {node.get('domain')!r}")
        check(bad_domain not in (node.get("domain") or ""), f"{slug} does not keep {bad_domain}")
        check(node.get("in_register") is True, f"{slug} is on the register")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier page is on file")
    check("voyager" not in leftover_nodes, "voyager leftover graph node is gone")
    voyager_internet_node = leftover_nodes.get("voyager-internet") or {}
    check(voyager_internet_node.get("in_register") is True, "voyager-internet graph node is on the register")
    check(voyager_internet_node.get("domain") == "voyager.nz", "voyager-internet graph domain is voyager.nz")
    check(not (ROOT / "site" / "c" / "voyager.html").exists(), "voyager is not a second dossier page")
    check((ROOT / "site" / "c" / "voyager-internet.html").exists(), "voyager-internet dossier page is on file")
    datazoo_html = (ROOT / "site" / "c" / "data-zoo.html").read_text(encoding="utf-8")
    sms_html = (ROOT / "site" / "c" / "sms-magic.html").read_text(encoding="utf-8")
    jasper_html = (ROOT / "site" / "c" / "jasper-ai.html").read_text(encoding="utf-8")
    apideck_html = (ROOT / "site" / "c" / "apideck.html").read_text(encoding="utf-8")
    check('./voyager-internet.html">Voyager' in datazoo_html, "data-zoo Voyager lands on the Voyager Internet dossier")
    check('../graph.html#p=voyager"' not in datazoo_html, "data-zoo Voyager is no longer a leftover map node")
    check("./voyager.html" not in datazoo_html, "data-zoo does not link a second Voyager dossier")
    check("voyager.nz" not in datazoo_html, "data-zoo does not cite voyager.nz")
    check("./aircall.html\">Aircall" in sms_html, "sms-magic Aircall lands on the Aircall dossier")
    check("../graph.html#p=aircall" not in sms_html, "sms-magic Aircall is no longer a leftover map node")
    check("aircall.se" not in sms_html, "sms-magic does not cite aircall.se")
    check("./maxio.html\">Maxio" in jasper_html, "jasper Maxio lands on the Maxio dossier")
    check("../graph.html#p=maxio" not in jasper_html, "jasper Maxio is no longer a leftover map node")
    check("maxionwheels.com" not in jasper_html, "jasper does not cite maxionwheels.com")
    check("./fathom-analytics.html\">Fathom Analytics, Inc" in apideck_html, "apideck Fathom Analytics lands on the Fathom dossier")
    check("../graph.html#p=fathom-analytics" not in apideck_html, "apideck Fathom Analytics is no longer a leftover map node")
    check("fathom.video" not in apideck_html, "apideck does not cite fathom.video")
    check("fathom.ai" not in apideck_html, "apideck does not cite fathom.ai")
    check(len(by_pub["liveblocks"].get("processors") or []) == 14, "liveblocks 14 names stay")
    check(len(by_pub["rollbar"].get("processors") or []) == 14, "rollbar 14 names stay")
    check(len(by_pub["sigma"].get("processors") or []) == 20, "sigma 20 names stay")
    check(len(by_pub["synadia-cloud"].get("processors") or []) == 13, "synadia 13 names stay")
    check(not (by_pub["84codes-cloudamqp"].get("processors") or []), "CloudAMQP names no processors")
    modal_html = (ROOT / "site" / "c" / "modal.html").read_text(encoding="utf-8")
    check("Technical and Organizational Security Measure" not in modal_html, "Modal does not print DPA TOM headings")
    check("Measures of pseudonymisation" not in modal_html, "Modal does not print SCC annex measures")
    # PR 263 filings stay on file. Annex/cookie/data-category drops stay unread.
    check(len(by_pub["clazar"].get("processors") or []) == 17, "clazar 17 names stay")
    check(len(by_pub["daily"].get("processors") or []) == 22, "daily 22 names stay")
    check(len(by_pub["front"].get("processors") or []) == 9, "front 9 names stay")
    check(len(by_pub["sentry"].get("processors") or []) == 7, "sentry 7 names stay")
    check(len(by_pub["stream-io"].get("processors") or []) == 15, "stream-io 15 names stay")
    for slug in ("arkose-labs", "qualified-com", "incident-io", "mapbox"):
        check(not (by_pub[slug].get("processors") or []), f"{slug} names no processors")
        check((by_pub[slug].get("file") or {}).get("subprocessors") in (0, 10, False, None), f"{slug} processors glyph is not printed")
    check("subprocessors" not in ((by_enr["arkose-labs"].get("links") or {})), "arkose-labs links.subprocessors stays off file")
    check(
        (by_enr["incident-io"].get("links") or {}).get("subprocessors")
        == "https://incident.io/legal/sub-processors",
        "incident-io list URL stays the first-party sub-processors page",
    )
    check(
        (by_enr["qualified-com"].get("links") or {}).get("subprocessors")
        == "https://www.qualified.com/legal/subprocessors",
        "qualified-com stored list URL stays, names stay unread",
    )
    check(
        (by_enr["mapbox"].get("links") or {}).get("subprocessors")
        == "https://www.mapbox.com/legal/subprocessors",
        "mapbox stored list URL stays, names stay unread",
    )
    arkose_html = (ROOT / "site" / "c" / "arkose-labs.html").read_text(encoding="utf-8")
    check("Data Subjects" not in arkose_html, "arkose-labs does not print SCC annex headings")
    check("UK GDPR" not in arkose_html, "arkose-labs does not print UK GDPR as a processor")
    q_html = (ROOT / "site" / "c" / "qualified-com.html").read_text(encoding="utf-8")
    check("qualified_session" not in q_html, "qualified-com does not print cookie names")
    check("my_onetrust_groups" not in q_html, "qualified-com does not print OneTrust cookie rows")
    inc_html = (ROOT / "site" / "c" / "incident-io.html").read_text(encoding="utf-8")
    check("company-number-or-equivalent" not in inc_html, "incident-io does not print DPA annex headings")
    check("Role (controller/processor)" not in inc_html, "incident-io does not print Role heading")
    mapbox_html = (ROOT / "site" / "c" / "mapbox.html").read_text(encoding="utf-8")
    check("Geolocation Data" not in mapbox_html, "mapbox does not print data-category rows")
    check("Commercial Information" not in mapbox_html, "mapbox does not print Commercial Information")
    pronto_html = (ROOT / "site" / "c" / "pronto-software.html").read_text(encoding="utf-8")
    check("Official page" in pronto_html, "Pronto Software still prints Official page")
    cognition = (ROOT / "site" / "c" / "cognition.html").read_text(encoding="utf-8")
    check(
        "cognition.com/legal/data-processing-statement" in cognition,
        "AITI cognition named-processor source-line stays",
    )

    # This cut: Plume first-party subcontractor table at /legal/subprocessors/.
    plume_names = [p.get("name") for p in (by_pub["plume"].get("processors") or [])]
    check(
        instrument_url(by_pub["plume"], "subprocessors")
        == "https://www.plume.com/legal/subprocessors/",
        "plume list URL stays the first-party subcontractor table",
    )
    check((by_pub["plume"].get("file") or {}).get("subprocessors") == 20, "plume list printed")
    check("AWS, Amazon.com, Inc" in plume_names, "plume names AWS, Amazon.com, Inc")
    check("Okta Inc" in plume_names, "plume names Okta Inc")
    check("Databricks Inc" in plume_names, "plume names Databricks Inc")
    check("Mobile Apps" not in plume_names, "plume section header Mobile Apps stays off file")
    check(len(plume_names) == 19, f"plume printed 19 named processors, got {len(plume_names)}")
    check("SamKnows LTD" in plume_names, "plume names SamKnows LTD")
    plume_slugs = [p.get("slug") for p in (by_pub["plume"].get("processors") or [])]
    check("cisco" in plume_slugs, "plume SamKnows uses the Cisco file")
    check("samknows" not in plume_slugs, "plume does not invent a second SamKnows dossier")
    plume_html = (ROOT / "site" / "c" / "plume.html").read_text(encoding="utf-8")
    check("https://www.plume.com/legal/subprocessors/" in plume_html, "plume dossier keeps the list URL")
    check("./cisco.html" in plume_html, "plume SamKnows cross-links to Cisco")

    # This cut: Responsive first-party DPA + subprocessor table; RFPIO aliases here.
    check(
        instrument_url(by_pub["responsive"], "dpa") == "https://www.responsive.io/legal/dpa",
        "responsive DPA stays the first-party addendum",
    )
    check((by_pub["responsive"].get("file") or {}).get("dpa") == 20, "responsive DPA prints")
    check(
        instrument_url(by_pub["responsive"], "subprocessors")
        == "https://www.responsive.io/legal/dpa-sub-processor-list",
        "responsive list URL stays the first-party table",
    )
    check((by_pub["responsive"].get("file") or {}).get("subprocessors") == 20, "responsive list printed")
    responsive_names = [p.get("name") for p in (by_pub["responsive"].get("processors") or [])]
    check("Amazon Web Services (“AWS”) aws.amazon.com" in responsive_names, "responsive names AWS")
    check("MongoDB mongodb.com" in responsive_names, "responsive names MongoDB")
    check("OpenAI openai.com" in responsive_names, "responsive names OpenAI")
    check(
        "RFPIO India Private Limited Responsive.io" not in responsive_names,
        "responsive self-affiliate RFPIO India stays off file",
    )
    check(len(responsive_names) == 9, f"responsive printed 9 named processors, got {len(responsive_names)}")
    responsive_html = (ROOT / "site" / "c" / "responsive.html").read_text(encoding="utf-8")
    check("https://www.responsive.io/legal/dpa" in responsive_html, "responsive dossier keeps the DPA URL")
    check(
        "https://www.responsive.io/legal/dpa-sub-processor-list" in responsive_html,
        "responsive dossier keeps the list URL",
    )
    meltwater_html = (ROOT / "site" / "c" / "meltwater.html").read_text(encoding="utf-8")
    check("./responsive.html\">RFPIO</a>" in meltwater_html, "Meltwater RFPIO wire lands on Responsive")
    check((by_pub["rfpio"].get("file") or {}).get("dpa") in (0, False, None), "empty rfpio shell does not copy Responsive DPA")

    # This cut: Constella first-party Data Processing Amendment at /policies/dpa/.
    # Exhibit B on that same page names two Authorized Sub-Processors.
    check(
        instrument_url(by_pub["constella-intelligence"], "dpa")
        == "https://constella.ai/policies/dpa/",
        "constella DPA stays the first-party Data Processing Amendment",
    )
    check((by_pub["constella-intelligence"].get("file") or {}).get("dpa") == 20, "constella DPA prints")
    check((by_pub["constella-intelligence"].get("file") or {}).get("subprocessors") == 20, "constella Exhibit B processors print")
    check((by_pub["constella-intelligence"].get("file") or {}).get("page") in (0, False, None), "constella Official page stays open")
    check((by_pub["constella-intelligence"].get("file") or {}).get("marks") in (0, False, None), "constella homepage SOC 2 pitch stays open")
    check((by_pub["constella-intelligence"].get("file") or {}).get("years") in (0, False, None), "constella years stay open")
    constella_names = [p.get("name") for p in (by_pub["constella-intelligence"].get("processors") or [])]
    constella_slugs = [p.get("slug") for p in (by_pub["constella-intelligence"].get("processors") or [])]
    check(
        "Amazon Web Services (Web/Hosting services)" in constella_names,
        "constella names Amazon Web Services from Exhibit B",
    )
    check("Arsys (Web/Hosting services)" in constella_names, "constella names Arsys from Exhibit B")
    check(constella_slugs == ["amazon-web-services", "arsys"], f"constella processor slugs {constella_slugs}")
    check(len(constella_names) == 2, f"constella printed 2 Exhibit B processors, got {len(constella_names)}")
    constella_html = (ROOT / "site" / "c" / "constella-intelligence.html").read_text(encoding="utf-8")
    check("https://constella.ai/policies/dpa/" in constella_html, "constella dossier keeps the DPA URL")
    check("./amazon-web-services.html\">Amazon Web Services" in constella_html, "constella AWS cross-links to the existing file")
    check("./arsys.html\">Arsys" in constella_html, "constella Arsys cross-links to its own file")
    check("ionos" not in constella_html.lower(), "constella does not send Arsys to IONOS")
    check(
        (by_enr["constella-intelligence"].get("links") or {}).get("dpa")
        == "https://constella.ai/policies/dpa/",
        "constella enriched DPA URL stays",
    )
    check(by_pub["arsys"]["domain"] == "arsys.es", "arsys official domain is arsys.es")
    check((by_pub["arsys"].get("file") or {}).get("page") == 20, "arsys Official page prints")
    check(sum(int((by_pub["arsys"].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years")) == 40, "arsys Completeness is page + marks")
    check(by_pub["arsys"].get("found") is True, "arsys Official page is on file")
    check((by_pub["ionos"].get("domain") or "") == "ionos.com", "ionos row stays ionos.com")
    arsys_html = (ROOT / "site" / "c" / "arsys.html").read_text(encoding="utf-8")
    check("<h1>Arsys</h1>" in arsys_html, "arsys dossier is its own file")
    check("ionos" not in arsys_html.lower(), "arsys dossier does not copy IONOS")
    check("https://www.arsys.es/" in arsys_html, "arsys dossier keeps arsys.es")

    # This cut: Namely first-party Data Processing Addendum. Annex III names four
    # EU/UK sub-processors. Official page stays open. Conversocial is not Verint.
    check(
        instrument_url(by_pub["namely"], "dpa")
        == "https://namely.com/legal/data-processing-addendum/",
        "namely DPA stays the first-party Data Processing Addendum",
    )
    check((by_pub["namely"].get("file") or {}).get("dpa") == 20, "namely DPA prints")
    check((by_pub["namely"].get("file") or {}).get("subprocessors") == 20, "namely Annex III processors print")
    check((by_pub["namely"].get("file") or {}).get("page") == 20, "namely Official page prints")
    check((by_pub["namely"].get("file") or {}).get("marks") == 10, "namely marks stay dotted")
    check((by_pub["namely"].get("file") or {}).get("years") in (0, False, None), "namely years stay open")
    namely_names = [p.get("name") for p in (by_pub["namely"].get("processors") or [])]
    namely_slugs = [p.get("slug") for p in (by_pub["namely"].get("processors") or [])]
    check("Amazon Web Services, Inc." in namely_names, "namely names Amazon Web Services, Inc.")
    check("HubSpot, Inc." in namely_names, "namely names HubSpot, Inc.")
    check("Google (Alphabet, Inc.)" in namely_names, "namely names Google (Alphabet, Inc.)")
    check("Salesforce, Inc." in namely_names, "namely names Salesforce, Inc.")
    check(
        namely_slugs == ["amazon-web-services", "hubspot", "google", "salesforce"],
        f"namely processor slugs {namely_slugs}",
    )
    check(len(namely_names) == 4, f"namely printed 4 Annex III processors, got {len(namely_names)}")
    namely_html = (ROOT / "site" / "c" / "namely.html").read_text(encoding="utf-8")
    check(
        "https://namely.com/legal/data-processing-addendum/" in namely_html,
        "namely dossier keeps the DPA URL",
    )
    check("./amazon-web-services.html\">Amazon Web Services" in namely_html, "namely AWS cross-links to the existing file")
    check("./hubspot.html\">HubSpot" in namely_html, "namely HubSpot cross-links to the existing file")
    check("./google.html\">Google" in namely_html, "namely Google cross-links to the existing file")
    check("./salesforce.html\">Salesforce" in namely_html, "namely Salesforce cross-links to the existing file")
    check(
        (by_enr["namely"].get("links") or {}).get("dpa")
        == "https://namely.com/legal/data-processing-addendum/",
        "namely enriched DPA URL stays",
    )
    check(by_pub["conversocial"]["domain"] == "conversocial.com", "conversocial official domain stays conversocial.com")
    check(by_pub["conversocial"].get("found") is False, "conversocial Verint product page is not Official page")
    check(
        sum(int((by_pub["conversocial"].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years")) == 0,
        "conversocial Completeness is 0",
    )
    conversocial_html = (ROOT / "site" / "c" / "conversocial.html").read_text(encoding="utf-8")
    check("<h1>Conversocial</h1>" in conversocial_html, "conversocial dossier is its own file")
    check("verint" not in conversocial_html.lower(), "conversocial dossier does not copy Verint")
    check((by_pub["verint-systems"].get("found") is True), "verint-systems file stays on its own row")
    for slug in ("emplifi", "letgo", "digital-assembly"):
        check(by_pub[slug].get("found") is False, f"{slug} usual paths did not invent Official page")
        check(
            sum(int((by_pub[slug].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years")) == 0,
            f"{slug} Completeness is 0",
        )

    # This cut: Contentsquare first-party affiliate + third-party table.
    # Content Square / Hotjar / Loris group rows stay off file (same company).
    cs_names = [p.get("name") for p in (by_pub["contentsquare"].get("processors") or [])]
    cs_slugs = [p.get("slug") for p in (by_pub["contentsquare"].get("processors") or [])]
    check(
        instrument_url(by_pub["contentsquare"], "subprocessors")
        == "https://contentsquare.com/privacy-center/subprocessors/",
        "contentsquare list URL stays the first-party privacy-center table",
    )
    check((by_pub["contentsquare"].get("file") or {}).get("subprocessors") == 20, "contentsquare list printed")
    check((by_pub["contentsquare"].get("file") or {}).get("dpa") in (0, False, None), "contentsquare DPA stays open")
    check("Atlassian Pty Ltd (Jira)" in cs_names, "contentsquare names Atlassian Pty Ltd (Jira)")
    check("Amazon Web Services, Inc" in cs_names, "contentsquare names Amazon Web Services, Inc")
    check("Microsoft Azure" in cs_names, "contentsquare names Microsoft Azure")
    check("Ada Support, Inc" in cs_names, "contentsquare names Ada Support, Inc")
    check("OpenAI OpCo, LLC" in cs_names, "contentsquare names OpenAI OpCo, LLC")
    check("Turbopuffer Inc" in cs_names, "contentsquare names Turbopuffer Inc")
    check("Content Square SAS" not in cs_names, "contentsquare self-affiliate Content Square SAS stays off file")
    check("Hotjar Germany GmbH" not in cs_names, "contentsquare Hotjar group row stays off file")
    check("Loris Technologies, Ltd" not in cs_names, "contentsquare Loris group row stays off file")
    check(len(cs_names) == 24, f"contentsquare printed 24 third-party names, got {len(cs_names)}")
    check("amazon-web-services" in cs_slugs, "contentsquare AWS uses the Amazon Web Services file")
    check("microsoft" in cs_slugs, "contentsquare Azure uses the Microsoft file")
    check("ada" in cs_slugs, "contentsquare Ada Support uses the Ada file")
    check("content-square-sas" not in cs_slugs, "contentsquare does not invent a Content Square dossier")
    check("hotjar-germany" not in cs_slugs, "contentsquare does not invent a Hotjar Germany dossier")
    cs_html = (ROOT / "site" / "c" / "contentsquare.html").read_text(encoding="utf-8")
    check(
        "https://contentsquare.com/privacy-center/subprocessors/" in cs_html,
        "contentsquare dossier keeps the list URL",
    )
    check("./amazon-web-services.html" in cs_html, "contentsquare AWS cross-links to Amazon Web Services")
    check("./microsoft.html" in cs_html, "contentsquare Azure cross-links to Microsoft")
    check("./ada.html" in cs_html, "contentsquare Ada Support cross-links to Ada")
    check("Content Square SAS" not in cs_html, "contentsquare dossier does not print Content Square SAS")
    check("Hotjar Germany" not in cs_html, "contentsquare dossier does not print Hotjar Germany")

    # This cut: Uploadcare first-party /about/sub-processors/ table. Portal
    # catalog URL upgraded to printed HTML. Product cells alias to existing files.
    uc_names = [p.get("name") for p in (by_pub["uploadcare"].get("processors") or [])]
    uc_slugs = [p.get("slug") for p in (by_pub["uploadcare"].get("processors") or [])]
    check(
        instrument_url(by_pub["uploadcare"], "subprocessors")
        == "https://uploadcare.com/about/sub-processors/",
        "uploadcare list URL is the first-party printed table",
    )
    check((by_pub["uploadcare"].get("file") or {}).get("subprocessors") == 20, "uploadcare list printed")
    check((by_pub["uploadcare"].get("file") or {}).get("dpa") in (0, False, None), "uploadcare DPA stays open")
    check("Amazon Web Services" in uc_names, "uploadcare names Amazon Web Services")
    check("Zencoder" in uc_names, "uploadcare names Zencoder")
    check("Facebook for Business" in uc_names, "uploadcare names Facebook for Business")
    check("Google Cloud" in uc_names, "uploadcare names Google Cloud")
    check("Google Workspace" in uc_names, "uploadcare names Google Workspace")
    check("Google Marketing Platform" in uc_names, "uploadcare names Google Marketing Platform")
    check("Microsoft Advertising" in uc_names, "uploadcare names Microsoft Advertising")
    check("Talend" in uc_names, "uploadcare names Talend")
    check(len(uc_names) == 25, f"uploadcare printed 25 named processors, got {len(uc_names)}")
    check("amazon-web-services" in uc_slugs, "uploadcare AWS uses the Amazon Web Services file")
    check("brightcove" in uc_slugs, "uploadcare Zencoder uses the Brightcove file")
    check("meta" in uc_slugs, "uploadcare Facebook for Business uses the Meta file")
    check("google" in uc_slugs, "uploadcare Google cells use the Google file")
    check("microsoft" in uc_slugs, "uploadcare Microsoft Advertising uses the Microsoft file")
    check("qlik" in uc_slugs, "uploadcare Talend uses the Qlik file")
    check("facebook-for-business" not in uc_slugs, "uploadcare does not invent a Facebook for Business dossier")
    check("talend" not in uc_slugs, "uploadcare does not invent a Talend dossier")
    check("kaleido" not in by_pub, "kaleido leftover does not invent a dossier")
    # Expand on main filed Fern from the Uploadcare leftover onto first-party
    # buildwithfern.com. Official page stays open. Kaleido stays frozen.
    check("fern" in by_pub, "fern is on the register")
    check(by_pub["fern"]["domain"] == "buildwithfern.com", "fern official domain is buildwithfern.com")
    check(by_pub["fern"].get("found") is False, "fern Official page stays open")
    check((by_pub["fern"].get("file") or {}).get("page") in (0, False, None), "fern Official page stays unread")
    # Expand on main promoted Zamzar / Mezmo from leftover nodes to silent
    # register rows. This cut does not invent a first-party file for them.
    check(by_pub["zamzar"].get("found") is False, "zamzar Official page stays open")
    check((by_pub["zamzar"].get("file") or {}).get("page") in (0, False, None), "zamzar Official page stays unread")
    check(by_pub["mezmo"].get("found") is False, "mezmo Official page stays open")
    check((by_pub["mezmo"].get("file") or {}).get("page") in (0, False, None), "mezmo Official page stays unread")
    uc_html = (ROOT / "site" / "c" / "uploadcare.html").read_text(encoding="utf-8")
    check("https://uploadcare.com/about/sub-processors/" in uc_html, "uploadcare dossier keeps the list URL")
    check("./amazon-web-services.html" in uc_html, "uploadcare AWS cross-links to Amazon Web Services")
    check("./brightcove.html" in uc_html, "uploadcare Zencoder cross-links to Brightcove")
    check("./meta.html" in uc_html, "uploadcare Facebook for Business cross-links to Meta")
    check("./google.html" in uc_html, "uploadcare Google cells cross-link to Google")
    check("./qlik.html" in uc_html, "uploadcare Talend cross-links to Qlik")
    check("trust.uploadcare.com/subprocessors" not in uc_html, "uploadcare dossier dropped the portal list URL")

    # This cut: Branch Metrics leftover. First-party /security is Official page.
    # legal.branch.io DPA and Subprocessor List print. Conveyor stays off Official page.
    check(
        instrument_url(by_pub["branch-metrics"], "dpa")
        == "https://legal.branch.io/saas/branch-saas-dpa/",
        "branch DPA stays the first-party Branch SaaS DPA",
    )
    check(
        instrument_url(by_pub["branch-metrics"], "subprocessors")
        == "https://legal.branch.io/saas/subprocessor-list/",
        "branch list stays the first-party Subprocessor List",
    )
    check((by_pub["branch-metrics"].get("file") or {}).get("dpa") == 20, "branch DPA prints")
    check((by_pub["branch-metrics"].get("file") or {}).get("subprocessors") == 20, "branch processors print")
    check((by_pub["branch-metrics"].get("file") or {}).get("page") == 20, "branch Official page prints")
    check((by_pub["branch-metrics"].get("file") or {}).get("marks") == 10, "branch marks stay dotted — page on file, none extracted")
    check((by_pub["branch-metrics"].get("file") or {}).get("years") in (0, False, None), "branch years stay open")
    check(by_pub["branch-metrics"].get("found") is True, "branch Official page is on file")
    check(
        by_pub["branch-metrics"].get("trust_url") == "https://www.branch.io/security",
        "branch Official page is first-party /security",
    )
    check("conveyor" not in (by_pub["branch-metrics"].get("trust_url") or "").lower(), "branch Official page is not the Conveyor portal")
    check(by_pub["branch-metrics"]["domain"] == "branch.io", "branch official domain is branch.io")
    branch_names = [p.get("name") for p in (by_pub["branch-metrics"].get("processors") or [])]
    branch_slugs = [p.get("slug") for p in (by_pub["branch-metrics"].get("processors") or [])]
    check("Amazon Web Services, Inc" in branch_names, "branch names Amazon Web Services, Inc")
    check("Zendesk" in branch_names, "branch names Zendesk")
    check("Atlassian" in branch_names, "branch names Atlassian")
    check("Software Minds, Inc" in branch_names, "branch names Software Minds, Inc")
    check("DataGrail, Inc" in branch_names, "branch names DataGrail, Inc")
    check("Auth0" in branch_names, "branch names Auth0")
    check("Anthropic" in branch_names, "branch names Anthropic")
    check("Thoughtspot, LLC" in branch_names, "branch names Thoughtspot, LLC")
    check(
        set(s for s in branch_slugs if s)
        == {
            "amazon-web-services",
            "zendesk",
            "atlassian",
            "datagrail",
            "auth0",
            "anthropic",
            "thoughtspot",
            "software-mind",
        },
        f"branch processor slugs {branch_slugs}",
    )
    check("software-mind" in branch_slugs, "software-minds lands on the Software Mind file")
    check(None not in branch_slugs, "branch leftover Software Minds is gone")
    check(len(branch_names) == 8, f"branch printed 8 named processors, got {len(branch_names)}")
    branch_html = (ROOT / "site" / "c" / "branch-metrics.html").read_text(encoding="utf-8")
    check("https://legal.branch.io/saas/branch-saas-dpa/" in branch_html, "branch dossier keeps the DPA URL")
    check("https://legal.branch.io/saas/subprocessor-list/" in branch_html, "branch dossier keeps the list URL")
    check("./amazon-web-services.html\">Amazon Web Services, Inc" in branch_html, "branch AWS cross-links to the existing file")
    check("./zendesk.html\">Zendesk" in branch_html, "branch Zendesk cross-links to the existing file")
    check("./atlassian.html\">Atlassian" in branch_html, "branch Atlassian cross-links to the existing file")
    check("./datagrail.html\">DataGrail, Inc" in branch_html, "branch DataGrail cross-links to the existing file")
    check("./auth0.html\">Auth0" in branch_html, "branch Auth0 cross-links to the existing file")
    check("./anthropic.html\">Anthropic" in branch_html, "branch Anthropic cross-links to the existing file")
    check("./thoughtspot.html\">Thoughtspot, LLC" in branch_html, "branch Thoughtspot cross-links to the existing file")
    check("./software-mind.html\">Software Minds, Inc" in branch_html, "branch Software Minds cross-links to Software Mind")
    check("../graph.html#p=software-minds" not in branch_html, "software-minds is no longer a leftover map node")
    check("conveyor" not in branch_html.lower(), "branch dossier does not name Conveyor")
    check("trust.branch.io" not in branch_html, "branch dossier does not cite the Conveyor portal")
    check("<h1>Branch Metrics</h1>" in branch_html, "branch dossier is its own file")
    plume_html = (ROOT / "site" / "c" / "plume.html").read_text(encoding="utf-8")
    check("./branch-metrics.html\">Branch Metrics, Inc" in plume_html, "Plume Branch Metrics wire lands on the new file")
    check(
        (by_enr["branch-metrics"].get("links") or {}).get("dpa")
        == "https://legal.branch.io/saas/branch-saas-dpa/",
        "branch enriched DPA URL stays",
    )
    # This cut: Route Mobile first-party DPA HTML. ISO 27001 is contractor
    # language on that DPA, not Route Mobile's own hold.
    check(
        instrument_url(by_pub["route-mobile"], "dpa") == "https://routemobile.com/dpa/",
        "route-mobile DPA is first-party HTML",
    )
    check((by_pub["route-mobile"].get("file") or {}).get("dpa") == 20, "route-mobile DPA prints")
    check((by_pub["route-mobile"].get("file") or {}).get("page") in (0, False, None), "route-mobile Official page stays open")
    check((by_pub["route-mobile"].get("certs") or []) == [], "route-mobile DPA contractor ISO stays unread")
    check("ISO 27001" not in (by_pub["route-mobile"].get("certs") or []), "route-mobile does not file contractor ISO 27001")
    check(by_pub["route-mobile"].get("found") is False, "route-mobile DPA is not Official page")
    rm_html = (ROOT / "site" / "c" / "route-mobile.html").read_text(encoding="utf-8")
    check("<h1>Route Mobile</h1>" in rm_html, "route-mobile dossier is its own file")
    check("https://routemobile.com/dpa/" in rm_html, "route-mobile dossier keeps the DPA URL")
    check("ISO 27001" not in rm_html, "route-mobile dossier does not print contractor ISO 27001")

    # This cut: OneSignal first-party list-of-subprocessors table. Official page
    # stays open. Privacy-page HIPAA-compliant + BAA stays unread. Census Inc is
    # the standing Fivetran alias (Fivetran acquired Census).
    check(
        instrument_url(by_pub["onesignal"], "dpa") == "https://onesignal.com/dpa",
        "onesignal DPA stays the first-party addendum",
    )
    check(
        instrument_url(by_pub["onesignal"], "subprocessors")
        == "https://onesignal.com/list-of-subprocessors",
        "onesignal list is the first-party List of subprocessors",
    )
    check((by_pub["onesignal"].get("file") or {}).get("dpa") == 20, "onesignal DPA prints")
    check((by_pub["onesignal"].get("file") or {}).get("subprocessors") == 20, "onesignal processors print")
    check((by_pub["onesignal"].get("file") or {}).get("page") in (0, False, None), "onesignal Official page stays open")
    check((by_pub["onesignal"].get("file") or {}).get("marks") == 20, "onesignal marks stay")
    check((by_pub["onesignal"].get("file") or {}).get("years") in (0, False, None), "onesignal years stay open")
    check(by_pub["onesignal"].get("found") is False, "onesignal privacy is not Official page")
    check("HIPAA" not in (by_pub["onesignal"].get("certs") or []), "onesignal HIPAA-compliant BAA stays unread")
    onesignal_names = [p.get("name") for p in (by_pub["onesignal"].get("processors") or [])]
    onesignal_slugs = [p.get("slug") for p in (by_pub["onesignal"].get("processors") or [])]
    check("Intercom Inc" in onesignal_names, "onesignal names Intercom Inc")
    check("Cloudflare Inc" in onesignal_names, "onesignal names Cloudflare Inc")
    check("Census Inc" in onesignal_names, "onesignal names Census Inc")
    check("Google Inc" in onesignal_names, "onesignal names Google Inc")
    check("Rollbar Inc" in onesignal_names, "onesignal names Rollbar Inc")
    check("Filestack Inc" in onesignal_names, "onesignal names Filestack Inc")
    check("Mailgun Inc" in onesignal_names, "onesignal names Mailgun Inc")
    check("Twilio Inc" in onesignal_names, "onesignal names Twilio Inc")
    check(
        onesignal_slugs
        == ["intercom", "cloudflare", "fivetran", "google", "rollbar", "filestack", "mailgun", "twilio"],
        f"onesignal processor slugs {onesignal_slugs}",
    )
    check(len(onesignal_names) == 8, f"onesignal printed 8 named processors, got {len(onesignal_names)}")
    os_html = (ROOT / "site" / "c" / "onesignal.html").read_text(encoding="utf-8")
    check("<h1>OneSignal</h1>" in os_html, "onesignal dossier is its own file")
    check("https://onesignal.com/dpa" in os_html, "onesignal dossier keeps the DPA URL")
    check("https://onesignal.com/list-of-subprocessors" in os_html, "onesignal dossier keeps the list URL")
    check("./intercom.html\">Intercom Inc" in os_html, "onesignal Intercom cross-links to the existing file")
    check("./cloudflare.html\">Cloudflare Inc" in os_html, "onesignal Cloudflare cross-links to the existing file")
    check("./fivetran.html\">Census Inc" in os_html, "onesignal Census Inc uses the standing Fivetran alias")
    check("./google.html\">Google Inc" in os_html, "onesignal Google cross-links to the existing file")
    check("./rollbar.html\">Rollbar Inc" in os_html, "onesignal Rollbar cross-links to the existing file")
    check("./filestack.html\">Filestack Inc" in os_html, "onesignal Filestack cross-links to the existing file")
    check("./mailgun.html\">Mailgun Inc" in os_html, "onesignal Mailgun cross-links to the existing file")
    check("./twilio.html\">Twilio Inc" in os_html, "onesignal Twilio cross-links to the existing file")
    check("HIPAA" not in os_html, "onesignal dossier does not print HIPAA-compliant BAA")
    check("Official page · not on file" in os_html, "onesignal Official page stays not on file")
    check(
        (by_enr["onesignal"].get("links") or {}).get("subprocessors")
        == "https://onesignal.com/list-of-subprocessors",
        "onesignal enriched list URL stays",
    )

    # This cut: LinkedIn first-party customer-subprocessors table. DPA product
    # lines (Talent/Hire, Learning, Sales Solutions) stay unread. Sparkpost /
    # Momentive / TDCX / Code 42 / Microsoft affiliates land on existing files.
    check(
        instrument_url(by_pub["linkedin"], "dpa") == "https://www.linkedin.com/legal/l/dpa",
        "linkedin DPA stays the first-party addendum",
    )
    check(
        instrument_url(by_pub["linkedin"], "subprocessors")
        == "https://www.linkedin.com/legal/l/customer-subprocessors",
        "linkedin list is the first-party customer-subprocessors table",
    )
    check((by_pub["linkedin"].get("file") or {}).get("dpa") == 20, "linkedin DPA prints")
    check((by_pub["linkedin"].get("file") or {}).get("subprocessors") == 20, "linkedin processors print")
    check((by_pub["linkedin"].get("file") or {}).get("page") == 20, "linkedin Official page stays")
    check((by_pub["linkedin"].get("file") or {}).get("marks") == 20, "linkedin marks stay")
    check((by_pub["linkedin"].get("file") or {}).get("years") in (0, False, None), "linkedin years stay open")
    linkedin_names = [p.get("name") for p in (by_pub["linkedin"].get("processors") or [])]
    linkedin_slugs = [p.get("slug") for p in (by_pub["linkedin"].get("processors") or [])]
    check("Microsoft Corporation and its Affiliates" in linkedin_names, "linkedin names Microsoft affiliates")
    check("Amazon Web Services, Inc" in linkedin_names, "linkedin names AWS")
    check("Box.com, Inc" in linkedin_names, "linkedin names Box")
    check("Message Systems, Inc. dba Sparkpost" in linkedin_names, "linkedin names Sparkpost")
    check("Momentive, Inc. (fka SurveyMonkey, Inc.)" in linkedin_names, "linkedin names Momentive")
    check("Code 42 Software Inc" in linkedin_names, "linkedin names Code 42")
    check("TDCX Digilab India Private Limited" in linkedin_names, "linkedin names TDCX")
    check("Talent/Hire" not in linkedin_names, "linkedin DPA Talent/Hire product line stays unread")
    check("Learning" not in linkedin_names, "linkedin DPA Learning product line stays unread")
    check("Sales Solutions" not in linkedin_names, "linkedin DPA Sales Solutions product line stays unread")
    check("Marketing Solutions" not in linkedin_names, "linkedin DPA Marketing Solutions product line stays unread")
    check("microsoft" in linkedin_slugs, "linkedin Microsoft affiliates use the Microsoft file")
    check("amazon-web-services" in linkedin_slugs, "linkedin AWS uses the existing file")
    check("box" in linkedin_slugs, "linkedin Box uses the existing file")
    check("messagebird" in linkedin_slugs, "linkedin Sparkpost uses the MessageBird file")
    check("surveymonkey" in linkedin_slugs, "linkedin Momentive uses the SurveyMonkey file")
    check("code42" in linkedin_slugs, "linkedin Code 42 uses the Code42 file")
    check("tdcx" in linkedin_slugs, "linkedin TDCX uses the existing file")
    check("concentrix" in linkedin_slugs, "linkedin Concentrix uses the existing file")
    check("tata-communications" in linkedin_slugs, "linkedin Tata Communications Ireland uses the Tata Communications file")
    check("hcl-tech" in linkedin_slugs, "linkedin HCL America uses the HCLTech file")
    check("teleperformance-colombia" in linkedin_slugs, "linkedin Ypiresia 800 uses the Teleperformance file")
    check("ibm" in linkedin_slugs, "linkedin NSONE uses the IBM file")
    check("ai-media" in linkedin_slugs, "linkedin Ai-Media uses the new file")
    check(linkedin_slugs.count("teleperformance-colombia") == 2, "linkedin Ypiresia 800 and CRM Services India land on Teleperformance")
    check(linkedin_slugs.count("ai-media") == 2, "linkedin Ai-Media and EEG Enterprises land on Ai-Media")
    check("crm-services-india-private" not in linkedin_slugs, "linkedin does not invent a second Teleperformance dossier")
    check("eeg-enterprises" not in linkedin_slugs, "linkedin does not invent a second Ai-Media dossier")
    check("tata-communications-ireland" not in linkedin_slugs, "linkedin does not invent a second Tata dossier")
    check("hcl-america" not in linkedin_slugs, "linkedin does not invent a second HCL dossier")
    check("nsone" not in linkedin_slugs, "linkedin does not invent a second NS1 dossier")
    check(linkedin_slugs.count("tdcx") == 1, "linkedin TDCX regional rows collapse to one file")
    check(linkedin_slugs.count("concentrix") == 1, "linkedin Concentrix regional rows collapse to one file")
    check(len(linkedin_names) == 34, f"linkedin printed 34 named processors, got {len(linkedin_names)}")
    li_html = (ROOT / "site" / "c" / "linkedin.html").read_text(encoding="utf-8")
    check("<h1>LinkedIn</h1>" in li_html, "linkedin dossier is its own file")
    check("https://www.linkedin.com/legal/l/dpa" in li_html, "linkedin dossier keeps the DPA URL")
    check("https://www.linkedin.com/legal/l/customer-subprocessors" in li_html, "linkedin dossier keeps the list URL")
    check("./microsoft.html\">Microsoft Corporation and its Affiliates" in li_html, "linkedin Microsoft cross-links to the existing file")
    check("./amazon-web-services.html\">Amazon Web Services, Inc" in li_html, "linkedin AWS cross-links to the existing file")
    check("./box.html\">Box.com, Inc" in li_html, "linkedin Box cross-links to the existing file")
    check("./messagebird.html\">Message Systems, Inc. dba Sparkpost" in li_html, "linkedin Sparkpost uses the MessageBird alias")
    check("./surveymonkey.html\">Momentive, Inc. (fka SurveyMonkey, Inc.)" in li_html, "linkedin Momentive uses the SurveyMonkey alias")
    check("./code42.html\">Code 42 Software Inc" in li_html, "linkedin Code 42 cross-links to the existing file")
    check("./tdcx.html\">TDCX Digilab India Private Limited" in li_html, "linkedin TDCX cross-links to the existing file")
    check("Talent/Hire" not in li_html, "linkedin dossier does not print DPA product lines")

    # This cut: Nylas first-party /security/subprocessors table. URL-only list
    # upgrades to printed names. Twilio Segment is Segment. GCP / Gemini / Looker
    # land on Google. Gong.io lands on Gong. DPA stays open.
    check(
        instrument_url(by_pub["nylas"], "subprocessors")
        == "https://www.nylas.com/security/subprocessors/",
        "nylas list is the first-party Subprocessors table",
    )
    check((by_pub["nylas"].get("file") or {}).get("subprocessors") == 20, "nylas processors print")
    check((by_pub["nylas"].get("file") or {}).get("dpa") in (0, False, None), "nylas DPA stays open")
    check((by_pub["nylas"].get("file") or {}).get("page") == 20, "nylas Official page stays")
    check((by_pub["nylas"].get("file") or {}).get("marks") == 20, "nylas marks stay")
    check((by_pub["nylas"].get("file") or {}).get("years") in (0, False, None), "nylas years stay open")
    nylas_names = [p.get("name") for p in (by_pub["nylas"].get("processors") or [])]
    nylas_slugs = [p.get("slug") for p in (by_pub["nylas"].get("processors") or [])]
    check("Amazon Web Services" in nylas_names, "nylas names AWS")
    check("Google Cloud Platform" in nylas_names, "nylas names GCP")
    check("Twilio Segment" in nylas_names, "nylas names Twilio Segment")
    check("Gong.io" in nylas_names, "nylas names Gong.io")
    check("MadKudu" in nylas_names, "nylas names MadKudu")
    check("hg-insights" in nylas_slugs, "nylas MadKudu uses the HG Insights file")
    check("madkudu" not in nylas_slugs, "nylas does not invent a second MadKudu dossier")
    check("amazon-web-services" in nylas_slugs, "nylas AWS uses the existing file")
    check("google" in nylas_slugs, "nylas GCP uses the Google file")
    check("segment" in nylas_slugs, "nylas Twilio Segment uses the Segment file")
    check("gong" in nylas_slugs, "nylas Gong.io uses the Gong file")
    check("apollo-io" in nylas_slugs, "nylas Apollo uses the Apollo.io file")
    check("teleport" in nylas_slugs, "nylas Gravitational uses the Teleport file")
    check("ordway" in nylas_slugs, "nylas Ordway uses the new file")
    check("apollo" not in nylas_slugs, "nylas does not invent a second Apollo dossier")
    check("gravitational-teleport" not in nylas_slugs, "nylas does not invent a second Teleport dossier")
    check("twilio" not in nylas_slugs, "nylas Twilio Segment is not filed as Twilio")
    check(nylas_slugs.count("google") == 1, "nylas GCP / Gemini / Looker collapse to one Google file")
    check(len(nylas_names) == 40, f"nylas printed 40 named processors, got {len(nylas_names)}")
    ny_html = (ROOT / "site" / "c" / "nylas.html").read_text(encoding="utf-8")
    check("<h1>Nylas</h1>" in ny_html, "nylas dossier is its own file")
    check("https://www.nylas.com/security/subprocessors/" in ny_html, "nylas dossier keeps the list URL")
    check("./amazon-web-services.html\">Amazon Web Services" in ny_html, "nylas AWS cross-links to the existing file")
    check("./google.html\">Google Cloud Platform" in ny_html, "nylas GCP cross-links to the Google file")
    check("./segment.html\">Twilio Segment" in ny_html, "nylas Twilio Segment uses the Segment alias")
    check("./gong.html\">Gong.io" in ny_html, "nylas Gong.io uses the Gong alias")
    check("./apollo-io.html\">Apollo" in ny_html, "nylas Apollo cross-links to Apollo.io")
    check("./teleport.html" in ny_html, "nylas Gravitational cross-links to Teleport")
    check("./hg-insights.html\">MadKudu" in ny_html, "nylas MadKudu cross-links to HG Insights")

    check(
        instrument_url(by_pub["hg-insights"], "dpa") == "https://hginsights.com/dpa/",
        "hg-insights DPA is first-party HTML",
    )
    check((by_pub["hg-insights"].get("file") or {}).get("dpa") == 20, "hg-insights DPA prints")
    check(
        ((by_pub["hg-insights"].get("instruments") or {}).get("privacy") or {}).get("url")
        == "https://hginsights.com/privacy-policy/",
        "hg-insights privacy is first-party HTML",
    )
    dashlane_names = [p.get("name") for p in (by_pub["dashlane"].get("processors") or [])]
    dashlane_slugs = [p.get("slug") for p in (by_pub["dashlane"].get("processors") or [])]
    check(any("Intersections" in (n or "") for n in dashlane_names), "dashlane names Intersections")
    check("aura-previously-pango-anchorfree" in dashlane_slugs, "dashlane Intersections uses the Aura file")
    check("intersections" not in dashlane_slugs, "dashlane does not invent a second Aura dossier")

    check(
        instrument_url(by_pub["teleport"], "dpa") == "https://goteleport.com/legal/dpa/",
        "teleport DPA is first-party HTML",
    )
    check((by_pub["teleport"].get("file") or {}).get("dpa") == 20, "teleport DPA prints")
    check((by_enr["teleport"].get("links") or {}).get("subprocessors") in (None, ""), "teleport Vanta list stays unread")
    check(by_pub["teleport"].get("founded_year") == 2015, "teleport year is first-party foundingDate")
    check(by_pub["teleport"].get("founded_source") == "https://goteleport.com/about", "teleport year source is /about")
    check((by_pub["teleport"].get("file") or {}).get("years") == 20, "teleport years print")
    check(
        instrument_url(by_pub["ketch"], "dpa") == "https://www.ketch.com/data-processing-addendum",
        "ketch DPA is first-party HTML",
    )
    check((by_pub["ketch"].get("file") or {}).get("dpa") == 20, "ketch DPA prints")
    check(by_pub["ketch"].get("found") is True, "ketch Official page is on file")
    check(by_pub["ketch"].get("trust_url") == "https://trust.ketch.com", "ketch Official page is the Vanta trust portal")
    check(by_pub["ketch"].get("founded_year") == 2020, "ketch year is first-party foundingDate")
    check(by_pub["ketch"].get("founded_source") == "https://www.ketch.com/about", "ketch year source is /about")
    check((by_pub["ketch"].get("file") or {}).get("years") == 20, "ketch years print")
    check(by_pub["inkeep"].get("founded_year") == 2023, "inkeep year is first-party foundingDate")
    check(by_pub["inkeep"].get("founded_source") == "https://inkeep.com/about", "inkeep year source is /about")
    check((by_pub["inkeep"].get("file") or {}).get("years") == 20, "inkeep years print")
    check(instrument_url(by_pub["inkeep"], "dpa") in (None, ""), "inkeep DPA PDF stays unread")
    check(
        instrument_url(by_pub["spekit"], "dpa") == "https://www.spekit.com/legal/dpa",
        "spekit DPA is first-party HTML",
    )
    check((by_pub["spekit"].get("file") or {}).get("dpa") == 20, "spekit DPA prints")
    check(by_pub["spekit"].get("found") is False, "spekit Official page stays open")
    check(not by_pub["spekit"].get("trust_url"), "spekit has no invented Official page")
    check(by_pub["spekit"].get("founded_year") == 2018, "spekit year is first-party foundingDate")
    check(by_pub["spekit"].get("founded_source") == "https://www.spekit.com/about-us", "spekit year source is /about-us")
    check((by_pub["spekit"].get("file") or {}).get("years") == 20, "spekit years print")
    check(
        instrument_url(by_pub["tropic"], "subprocessors")
        == "https://www.tropicapp.io/legal/subprocessors",
        "tropic list is first-party HTML",
    )
    check((by_pub["tropic"].get("file") or {}).get("subprocessors") == 20, "tropic processors print")
    tropic_names = [p.get("name") for p in (by_pub["tropic"].get("processors") or [])]
    tropic_slugs = [p.get("slug") for p in (by_pub["tropic"].get("processors") or [])]
    tropic_ids = [p.get("id") for p in (by_pub["tropic"].get("processors") or [])]
    check("Amazon Web Services" in tropic_names, "tropic names AWS")
    check("Google Cloud Platform" in tropic_names, "tropic names GCP")
    check("Omni" in tropic_names, "tropic names Omni")
    check("amazon-web-services" in tropic_slugs, "tropic AWS uses the existing file")
    check("google" in tropic_slugs, "tropic GCP uses the Google file")
    check("aws" not in tropic_ids, "tropic does not keep a raw aws wire id")
    check("gcp" not in tropic_ids, "tropic does not keep a raw gcp wire id")
    check("omni-analytics" in tropic_slugs, "tropic Omni uses the existing Omni Analytics file")
    check("omni" not in tropic_ids, "tropic does not keep a raw omni wire id")
    check("omni" not in tropic_slugs, "tropic does not invent a second Omni dossier")
    check(len(tropic_names) == 16, f"tropic printed 16 named processors, got {len(tropic_names)}")
    tropic_html = (ROOT / "site" / "c" / "tropic.html").read_text(encoding="utf-8")
    check("<h1>Tropic</h1>" in tropic_html, "tropic dossier is its own file")
    check("https://www.tropicapp.io/legal/subprocessors" in tropic_html, "tropic dossier cites the list")
    check("./amazon-web-services.html\">Amazon Web Services" in tropic_html, "tropic AWS cross-links")
    check("./google.html\">Google Cloud Platform" in tropic_html, "tropic GCP cross-links")
    check("./omni-analytics.html\">Omni" in tropic_html, "tropic Omni cross-links to Omni Analytics")
    check("../graph.html#p=omni" not in tropic_html, "tropic Omni is no longer a leftover map node")
    check(
        instrument_url(by_pub["kickbox"], "subprocessors")
        == "https://docs.kickbox.com/docs/subprocessors",
        "kickbox list is first-party docs HTML",
    )
    check((by_pub["kickbox"].get("file") or {}).get("subprocessors") == 20, "kickbox processors print")
    kickbox_names = [p.get("name") for p in (by_pub["kickbox"].get("processors") or [])]
    kickbox_slugs = [p.get("slug") for p in (by_pub["kickbox"].get("processors") or [])]
    kickbox_ids = [p.get("id") for p in (by_pub["kickbox"].get("processors") or [])]
    check("Stripe" in kickbox_names, "kickbox names Stripe")
    check("Sift Science" in kickbox_names, "kickbox names Sift Science")
    check("Amazon AWS" in kickbox_names, "kickbox names Amazon AWS")
    check("sift" in kickbox_slugs, "kickbox Sift Science uses the existing Sift file")
    check("amazon-web-services" in kickbox_slugs, "kickbox AWS uses the existing file")
    check("sift-science" not in kickbox_ids, "kickbox does not keep a raw sift-science wire id")
    check("aws" not in kickbox_ids, "kickbox does not keep a raw aws wire id")
    check(by_pub["kickbox"].get("found") is True, "kickbox Official page is on file")
    check((by_pub["kickbox"].get("certs") or []) == [], "kickbox DPF / Vanta marks stay unread")
    kickbox_html = (ROOT / "site" / "c" / "kickbox.html").read_text(encoding="utf-8")
    check("<h1>Kickbox</h1>" in kickbox_html, "kickbox dossier is its own file")
    check("https://docs.kickbox.com/docs/subprocessors" in kickbox_html, "kickbox dossier cites the list")
    check("./sift.html\">Sift Science" in kickbox_html, "kickbox Sift Science cross-links to Sift")
    check("../graph.html#p=sift-science" not in kickbox_html, "kickbox Sift Science is no longer a leftover map node")
    check(
        instrument_url(by_pub["rootly"], "subprocessors")
        == "https://docs.rootly.com/configuration/subprocessors",
        "rootly list is first-party docs HTML",
    )
    check((by_pub["rootly"].get("file") or {}).get("subprocessors") == 20, "rootly processors print")
    rootly_names = [p.get("name") for p in (by_pub["rootly"].get("processors") or [])]
    rootly_slugs = [p.get("slug") for p in (by_pub["rootly"].get("processors") or [])]
    rootly_ids = [p.get("id") for p in (by_pub["rootly"].get("processors") or [])]
    check("Amazon Web Services" in rootly_names, "rootly names AWS")
    check("Mailgun (Sinch AB)" in rootly_names, "rootly names Mailgun (Sinch AB)")
    check("Firebase Cloud Messaging" in rootly_names, "rootly names Firebase Cloud Messaging")
    check("ClickHouse Cloud" in rootly_names, "rootly names ClickHouse Cloud")
    check("AssemblyAI (via Recall.ai)" in rootly_names, "rootly names AssemblyAI")
    check("Apple Push Notification service" in rootly_names, "rootly names APNs")
    check("QuotaGuard" in rootly_names, "rootly names QuotaGuard")
    check("mailgun" in rootly_slugs, "rootly Mailgun uses the existing file")
    check("google" in rootly_slugs, "rootly Firebase uses the Google file")
    check("clickhouse" in rootly_slugs, "rootly ClickHouse Cloud uses the existing file")
    check("assemblyai" in rootly_slugs, "rootly AssemblyAI uses the existing file")
    check("apple" in rootly_slugs, "rootly APNs uses the Apple file")
    check("amazon-web-services" in rootly_slugs, "rootly AWS uses the existing file")
    check("quotaguard" in rootly_slugs, "rootly QuotaGuard uses the new file")
    check("mailgun-sinch" not in rootly_ids, "rootly does not keep a raw mailgun-sinch wire id")
    check("firebase-cloud-messaging" not in rootly_ids, "rootly does not keep a raw firebase wire id")
    check("clickhouse-cloud" not in rootly_ids, "rootly does not keep a raw clickhouse-cloud wire id")
    check("assemblyai-via-recall-ai" not in rootly_ids, "rootly does not keep a raw assemblyai-via wire id")
    check("apple-push-notification-service" not in rootly_ids, "rootly does not keep a raw APNs wire id")
    check("aws" not in rootly_ids, "rootly does not keep a raw aws wire id")
    check("sendgrid" not in rootly_ids, "rootly SendGrid lands on Twilio")
    check(len(rootly_names) == 19, f"rootly printed 19 named processors, got {len(rootly_names)}")
    check(by_pub["rootly"].get("found") is True, "rootly Official page is on file")
    check((by_pub["rootly"].get("certs") or []) == [], "rootly product-page marks stay unread")
    rootly_html = (ROOT / "site" / "c" / "rootly.html").read_text(encoding="utf-8")
    check("<h1>Rootly</h1>" in rootly_html, "rootly dossier is its own file")
    check("https://docs.rootly.com/configuration/subprocessors" in rootly_html, "rootly dossier cites the list")
    check("./mailgun.html\">Mailgun (Sinch AB)" in rootly_html, "rootly Mailgun cross-links")
    check("./google.html\">Firebase Cloud Messaging" in rootly_html, "rootly Firebase cross-links to Google")
    check("./clickhouse.html\">ClickHouse Cloud" in rootly_html, "rootly ClickHouse Cloud cross-links")
    check("./assemblyai.html\">AssemblyAI (via Recall.ai)" in rootly_html, "rootly AssemblyAI cross-links")
    check("./apple.html\">Apple Push Notification service" in rootly_html, "rootly APNs cross-links")
    check("./quotaguard.html\">QuotaGuard" in rootly_html, "rootly QuotaGuard cross-links to the new file")
    check("./pushy.html\">Pushy" in rootly_html, "rootly Pushy cross-links to the new file")
    check("./pganalyze-duboce-labs.html\">pganalyze (Duboce Labs, Inc.)" in rootly_html, "rootly pganalyze cross-links")
    check("./short-io.html\">Short.io" in rootly_html, "rootly Short.io cross-links")
    check("../graph.html#p=quotaguard" not in rootly_html, "rootly QuotaGuard is no longer a leftover map node")
    check("safebase" not in rootly_html.lower(), "rootly dossier does not name a portal vendor")
    check(by_pub["quotaguard"].get("domain") == "quotaguard.com", "quotaguard domain is first-party proven")
    check(by_pub["pushy"].get("domain") == "pushy.me", "pushy domain is first-party proven")
    check(by_pub["pganalyze-duboce-labs"].get("domain") == "pganalyze.com", "pganalyze domain is first-party proven")
    check(by_pub["short-io"].get("domain") == "short.io", "short-io domain is first-party proven")
    check(by_pub["quotaguard"].get("found") is True, "quotaguard Official page is on file")
    check(by_pub["pushy"].get("found") is False, "pushy Official page stays open")
    check((by_pub["quotaguard"].get("file") or {}).get("years") == 20, "quotaguard years print")
    check(
        instrument_url(by_pub["pushy"], "dpa") == "https://pushy.me/data-processing-addendum",
        "pushy DPA is first-party HTML",
    )
    check((by_pub["pushy"].get("file") or {}).get("dpa") == 20, "pushy DPA prints")
    pushy_html = (ROOT / "site" / "c" / "pushy.html").read_text(encoding="utf-8")
    check("https://pushy.me/data-processing-addendum" in pushy_html, "pushy dossier cites the DPA")
    check(by_pub["pganalyze-duboce-labs"].get("found") is True, "pganalyze Official page is /security")
    check(
        by_pub["pganalyze-duboce-labs"].get("trust_url") == "https://pganalyze.com/security",
        "pganalyze Official page URL is first-party security HTML",
    )
    check((by_pub["pganalyze-duboce-labs"].get("certs") or []) == [], "pganalyze AWS data-center marks stay unread")
    check((by_pub["pganalyze-duboce-labs"].get("file") or {}).get("page") == 20, "pganalyze page prints")
    pga_html = (ROOT / "site" / "c" / "pganalyze-duboce-labs.html").read_text(encoding="utf-8")
    check("https://pganalyze.com/security" in pga_html, "pganalyze dossier cites /security")
    check(
        instrument_url(by_pub["short-io"], "subprocessors") == "https://short.io/privacy",
        "short-io list is first-party privacy HTML",
    )
    check((by_pub["short-io"].get("file") or {}).get("subprocessors") == 20, "short-io processors print")
    short_names = [p.get("name") for p in (by_pub["short-io"].get("processors") or [])]
    short_slugs = [p.get("slug") for p in (by_pub["short-io"].get("processors") or [])]
    short_ids = [p.get("id") for p in (by_pub["short-io"].get("processors") or [])]
    check("Amazon Web Services" in short_names, "short-io names AWS")
    check("Google (Sign-In)" in short_names, "short-io names Google (Sign-In)")
    check("Google Ads" in short_names, "short-io names Google Ads")
    check("Google Web Risk" in short_names, "short-io names Google Web Risk")
    check("Google (Gemini)" in short_names, "short-io names Google (Gemini)")
    check("Hivelocity" in short_names, "short-io names Hivelocity")
    check("Telegram" in short_names, "short-io names Telegram")
    check("SURBL" in short_names, "short-io names SURBL")
    check("Let's Encrypt" in short_names, "short-io names Let's Encrypt")
    check("amazon-web-services" in short_slugs, "short-io AWS uses the existing file")
    check("google" in short_slugs, "short-io Google products use the Google file")
    check("hivelocity" in short_slugs, "short-io Hivelocity uses the new file")
    check("telegram" in short_slugs, "short-io Telegram uses the new file")
    check("surbl" in short_slugs, "short-io SURBL uses the new file")
    check("let-s-encrypt" in short_slugs, "short-io Let's Encrypt uses the new file")
    check("aws" not in short_ids, "short-io does not keep a raw aws wire id")
    check("google-sign-in" not in short_ids, "short-io does not keep a raw google-sign-in wire id")
    check("google-ads" not in short_ids, "short-io does not keep a raw google-ads wire id")
    check("google-web-risk" not in short_ids, "short-io does not keep a raw google-web-risk wire id")
    check("google-gemini" not in short_ids, "short-io does not keep a raw google-gemini wire id")
    check(by_pub["short-io"].get("found") is False, "short-io Official page stays open")
    check(not by_pub["short-io"].get("founded_year"), "short-io years stay open (2015 vs 2016)")
    short_html = (ROOT / "site" / "c" / "short-io.html").read_text(encoding="utf-8")
    check("https://short.io/privacy" in short_html, "short-io dossier cites the list")
    check("./google.html\">Google (Sign-In)" in short_html, "short-io Google Sign-In cross-links")
    check("./google.html\">Google Ads" in short_html, "short-io Google Ads cross-links")
    check("./hivelocity.html\">Hivelocity" in short_html, "short-io Hivelocity cross-links to the new file")
    check("./telegram.html\">Telegram" in short_html, "short-io Telegram cross-links to the new file")
    check("./surbl.html\">SURBL" in short_html, "short-io SURBL cross-links to the new file")
    check("./let-s-encrypt.html\">Let&#x27;s Encrypt" in short_html, "short-io Let's Encrypt cross-links to the new file")
    check(by_pub["hivelocity"].get("domain") == "hivelocity.net", "hivelocity domain is first-party proven")
    check(by_pub["telegram"].get("domain") == "telegram.org", "telegram domain is first-party proven")
    check(by_pub["surbl"].get("domain") == "surbl.org", "surbl domain is first-party proven")
    check(by_pub["let-s-encrypt"].get("domain") == "letsencrypt.org", "let-s-encrypt domain is first-party proven")
    check(by_pub["hivelocity"].get("found") is False, "hivelocity Official page stays open")
    check(by_pub["telegram"].get("found") is True, "telegram Official page is on file")

    check(
        ((by_pub["ai-media"].get("instruments") or {}).get("privacy") or {}).get("url")
        == "https://www.ai-media.tv/privacy-policy/",
        "ai-media privacy is first-party HTML",
    )
    check(by_pub["ai-media"].get("found") is True, "ai-media Official page is on file")
    check(
        by_pub["ai-media"].get("trust_url") == "https://trust.ai-media.tv",
        "ai-media Official page is the trust host",
    )
    check(
        ((by_pub["ordway"].get("instruments") or {}).get("privacy") or {}).get("url")
        == "https://ordwaylabs.com/privacy/",
        "ordway privacy is first-party HTML",
    )
    check(
        ((by_pub["thorn"].get("instruments") or {}).get("privacy") or {}).get("url")
        == "https://www.thorn.org/privacy-policy/",
        "thorn privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["capacity"], "dpa") in (None, ""),
        "capacity DPA stays open",
    )

    check(
        instrument_url(by_pub["clari"], "dpa") == "https://www.clari.com/dpa/2026-02-10/",
        "clari DPA is first-party HTML",
    )
    check((by_pub["clari"].get("file") or {}).get("dpa") == 20, "clari DPA prints")
    check(not (by_pub["clari"].get("processors") or []), "clari named processors stay open")
    clari_html = (ROOT / "site" / "c" / "clari.html").read_text(encoding="utf-8")
    check("https://www.clari.com/dpa/2026-02-10/" in clari_html, "clari dossier cites the DPA")
    check(
        instrument_url(by_pub["supportlogic"], "dpa")
        == "https://www.supportlogic.com/data-processing-addendum/",
        "supportlogic DPA is first-party HTML",
    )
    check((by_pub["supportlogic"].get("file") or {}).get("dpa") == 20, "supportlogic DPA prints")
    check(not (by_pub["supportlogic"].get("processors") or []), "supportlogic named processors stay open")
    sl_html = (ROOT / "site" / "c" / "supportlogic.html").read_text(encoding="utf-8")
    check(
        "https://www.supportlogic.com/data-processing-addendum/" in sl_html,
        "supportlogic dossier cites the DPA",
    )
    check(
        instrument_url(by_pub["livekit"], "dpa")
        == "https://livekit.com/legal/data-processing-addendum",
        "livekit DPA is first-party HTML",
    )
    check(
        instrument_url(by_pub["livekit"], "subprocessors")
        == "https://livekit.com/legal/sub-processors",
        "livekit list is first-party HTML",
    )
    check((by_pub["livekit"].get("file") or {}).get("dpa") == 20, "livekit DPA prints")
    check((by_pub["livekit"].get("file") or {}).get("subprocessors") == 20, "livekit processors print")
    livekit_names = [p.get("name") for p in (by_pub["livekit"].get("processors") or [])]
    livekit_slugs = [p.get("slug") for p in (by_pub["livekit"].get("processors") or [])]
    livekit_ids = [p.get("id") for p in (by_pub["livekit"].get("processors") or [])]
    check("DigitalOcean" in livekit_names, "livekit names DigitalOcean")
    check("SpaceXAI" in livekit_names, "livekit names SpaceXAI")
    check("Cockroach Labs" in livekit_names, "livekit names Cockroach Labs")
    check("digitalocean" in livekit_slugs, "livekit DigitalOcean uses the existing file")
    check("spacexai" in livekit_ids, "livekit SpaceXAI stays a leftover wire id")
    check("xai" not in livekit_slugs, "livekit does not force-alias SpaceXAI to xAI")
    check(len(livekit_names) == 30, f"livekit printed 30 named processors, got {len(livekit_names)}")
    check(not by_pub["livekit"].get("founded_year"), "livekit years stay open")
    livekit_html = (ROOT / "site" / "c" / "livekit.html").read_text(encoding="utf-8")
    check("https://livekit.com/legal/data-processing-addendum" in livekit_html, "livekit dossier cites the DPA")
    check("https://livekit.com/legal/sub-processors" in livekit_html, "livekit dossier cites the list")
    check("../graph.html#p=spacexai\">SpaceXAI" in livekit_html, "livekit SpaceXAI stays a leftover map node")
    check("./xai.html\">SpaceXAI" not in livekit_html, "livekit does not send SpaceXAI to xAI")
    check("./cockroach-labs.html\">Cockroach Labs" in livekit_html, "livekit Cockroach Labs cross-links to the filed row")
    check("../graph.html#p=cockroach-labs" not in livekit_html, "livekit Cockroach Labs is no longer a leftover map node")
    check("./metabase.html\">Metabase" in livekit_html, "livekit Metabase cross-links to the filed row")
    check("./lightdash.html\">Lightdash" in livekit_html, "livekit Lightdash cross-links to the filed row")
    check("./loops.html\">Loops" in livekit_html, "livekit Loops cross-links to the filed row")
    check("./inworld.html\">Inworld" in livekit_html, "livekit Inworld cross-links to the filed row")
    check("./rime.html\">Rime" in livekit_html, "livekit Rime cross-links to the filed row")
    check(
        instrument_url(by_pub["retool"], "dpa") == "https://docs.retool.com/legal/dpa",
        "retool DPA is first-party docs HTML",
    )
    check(
        instrument_url(by_pub["retool"], "subprocessors")
        == "https://docs.retool.com/legal/subprocessors",
        "retool list is first-party docs HTML",
    )
    check((by_pub["retool"].get("file") or {}).get("dpa") == 20, "retool DPA prints")
    check((by_pub["retool"].get("file") or {}).get("subprocessors") == 20, "retool processors print")
    retool_names = [p.get("name") for p in (by_pub["retool"].get("processors") or [])]
    retool_slugs = [p.get("slug") for p in (by_pub["retool"].get("processors") or [])]
    retool_ids = [p.get("id") for p in (by_pub["retool"].get("processors") or [])]
    check("Amazon Web Services, Inc" in retool_names, "retool names AWS")
    check("Neon, Inc" in retool_names, "retool names Neon, Inc")
    check("Temporal Technologies, Inc" in retool_names, "retool names Temporal")
    check("amazon-web-services" in retool_slugs, "retool AWS uses the existing file")
    check("neon" in retool_slugs, "retool Neon uses the Neon file")
    check("databricks" not in retool_slugs, "retool Neon is not Databricks")
    check("temporal" in retool_slugs, "retool Temporal uses the existing file")
    check("tavily" in retool_slugs, "retool Tavily uses the existing file")
    check("aws" not in retool_ids, "retool does not keep a raw aws wire id")
    check("neon" not in retool_ids or "neon" in retool_slugs, "retool Neon wire lands on the neon row")
    check(len(retool_names) == 11, f"retool printed 11 named processors, got {len(retool_names)}")
    retool_html = (ROOT / "site" / "c" / "retool.html").read_text(encoding="utf-8")
    check("https://docs.retool.com/legal/dpa" in retool_html, "retool dossier cites the DPA")
    check("https://docs.retool.com/legal/subprocessors" in retool_html, "retool dossier cites the list")
    check("./amazon-web-services.html\">Amazon Web Services, Inc" in retool_html, "retool AWS cross-links")
    check("./neon.html\">Neon, Inc" in retool_html, "retool Neon cross-links to the Neon file")
    check("./databricks.html\">Neon, Inc" not in retool_html, "retool Neon does not cross-link to Databricks")
    check(by_pub["neon"]["domain"] == "neon.tech", "neon domain is neon.tech")
    check(by_pub["neon"].get("found") is True, "neon Official page is on file")
    check(
        sum(int((by_pub["neon"].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years"))
        == 40,
        "neon Completeness is page + marks",
    )
    check("./temporal.html\">Temporal Technologies, Inc" in retool_html, "retool Temporal cross-links")
    check(
        instrument_url(by_pub["rocketlane"], "dpa")
        == "https://www.rocketlane.com/legal/data-processing-agreement",
        "rocketlane DPA is first-party HTML",
    )
    check(
        instrument_url(by_pub["rocketlane"], "subprocessors")
        == "https://www.rocketlane.com/legal/sub-processors",
        "rocketlane list is first-party HTML",
    )
    check((by_pub["rocketlane"].get("file") or {}).get("dpa") == 20, "rocketlane DPA prints")
    check((by_pub["rocketlane"].get("file") or {}).get("subprocessors") == 20, "rocketlane processors print")
    rocket_names = [p.get("name") for p in (by_pub["rocketlane"].get("processors") or [])]
    rocket_slugs = [p.get("slug") for p in (by_pub["rocketlane"].get("processors") or [])]
    rocket_ids = [p.get("id") for p in (by_pub["rocketlane"].get("processors") or [])]
    check("Amazon Web Services" in rocket_names, "rocketlane names AWS")
    check("SendGrid / Twilio" in rocket_names, "rocketlane names SendGrid / Twilio")
    check("Langsmith" in rocket_names, "rocketlane names Langsmith")
    check("amazon-web-services" in rocket_slugs, "rocketlane AWS uses the existing file")
    check("twilio" in rocket_slugs, "rocketlane SendGrid uses the Twilio file")
    check("langchain" in rocket_slugs, "rocketlane Langsmith uses the LangChain file")
    check("aws" not in rocket_ids, "rocketlane does not keep a raw aws wire id")
    check("langsmith" not in rocket_ids, "rocketlane does not keep a raw langsmith wire id")
    check(len(rocket_names) == 19, f"rocketlane printed 19 named processors, got {len(rocket_names)}")
    rocket_html = (ROOT / "site" / "c" / "rocketlane.html").read_text(encoding="utf-8")
    check(
        "https://www.rocketlane.com/legal/data-processing-agreement" in rocket_html,
        "rocketlane dossier cites the DPA",
    )
    check("https://www.rocketlane.com/legal/sub-processors" in rocket_html, "rocketlane dossier cites the list")
    check("./twilio.html\">SendGrid / Twilio" in rocket_html, "rocketlane SendGrid cross-links to Twilio")
    check("./langchain.html\">Langsmith" in rocket_html, "rocketlane Langsmith cross-links to LangChain")
    check("./weaviate.html\">Weaviate" in rocket_html, "rocketlane Weaviate cross-links to the filed row")
    check("../graph.html#p=weaviate" not in rocket_html, "rocketlane Weaviate is no longer a leftover map node")
    check("./scalekit.html\">Scalekit" in rocket_html, "rocketlane Scalekit cross-links to the filed row")
    check("./fwd-deploy.html\">SaasGenie" in rocket_html, "rocketlane SaasGenie cross-links to fwdDeploy")
    check("../graph.html#p=saasgenie" not in rocket_html, "rocketlane SaasGenie is no longer a leftover map node")
    check("./apricity-group.html\">Apricity" in rocket_html, "rocketlane Apricity cross-links to Apricity Group")
    check("./mako-it-lab.html\">Mako IT Lab Pvt Ltd" in rocket_html, "rocketlane Mako IT Lab cross-links to the filed row")

    # This cut: leftover product vendors from LiveKit / Rocketlane / Weaviate lists.
    check(by_pub["cockroach-labs"]["domain"] == "cockroachlabs.com", "cockroach-labs domain is cockroachlabs.com")
    check(
        instrument_url(by_pub["cockroach-labs"], "dpa")
        == "https://www.cockroachlabs.com/cloud-terms-and-conditions/data-processing-addendum/",
        "cockroach-labs DPA is first-party HTML",
    )
    check(
        instrument_url(by_pub["cockroach-labs"], "subprocessors")
        == "https://www.cockroachlabs.com/cloud-terms-and-conditions/data-processing-addendum/cockroach-labs-sub-processors/",
        "cockroach-labs list is first-party HTML",
    )
    check((by_pub["cockroach-labs"].get("file") or {}).get("dpa") == 20, "cockroach-labs DPA prints")
    check((by_pub["cockroach-labs"].get("file") or {}).get("subprocessors") == 20, "cockroach-labs processors print")
    crdb_slugs = [p.get("slug") for p in (by_pub["cockroach-labs"].get("processors") or [])]
    check(crdb_slugs == ["amazon-web-services", "microsoft", "google", "stripe"], f"cockroach-labs slugs {crdb_slugs}")
    check(by_pub["weaviate"]["domain"] == "weaviate.io", "weaviate domain is weaviate.io")
    check(instrument_url(by_pub["weaviate"], "dpa") == "https://weaviate.io/dpa", "weaviate DPA is first-party HTML")
    check(
        instrument_url(by_pub["weaviate"], "subprocessors") == "https://weaviate.io/subprocessors",
        "weaviate list is first-party HTML",
    )
    check((by_pub["weaviate"].get("file") or {}).get("dpa") == 20, "weaviate DPA prints")
    check((by_pub["weaviate"].get("file") or {}).get("subprocessors") == 20, "weaviate processors print")
    weav_slugs = [p.get("slug") for p in (by_pub["weaviate"].get("processors") or [])]
    check("voyage-ai" in weav_slugs, "weaviate Voyage AI uses the filed row")
    check("amazon-web-services" in weav_slugs, "weaviate AWS uses the existing file")
    check(by_pub["scalekit"]["domain"] == "scalekit.com", "scalekit domain is scalekit.com")
    check(
        instrument_url(by_pub["scalekit"], "dpa")
        == "https://www.scalekit.com/legal/data-processing-agreement",
        "scalekit DPA is first-party HTML",
    )
    check((by_pub["scalekit"].get("file") or {}).get("dpa") == 20, "scalekit DPA prints")
    check(not (by_pub["scalekit"].get("processors") or []), "scalekit named processors stay open")
    check(instrument_url(by_pub["inworld"], "dpa") == "https://inworld.ai/data-processing-addendum", "inworld DPA is first-party HTML")
    check((by_pub["inworld"].get("file") or {}).get("dpa") == 20, "inworld DPA prints")
    check(
        by_pub["inworld"].get("trust_url") == "https://inworld.ai/security",
        "inworld Official page is first-party /security",
    )
    check("trust.inworld.ai" not in (by_pub["inworld"].get("trust_url") or ""), "inworld Official page is not the portal")
    check(
        instrument_url(by_pub["inworld"], "subprocessors") == "https://trust.inworld.ai/subprocessors",
        "inworld subprocessors stay portal URL-only",
    )
    check((by_pub["inworld"].get("file") or {}).get("subprocessors") == 10, "inworld processors stay dotted")
    check(
        instrument_url(by_pub["rime"], "subprocessors") == "https://www.rime.ai/rime-subprocessors",
        "rime list is first-party HTML",
    )
    check((by_pub["rime"].get("file") or {}).get("subprocessors") == 20, "rime processors print")
    check(by_pub["loops"]["domain"] == "loops.so", "loops domain is loops.so email product")
    check(by_pub["lightdash"]["domain"] == "lightdash.com", "lightdash domain is lightdash.com")
    check(by_pub["voyage-ai"]["domain"] == "voyageai.com", "voyage-ai domain is voyageai.com")
    check(by_pub["loops"].get("found") is False, "loops Official page stays open")
    check((by_pub["loops"].get("file") or {}).get("dpa") == 20, "loops DPA prints")
    check(
        sum(int((by_pub["loops"].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years"))
        == 20,
        "loops Completeness is DPA only",
    )
    check(by_pub["lightdash"].get("found") is False, "lightdash Official page stays open")
    check(
        sum(int((by_pub["lightdash"].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years"))
        == 0,
        "lightdash Completeness is 0",
    )
    check("regalix" not in by_pub, "regalix does not invent a second dossier")
    check("saasgenie" not in by_pub, "saasgenie does not invent a second dossier")
    check(by_pub["fwd-deploy"]["domain"] == "fwddeploy.ai", "fwd-deploy domain is fwddeploy.ai")
    check(by_pub["apricity-group"]["domain"] == "apricitygroup.com", "apricity-group domain is apricitygroup.com")
    check(by_pub["mako-it-lab"]["domain"] == "makoitlab.com", "mako-it-lab domain is makoitlab.com")
    check(by_pub["software-mind"]["domain"] == "softwaremind.com", "software-mind domain is softwaremind.com")
    check(by_pub["marketstar"]["domain"] == "marketstar.com", "marketstar domain is marketstar.com")
    check(by_pub["codecentric"]["domain"] == "codecentric.de", "codecentric domain is codecentric.de")
    check(by_pub["level-ai"]["domain"] == "thelevel.ai", "level-ai domain is thelevel.ai")
    check(by_pub["level-ai"].get("trust_url") == "https://thelevel.ai/security", "level-ai Official page is first-party /security")
    check("trust.thelevel.ai" not in (by_pub["level-ai"].get("trust_url") or ""), "level-ai Official page is not the Secureframe portal")
    check(instrument_url(by_pub["level-ai"], "dpa") == "https://thelevel.ai/legal/dpa", "level-ai DPA URL is first-party")
    check(instrument_url(by_pub["level-ai"], "subprocessors") == "https://thelevel.ai/legal/subprocessors", "level-ai subprocessors URL is first-party")
    check((by_pub["level-ai"].get("file") or {}).get("page") == 20, "level-ai Official page prints")
    check((by_pub["level-ai"].get("file") or {}).get("marks") == 10, "level-ai marks stay dotted — portal request labels unread")
    check((by_pub["level-ai"].get("file") or {}).get("dpa") == 20, "level-ai DPA prints")
    check((by_pub["level-ai"].get("file") or {}).get("subprocessors") == 10, "level-ai processors stay dotted")
    check(not (by_pub["level-ai"].get("certs") or []), "level-ai portal GDPR/HIPAA stay off the mark list")
    check(by_pub["ai-data-innovations"]["domain"] == "aidatainnovations.com", "ai-data-innovations domain is aidatainnovations.com")
    check(by_pub["cloud-support-technologies"]["domain"] == "cloudsupport.co.in", "cloud-support-technologies domain is cloudsupport.co.in")
    check(by_pub["amx"]["domain"] == "amxconsulting.com", "amx domain is amxconsulting.com")
    check(by_pub["amx"].get("founded_year") == 2017, "amx year is the first-party 2017 press sentence")
    check((by_pub["amx"].get("file") or {}).get("years") == 20, "amx years print")
    check(by_pub["swan"]["domain"] == "getswan.com", "swan domain is getswan.com")
    check(
        instrument_url(by_pub["swan"], "dpa") == "https://www.getswan.com/legal/dpa",
        "swan DPA is first-party HTML",
    )
    check((by_pub["swan"].get("file") or {}).get("dpa") == 20, "swan DPA prints")
    check((by_pub["swan"].get("file") or {}).get("years") == 20, "swan years print")
    check(by_pub["swan"].get("found") is False, "swan Official page stays open")
    check(not (by_pub["swan"].get("processors") or []), "swan Notion list stays unread")
    check((by_pub["swan"].get("file") or {}).get("subprocessors") in (0, False, None), "swan processors stay open")
    swan_html = (ROOT / "site" / "c" / "swan.html").read_text(encoding="utf-8")
    check("https://www.getswan.com/legal/dpa" in swan_html, "swan dossier cites the DPA")
    check("notion.site" not in swan_html, "swan dossier does not file the Notion processor shell")
    # Prior cut: first-party Completeness DPA on Coralogix. SafeBase
    # trust.coralogix.com is not Official page — URL-only instrument.
    # Footer SOC/ISO/PCI/HIPAA chips stay unread. This cut files the
    # first-party authorized-sub-processors list; Official page stays open.
    check(
        instrument_url(by_pub["coralogix"], "dpa")
        == "https://coralogix.com/data-processing-agreement/",
        "coralogix DPA is first-party HTML",
    )
    check((by_pub["coralogix"].get("file") or {}).get("dpa") == 20, "coralogix DPA prints")
    check(by_pub["coralogix"].get("found") is False, "coralogix SafeBase portal is not Official page")
    check(not by_pub["coralogix"].get("trust_url"), "coralogix portal is not the Official page URL")
    check(
        ((by_pub["coralogix"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.coralogix.com",
        "coralogix trust instrument keeps the portal URL as a link",
    )
    check(not (by_pub["coralogix"].get("certs") or []), "coralogix footer chips stay unread")
    check((by_pub["coralogix"].get("file") or {}).get("marks") in (0, False, None), "coralogix marks stay open")
    check((by_pub["coralogix"].get("file") or {}).get("page") in (0, False, None), "coralogix Official page stays open")
    check(len(by_pub["coralogix"].get("processors") or []) == 13, "coralogix 13 names print")
    check((by_pub["coralogix"].get("file") or {}).get("subprocessors") == 20, "coralogix processors print")
    check(
        instrument_url(by_pub["coralogix"], "subprocessors")
        == "https://coralogix.com/authorized-sub-processors/",
        "coralogix list URL is the first-party authorized-sub-processors page",
    )
    check(by_pub["coralogix"].get("founded_year") in (None, 0, False), "coralogix years stay open")
    coralogix_html = (ROOT / "site" / "c" / "coralogix.html").read_text(encoding="utf-8")
    check("<h1>Coralogix</h1>" in coralogix_html, "coralogix dossier is its own file")
    check(
        "https://coralogix.com/data-processing-agreement/" in coralogix_html,
        "coralogix dossier cites the DPA",
    )
    check(
        "https://coralogix.com/authorized-sub-processors/" in coralogix_html,
        "coralogix dossier cites the authorized-sub-processors list",
    )
    check("https://trust.coralogix.com" in coralogix_html, "coralogix dossier cites the portal as an instrument URL")
    check("Official page · not on file" in coralogix_html, "coralogix Official page stays open")
    check("SOC 2" not in coralogix_html, "coralogix dossier does not print footer SOC 2")
    check("ISO 27001" not in coralogix_html, "coralogix dossier does not print footer ISO 27001")
    check("vanta" not in coralogix_html.lower(), "coralogix dossier names no portal vendor")
    check("safebase" not in coralogix_html.lower(), "coralogix dossier names no portal vendor")
    linkedin_html = (ROOT / "site" / "c" / "linkedin.html").read_text(encoding="utf-8")
    check("./marketstar.html\">Regalix, Inc" in linkedin_html, "linkedin Regalix cross-links to MarketStar")
    check("./ai-data-innovations.html\">AI Data Innovation Corporation" in linkedin_html, "linkedin AI Data Innovation cross-links to the filed row")
    gitlab_html = (ROOT / "site" / "c" / "gitlab.html").read_text(encoding="utf-8")
    check("./codecentric.html\">cc cloud GmbH" in gitlab_html, "gitlab cc cloud GmbH cross-links to codecentric")
    smart_html = (ROOT / "site" / "c" / "smartsheet.html").read_text(encoding="utf-8")
    check("./level-ai.html\">Ujwal Inc" in smart_html, "smartsheet Ujwal cross-links to Level AI")
    check("./amx.html\">Agile Management Experts" in smart_html, "smartsheet Agile Management Experts cross-links to AMX")
    sonic_html = (ROOT / "site" / "c" / "sonicwall.html").read_text(encoding="utf-8")
    check("./e2open.html\">Avertech" in sonic_html, "sonicwall Avertech cross-links to E2open")
    rime_html = (ROOT / "site" / "c" / "rime.html").read_text(encoding="utf-8")
    check("./swan.html\">Swan" in rime_html, "rime Swan cross-links to the filed row")
    check("./vector.html\">Vector" in rime_html, "rime Vector cross-links to the filed row")
    check("benjamin-mosse-consulting" not in by_pub, "benjamin-mosse-consulting does not invent a second dossier")
    check(by_pub["mosse-security"]["domain"] == "mosse-security.com", "mosse-security domain is mosse-security.com")
    check(by_pub["mosse-security"].get("found") is False, "mosse-security Official page stays open")
    check(by_pub["vector"]["domain"] == "vector.co", "vector domain is vector.co")
    check(by_pub["vector"].get("trust_url") == "https://www.vector.co/security", "vector Official page is first-party /security")
    check("trust.vector.co" not in (by_pub["vector"].get("trust_url") or ""), "vector Official page is not the portal")
    check(instrument_url(by_pub["vector"], "subprocessors") == "https://trust.vector.co/subprocessors", "vector subprocessors stay portal URL-only")
    check((by_pub["vector"].get("file") or {}).get("subprocessors") == 10, "vector processors stay dotted")
    check((by_pub["vector"].get("certs") or []) == [], "vector regulation-only GDPR/CCPA/PIPEDA/LGPD stay off file")
    check("GDPR" not in (by_pub["vector"].get("certs") or []), "vector GDPR stays open")
    check("CCPA" not in (by_pub["vector"].get("certs") or []), "vector CCPA stays open")
    check("PIPEDA" not in (by_pub["vector"].get("certs") or []), "vector PIPEDA stays open")
    check("LGPD" not in (by_pub["vector"].get("certs") or []), "vector LGPD stays open")
    check("SOC 2 Type I" not in (by_pub["vector"].get("certs") or []), "vector SOC 2 Type I stays unread — preparing for audit")
    check((by_pub["vector"].get("file") or {}).get("marks") in (0, 10), "vector marks stay dotted — no Completeness 20 from privacy-law names")
    check((by_pub["vector"].get("file") or {}).get("page") == 20, "vector Official page stays on")
    sophos_html = (ROOT / "site" / "c" / "sophos.html").read_text(encoding="utf-8")
    check("./mosse-security.html\">Benjamin Mosse Consulting Pty Ltd" in sophos_html, "sophos Benjamin Mosse Consulting cross-links to Mossé Security")
    after_html = (ROOT / "site" / "c" / "aftership.html").read_text(encoding="utf-8")
    check("./cloud-support-technologies.html\">Cloud Support Technologies" in after_html, "aftership Cloud Support Technologies cross-links to the filed row")
    # This cut: first-party Completeness DPA on CloudAMQP (84codes).
    # The ToS exhibit is the printed DPA. Annex headers stay unread.
    check(
        instrument_url(by_pub["84codes-cloudamqp"], "dpa")
        == "https://www.cloudamqp.com/legal/terms_of_service.html#data-processing-agreement",
        "cloudamqp DPA is the first-party ToS exhibit",
    )
    check((by_pub["84codes-cloudamqp"].get("file") or {}).get("dpa") == 20, "cloudamqp DPA prints")
    check(not (by_pub["84codes-cloudamqp"].get("processors") or []), "cloudamqp DPA annex headers stay unread")
    # This cut: first-party Completeness DPA on Loops. Framer page prints
    # the agreement opening. Official page stays open.
    check(
        instrument_url(by_pub["loops"], "dpa") == "https://loops.so/dpa",
        "loops DPA is first-party HTML",
    )
    check((by_pub["loops"].get("file") or {}).get("dpa") == 20, "loops DPA prints")
    check(not (by_pub["loops"].get("processors") or []), "loops named processors stay open")
    # This cut: first-party Completeness DPA on Voyage AI. Footer SOC 2 /
    # HIPAA chips stay unread. DPA annex headers stay unread as processors.
    # Do not alias to MongoDB. Official page stays open.
    check(
        instrument_url(by_pub["voyage-ai"], "dpa") == "https://www.voyageai.com/dpa",
        "voyage-ai DPA is first-party HTML",
    )
    check((by_pub["voyage-ai"].get("file") or {}).get("dpa") == 20, "voyage-ai DPA prints")
    check(by_pub["voyage-ai"].get("found") is False, "voyage-ai Official page stays open")
    check(not by_pub["voyage-ai"].get("trust_url"), "voyage-ai homepage is not Official page")
    check(not (by_pub["voyage-ai"].get("certs") or []), "voyage-ai footer chips stay unread")
    check((by_pub["voyage-ai"].get("file") or {}).get("marks") in (0, False, None), "voyage-ai marks stay open")
    check((by_pub["voyage-ai"].get("file") or {}).get("page") in (0, False, None), "voyage-ai Official page stays open")
    check(not (by_pub["voyage-ai"].get("processors") or []), "voyage-ai DPA annex headers stay unread")
    check(
        (by_pub["voyage-ai"].get("file") or {}).get("subprocessors") in (0, False, None),
        "voyage-ai processors stay open",
    )
    check(by_pub["voyage-ai"].get("founded_year") in (None, 0, False), "voyage-ai years stay open")
    check(
        sum(int((by_pub["voyage-ai"].get("file") or {}).get(k) or 0) for k in ("page", "marks", "dpa", "subprocessors", "years"))
        == 20,
        "voyage-ai Completeness is DPA only",
    )
    voyage_html = (ROOT / "site" / "c" / "voyage-ai.html").read_text(encoding="utf-8")
    check("<h1>Voyage AI</h1>" in voyage_html, "voyage-ai dossier is its own file")
    check("https://www.voyageai.com/dpa" in voyage_html, "voyage-ai dossier cites the DPA")
    check("Official page · not on file" in voyage_html, "voyage-ai Official page stays open")
    check("SOC 2" not in voyage_html, "voyage-ai dossier does not print footer SOC 2")
    check("HIPAA" not in voyage_html, "voyage-ai dossier does not print footer HIPAA")
    check("mongodb" not in voyage_html.lower(), "voyage-ai is not aliased to MongoDB")
    check("vanta" not in voyage_html.lower(), "voyage-ai dossier names no portal vendor")

    # This cut: alias Clearbit→HubSpot and Mode→ThoughtSpot. File Resend,
    # Superhuman, and Svix on verified first-party domains. Do not invent a
    # second dossier for Clearbit or Mode. Superhuman's only trust URL is
    # trust.superhuman.com (SafeBase). Portals are never Official page.
    check(by_pub["resend"]["domain"] == "resend.com", "resend official domain is resend.com")
    check(by_pub["superhuman"]["domain"] == "superhuman.com", "superhuman official domain is superhuman.com")
    check(by_pub["svix"]["domain"] == "svix.com", "svix official domain is svix.com")
    check("clearbit" not in by_pub, "clearbit is not a second HubSpot dossier")
    check("mode" not in by_pub, "mode is not a second ThoughtSpot dossier")
    check(by_pub["resend"].get("found") is True, "resend Official page is on file")
    check((by_pub["resend"].get("file") or {}).get("page") == 20, "resend Official page prints")
    check((by_pub["resend"].get("file") or {}).get("dpa") == 20, "resend DPA prints")
    check("SOC 2 Type II" in (by_pub["resend"].get("certs") or []), "resend files SOC 2 Type II")
    check("ISO 27001" not in (by_pub["resend"].get("certs") or []), "resend does not hold ISO 27001")
    check("HIPAA" not in (by_pub["resend"].get("certs") or []), "resend does not hold HIPAA")
    check("GDPR" not in (by_pub["resend"].get("certs") or []), "resend GDPR is not a mark")
    check(by_pub["svix"].get("found") is True, "svix Official page is on file")
    check("SOC 2 Type II" in (by_pub["svix"].get("certs") or []), "svix files SOC 2 Type II")
    check("HIPAA" in (by_pub["svix"].get("certs") or []), "svix files HIPAA attestation")
    check("PCI DSS" in (by_pub["svix"].get("certs") or []), "svix files PCI-DSS attestation")
    check("GDPR" not in (by_pub["svix"].get("certs") or []), "svix GDPR is not a mark")
    check("CCPA" not in (by_pub["svix"].get("certs") or []), "svix CCPA is not a mark")
    svix_slugs = [p.get("slug") for p in (by_pub["svix"].get("processors") or [])]
    check("amazon-web-services" in svix_slugs, "svix names AWS on the existing file")
    check("plain" in svix_slugs, "svix Plain uses the Plain file")
    check(not (by_pub["superhuman"].get("certs") or []), "superhuman SafeBase marks stay unread")
    check(by_pub["superhuman"].get("found") is False, "superhuman SafeBase portal is not Official page")
    check(not by_pub["superhuman"].get("trust_url"), "superhuman portal is not the Official page URL")
    check((by_pub["superhuman"].get("file") or {}).get("page") in (0, False, None), "superhuman Official page stays open")
    check(
        ((by_pub["superhuman"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.superhuman.com",
        "superhuman trust instrument keeps the portal URL as a link",
    )
    check(
        instrument_url(by_pub["superhuman"], "dpa") == "https://superhuman.com/legal/dpa",
        "superhuman DPA URL stays on file",
    )
    check((by_pub["superhuman"].get("file") or {}).get("dpa") == 20, "superhuman DPA prints")
    check((by_pub["superhuman"].get("file") or {}).get("marks") in (0, False, None), "superhuman marks stay open")
    superhuman_html = (ROOT / "site" / "c" / "superhuman.html").read_text(encoding="utf-8")
    check("<h1>Superhuman</h1>" in superhuman_html, "superhuman dossier is its own file")
    check("https://trust.superhuman.com" in superhuman_html, "superhuman dossier cites the portal as an instrument URL")
    check("https://superhuman.com/legal/dpa" in superhuman_html, "superhuman dossier cites the DPA")
    check("Official page · not on file" in superhuman_html, "superhuman Official page stays open")
    check("safebase" not in superhuman_html.lower(), "superhuman dossier names no portal vendor")
    check("vanta" not in superhuman_html.lower(), "superhuman dossier names no portal vendor")

    # This cut: alias StreamSets→IBM and S&P Global Market Intelligence→S&P
    # Global. File named-by-1 leftovers on first-party domains. Portal chrome
    # (Vanta / SafeBase / Secureframe) is never Official page. GDPR/CCPA-as-
    # rights stay unread. Maxio / Aircall / Voyager / Fathom stay off.
    for slug, domain in (
        ("signalwire", "signalwire.com"),
        ("servers-com", "servers.com"),
        ("zenlayer", "zenlayer.com"),
        ("chili-piper", "chilipiper.com"),
        ("dagster", "dagster.io"),
        ("datafold", "datafold.com"),
        ("formspree", "formspree.io"),
        ("chargehound", "chargehound.com"),
        ("churnkey", "churnkey.co"),
        ("explo", "explo.co"),
        ("observe", "observeinc.com"),
        ("transcend", "transcend.io"),
        ("serpapi", "serpapi.com"),
        ("fingerprintjs", "fingerprint.com"),
        ("e-hawk", "ehawk.net"),
        ("docdelta", "docdelta.com"),
        ("baxter-planning-systems", "baxterplanning.com"),
        ("timescale", "tigerdata.com"),
    ):
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check("streamsets" not in by_pub, "streamsets is not a second IBM dossier")
        check("s-p-global-market-intelligence" not in by_pub, "S&P Market Intelligence is not a second S&P dossier")
    for slug, domain in (
        ("fluentd", "fluentd.org"),
        ("jscrambler", "jscrambler.com"),
        ("icinga", "icinga.com"),
    ):
        check(slug in by_pub, f"{slug} expand-hour silent file stays on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
    for slug in ("voyager",):
        check(slug not in by_pub, f"{slug} stays off the register")
    check(by_pub["chili-piper"].get("found") is True, "chili-piper Official page is on file")
    check(by_pub["chili-piper"].get("trust_url") == "https://www.chilipiper.com/security", "chili-piper Official page is first-party security")
    check("SOC 2 Type II" in (by_pub["chili-piper"].get("certs") or []), "chili-piper files SOC 2 Type II")
    check("ISO 27001" in (by_pub["chili-piper"].get("certs") or []), "chili-piper files ISO 27001")
    check("GDPR" not in (by_pub["chili-piper"].get("certs") or []), "chili-piper GDPR is not a mark")
    check("CCPA" not in (by_pub["chili-piper"].get("certs") or []), "chili-piper CCPA is not a mark")
    check(by_pub["formspree"].get("found") is True, "formspree Official page is on file")
    check(by_pub["formspree"].get("trust_url") == "https://formspree.io/security/", "formspree Official page is first-party security")
    check("SOC 2 Type II" in (by_pub["formspree"].get("certs") or []), "formspree files SOC 2 Type II")
    check("GDPR" not in (by_pub["formspree"].get("certs") or []), "formspree GDPR is not a mark")
    formspree_slugs = [p.get("slug") for p in (by_pub["formspree"].get("processors") or [])]
    check("twilio" in formspree_slugs, "formspree SendGrid lands on Twilio")
    check("hubspot" in formspree_slugs, "formspree Clearbit lands on HubSpot")
    check("hex" in formspree_slugs, "formspree Hex Technologies lands on Hex")
    check("sendgrid" not in formspree_slugs, "formspree does not invent a SendGrid dossier")
    check("clearbit" not in formspree_slugs, "formspree does not invent a Clearbit dossier")
    check(by_pub["dagster"].get("found") is True, "dagster Official page is on file")
    check("SOC 2 Type II" in (by_pub["dagster"].get("certs") or []), "dagster files SOC 2 Type II")
    check("HIPAA" in (by_pub["dagster"].get("certs") or []), "dagster files HIPAA")
    check(by_pub["timescale"].get("found") is True, "timescale Official page is on file")
    check(by_pub["timescale"].get("trust_url") == "https://www.tigerdata.com/security", "timescale Official page is Tiger Data security")
    check("SOC 2 Type II" in (by_pub["timescale"].get("certs") or []), "timescale files SOC 2 Type II")
    check(
        instrument_url(by_pub["timescale"], "dpa")
        == "https://www.tigerdata.com/legal/data-processing-addendum",
        "timescale DPA is first-party Tiger Data HTML",
    )
    check((by_pub["timescale"].get("file") or {}).get("dpa") == 20, "timescale DPA prints")
    check(by_pub["serpapi"].get("found") is True, "serpapi Official page is on file")
    check("SOC 2 Type II" in (by_pub["serpapi"].get("certs") or []), "serpapi files SOC 2 Type II")
    check("ISO 27001" in (by_pub["serpapi"].get("certs") or []), "serpapi files ISO 27001")
    check("ISO 27701" in (by_pub["serpapi"].get("certs") or []), "serpapi files ISO 27701")
    check("GDPR" not in (by_pub["serpapi"].get("certs") or []), "serpapi GDPR is not a mark")
    check(by_pub["fingerprintjs"].get("found") is True, "fingerprintjs Official page is on file")
    check(by_pub["fingerprintjs"].get("trust_url") == "https://fingerprint.com/security/", "fingerprintjs Official page is first-party security")
    # This cut: alias Klaxoon→Wrike and Squadcast→SolarWinds. File named-by-1
    # leftovers on first-party domains. Portal chrome is never Official page.
    # Aircall / Maxio / Voyager / Fathom stay off.
    for slug, domain in (
        ("statsig", "statsig.com"),
        ("planhat", "planhat.com"),
        ("pipedream", "pipedream.com"),
        ("jitsu", "jitsu.com"),
        ("whereby", "whereby.com"),
        ("jitterbit", "jitterbit.com"),
        ("wochit", "wochit.com"),
        ("rb2b", "rb2b.com"),
        ("magnite", "magnite.com"),
        ("ckeditor", "ckeditor.com"),
        ("smartcat-platform", "smartcat.com"),
        ("meilisearch", "meilisearch.com"),
        ("last9", "last9.io"),
        ("vespa-ai", "vespa.ai"),
        ("stigg", "stigg.io"),
        ("oopspam", "oopspam.com"),
        ("forsta-as", "forsta.com"),
        ("castlabs", "castlabs.com"),
    ):
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
    check("klaxoon-sas" not in by_pub, "klaxoon-sas is not a second Wrike dossier")
    check("squadcast" not in by_pub, "squadcast is not a second SolarWinds dossier")
    for slug in ("voyager",):
        check(slug not in by_pub, f"{slug} stays off the register")
    check(by_pub["statsig"].get("found") is True, "statsig Official page is on file")
    check(
        by_pub["statsig"].get("trust_url") == "https://www.statsig.com/legal/security",
        "statsig Official page is first-party security",
    )
    check("SOC 2 Type II" in (by_pub["statsig"].get("certs") or []), "statsig files SOC 2 Type II")
    check("amplitude.com" not in json.dumps(by_enr["statsig"].get("links") or {}), "statsig does not file Amplitude URLs")
    check(by_pub["planhat"].get("found") is True, "planhat Official page is on file")
    check(by_pub["planhat"].get("trust_url") == "https://www.planhat.com/security", "planhat Official page is first-party security")
    check("SOC 2 Type II" in (by_pub["planhat"].get("certs") or []), "planhat files SOC 2 Type II")
    check("ISO 27001" in (by_pub["planhat"].get("certs") or []), "planhat files ISO 27001")
    check(by_pub["jitsu"].get("found") is True, "jitsu Official page is on file")
    check(by_pub["jitsu"].get("trust_url") == "https://jitsu.com/security", "jitsu Official page is first-party security")
    check(by_pub["whereby"].get("found") is True, "whereby Official page is on file")
    check(
        by_pub["whereby"].get("trust_url") == "https://whereby.com/information/security/",
        "whereby Official page is first-party security",
    )
    check(by_pub["wochit"].get("found") is True, "wochit Official page is on file")
    check(by_pub["rb2b"].get("found") is True, "rb2b Official page is on file")
    check(by_pub["magnite"].get("found") is True, "magnite Official page is on file")
    check(by_pub["ckeditor"].get("found") is True, "ckeditor Official page is on file")
    check(by_pub["jitterbit"].get("found") is True, "jitterbit Official page is on file")
    check(by_pub["smartcat-platform"].get("found") is True, "smartcat Official page is on file")
    check(by_pub["meilisearch"].get("found") is False, "meilisearch Official page stays open (Bastion portal)")
    check(by_pub["last9"].get("found") is False, "last9 Official page stays open (trust.site portal)")
    check(by_pub["vespa-ai"].get("found") is False, "vespa-ai Official page stays open (portal)")
    check(by_pub["stigg"].get("found") is False, "stigg Official page stays open (SafeBase portal)")
    check(by_pub["pipedream"].get("found") is False, "pipedream Official page stays open (docs, not /security)")
    check(by_pub["oopspam"].get("found") is False, "oopspam Official page stays open")
    check(by_pub["castlabs"].get("found") is False, "castlabs Official page stays open")
    check("SOC 2 Type II" in (by_pub["fingerprintjs"].get("certs") or []), "fingerprintjs files SOC 2 Type II")
    check("ISO 27001" in (by_pub["fingerprintjs"].get("certs") or []), "fingerprintjs files ISO 27001")
    check(by_pub["chargehound"].get("found") is True, "chargehound Official page is on file")
    check("SOC 2 Type II" in (by_pub["chargehound"].get("certs") or []), "chargehound files SOC 2 Type II")
    check(by_pub["churnkey"].get("found") is True, "churnkey Official page is on file")
    check("SOC 2 Type I" in (by_pub["churnkey"].get("certs") or []), "churnkey files SOC 2 Type I")
    check(by_pub["transcend"].get("found") is False, "transcend Vanta portal is not Official page")
    check(not by_pub["transcend"].get("trust_url"), "transcend portal is not the Official page URL")
    check(
        instrument_url(by_pub["transcend"], "dpa")
        == "https://transcend.io/legal/data-processing-addendum",
        "transcend DPA URL stays on file",
    )
    check((by_pub["transcend"].get("file") or {}).get("dpa") == 20, "transcend DPA prints")
    check((by_pub["transcend"].get("file") or {}).get("page") in (0, False, None), "transcend Official page stays open")
    check(not (by_pub["transcend"].get("certs") or []), "transcend portal marks stay unread")
    check(by_pub["signalwire"].get("found") is False, "signalwire Vanta portal is not Official page")
    check(not (by_pub["signalwire"].get("certs") or []), "signalwire portal marks stay unread")
    check(by_pub["datafold"].get("found") is False, "datafold SafeBase portal is not Official page")
    check(not (by_pub["datafold"].get("certs") or []), "datafold portal marks stay unread")
    chili_html = (ROOT / "site" / "c" / "chili-piper.html").read_text(encoding="utf-8")
    check("<h1>Chili Piper</h1>" in chili_html, "chili-piper dossier is its own file")
    check("https://www.chilipiper.com/security" in chili_html, "chili-piper dossier cites first-party security")
    check("vanta" not in chili_html.lower(), "chili-piper dossier names no portal vendor")
    check("trust.chilipiper.com" not in chili_html, "chili-piper dossier does not cite the Vanta portal")
    form_html = (ROOT / "site" / "c" / "formspree.html").read_text(encoding="utf-8")
    check("<h1>Formspree</h1>" in form_html, "formspree dossier is its own file")
    check("https://formspree.io/security/" in form_html, "formspree dossier cites first-party security")
    check("secureframe" not in form_html.lower(), "formspree dossier names no portal vendor")
    ts_html = (ROOT / "site" / "c" / "timescale.html").read_text(encoding="utf-8")
    check("<h1>Timescale</h1>" in ts_html, "timescale dossier is its own file")
    check("https://www.tigerdata.com/security" in ts_html, "timescale dossier cites Tiger Data security")
    check("https://www.tigerdata.com/legal/data-processing-addendum" in ts_html, "timescale dossier cites the DPA")
    ibm_wires = [e for e in wires.get("edges") or [] if e.get("to") == "ibm" and "streamset" in (e.get("evidence") or "").lower()]
    check(ibm_wires, "Verimatrix Streamsets wire lands on IBM")
    check(not any(e.get("to") == "streamsets" for e in (wires.get("edges") or [])), "streamsets leftover node is gone")

    # This cut: file named-by-1 leftovers on first-party domains. No same-company
    # leftover proved onto an existing register slug. Portal chrome is never
    # Official page. GDPR/CCPA-as-rights stay unread. FireText homepage badges
    # stay unread. Intech /security is a researcher VDP, not Official page.
    for slug, domain in (
        ("vonq", "vonq.com"),
        ("textkernel", "textkernel.com"),
        ("ip-info", "ipinfo.io"),
        ("polar-signals", "polarsignals.com"),
        ("status-io", "status.io"),
        ("syncwords", "syncwords.com"),
        ("warmly-ai", "warmly.ai"),
        ("zipdx", "zipdx.info"),
        ("tandem-health", "tandemhealth.ai"),
        ("firetext-communications", "firetext.co.uk"),
        ("rev", "rev.com"),
        ("keen-io", "keen.io"),
        ("headwayapp", "headwayapp.co"),
        ("intech-solution", "intechsolutions.com.au"),
        ("match-my-email", "matchmyemail.com"),
    ):
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
    for slug in ("voyager", "kaleido"):
        check(slug not in by_pub, f"{slug} stays off the register")
    check(by_pub["rev"].get("found") is True, "rev Official page is on file")
    check(by_pub["rev"].get("trust_url") == "https://www.rev.com/security", "rev Official page is first-party security")
    check("SOC 2 Type II" in (by_pub["rev"].get("certs") or []), "rev files SOC 2 Type II")
    check("SOC 3" in (by_pub["rev"].get("certs") or []), "rev files SOC 3")
    check("HIPAA" in (by_pub["rev"].get("certs") or []), "rev files HIPAA")
    check("GDPR" not in (by_pub["rev"].get("certs") or []), "rev GDPR is not a mark")
    check("CCPA" not in (by_pub["rev"].get("certs") or []), "rev CCPA is not a mark")
    check(
        instrument_url(by_pub["rev"], "dpa")
        == "https://www.rev.com/legal/data-processing-addendum",
        "rev DPA is first-party HTML",
    )
    check((by_pub["rev"].get("file") or {}).get("dpa") == 20, "rev DPA prints")
    check(by_pub["status-io"].get("found") is True, "status-io Official page is on file")
    check(by_pub["status-io"].get("trust_url") == "https://status.io/security", "status-io Official page is first-party security")
    check("SOC 2 Type II" in (by_pub["status-io"].get("certs") or []), "status-io files SOC 2 Type II")
    check("ISO 27001" in (by_pub["status-io"].get("certs") or []), "status-io files ISO 27001")
    check("ISO 27018" in (by_pub["status-io"].get("certs") or []), "status-io files ISO 27018")
    check("GDPR" not in (by_pub["status-io"].get("certs") or []), "status-io GDPR is not a mark")
    check("CCPA" not in (by_pub["status-io"].get("certs") or []), "status-io CCPA is not a mark")
    check(by_pub["headwayapp"].get("found") is True, "headwayapp Official page is on file")
    check(
        by_pub["headwayapp"].get("trust_url") == "https://headwayapp.co/security",
        "headwayapp Official page is first-party security",
    )
    check(not (by_pub["headwayapp"].get("certs") or []), "headwayapp has no unread marks")
    check(by_pub["warmly-ai"].get("found") is False, "warmly SafeBase portal is not Official page")
    check(not by_pub["warmly-ai"].get("trust_url"), "warmly portal is not the Official page URL")
    check(
        ((by_pub["warmly-ai"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://security.warmly.ai",
        "warmly trust instrument keeps the portal URL as a link",
    )
    check(by_pub["tandem-health"].get("found") is False, "tandem Vanta portal is not Official page")
    check(not by_pub["tandem-health"].get("trust_url"), "tandem portal is not the Official page URL")
    check(
        instrument_url(by_pub["tandem-health"], "subprocessors") == "",
        "tandem portal subprocessors stay unread",
    )
    check(by_pub["vonq"].get("found") is False, "vonq Official page stays open")
    check(by_pub["textkernel"].get("found") is False, "textkernel Official page stays open")
    check(by_pub["intech-solution"].get("found") is True, "intech Official page is the vulnerability disclosure policy")
    check(
        by_pub["intech-solution"].get("trust_url") == "https://www.intechsolutions.com.au/security/",
        "intech Official page URL",
    )
    check(by_pub["firetext-communications"].get("found") is True, "firetext information security statement is Official page")
    check(
        by_pub["firetext-communications"].get("trust_url") == "https://www.firetext.co.uk/information-security-statement",
        "firetext Official page URL",
    )
    check(not (by_pub["firetext-communications"].get("certs") or []), "firetext homepage badges stay unread")
    check(by_pub["match-my-email"].get("found") is False, "match-my-email Official page stays open")
    rev_html = (ROOT / "site" / "c" / "rev.html").read_text(encoding="utf-8")
    check("<h1>Rev</h1>" in rev_html, "rev dossier is its own file")
    check("https://www.rev.com/security" in rev_html, "rev dossier cites first-party security")
    check("https://www.rev.com/legal/data-processing-addendum" in rev_html, "rev dossier cites the DPA")
    check("safebase" not in rev_html.lower(), "rev dossier names no portal vendor")
    warmly_html = (ROOT / "site" / "c" / "warmly-ai.html").read_text(encoding="utf-8")
    check("<h1>Warmly</h1>" in warmly_html, "warmly dossier is its own file")
    check("Official page · not on file" in warmly_html, "warmly Official page stays open")
    check("safebase" not in warmly_html.lower(), "warmly dossier names no portal vendor")
    tandem_html = (ROOT / "site" / "c" / "tandem-health.html").read_text(encoding="utf-8")
    check("<h1>Tandem Health</h1>" in tandem_html, "tandem dossier is its own file")
    check("Official page · not on file" in tandem_html, "tandem Official page stays open")
    check("vanta" not in tandem_html.lower(), "tandem dossier names no portal vendor")

    # This cut: no same-company leftover proved onto an existing register slug.
    # File named-by-1 leftovers on first-party domains. Portal chrome is never
    # Official page. GDPR/CCPA-as-rights stay unread.
    for slug, domain in (
        ("alliantis", "alliantis.de"),
        ("cielo", "cielotalent.com"),
        ("cloudorizon", "cloudorizon.com"),
        ("converteo-sas", "converteo.com"),
        ("frequency-networks", "frequency.com"),
        ("group-onepoint-sas", "groupeonepoint.com"),
        ("hireport-nl", "hireport.io"),
        ("j-labs-spoika-z-ograniczona-odpowiedzialnoscia", "j-labs.pl"),
        ("temesis-sas", "temesis.com"),
        ("xfive", "xfive.co"),
        ("zilker-trail-consulting", "getzilker.com"),
        ("freonit", "freonit.com"),
        ("rhaegal-sasu", "rhaegal.com"),
        ("atoms-retex", "retex.com"),
        ("vroom-consultancy-worldofwork", "worldofwork.nl"),
    ):
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check("GDPR" not in (by_pub[slug].get("certs") or []), f"{slug} GDPR is not a mark")
        check("CCPA" not in (by_pub[slug].get("certs") or []), f"{slug} CCPA is not a mark")
    for slug in (
        "aircall-sas", "voyager",
        "kaleido", "cookie-bot",
        "springserve", "profitwell",
        "pigeonlab", "bt", "gcs",
    ):
        check(slug not in by_pub, f"{slug} stays off the register")
    check(not by_pub["cielo"].get("trust_url"), "cielo portal is not the Official page URL")
    check(
        ((by_pub["cielo"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.cielotalent.com",
        "cielo trust instrument keeps the portal URL as a link",
    )
    check(
        instrument_url(by_pub["cielo"], "privacy")
        == "https://www.cielotalent.com/privacy-legal/privacy-notice/",
        "cielo privacy is first-party HTML",
    )
    check(not by_pub["hireport-nl"].get("trust_url"), "hireport portal is not the Official page URL")
    check(
        ((by_pub["hireport-nl"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.hireport.io",
        "hireport trust instrument keeps the portal URL as a link",
    )
    check(
        instrument_url(by_pub["hireport-nl"], "subprocessors") == "",
        "hireport portal subprocessors stay unread",
    )
    check(
        instrument_url(by_pub["converteo-sas"], "privacy")
        == "https://converteo.com/privacy-policy",
        "converteo privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["frequency-networks"], "privacy")
        == "https://www.frequency.com/privacy",
        "frequency privacy is first-party HTML",
    )
    cielo_html = (ROOT / "site" / "c" / "cielo.html").read_text(encoding="utf-8")
    check("<h1>Cielo</h1>" in cielo_html, "cielo dossier is its own file")
    check("Official page · not on file" in cielo_html, "cielo Official page stays open")
    check("safebase" not in cielo_html.lower(), "cielo dossier names no portal vendor")
    hire_html = (ROOT / "site" / "c" / "hireport-nl.html").read_text(encoding="utf-8")
    check("<h1>HirePort</h1>" in hire_html, "hireport dossier is its own file")
    check("Official page · not on file" in hire_html, "hireport Official page stays open")
    check("vanta" not in hire_html.lower(), "hireport dossier names no portal vendor")
    retex_html = (ROOT / "site" / "c" / "atoms-retex.html").read_text(encoding="utf-8")
    check("<h1>Retex</h1>" in retex_html, "atoms-retex dossier is its own file")
    check("https://www.retex.com/privacy" in retex_html, "atoms-retex dossier cites first-party privacy")

    # This cut: no same-company leftover proved onto an existing register slug.
    # File named-by-1 leftovers on first-party domains. DocQ /security is
    # Official page; partner SOC 2 / CSA STAR and GDPR/CCPA/HIPAA-as-rights
    # stay unread. Portal chrome is never Official page.
    for slug, domain in (
        ("ndm-global", "docq.app"),
        ("media-connect", "mediaconnect.com.au"),
        ("the-udder-group-t-a-udder", "udder.rocks"),
        ("dare-to-change", "dtcsolution.org"),
        ("edgetech-consulting", "edgetech-consulting.com"),
        ("tq-solutions", "tqsolutions.com.au"),
    ):
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check("GDPR" not in (by_pub[slug].get("certs") or []), f"{slug} GDPR is not a mark")
        check("CCPA" not in (by_pub[slug].get("certs") or []), f"{slug} CCPA is not a mark")
    for slug in (
        "aircall-sas", "voyager",
        "kaleido", "cookie-bot",
        "springserve", "profitwell",
        "pigeonlab", "bt", "gcs",
    ):
        check(slug not in by_pub, f"{slug} stays off the register")
    check(by_pub["ndm-global"].get("found") is True, "ndm-global Official page is on file")
    check(
        by_pub["ndm-global"].get("trust_url") == "https://www.docq.app/security",
        "ndm-global Official page is first-party security",
    )
    check("ISO 27001" in (by_pub["ndm-global"].get("certs") or []), "ndm-global files ISO 27001")
    check("SOC 2 Type II" not in (by_pub["ndm-global"].get("certs") or []), "ndm-global partner SOC 2 stays unread")
    check("CSA STAR" not in (by_pub["ndm-global"].get("certs") or []), "ndm-global partner CSA STAR stays unread")
    check("HIPAA" not in (by_pub["ndm-global"].get("certs") or []), "ndm-global HIPAA-compliant stays unread")
    check(
        instrument_url(by_pub["ndm-global"], "privacy") == "https://www.docq.app/privacy",
        "ndm-global privacy is first-party HTML",
    )
    for slug in (
        "media-connect",
        "the-udder-group-t-a-udder",
        "dare-to-change",
        "edgetech-consulting",
        "tq-solutions",
    ):
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
    check(
        instrument_url(by_pub["the-udder-group-t-a-udder"], "privacy")
        == "https://udder.rocks/privacy-policy",
        "udder privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["dare-to-change"], "privacy")
        == "https://dtcsolution.org/privacy-statement/",
        "dare-to-change privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["tq-solutions"], "privacy")
        == "https://www.tqsolutions.com.au/privacy-policy",
        "tq-solutions privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["edgetech-consulting"], "security") == "",
        "edgetech services lander is not a security instrument",
    )
    docq_html = (ROOT / "site" / "c" / "ndm-global.html").read_text(encoding="utf-8")
    check("<h1>DocQ</h1>" in docq_html, "ndm-global dossier is its own file")
    check("https://www.docq.app/security" in docq_html, "ndm-global dossier cites first-party security")
    check("https://www.docq.app/privacy" in docq_html, "ndm-global dossier cites first-party privacy")
    check("vanta" not in docq_html.lower(), "ndm-global dossier names no portal vendor")
    check("safebase" not in docq_html.lower(), "ndm-global dossier names no portal vendor")
    udder_html = (ROOT / "site" / "c" / "the-udder-group-t-a-udder.html").read_text(encoding="utf-8")
    check("<h1>Udder</h1>" in udder_html, "udder dossier is its own file")
    check("Official page · not on file" in udder_html, "udder Official page stays open")
    check("https://udder.rocks/privacy-policy" in udder_html, "udder dossier cites first-party privacy")

    # This cut: drop regula-baltija / up-reply (no first-party Baltija print;
    # upreply.de is a JS/challenge shell). File named-by-1 leftovers whose
    # first-party HTML prints the leftover name. SafeBase chrome is never
    # Official page. GDPR/CCPA-as-rights stay unread.
    for slug, domain in (
        ("adeptid", "adept-id.com"),
        ("rare-patient-voice", "rarepatientvoice.com"),
        ("cardinal-path", "cardinalpath.com"),
    ):
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check("GDPR" not in (by_pub[slug].get("certs") or []), f"{slug} GDPR is not a mark")
        check("CCPA" not in (by_pub[slug].get("certs") or []), f"{slug} CCPA is not a mark")
    for slug in (
        "aircall-sas", "voyager",
        "kaleido", "cookie-bot",
        "springserve", "profitwell",
        "pigeonlab", "bt", "gcs",
        "regula-baltija", "up-reply",
    ):
        check(slug not in by_pub, f"{slug} stays off the register")
    check(not by_pub["adeptid"].get("trust_url"), "adeptid SafeBase portal is not the Official page URL")
    check(
        ((by_pub["adeptid"].get("instruments") or {}).get("trust") or {}).get("url")
        == "https://trust.adept-id.com",
        "adeptid trust instrument keeps the portal URL as a link",
    )
    check(
        instrument_url(by_pub["adeptid"], "privacy")
        == "https://www.adept-id.com/privacy-policy/",
        "adeptid privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["adeptid"], "subprocessors") == "",
        "adeptid portal subprocessors stay unread",
    )
    check(
        instrument_url(by_pub["rare-patient-voice"], "privacy")
        == "https://rarepatientvoice.com/read-our-privacy-policy/",
        "rare-patient-voice privacy is first-party HTML",
    )
    check(
        instrument_url(by_pub["cardinal-path"], "privacy")
        == "https://www.cardinalpath.com/policies/privacy-policy",
        "cardinal-path privacy is first-party HTML",
    )
    adept_html = (ROOT / "site" / "c" / "adeptid.html").read_text(encoding="utf-8")
    check("<h1>AdeptID</h1>" in adept_html, "adeptid dossier is its own file")
    check("Official page · not on file" in adept_html, "adeptid Official page stays open")
    check("https://www.adept-id.com/privacy-policy/" in adept_html, "adeptid dossier cites first-party privacy")
    check("vanta" not in adept_html.lower(), "adeptid dossier names no portal vendor")
    check("safebase" not in adept_html.lower(), "adeptid dossier names no portal vendor")
    rpv_html = (ROOT / "site" / "c" / "rare-patient-voice.html").read_text(encoding="utf-8")
    check("<h1>Rare Patient Voice</h1>" in rpv_html, "rare-patient-voice dossier is its own file")
    check("Official page · not on file" in rpv_html, "rare-patient-voice Official page stays open")
    check("https://rarepatientvoice.com/read-our-privacy-policy/" in rpv_html, "rpv dossier cites first-party privacy")
    cp_html = (ROOT / "site" / "c" / "cardinal-path.html").read_text(encoding="utf-8")
    check("<h1>Cardinal Path</h1>" in cp_html, "cardinal-path dossier is its own file")
    check("Official page · not on file" in cp_html, "cardinal-path Official page stays open")
    check("https://www.cardinalpath.com/policies/privacy-policy" in cp_html, "cardinal-path dossier cites first-party privacy")

    # This cut: alias SpringServe→Magnite. Brightcove names SpringServe, Inc.
    # springserve.com 301s to Magnite's first-party homepage, which prints
    # SpringServe. magnite.com/sellers/ prints Magnite SpringServe. magnite
    # is on the register. Do not invent a second SpringServe dossier. Fern
    # stays the expand-hour silent file. No other leftover proved onto an
    # existing slug. Remaining named-by-1 leftovers lack a resolvable
    # official domain that prints the leftover name (or sit on the
    # permanent skip list). Portal chrome is never Official page.
    # GDPR/CCPA-as-rights stay unread.
    check("springserve" not in by_pub, "springserve is not a second Magnite dossier")
    check("magnite" in by_pub, "magnite stays the filed SpringServe row")
    for slug in (
        "aircall-sas", "voyager",
        "kaleido", "cookie-bot",
        "springserve", "profitwell",
        "pigeonlab", "bt", "gcs",
        "regula-baltija", "up-reply",
        "24slides-aps",
        "df-tech-fz", "dentsu-manchester",
    ):
        check(slug not in by_pub, f"{slug} stays off the register")
    # Expand on main filed the SMT leftover onto first-party smttech.com.br.
    # Official page stays open. This cut does not invent a file for it.
    check("smt-consultoria-e-solucoes-em-technologia-ltda" in by_pub, "smt is on the register")
    check(
        by_pub["smt-consultoria-e-solucoes-em-technologia-ltda"]["domain"] == "smttech.com.br",
        "smt official domain is smttech.com.br",
    )
    check(
        by_pub["smt-consultoria-e-solucoes-em-technologia-ltda"].get("found") is False,
        "smt Official page stays open",
    )
    mag_wires = [
        e for e in wires.get("edges") or []
        if e.get("to") == "magnite" and "springserve" in (e.get("evidence") or "").lower()
    ]
    check(mag_wires, "Brightcove SpringServe wire lands on Magnite")
    check(not any(e.get("to") == "springserve" for e in (wires.get("edges") or [])), "springserve leftover node is gone")
    bright_html = (ROOT / "site" / "c" / "brightcove.html").read_text(encoding="utf-8")
    check("../graph.html#p=springserve" not in bright_html, "brightcove SpringServe is no longer a leftover map node")
    check("./magnite.html\">SpringServe, Inc" in bright_html, "brightcove SpringServe lands on the Magnite dossier")
    check("safebase" not in bright_html.lower(), "brightcove dossier names no portal vendor")
    check("vanta" not in bright_html.lower(), "brightcove dossier names no portal vendor")

    # This cut: alias Dapresy Deutschland→Forsta and Cloudways→DigitalOcean.
    # File Lemlist on first-party lemlist.com. dapresy.com 302s to Forsta.
    # legal.forsta.com prints Dapresy. digitalocean.com/products/cloudways
    # prints Cloudways. lemlist.com titles lemlist and prints a first-party
    # DPA / privacy policy. Bastion trust.lemlist.com is never Official page.
    # /security 404s. GDPR/CCPA-as-rights stay unread. Fern stays silent.
    # springserve stays aliased onto magnite.
    check("dapresy-deutschland" not in by_pub, "dapresy-deutschland is not a second Forsta dossier")
    check("forsta-as" in by_pub, "forsta-as stays the filed Dapresy row")
    check("cloudways" not in by_pub, "cloudways is not a second DigitalOcean dossier")
    check("digitalocean" in by_pub, "digitalocean stays the filed Cloudways row")
    check("lemlist" in by_pub, "lemlist is on the register")
    check(by_pub["lemlist"]["domain"] == "lemlist.com", "lemlist official domain is lemlist.com")
    check(by_pub["lemlist"].get("found") is False, "lemlist Bastion portal is not Official page")
    check(not by_pub["lemlist"].get("trust_url"), "lemlist portal is not the Official page URL")
    check(
        instrument_url(by_pub["lemlist"], "dpa") == "https://www.lemlist.com/legal/dpa",
        "lemlist DPA is first-party HTML",
    )
    check((by_pub["lemlist"].get("file") or {}).get("dpa") == 20, "lemlist DPA prints")
    check(
        instrument_url(by_pub["lemlist"], "privacy")
        == "https://www.lemlist.com/legal/privacy-policy",
        "lemlist privacy is first-party HTML",
    )
    check(not (by_pub["lemlist"].get("processors") or []), "lemlist named list stays open")
    check((by_pub["lemlist"].get("file") or {}).get("subprocessors") in (0, False, None), "lemlist processors stay open")
    check("GDPR" not in (by_pub["lemlist"].get("certs") or []), "lemlist GDPR is not a mark")
    check("CCPA" not in (by_pub["lemlist"].get("certs") or []), "lemlist CCPA is not a mark")
    check(by_pub["fern"].get("found") is False, "fern Official page stays open")
    check(by_pub["fern"]["domain"] == "buildwithfern.com", "fern stays the silent buildwithfern.com file")
    check("springserve" not in by_pub, "springserve stays aliased onto magnite")
    dap_wires = [
        e for e in wires.get("edges") or []
        if e.get("to") == "forsta-as" and "dapresy" in (e.get("evidence") or "").lower()
    ]
    check(dap_wires, "Forsta Dapresy Deutschland wire lands on Forsta")
    check(
        not any(e.get("to") == "dapresy-deutschland" for e in (wires.get("edges") or [])),
        "dapresy-deutschland leftover node is gone",
    )
    cw_wires = [
        e for e in wires.get("edges") or []
        if e.get("to") == "digitalocean" and "cloudways" in (e.get("evidence") or "").lower()
    ]
    check(cw_wires, "CookieYes Cloudways wire lands on DigitalOcean")
    check(not any(e.get("to") == "cloudways" for e in (wires.get("edges") or [])), "cloudways leftover node is gone")
    forsta_html = (ROOT / "site" / "c" / "forsta-as.html").read_text(encoding="utf-8")
    check("<h1>Forsta</h1>" in forsta_html, "forsta dossier is its own file")
    check("../graph.html#p=dapresy-deutschland" not in forsta_html, "forsta Dapresy is no longer a leftover map node")
    check("./forsta-as.html\">Dapresy Deutschland GmbH" in forsta_html, "forsta Dapresy lands on the Forsta dossier")
    cy_html_cut = (ROOT / "site" / "c" / "cookieyes.html").read_text(encoding="utf-8")
    check("../graph.html#p=cloudways" not in cy_html_cut, "cookieyes Cloudways is no longer a leftover map node")
    check("./digitalocean.html\">Cloudways Ltd" in cy_html_cut, "cookieyes Cloudways lands on the DigitalOcean dossier")
    check("./lemlist.html\">Lemlist" in cy_html_cut, "cookieyes Lemlist lands on the Lemlist dossier")
    check("../graph.html#p=lemlist" not in cy_html_cut, "cookieyes Lemlist is no longer a leftover map node")
    lem_html = (ROOT / "site" / "c" / "lemlist.html").read_text(encoding="utf-8")
    check("<h1>Lemlist</h1>" in lem_html, "lemlist dossier is its own file")
    check("Official page · not on file" in lem_html, "lemlist Official page stays open")
    check("https://www.lemlist.com/legal/dpa" in lem_html, "lemlist dossier cites the DPA")
    check("https://www.lemlist.com/legal/privacy-policy" in lem_html, "lemlist dossier cites first-party privacy")
    check("trust.lemlist.com" not in lem_html, "lemlist dossier does not file the Bastion portal")
    check("vanta" not in lem_html.lower(), "lemlist dossier names no portal vendor")
    check("safebase" not in lem_html.lower(), "lemlist dossier names no portal vendor")
    check("bastion" not in lem_html.lower(), "lemlist dossier names no portal vendor")

    # This cut: alias same-company wire ids onto an existing or newly filed
    # slug. File the vetted domain-only rows. No trust URL, mark, DPA,
    # named list, or year on these new files. Completeness stays 0.
    # Rejected domains stay rejected. Skip-list names stay off the register.
    filed = {
        "aircall": "aircall.io",
        "airbyte": "airbyte.com",
        "kong": "konghq.com",
        "visier": "visier.com",
        "altinity": "altinity.com",
        "level-access": "levelaccess.com",
        "fathom-analytics": "usefathom.com",
        "maxio": "maxio.com",
        "joveo": "joveo.com",
        "allego": "allego.com",
        "usercentrics": "usercentrics.com",
        "paddle": "paddle.com",
        "24slides": "24slides.com",
        "altexchange": "altexchange.com",
    }
    for slug, domain in filed.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    for slug in (
        "aircall-sas", "apigee-x-google", "google-apps", "abnormal-security",
        "bt", "heap", "profitwell", "cookie-bot", "24slides-aps",
        "workramp", "mozilor-technologies-pvt",
        "kaleido", "voyager",
    ):
        check(slug not in by_pub, f"{slug} is not a second dossier")
    gap_nodes = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed:
        node = gap_nodes.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed[slug], f"{slug} graph domain is the filed domain")
    for src, dest in (
        ("aircall-sas", "aircall"),
        ("apigee-x-google", "google"),
        ("google-apps", "google"),
        ("abnormal-security", "abnormal-ai"),
        ("bt", "bt-business-and-public-sector"),
        ("heap", "contentsquare"),
        ("profitwell", "paddle"),
        ("cookie-bot", "usercentrics"),
        ("24slides-aps", "24slides"),
    ):
        check(src not in gap_nodes, f"{src} leftover node is gone")
        check((gap_nodes.get(dest) or {}).get("in_register") is True, f"{dest} stays on the register")
        check(not any(e.get("to") == src for e in (wires.get("edges") or [])), f"{src} wire is remapped")
    addepar_html = (ROOT / "site" / "c" / "addepar.html").read_text(encoding="utf-8")
    check("./abnormal-ai.html\">Abnormal Security" in addepar_html, "addepar Abnormal Security lands on Abnormal AI")
    check("./airbyte.html\">Airbyte, Inc" in addepar_html, "addepar Airbyte lands on the Airbyte dossier")
    check("./allego.html\">Allego, Inc" in addepar_html, "addepar Allego lands on the Allego dossier")
    check("./altexchange.html\">AltExchange, Inc" in addepar_html, "addepar AltExchange lands on the AltExchange dossier")
    check("./google.html\">Apigee X (Google)" in addepar_html, "addepar Apigee X lands on Google")
    check("./google.html\">Google Apps" in addepar_html, "addepar Google Apps lands on Google")
    check("./contentsquare.html\">Heap" in addepar_html, "addepar Heap lands on Contentsquare")
    check("./kong.html\">Kong, Inc" in addepar_html, "addepar Kong lands on the Kong dossier")
    check("../graph.html#p=airbyte" not in addepar_html, "addepar Airbyte is no longer a leftover map node")
    check("../graph.html#p=heap" not in addepar_html, "addepar Heap is no longer a leftover map node")
    plivo_html = (ROOT / "site" / "c" / "plivo.html").read_text(encoding="utf-8")
    check("./usercentrics.html\">Cookie Bot" in plivo_html, "plivo Cookie Bot lands on Usercentrics")
    check("./altinity.html\">Altinity Inc" in plivo_html, "plivo Altinity lands on the Altinity dossier")
    check("../graph.html#p=cookie-bot" not in plivo_html, "plivo Cookie Bot is no longer a leftover map node")
    form_html_cut = (ROOT / "site" / "c" / "formspree.html").read_text(encoding="utf-8")
    check("./paddle.html\">Profitwell" in form_html_cut, "formspree Profitwell lands on Paddle")
    check("../graph.html#p=profitwell" not in form_html_cut, "formspree Profitwell is no longer a leftover map node")
    cs_html = (ROOT / "site" / "c" / "contentsquare.html").read_text(encoding="utf-8")
    check("./level-access.html\">Level Access, Inc" in cs_html, "contentsquare Level Access lands on the Level Access dossier")
    sr_html = (ROOT / "site" / "c" / "smartrecruiters.html").read_text(encoding="utf-8")
    check("./visier.html" in sr_html, "smartrecruiters Visier lands on the Visier dossier")
    check("./joveo.html" in sr_html, "smartrecruiters Joveo lands on the Joveo dossier")
    alpha_html = (ROOT / "site" / "c" / "alphasights.html").read_text(encoding="utf-8")
    check("./24slides.html\">24Slides ApS" in alpha_html, "alphasights 24Slides ApS lands on the 24Slides dossier")
    check("../graph.html#p=24slides-aps" not in alpha_html, "alphasights 24Slides is no longer a leftover map node")
    check("./aircall.html\">Aircall SAS" in accurx_html, "accurx Aircall SAS lands on the Aircall dossier")
    check("../graph.html#p=aircall-sas" not in accurx_html, "accurx Aircall SAS is no longer a leftover map node")
    check("../graph.html#p=bt\"" not in accurx_html, "accurx BT Ltd is no longer a leftover map node")
    check("./bt-business-and-public-sector.html" in accurx_html, "accurx BT Ltd lands on the BT dossier")

    # This cut: alias same-company wire ids onto an existing or newly filed
    # slug. File the vetted domain-only rows. No trust URL, mark, DPA,
    # named list, or year on these new files. Completeness stays 0.
    # Skip-list names stay off the register.
    filed_cut2 = {
        "reply": "reply.com",
        "dentsu": "dentsu.com",
        "regula": "regulaforensics.com",
        "booth": "hirebooth.com",
        "sg360": "sg360.com",
        "asora": "asora.com",
        "nahan": "nahan.com",
        "darwill": "darwill.com",
        "admail-west": "admailwest.com",
        "anro": "anro.com",
        "printcomm": "printcomm.com",
        "citipost": "citipost.com",
        "dot-corp": "thedotcorp.com",
    }
    for slug, domain in filed_cut2.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    for slug in (
        "curtis-1000", "mirador", "mirador-worldwide", "up-reply",
        "dentsu-manchester", "regula-baltija", "booth-partners-pte",
        "the-segerdahl-group-dba-sg360", "asora-technologies",
        "nahan-printings", "the-dot",
        "workramp", "voyager",
        "kaleido",
    ):
        check(slug not in by_pub, f"{slug} is not a second dossier")
    gap_nodes_cut2 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut2:
        node = gap_nodes_cut2.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut2[slug], f"{slug} graph domain is the filed domain")
    for src, dest in (
        ("curtis-1000", "taylor"),
        ("mirador", "icapital"),
        ("mirador-worldwide", "icapital"),
        ("up-reply", "reply"),
        ("dentsu-manchester", "dentsu"),
        ("regula-baltija", "regula"),
        ("booth-partners-pte", "booth"),
        ("the-segerdahl-group-dba-sg360", "sg360"),
        ("asora-technologies", "asora"),
        ("nahan-printings", "nahan"),
        ("the-dot", "dot-corp"),
    ):
        check(src not in gap_nodes_cut2, f"{src} leftover node is gone")
        check((gap_nodes_cut2.get(dest) or {}).get("in_register") is True, f"{dest} stays on the register")
        check(not any(e.get("to") == src for e in (wires.get("edges") or [])), f"{src} wire is remapped")
    lob_html = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check("./taylor.html\">Curtis 1000 Inc" in lob_html, "lob Curtis 1000 lands on Taylor")
    check("./darwill.html\">Darwill, Inc" in lob_html, "lob Darwill lands on the Darwill dossier")
    check("./admail-west.html\">Admail West, Inc" in lob_html, "lob Admail West lands on the Admail West dossier")
    check("./anro.html\">ANRO Inc" in lob_html, "lob ANRO lands on the ANRO dossier")
    check("./printcomm.html\">PrintComm Inc" in lob_html, "lob PrintComm lands on the PrintComm dossier")
    check("./citipost.html\">Citipost Ltd" in lob_html, "lob Citipost lands on the Citipost dossier")
    check("./nahan.html\">Nahan Printings, Inc" in lob_html, "lob Nahan lands on the Nahan dossier")
    check("./sg360.html\">The Segerdahl Group dba SG360" in lob_html, "lob SG360 lands on the sg360 dossier")
    check("./dot-corp.html\">The Dot Corp Inc" in lob_html, "lob The Dot lands on the Dot dossier")
    check("../graph.html#p=curtis-1000" not in lob_html, "lob Curtis 1000 is no longer a leftover map node")
    check("../graph.html#p=the-dot" not in lob_html, "lob The Dot is no longer a leftover map node")
    check("../graph.html#p=the-segerdahl-group-dba-sg360" not in lob_html, "lob SG360 is no longer a leftover map node")
    cs_html_cut2 = (ROOT / "site" / "c" / "contentsquare.html").read_text(encoding="utf-8")
    check("./reply.html\">Up Reply GmbH" in cs_html_cut2, "contentsquare Up Reply lands on the Reply dossier")
    check("./dentsu.html\">Dentsu Manchester Limited" in cs_html_cut2, "contentsquare Dentsu Manchester lands on dentsu")
    check("../graph.html#p=up-reply" not in cs_html_cut2, "contentsquare Up Reply is no longer a leftover map node")
    check("../graph.html#p=dentsu-manchester" not in cs_html_cut2, "contentsquare Dentsu Manchester is no longer a leftover map node")
    dz_html = (ROOT / "site" / "c" / "data-zoo.html").read_text(encoding="utf-8")
    check("./regula.html\">Regula Baltija LLC" in dz_html, "data-zoo Regula Baltija lands on the Regula dossier")
    check("../graph.html#p=regula-baltija" not in dz_html, "data-zoo Regula Baltija is no longer a leftover map node")
    check('./voyager-internet.html">Voyager' in dz_html, "data-zoo Voyager lands on the Voyager Internet dossier")
    check('../graph.html#p=voyager"' not in dz_html, "data-zoo Voyager is no longer a leftover map node")
    forsta_html_cut2 = (ROOT / "site" / "c" / "forsta-as.html").read_text(encoding="utf-8")
    check("./booth.html\">Booth &amp; Partners PTE. Ltd" in forsta_html_cut2, "forsta Booth lands on the Booth dossier")
    check("../graph.html#p=booth-partners-pte" not in forsta_html_cut2, "forsta Booth is no longer a leftover map node")
    addepar_html_cut2 = (ROOT / "site" / "c" / "addepar.html").read_text(encoding="utf-8")
    check("./asora.html\">Asora Technologies, Ltd" in addepar_html_cut2, "addepar Asora lands on the Asora dossier")
    check("./icapital.html\">Mirador, LLC" in addepar_html_cut2, "addepar Mirador lands on ICapital")
    check("./icapital.html\">Mirador, Worldwide Ltd" in addepar_html_cut2, "addepar Mirador Worldwide lands on ICapital")
    check("../graph.html#p=asora-technologies" not in addepar_html_cut2, "addepar Asora is no longer a leftover map node")
    check("../graph.html#p=mirador\"" not in addepar_html_cut2, "addepar Mirador is no longer a leftover map node")
    check("../graph.html#p=mirador-worldwide" not in addepar_html_cut2, "addepar Mirador Worldwide is no longer a leftover map node")

    # This cut: Mozilor Technologies is CookieYes. File Lake County Press and
    # Pel Hughes on the vetted domain only. No trust URL, mark, DPA,
    # named list, or year on these new files. Completeness stays 0.
    filed_cut3 = {
        "lake-county-press": "lakecountypress.com",
        "pel-hughes-printing": "pelhughes.com",
    }
    for slug, domain in filed_cut3.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    for slug in ("mozilor-technologies-pvt", "workramp", "voyager"):
        check(slug not in by_pub, f"{slug} is not a second dossier")
    gap_nodes_cut3 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut3:
        node = gap_nodes_cut3.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut3[slug], f"{slug} graph domain is the filed domain")
    check("mozilor-technologies-pvt" not in gap_nodes_cut3, "mozilor leftover node is gone")
    check((gap_nodes_cut3.get("cookieyes") or {}).get("in_register") is True, "cookieyes stays on the register")
    check(
        not any(e.get("to") == "mozilor-technologies-pvt" for e in (wires.get("edges") or [])),
        "mozilor wire is remapped",
    )
    lob_html_cut3 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check("./lake-county-press.html\">Lake County Press, Inc" in lob_html_cut3, "lob Lake County Press lands on its dossier")
    check("./pel-hughes-printing.html\">Pel Hughes Printing LLC" in lob_html_cut3, "lob Pel Hughes lands on its dossier")
    check("../graph.html#p=lake-county-press" not in lob_html_cut3, "lob Lake County Press is no longer a leftover map node")
    check("../graph.html#p=pel-hughes-printing" not in lob_html_cut3, "lob Pel Hughes is no longer a leftover map node")
    cy_html_cut3 = (ROOT / "site" / "c" / "cookieyes.html").read_text(encoding="utf-8")
    check("./cookieyes.html\">Mozilor Technologies Pvt Ltd" in cy_html_cut3, "cookieyes Mozilor lands on the CookieYes dossier")
    check("../graph.html#p=mozilor-technologies-pvt" not in cy_html_cut3, "cookieyes Mozilor is no longer a leftover map node")

    # This cut: file Blue Ocean Contact Centers on the vetted domain only.
    # Named by Sophos. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0. No alias.
    filed_cut4 = {
        "blue-ocean-contact-centres": "blueocean.ca",
    }
    for slug, domain in filed_cut4.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    gap_nodes_cut4 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut4:
        node = gap_nodes_cut4.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut4[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    sophos_html_cut4 = (ROOT / "site" / "c" / "sophos.html").read_text(encoding="utf-8")
    check(
        "./blue-ocean-contact-centres.html\">Blue Ocean Contact Centres Inc" in sophos_html_cut4,
        "sophos Blue Ocean lands on its dossier",
    )
    check(
        "../graph.html#p=blue-ocean-contact-centres" not in sophos_html_cut4,
        "sophos Blue Ocean is no longer a leftover map node",
    )

    # This cut: file four Lob-named printers on the vetted domain only.
    # No trust URL, mark, DPA, named list, or year. Completeness stays 0.
    # No alias.
    filed_cut5 = {
        "hatteras-press": "hatteras.us",
        "wolverine-solutions-group": "wolverinemail.com",
        "quantum-color-graphics": "quantumgroup.com",
        "liberty-lithographers": "libertycreativesolutions.com",
    }
    for slug, domain in filed_cut5.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    gap_nodes_cut5 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut5:
        node = gap_nodes_cut5.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut5[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    lob_html_cut5 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    lob_landings_cut5 = {
        "hatteras-press": "Hatteras Press, Inc",
        "wolverine-solutions-group": "Wolverine Solutions Group",
        "quantum-color-graphics": "Quantum Color Graphics, LLC",
        "liberty-lithographers": "Liberty Lithographers, Inc",
    }
    for slug, evidence in lob_landings_cut5.items():
        check(
            f"./{slug}.html\">{evidence}" in lob_html_cut5,
            f"lob {evidence} lands on its dossier",
        )
        check(
            f"../graph.html#p={slug}" not in lob_html_cut5,
            f"lob {evidence} is no longer a leftover map node",
        )

    # This cut: Kaleido is Canva. File DS Graphics Universal Wilde on the
    # vetted domain only. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0. No second Kaleido dossier.
    filed_cut6 = {
        "ds-graphics-dba-ds-graphics-universal-wilde": "dsgraphics.com",
    }
    for slug, domain in filed_cut6.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    gap_nodes_cut6 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut6:
        node = gap_nodes_cut6.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut6[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("kaleido" not in gap_nodes_cut6, "kaleido leftover node is gone")
    check((gap_nodes_cut6.get("canva") or {}).get("in_register") is True, "canva stays on the register")
    check(
        not any(e.get("to") == "kaleido" for e in (wires.get("edges") or [])),
        "kaleido wire is remapped",
    )
    lob_html_cut6 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check(
        "./ds-graphics-dba-ds-graphics-universal-wilde.html\">DS Graphics Inc. dba DS Graphics Universal Wilde" in lob_html_cut6,
        "lob DS Graphics lands on its dossier",
    )
    check(
        "../graph.html#p=ds-graphics-dba-ds-graphics-universal-wilde" not in lob_html_cut6,
        "lob DS Graphics is no longer a leftover map node",
    )
    uc_html_cut6 = (ROOT / "site" / "c" / "uploadcare.html").read_text(encoding="utf-8")
    check("./canva.html\">Kaleido" in uc_html_cut6, "uploadcare Kaleido lands on the Canva dossier")
    check("../graph.html#p=kaleido" not in uc_html_cut6, "uploadcare Kaleido is no longer a leftover map node")

    # This cut: file Luma (luma.com) and Hydrolix (hydrolix.io) on the vetted
    # domain only. Luma the events platform is not Luma AI (luma.ai). No
    # alias either way. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0.
    filed_cut7 = {
        "luma": "luma.com",
        "hydrolix": "hydrolix.io",
    }
    for slug, domain in filed_cut7.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["luma-ai"]["domain"] == "luma.ai", "luma-ai stays on luma.ai")
    check(by_pub["luma-ai"]["name"] == "Luma AI", "luma-ai name stays Luma AI")
    check(by_pub["luma"]["name"] == "Luma", "luma name is Luma")
    check(by_pub["hydrolix"]["name"] == "Hydrolix", "hydrolix name is Hydrolix")
    check(match_processor("Luma", by_enr)[0] == "luma", "Luma the events platform is not Luma AI")
    check(match_processor("Luma AI", by_enr)[0] == "luma-ai", "Luma AI stays luma-ai")
    check(match_processor("Hydrolix Inc", by_enr)[0] == "hydrolix", "Hydrolix Inc is hydrolix")
    gap_nodes_cut7 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut7:
        node = gap_nodes_cut7.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut7[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check((gap_nodes_cut7.get("luma-ai") or {}).get("domain") == "luma.ai", "luma-ai graph domain stays luma.ai")
    check(
        not any(e.get("to") == "luma-ai" and e.get("from") == "shortcut-software" for e in (wires.get("edges") or [])),
        "shortcut Luma wire does not land on luma-ai",
    )
    check(
        any(e.get("to") == "luma" and e.get("from") == "shortcut-software" for e in (wires.get("edges") or [])),
        "shortcut Luma wire stays on luma",
    )
    sc_html_cut7 = (ROOT / "site" / "c" / "shortcut-software.html").read_text(encoding="utf-8")
    check("./luma.html\">Luma" in sc_html_cut7, "shortcut Luma lands on the Luma dossier")
    check("./luma-ai.html\">Luma" not in sc_html_cut7, "shortcut Luma does not land on Luma AI")
    check("../graph.html#p=luma" not in sc_html_cut7, "shortcut Luma is no longer a leftover map node")
    qi_html_cut7 = (ROOT / "site" / "c" / "queue-it.html").read_text(encoding="utf-8")
    check("./hydrolix.html\">Hydrolix Inc" in qi_html_cut7, "queue-it Hydrolix lands on its dossier")
    check("../graph.html#p=hydrolix" not in qi_html_cut7, "queue-it Hydrolix is no longer a leftover map node")

    # This cut: SmartRecruiters names three AMS entities. They are one
    # company. File AMS on the vetted domain only and alias the two
    # variant nodes onto it. No trust URL, mark, DPA, named list, or
    # year. Completeness stays 0. Korn Ferry stays off the register.
    filed_cut8 = {
        "alexander-mann-solutions": "weareams.com",
    }
    for slug, domain in filed_cut8.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["alexander-mann-solutions"]["name"] == "AMS (Alexander Mann Solutions)", "AMS name is the filed name")
    check("korn-ferry" not in by_pub, "Korn Ferry stays off the register")
    check(
        match_processor("AMS (Alexander Mann Solutions)", by_enr)[0] == "alexander-mann-solutions",
        "filed AMS name matches the AMS row",
    )
    gap_nodes_cut8 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut8:
        node = gap_nodes_cut8.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut8[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("ams-alexander-mann-solutions" not in gap_nodes_cut8, "AMS Corporation leftover node is gone")
    check(
        "alexander-mann-bpo-solutions-pte-singapore" not in gap_nodes_cut8,
        "AMS Singapore leftover node is gone",
    )
    check(
        not any(e.get("to") == "ams-alexander-mann-solutions" for e in (wires.get("edges") or [])),
        "AMS Corporation wire is remapped",
    )
    check(
        not any(
            e.get("to") == "alexander-mann-bpo-solutions-pte-singapore"
            for e in (wires.get("edges") or [])
        ),
        "AMS Singapore wire is remapped",
    )
    sr_html_cut8 = (ROOT / "site" / "c" / "smartrecruiters.html").read_text(encoding="utf-8")
    sr_landings_cut8 = {
        "Alexander Mann Solutions Limited": "Alexander Mann Solutions Limited",
        "AMS Corporation": "AMS - Alexander Mann Solutions Corporation",
        "AMS Singapore": "ALEXANDER MANN BPO SOLUTIONS PTE. LTD. (SINGAPORE)",
    }
    for label, evidence in sr_landings_cut8.items():
        check(
            f"./alexander-mann-solutions.html\">{evidence}" in sr_html_cut8,
            f"smartrecruiters {label} lands on the AMS dossier",
        )
    check(
        "../graph.html#p=alexander-mann-solutions" not in sr_html_cut8,
        "smartrecruiters Alexander Mann Solutions is no longer a leftover map node",
    )
    check(
        "../graph.html#p=ams-alexander-mann-solutions" not in sr_html_cut8,
        "smartrecruiters AMS Corporation is no longer a leftover map node",
    )
    check(
        "../graph.html#p=alexander-mann-bpo-solutions-pte-singapore" not in sr_html_cut8,
        "smartrecruiters AMS Singapore is no longer a leftover map node",
    )

    # This cut: Jasper names Paragon, the integration platform. That is a
    # different company from Paragon Software Group. Lob names LSC
    # Communications US, LLC dba Digital Lizard. File both on the vetted
    # domain only and alias the Lob node onto digital-lizard. No trust
    # URL, mark, DPA, named list, or year. Completeness stays 0.
    filed_cut9 = {
        "paragon": "useparagon.com",
        "digital-lizard": "digitallizardprint.com",
    }
    for slug, domain in filed_cut9.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["paragon"]["name"] == "Paragon", "Paragon name is Paragon")
    check(by_pub["digital-lizard"]["name"] == "Digital Lizard", "Digital Lizard name is Digital Lizard")
    check(
        by_pub["paragon-software-group"]["domain"] == "paragon-software.com",
        "paragon-software-group stays on paragon-software.com",
    )
    check(
        by_pub["paragon-software-group"]["name"] == "Paragon Software Group",
        "paragon-software-group name stays Paragon Software Group",
    )
    check(
        match_processor("Paragon", by_enr)[0] == "paragon",
        "Paragon the integration platform is not Paragon Software Group",
    )
    check(
        match_processor("Paragon Software Group", by_enr)[0] == "paragon-software-group",
        "Paragon Software Group stays paragon-software-group",
    )
    check(
        match_processor("Digital Lizard", by_enr)[0] == "digital-lizard",
        "Digital Lizard matches the filed row",
    )
    gap_nodes_cut9 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut9:
        node = gap_nodes_cut9.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut9[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check(
        (gap_nodes_cut9.get("paragon-software-group") or {}).get("domain") == "paragon-software.com",
        "paragon-software-group graph domain stays paragon-software.com",
    )
    check(
        "lsc-communications-us-dba-digital-lizard" not in gap_nodes_cut9,
        "Digital Lizard leftover node is gone",
    )
    check(
        not any(
            e.get("to") == "lsc-communications-us-dba-digital-lizard"
            for e in (wires.get("edges") or [])
        ),
        "Digital Lizard wire is remapped",
    )
    check(
        any(e.get("to") == "paragon" and e.get("from") == "jasper-ai" for e in (wires.get("edges") or [])),
        "jasper Paragon wire stays on paragon",
    )
    check(
        not any(
            e.get("to") == "paragon-software-group" and e.get("from") == "jasper-ai"
            for e in (wires.get("edges") or [])
        ),
        "jasper Paragon wire does not land on paragon-software-group",
    )
    check(
        any(e.get("to") == "digital-lizard" and e.get("from") == "lob-com" for e in (wires.get("edges") or [])),
        "lob Digital Lizard wire lands on digital-lizard",
    )
    jasper_html_cut9 = (ROOT / "site" / "c" / "jasper-ai.html").read_text(encoding="utf-8")
    check("./paragon.html\">Paragon" in jasper_html_cut9, "jasper Paragon lands on the Paragon dossier")
    check(
        "./paragon-software-group.html\">Paragon" not in jasper_html_cut9,
        "jasper Paragon does not land on Paragon Software Group",
    )
    check("../graph.html#p=paragon" not in jasper_html_cut9, "jasper Paragon is no longer a leftover map node")
    lob_html_cut9 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check(
        "./digital-lizard.html\">LSC Communications US, LLC dba Digital Lizard" in lob_html_cut9,
        "lob Digital Lizard lands on its dossier",
    )
    check(
        "../graph.html#p=lsc-communications-us-dba-digital-lizard" not in lob_html_cut9,
        "lob Digital Lizard is no longer a leftover map node",
    )
    check(
        "../graph.html#p=digital-lizard" not in lob_html_cut9,
        "lob Digital Lizard is no longer a leftover map node",
    )

    # This cut: Addepar names Input Zero Technologies Pvt Ltd. Forsta names
    # Focus Forward LLC dba Panel Direct Online. File both on the vetted
    # domain only and alias the raw graph nodes onto those slugs. No trust
    # URL, mark, DPA, named list, or year. Completeness stays 0.
    # inputzero.io is an unrelated blog and stays off the register.
    filed_cut10 = {
        "input-zero-technologies": "inputzero.com",
        "focus-forward": "focusfwd.com",
    }
    for slug, domain in filed_cut10.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["input-zero-technologies"]["name"] == "Input Zero Technologies", "Input Zero name is Input Zero Technologies")
    check(by_pub["focus-forward"]["name"] == "Focus Forward", "Focus Forward name is Focus Forward")
    check(
        by_enr["input-zero-technologies"].get("official_url") == "https://inputzero.com/",
        "Input Zero homepage is the apex that returned 200",
    )
    check(
        by_pub["input-zero-technologies"].get("official_url") == "https://inputzero.com/",
        "Input Zero public homepage is inputzero.com",
    )
    check(
        by_enr["focus-forward"].get("official_url") == "https://www.focusfwd.com/",
        "Focus Forward homepage is the www host that returned 200",
    )
    check(
        by_pub["focus-forward"].get("official_url") == "https://www.focusfwd.com/",
        "Focus Forward public homepage is www.focusfwd.com",
    )
    check(
        not any((c.get("domain") or "") == "inputzero.io" for c in by_enr.values()),
        "inputzero.io stays off the register",
    )
    check(
        match_processor("Input Zero Technologies", by_enr)[0] == "input-zero-technologies",
        "Input Zero Technologies matches the filed row",
    )
    check(
        match_processor("Focus Forward", by_enr)[0] == "focus-forward",
        "Focus Forward matches the filed row",
    )
    gap_nodes_cut10 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut10:
        node = gap_nodes_cut10.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut10[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check(
        "input-zero-technologies-pvt" not in gap_nodes_cut10,
        "Input Zero leftover node is gone",
    )
    check(
        "focus-forward-dba-panel-direct-online" not in gap_nodes_cut10,
        "Focus Forward leftover node is gone",
    )
    check(
        not any(e.get("to") == "input-zero-technologies-pvt" for e in (wires.get("edges") or [])),
        "Input Zero wire is remapped",
    )
    check(
        not any(
            e.get("to") == "focus-forward-dba-panel-direct-online"
            for e in (wires.get("edges") or [])
        ),
        "Focus Forward wire is remapped",
    )
    check(
        any(
            e.get("to") == "input-zero-technologies" and e.get("from") == "addepar"
            for e in (wires.get("edges") or [])
        ),
        "addepar Input Zero wire lands on input-zero-technologies",
    )
    check(
        any(
            e.get("to") == "focus-forward" and e.get("from") == "forsta-as"
            for e in (wires.get("edges") or [])
        ),
        "forsta Focus Forward wire lands on focus-forward",
    )
    addepar_html_cut10 = (ROOT / "site" / "c" / "addepar.html").read_text(encoding="utf-8")
    check(
        "./input-zero-technologies.html\">Input Zero Technologies Pvt Ltd" in addepar_html_cut10,
        "addepar Input Zero lands on its dossier",
    )
    check(
        "../graph.html#p=input-zero-technologies-pvt" not in addepar_html_cut10,
        "addepar Input Zero is no longer a leftover map node",
    )
    check(
        "../graph.html#p=input-zero-technologies" not in addepar_html_cut10,
        "addepar Input Zero is no longer a leftover map node",
    )
    forsta_html_cut10 = (ROOT / "site" / "c" / "forsta-as.html").read_text(encoding="utf-8")
    check(
        "./focus-forward.html\">Focus Forward LLC dba Panel Direct Online" in forsta_html_cut10,
        "forsta Focus Forward lands on its dossier",
    )
    check(
        "../graph.html#p=focus-forward-dba-panel-direct-online" not in forsta_html_cut10,
        "forsta Focus Forward is no longer a leftover map node",
    )
    check(
        "../graph.html#p=focus-forward" not in forsta_html_cut10,
        "forsta Focus Forward is no longer a leftover map node",
    )

    # This cut: Help Scout names Freeplay. Addepar names Workramp, which
    # is now Confirm. File both on the vetted domain only and alias
    # workramp onto confirm. No trust URL, mark, DPA, named list, or
    # year. Completeness stays 0. confirm is not a garbage slug.
    filed_cut11 = {
        "freeplay": "freeplay.ai",
        "confirm": "confirm.com",
    }
    for slug, domain in filed_cut11.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["freeplay"]["name"] == "Freeplay", "Freeplay name is Freeplay")
    check(by_pub["confirm"]["name"] == "Confirm", "Confirm name is Confirm")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "confirm") == 1, "confirm slug is unique")
    check(
        by_enr["freeplay"].get("official_url") == "https://docs.freeplay.ai/",
        "Freeplay homepage is the docs host",
    )
    check(
        by_pub["freeplay"].get("official_url") == "https://docs.freeplay.ai/",
        "Freeplay public homepage is docs.freeplay.ai",
    )
    check(
        by_enr["confirm"].get("official_url") == "https://www.confirm.com/",
        "Confirm homepage is the www host that returned 200",
    )
    check(
        by_pub["confirm"].get("official_url") == "https://www.confirm.com/",
        "Confirm public homepage is www.confirm.com",
    )
    check(match_processor("Freeplay", by_enr)[0] == "freeplay", "Freeplay matches the filed row")
    check(match_processor("Confirm", by_enr)[0] == "confirm", "Confirm matches the filed row")
    check("workramp" not in by_pub, "workramp is not a second Confirm dossier")
    gap_nodes_cut11 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut11:
        node = gap_nodes_cut11.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut11[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("workramp" not in gap_nodes_cut11, "workramp leftover node is gone")
    check(
        not any(e.get("to") == "workramp" for e in (wires.get("edges") or [])),
        "workramp wire is remapped",
    )
    check(
        any(e.get("to") == "freeplay" and e.get("from") == "help-scout" for e in (wires.get("edges") or [])),
        "help-scout Freeplay wire stays on freeplay",
    )
    check(
        any(e.get("to") == "confirm" and e.get("from") == "addepar" for e in (wires.get("edges") or [])),
        "addepar Workramp wire lands on confirm",
    )
    hs_html_cut11 = (ROOT / "site" / "c" / "help-scout.html").read_text(encoding="utf-8")
    check("./freeplay.html\">Freeplay" in hs_html_cut11, "help-scout Freeplay lands on its dossier")
    check("../graph.html#p=freeplay" not in hs_html_cut11, "help-scout Freeplay is no longer a leftover map node")
    addepar_html_cut11 = (ROOT / "site" / "c" / "addepar.html").read_text(encoding="utf-8")
    check("./confirm.html\">Workramp" in addepar_html_cut11, "addepar Workramp lands on the Confirm dossier")
    check("../graph.html#p=workramp" not in addepar_html_cut11, "addepar Workramp is no longer a leftover map node")
    check("../graph.html#p=confirm" not in addepar_html_cut11, "addepar Workramp is no longer a leftover map node")

    # This cut: WatchGuard names Ártica PFMS SLU. That entity is Pandora FMS.
    # File pandora-fms on pandorafms.com only and alias rtica-pfms-slu onto
    # it. No trust URL, mark, DPA, named list, or year. Completeness stays 0.
    filed_cut12 = {
        "pandora-fms": "pandorafms.com",
    }
    for slug, domain in filed_cut12.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["pandora-fms"]["name"] == "Pandora FMS", "Pandora FMS name is Pandora FMS")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "pandora-fms") == 1, "pandora-fms slug is unique")
    check(
        by_enr["pandora-fms"].get("official_url") == "https://pandorafms.com/en/",
        "Pandora FMS homepage is the English host",
    )
    check(
        by_pub["pandora-fms"].get("official_url") == "https://pandorafms.com/en/",
        "Pandora FMS public homepage is pandorafms.com/en/",
    )
    check(match_processor("Pandora FMS", by_enr)[0] == "pandora-fms", "Pandora FMS matches the filed row")
    check("rtica-pfms-slu" not in by_pub, "rtica-pfms-slu is not a second Pandora FMS dossier")
    gap_nodes_cut12 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut12:
        node = gap_nodes_cut12.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut12[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("rtica-pfms-slu" not in gap_nodes_cut12, "rtica-pfms-slu leftover node is gone")
    check(
        not any(e.get("to") == "rtica-pfms-slu" for e in (wires.get("edges") or [])),
        "rtica-pfms-slu wire is remapped",
    )
    check(
        any(e.get("to") == "pandora-fms" and e.get("from") == "watchguard" for e in (wires.get("edges") or [])),
        "watchguard Ártica wire lands on pandora-fms",
    )
    wg_html_cut12 = (ROOT / "site" / "c" / "watchguard.html").read_text(encoding="utf-8")
    check("./pandora-fms.html\">Ártica PFMS SLU" in wg_html_cut12, "watchguard Ártica lands on the Pandora FMS dossier")
    check("../graph.html#p=rtica-pfms-slu" not in wg_html_cut12, "watchguard Ártica is no longer a leftover map node")
    check("../graph.html#p=pandora-fms" not in wg_html_cut12, "watchguard Ártica is no longer a leftover map node")

    # This cut: Meltwater names Zealep Business Solutions and Fineyear
    # Human Resources Service Ltd. The graph slugs are the register slugs.
    # File both on the vetted domain only. No alias. No trust URL, mark,
    # DPA, named list, or year. Completeness stays 0.
    filed_cut13 = {
        "zealep-business-solutions": "zbiz.solutions",
        "fineyear-human-resources-service": "fineyear.com",
    }
    for slug, domain in filed_cut13.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(
        by_pub["zealep-business-solutions"]["name"] == "ZBiz Solutions (Zealep Business Solutions)",
        "Zealep name is ZBiz Solutions (Zealep Business Solutions)",
    )
    check(
        by_pub["fineyear-human-resources-service"]["name"] == "Fineyear Human Resources Service",
        "Fineyear name is Fineyear Human Resources Service",
    )
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "zealep-business-solutions") == 1,
        "zealep-business-solutions slug is unique",
    )
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "fineyear-human-resources-service") == 1,
        "fineyear-human-resources-service slug is unique",
    )
    check(
        by_enr["zealep-business-solutions"].get("official_url") == "https://zbiz.solutions/",
        "Zealep homepage is zbiz.solutions",
    )
    check(
        by_pub["zealep-business-solutions"].get("official_url") == "https://zbiz.solutions/",
        "Zealep public homepage is zbiz.solutions",
    )
    check(
        by_enr["fineyear-human-resources-service"].get("official_url") == "https://fineyear.com/",
        "Fineyear homepage is fineyear.com",
    )
    check(
        by_pub["fineyear-human-resources-service"].get("official_url") == "https://fineyear.com/",
        "Fineyear public homepage is fineyear.com",
    )
    check(
        match_processor("ZBiz Solutions (Zealep Business Solutions)", by_enr)[0] == "zealep-business-solutions",
        "ZBiz Solutions matches the filed row",
    )
    check(
        match_processor("Zealep Business Solutions", by_enr)[0] == "zealep-business-solutions",
        "Zealep Business Solutions matches the filed row",
    )
    check(
        match_processor("Fineyear Human Resources Service", by_enr)[0] == "fineyear-human-resources-service",
        "Fineyear matches the filed row",
    )
    check(
        match_processor("Fineyear Human Resources Service Ltd", by_enr)[0] == "fineyear-human-resources-service",
        "Fineyear Ltd matches the filed row",
    )
    gap_nodes_cut13 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut13:
        node = gap_nodes_cut13.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut13[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(
            e.get("to") == "zealep-business-solutions" and e.get("from") == "meltwater"
            for e in (wires.get("edges") or [])
        ),
        "meltwater Zealep wire stays on zealep-business-solutions",
    )
    check(
        any(
            e.get("to") == "fineyear-human-resources-service" and e.get("from") == "meltwater"
            for e in (wires.get("edges") or [])
        ),
        "meltwater Fineyear wire stays on fineyear-human-resources-service",
    )
    mw_html_cut13 = (ROOT / "site" / "c" / "meltwater.html").read_text(encoding="utf-8")
    check(
        "./zealep-business-solutions.html\">Zealep Business Solutions" in mw_html_cut13,
        "meltwater Zealep lands on its dossier",
    )
    check(
        "../graph.html#p=zealep-business-solutions" not in mw_html_cut13,
        "meltwater Zealep is no longer a leftover map node",
    )
    check(
        "./fineyear-human-resources-service.html\">Fineyear Human Resources Service Ltd" in mw_html_cut13,
        "meltwater Fineyear lands on its dossier",
    )
    check(
        "../graph.html#p=fineyear-human-resources-service" not in mw_html_cut13,
        "meltwater Fineyear is no longer a leftover map node",
    )

    # This cut: Data Zoo names Voyager and links voyager.nz/terms/privacy.
    # AudioCodes names GCS - Computer Generated Solutions, Romania S.R.L.
    # File both on the vetted domain only and alias the graph ids onto them.
    # No trust URL, mark, DPA, named list, or year. Completeness stays 0.
    filed_cut14 = {
        "voyager-internet": "voyager.nz",
        "computer-generated-solutions": "cgsinc.com",
    }
    for slug, domain in filed_cut14.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["voyager-internet"]["name"] == "Voyager Internet", "Voyager Internet name is Voyager Internet")
    check(
        by_pub["computer-generated-solutions"]["name"] == "CGS (Computer Generated Solutions)",
        "CGS name is CGS (Computer Generated Solutions)",
    )
    check(sum(1 for c in by_enr.values() if c.get("slug") == "voyager-internet") == 1, "voyager-internet slug is unique")
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "computer-generated-solutions") == 1,
        "computer-generated-solutions slug is unique",
    )
    check(
        by_enr["voyager-internet"].get("official_url") == "https://voyager.nz/",
        "Voyager Internet homepage is voyager.nz",
    )
    check(
        by_pub["voyager-internet"].get("official_url") == "https://voyager.nz/",
        "Voyager Internet public homepage is voyager.nz",
    )
    check(
        by_enr["computer-generated-solutions"].get("official_url") == "https://cgsinc.com/",
        "CGS homepage is cgsinc.com",
    )
    check(
        by_pub["computer-generated-solutions"].get("official_url") == "https://cgsinc.com/",
        "CGS public homepage is cgsinc.com",
    )
    check(match_processor("Voyager Internet", by_enr)[0] == "voyager-internet", "Voyager Internet matches the filed row")
    check(
        match_processor("CGS (Computer Generated Solutions)", by_enr)[0] == "computer-generated-solutions",
        "CGS matches the filed row",
    )
    check("voyager" not in by_pub, "voyager is not a second Voyager dossier")
    check("gcs" not in by_pub, "gcs is not a second CGS dossier")
    gap_nodes_cut14 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut14:
        node = gap_nodes_cut14.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut14[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("voyager" not in gap_nodes_cut14, "voyager leftover node is gone")
    check("gcs" not in gap_nodes_cut14, "gcs leftover node is gone")
    check(
        not any(e.get("to") == "voyager" for e in (wires.get("edges") or [])),
        "voyager wire is remapped",
    )
    check(
        not any(e.get("to") == "gcs" for e in (wires.get("edges") or [])),
        "gcs wire is remapped",
    )
    check(
        any(e.get("to") == "voyager-internet" and e.get("from") == "data-zoo" for e in (wires.get("edges") or [])),
        "data-zoo Voyager wire lands on voyager-internet",
    )
    check(
        any(
            e.get("to") == "computer-generated-solutions" and e.get("from") == "audiocodes"
            for e in (wires.get("edges") or [])
        ),
        "audiocodes GCS wire lands on computer-generated-solutions",
    )
    check((wires.get("aliases") or {}).get("voyager") == "voyager-internet", "voyager alias is on the graph")
    check((wires.get("aliases") or {}).get("gcs") == "computer-generated-solutions", "gcs alias is on the graph")
    dz_html_cut14 = (ROOT / "site" / "c" / "data-zoo.html").read_text(encoding="utf-8")
    check('./voyager-internet.html">Voyager' in dz_html_cut14, "data-zoo Voyager lands on the Voyager Internet dossier")
    check('../graph.html#p=voyager"' not in dz_html_cut14, "data-zoo Voyager is no longer a leftover map node")
    ac_html_cut14 = (ROOT / "site" / "c" / "audiocodes.html").read_text(encoding="utf-8")
    check(
        './computer-generated-solutions.html">GCS' in ac_html_cut14,
        "audiocodes GCS lands on the CGS dossier",
    )
    check('../graph.html#p=gcs"' not in ac_html_cut14, "audiocodes GCS is no longer a leftover map node")

    # This cut: Addepar names Lightspeed for provision of trading
    # functionality. That is Lightspeed Financial Services Group, LLC
    # (lightspeed.com), not Lightspeed Commerce or Lightspeed Systems.
    # File the vetted domain only and alias graph id lightspeed onto it.
    # No trust URL, mark, DPA, named list, or year. Completeness stays 0.
    filed_cut15 = {
        "lightspeed-financial": "lightspeed.com",
    }
    for slug, domain in filed_cut15.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(
        by_pub["lightspeed-financial"]["name"] == "Lightspeed Financial Services Group",
        "Lightspeed Financial name is Lightspeed Financial Services Group",
    )
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "lightspeed-financial") == 1,
        "lightspeed-financial slug is unique",
    )
    check(
        by_enr["lightspeed-financial"].get("official_url") == "https://lightspeed.com/",
        "Lightspeed Financial homepage is lightspeed.com",
    )
    check(
        by_pub["lightspeed-financial"].get("official_url") == "https://lightspeed.com/",
        "Lightspeed Financial public homepage is lightspeed.com",
    )
    check(
        match_processor("Lightspeed Financial Services Group", by_enr)[0] == "lightspeed-financial",
        "Lightspeed Financial Services Group matches the filed row",
    )
    check("lightspeed" not in by_pub, "lightspeed is not a second Lightspeed dossier")
    check(by_pub["lightspeed-commerce"]["domain"] == "lightspeedhq.com", "Lightspeed Commerce domain stays lightspeedhq.com")
    check(
        by_pub["lightspeed-systems"]["domain"] == "lightspeedsystems.com",
        "Lightspeed Systems domain stays lightspeedsystems.com",
    )
    gap_nodes_cut15 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut15:
        node = gap_nodes_cut15.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut15[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("lightspeed" not in gap_nodes_cut15, "lightspeed leftover node is gone")
    check(
        not any(e.get("to") == "lightspeed" for e in (wires.get("edges") or [])),
        "lightspeed wire is remapped",
    )
    check(
        any(
            e.get("to") == "lightspeed-financial" and e.get("from") == "addepar"
            for e in (wires.get("edges") or [])
        ),
        "addepar Lightspeed wire lands on lightspeed-financial",
    )
    check(
        (wires.get("aliases") or {}).get("lightspeed") == "lightspeed-financial",
        "lightspeed alias is on the graph",
    )
    check(
        (wires.get("aliases") or {}).get("shopkeep") == "lightspeed-commerce",
        "shopkeep alias stays on lightspeed-commerce",
    )
    addepar_html = (ROOT / "site" / "c" / "addepar.html").read_text(encoding="utf-8")
    check(
        './lightspeed-financial.html">Lightspeed' in addepar_html,
        "addepar Lightspeed lands on the Lightspeed Financial dossier",
    )
    check(
        '../graph.html#p=lightspeed"' not in addepar_html,
        "addepar Lightspeed is no longer a leftover map node",
    )

    # This cut: Brightcove's services sub-processor list names PigeonLab.
    # PigeonLab Pte Ltd makes Pigeonhole Live (pigeonholelive.com).
    # File the vetted domain only and alias graph id pigeonlab onto it.
    # No trust URL, mark, DPA, named list, or year. Completeness stays 0.
    filed_cut16 = {
        "pigeonhole-live": "pigeonholelive.com",
    }
    for slug, domain in filed_cut16.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(
        by_pub["pigeonhole-live"]["name"] == "Pigeonhole Live (PigeonLab)",
        "Pigeonhole Live name is Pigeonhole Live (PigeonLab)",
    )
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "pigeonhole-live") == 1,
        "pigeonhole-live slug is unique",
    )
    check(
        by_enr["pigeonhole-live"].get("official_url") == "https://pigeonholelive.com/",
        "Pigeonhole Live homepage is pigeonholelive.com",
    )
    check(
        by_pub["pigeonhole-live"].get("official_url") == "https://pigeonholelive.com/",
        "Pigeonhole Live public homepage is pigeonholelive.com",
    )
    check(
        match_processor("Pigeonhole Live (PigeonLab)", by_enr)[0] == "pigeonhole-live",
        "Pigeonhole Live (PigeonLab) matches the filed row",
    )
    check("pigeonlab" not in by_pub, "pigeonlab is not a second PigeonLab dossier")
    gap_nodes_cut16 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut16:
        node = gap_nodes_cut16.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut16[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
    check("pigeonlab" not in gap_nodes_cut16, "pigeonlab leftover node is gone")
    check(
        not any(e.get("to") == "pigeonlab" for e in (wires.get("edges") or [])),
        "pigeonlab wire is remapped",
    )
    check(
        any(
            e.get("to") == "pigeonhole-live" and e.get("from") == "brightcove"
            for e in (wires.get("edges") or [])
        ),
        "brightcove PigeonLab wire lands on pigeonhole-live",
    )
    check(
        (wires.get("aliases") or {}).get("pigeonlab") == "pigeonhole-live",
        "pigeonlab alias is on the graph",
    )
    brightcove_html_cut16 = (ROOT / "site" / "c" / "brightcove.html").read_text(encoding="utf-8")
    check(
        './pigeonhole-live.html">PigeonLab' in brightcove_html_cut16,
        "brightcove PigeonLab lands on the Pigeonhole Live dossier",
    )
    check(
        '../graph.html#p=pigeonlab"' not in brightcove_html_cut16,
        "brightcove PigeonLab is no longer a leftover map node",
    )

    # This cut: Forsta names SyncScript, LLC. That company rebranded to
    # Sync Research Group (syncresearchgroup.com). SmartRecruiters names
    # Talent Tech Solutions Pty Ltd, which is TalentTech (talenttech.co).
    # Graph ids are the register slugs. File both on the vetted domain
    # only. No alias. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0.
    filed_cut17 = {
        "syncscript": "syncresearchgroup.com",
        "talent-tech-solutions": "talenttech.co",
    }
    for slug, domain in filed_cut17.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(
        by_pub["syncscript"]["name"] == "Sync Research Group (SyncScript)",
        "SyncScript name is Sync Research Group (SyncScript)",
    )
    check(
        by_pub["talent-tech-solutions"]["name"] == "TalentTech (Talent Tech Solutions)",
        "TalentTech name is TalentTech (Talent Tech Solutions)",
    )
    check(sum(1 for c in by_enr.values() if c.get("slug") == "syncscript") == 1, "syncscript slug is unique")
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "talent-tech-solutions") == 1,
        "talent-tech-solutions slug is unique",
    )
    check(
        by_enr["syncscript"].get("official_url") == "https://syncresearchgroup.com/",
        "Sync Research Group homepage is syncresearchgroup.com",
    )
    check(
        by_pub["syncscript"].get("official_url") == "https://syncresearchgroup.com/",
        "Sync Research Group public homepage is syncresearchgroup.com",
    )
    check(
        by_enr["talent-tech-solutions"].get("official_url") == "https://www.talenttech.co/",
        "TalentTech homepage is talenttech.co",
    )
    check(
        by_pub["talent-tech-solutions"].get("official_url") == "https://www.talenttech.co/",
        "TalentTech public homepage is talenttech.co",
    )
    check(
        match_processor("Sync Research Group (SyncScript)", by_enr)[0] == "syncscript",
        "Sync Research Group matches the filed row",
    )
    check(
        match_processor("SyncScript, LLC", by_enr)[0] == "syncscript",
        "SyncScript, LLC matches the filed row",
    )
    check(
        match_processor("TalentTech (Talent Tech Solutions)", by_enr)[0] == "talent-tech-solutions",
        "TalentTech matches the filed row",
    )
    check(
        match_processor("Talent Tech Solutions Pty Ltd", by_enr)[0] == "talent-tech-solutions",
        "Talent Tech Solutions Pty Ltd matches the filed row",
    )
    gap_nodes_cut17 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut17:
        node = gap_nodes_cut17.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut17[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "syncscript" and e.get("from") == "forsta-as" for e in (wires.get("edges") or [])),
        "forsta SyncScript wire stays on syncscript",
    )
    check(
        any(
            e.get("to") == "talent-tech-solutions" and e.get("from") == "smartrecruiters"
            for e in (wires.get("edges") or [])
        ),
        "smartrecruiters Talent Tech wire stays on talent-tech-solutions",
    )
    forsta_html_cut17 = (ROOT / "site" / "c" / "forsta-as.html").read_text(encoding="utf-8")
    check(
        './syncscript.html">SyncScript, LLC' in forsta_html_cut17,
        "forsta SyncScript lands on its dossier",
    )
    check(
        "../graph.html#p=syncscript" not in forsta_html_cut17,
        "forsta SyncScript is no longer a leftover map node",
    )
    sr_html_cut17 = (ROOT / "site" / "c" / "smartrecruiters.html").read_text(encoding="utf-8")
    check(
        './talent-tech-solutions.html">Talent Tech Solutions Pty Ltd' in sr_html_cut17,
        "smartrecruiters Talent Tech lands on its dossier",
    )
    check(
        "../graph.html#p=talent-tech-solutions" not in sr_html_cut17,
        "smartrecruiters Talent Tech is no longer a leftover map node",
    )

    # This cut: Lob names KP LLC, a US print/delivery partner. That is
    # KP Corporation (kpcorp.com; footer KP LLC). Graph id kp is the
    # register slug. File the vetted domain only. No alias. No trust
    # URL, mark, DPA, named list, or year. Completeness stays 0.
    # Do not touch KPIT Technologies or KPN.
    filed_cut18 = {
        "kp": "kpcorp.com",
    }
    for slug, domain in filed_cut18.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(
        by_pub["kp"]["name"] == "KP Corporation (KP LLC)",
        "KP name is KP Corporation (KP LLC)",
    )
    check(sum(1 for c in by_enr.values() if c.get("slug") == "kp") == 1, "kp slug is unique")
    check(
        by_enr["kp"].get("official_url") == "https://www.kpcorp.com/",
        "KP Corporation homepage is kpcorp.com",
    )
    check(
        by_pub["kp"].get("official_url") == "https://www.kpcorp.com/",
        "KP Corporation public homepage is kpcorp.com",
    )
    check(
        match_processor("KP Corporation (KP LLC)", by_enr)[0] == "kp",
        "KP Corporation (KP LLC) matches the filed row",
    )
    check(match_processor("KP LLC", by_enr)[0] == "kp", "KP LLC matches the filed row")
    check(by_pub["kpit-technologies"]["domain"] == "kpit.com", "KPIT Technologies domain stays kpit.com")
    check(by_pub["kpit-technologies"]["name"] == "KPIT Technologies", "KPIT Technologies name stays")
    check(by_pub["kpn"]["domain"] == "kpn.com", "KPN domain stays kpn.com")
    check(by_pub["kpn"]["name"] == "KPN", "KPN name stays")
    gap_nodes_cut18 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut18:
        node = gap_nodes_cut18.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut18[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "kp" and e.get("from") == "lob-com" for e in (wires.get("edges") or [])),
        "lob KP LLC wire stays on kp",
    )
    check((gap_nodes_cut18.get("kpit-technologies") or {}).get("domain") == "kpit.com", "kpit graph domain stays")
    check((gap_nodes_cut18.get("kpn") or {}).get("domain") == "kpn.com", "kpn graph domain stays")
    lob_html_cut18 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check('./kp.html">KP LLC' in lob_html_cut18, "lob KP LLC lands on its dossier")
    check("../graph.html#p=kp" not in lob_html_cut18, "lob KP LLC is no longer a leftover map node")
    kp_html = (ROOT / "site" / "c" / "kp.html").read_text(encoding="utf-8")
    check("<h1>KP Corporation (KP LLC)</h1>" in kp_html, "kp dossier is its own file")
    check("Official page · not on file" in kp_html, "kp Official page stays open")
    check("https://www.kpcorp.com/" in kp_html, "kp dossier cites the homepage")
    check("kpit.com" not in kp_html, "kp dossier is not KPIT")
    check("kpn.com" not in kp_html, "kp dossier is not KPN")

    # This cut: Lob names Immediate Mailing Services, Inc and ProCo Print Ltd.
    # IMS is Immediate Mailing Services (imsdirect.com). ProCo Print Ltd
    # trades as Precision Proco (precisionproco.co.uk). Graph ids stay the
    # register slugs. File the vetted domains only. No alias. No trust
    # URL, mark, DPA, named list, or year. Completeness stays 0.
    # Do not touch Procore or Precision Manuals.
    filed_cut19 = {
        "immediate-mailing-services": "imsdirect.com",
        "proco-print": "precisionproco.co.uk",
    }
    for slug, domain in filed_cut19.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(
        by_pub["immediate-mailing-services"]["name"] == "Immediate Mailing Services (IMS, Inc.)",
        "IMS name is Immediate Mailing Services (IMS, Inc.)",
    )
    check(
        by_pub["proco-print"]["name"] == "ProCo Print (Precision Proco)",
        "ProCo name is ProCo Print (Precision Proco)",
    )
    check(
        sum(1 for c in by_enr.values() if c.get("slug") == "immediate-mailing-services") == 1,
        "immediate-mailing-services slug is unique",
    )
    check(sum(1 for c in by_enr.values() if c.get("slug") == "proco-print") == 1, "proco-print slug is unique")
    check(
        by_enr["immediate-mailing-services"].get("official_url") == "https://imsdirect.com/",
        "IMS homepage is imsdirect.com",
    )
    check(
        by_pub["immediate-mailing-services"].get("official_url") == "https://imsdirect.com/",
        "IMS public homepage is imsdirect.com",
    )
    check(
        by_enr["proco-print"].get("official_url") == "https://precisionproco.co.uk/",
        "ProCo homepage is precisionproco.co.uk",
    )
    check(
        by_pub["proco-print"].get("official_url") == "https://precisionproco.co.uk/",
        "ProCo public homepage is precisionproco.co.uk",
    )
    check(
        match_processor("Immediate Mailing Services (IMS, Inc.)", by_enr)[0] == "immediate-mailing-services",
        "Immediate Mailing Services (IMS, Inc.) matches the filed row",
    )
    check(
        match_processor("Immediate Mailing Services, Inc", by_enr)[0] == "immediate-mailing-services",
        "Immediate Mailing Services, Inc matches the filed row",
    )
    check(
        match_processor("ProCo Print (Precision Proco)", by_enr)[0] == "proco-print",
        "ProCo Print (Precision Proco) matches the filed row",
    )
    check(match_processor("ProCo Print Ltd", by_enr)[0] == "proco-print", "ProCo Print Ltd matches the filed row")
    check(by_pub["procore"]["domain"] == "procore.com", "Procore domain stays procore.com")
    check(by_pub["procore"]["name"] == "Procore", "Procore name stays")
    check(
        by_pub["precision-manuals-development-group"]["domain"] == "precisionmanuals.com",
        "Precision Manuals domain stays precisionmanuals.com",
    )
    check(
        by_pub["precision-manuals-development-group"]["name"] == "Precision Manuals Development Group",
        "Precision Manuals name stays",
    )
    gap_nodes_cut19 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut19:
        node = gap_nodes_cut19.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut19[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(
            e.get("to") == "immediate-mailing-services" and e.get("from") == "lob-com"
            for e in (wires.get("edges") or [])
        ),
        "lob Immediate Mailing Services wire stays on immediate-mailing-services",
    )
    check(
        any(e.get("to") == "proco-print" and e.get("from") == "lob-com" for e in (wires.get("edges") or [])),
        "lob ProCo Print wire stays on proco-print",
    )
    check((gap_nodes_cut19.get("procore") or {}).get("domain") == "procore.com", "procore graph domain stays")
    check(
        (gap_nodes_cut19.get("precision-manuals-development-group") or {}).get("domain") == "precisionmanuals.com",
        "precision manuals graph domain stays",
    )
    lob_html_cut19 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check(
        './immediate-mailing-services.html">Immediate Mailing Services, Inc' in lob_html_cut19,
        "lob Immediate Mailing Services lands on its dossier",
    )
    check(
        "../graph.html#p=immediate-mailing-services" not in lob_html_cut19,
        "lob Immediate Mailing Services is no longer a leftover map node",
    )
    check('./proco-print.html">ProCo Print Ltd' in lob_html_cut19, "lob ProCo Print lands on its dossier")
    check("../graph.html#p=proco-print" not in lob_html_cut19, "lob ProCo Print is no longer a leftover map node")
    ims_html = (ROOT / "site" / "c" / "immediate-mailing-services.html").read_text(encoding="utf-8")
    check("<h1>Immediate Mailing Services (IMS, Inc.)</h1>" in ims_html, "ims dossier is its own file")
    check("Official page · not on file" in ims_html, "ims Official page stays open")
    check("https://imsdirect.com/" in ims_html, "ims dossier cites the homepage")
    check("procore.com" not in ims_html, "ims dossier is not Procore")
    proco_html = (ROOT / "site" / "c" / "proco-print.html").read_text(encoding="utf-8")
    check("<h1>ProCo Print (Precision Proco)</h1>" in proco_html, "proco dossier is its own file")
    check("Official page · not on file" in proco_html, "proco Official page stays open")
    check("https://precisionproco.co.uk/" in proco_html, "proco dossier cites the homepage")
    check("procore.com" not in proco_html, "proco dossier is not Procore")
    check("precisionmanuals.com" not in proco_html, "proco dossier is not Precision Manuals")

    # This cut: Sophos names Rule 56 (United States) on its Advisory
    # Services table. The official site is rule56.io. Graph id rule-56
    # stays the register slug. File the vetted domain only. No alias.
    # No trust URL, mark, DPA, named list, or year. Completeness stays 0.
    filed_cut20 = {
        "rule-56": "rule56.io",
    }
    for slug, domain in filed_cut20.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["rule-56"]["name"] == "Rule 56", "Rule 56 name is Rule 56")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "rule-56") == 1, "rule-56 slug is unique")
    check(
        by_enr["rule-56"].get("official_url") == "https://www.rule56.io/",
        "Rule 56 homepage is rule56.io",
    )
    check(
        by_pub["rule-56"].get("official_url") == "https://www.rule56.io/",
        "Rule 56 public homepage is rule56.io",
    )
    check(match_processor("Rule 56", by_enr)[0] == "rule-56", "Rule 56 matches the filed row")
    gap_nodes_cut20 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut20:
        node = gap_nodes_cut20.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut20[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "rule-56" and e.get("from") == "sophos" for e in (wires.get("edges") or [])),
        "sophos Rule 56 wire stays on rule-56",
    )
    sophos_html_cut20 = (ROOT / "site" / "c" / "sophos.html").read_text(encoding="utf-8")
    check('./rule-56.html">Rule 56' in sophos_html_cut20, "sophos Rule 56 lands on its dossier")
    check(
        "../graph.html#p=rule-56" not in sophos_html_cut20,
        "sophos Rule 56 is no longer a leftover map node",
    )
    rule56_html = (ROOT / "site" / "c" / "rule-56.html").read_text(encoding="utf-8")
    check("<h1>Rule 56</h1>" in rule56_html, "rule-56 dossier is its own file")
    check("Official page · not on file" in rule56_html, "rule-56 Official page stays open")
    check("https://www.rule56.io/" in rule56_html, "rule-56 dossier cites the homepage")

    # This cut: SmartRecruiters names Dispatch on its Optional Sub-processors
    # table (Oakville, Ontario). The company is Dispatch Integration
    # (dispatchintegration.com). Graph id dispatch stays the register slug.
    # File the vetted domain only. No alias. No trust URL, mark, DPA,
    # named list, or year. Completeness stays 0.
    filed_cut21 = {
        "dispatch": "dispatchintegration.com",
    }
    for slug, domain in filed_cut21.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["dispatch"]["name"] == "Dispatch Integration", "Dispatch Integration name is Dispatch Integration")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "dispatch") == 1, "dispatch slug is unique")
    check(
        by_enr["dispatch"].get("official_url") == "https://dispatchintegration.com/",
        "Dispatch Integration homepage is dispatchintegration.com",
    )
    check(
        by_pub["dispatch"].get("official_url") == "https://dispatchintegration.com/",
        "Dispatch Integration public homepage is dispatchintegration.com",
    )
    check(
        match_processor("Dispatch Integration", by_enr)[0] == "dispatch",
        "Dispatch Integration matches the filed row",
    )
    gap_nodes_cut21 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut21:
        node = gap_nodes_cut21.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut21[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(node.get("name") == "Dispatch Integration", f"{slug} graph name is Dispatch Integration")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "dispatch" and e.get("from") == "smartrecruiters" for e in (wires.get("edges") or [])),
        "smartrecruiters Dispatch wire stays on dispatch",
    )
    sr_html_cut21 = (ROOT / "site" / "c" / "smartrecruiters.html").read_text(encoding="utf-8")
    check('./dispatch.html">Dispatch' in sr_html_cut21, "smartrecruiters Dispatch lands on its dossier")
    check(
        "../graph.html#p=dispatch" not in sr_html_cut21,
        "smartrecruiters Dispatch is no longer a leftover map node",
    )
    dispatch_html = (ROOT / "site" / "c" / "dispatch.html").read_text(encoding="utf-8")
    check("<h1>Dispatch Integration</h1>" in dispatch_html, "dispatch dossier is its own file")
    check("Official page on file." in dispatch_html, "dispatch Official page is on file")
    check(
        "https://dispatchintegration.com/trust-center" in dispatch_html,
        "dispatch dossier cites the trust center",
    )
    check("https://dispatchintegration.com/" in dispatch_html, "dispatch dossier cites the homepage")

    # This cut: Lob names Encompass Elements on its sub-processor list
    # (Print / Delivery Partner, United States). The company is the Lansdale
    # marketing-fulfillment firm (encompasselements.com). Graph id
    # encompass-elements stays the register slug. File the vetted domain
    # only. No alias. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0.
    filed_cut22 = {
        "encompass-elements": "encompasselements.com",
    }
    for slug, domain in filed_cut22.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["encompass-elements"]["name"] == "Encompass Elements", "Encompass Elements name is Encompass Elements")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "encompass-elements") == 1, "encompass-elements slug is unique")
    check(
        by_enr["encompass-elements"].get("official_url") == "https://encompasselements.com/",
        "Encompass Elements homepage is encompasselements.com",
    )
    check(
        by_pub["encompass-elements"].get("official_url") == "https://encompasselements.com/",
        "Encompass Elements public homepage is encompasselements.com",
    )
    check(
        match_processor("Encompass Elements", by_enr)[0] == "encompass-elements",
        "Encompass Elements matches the filed row",
    )
    gap_nodes_cut22 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut22:
        node = gap_nodes_cut22.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut22[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(node.get("name") == "Encompass Elements", f"{slug} graph name is Encompass Elements")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "encompass-elements" and e.get("from") == "lob-com" for e in (wires.get("edges") or [])),
        "lob Encompass Elements wire stays on encompass-elements",
    )
    lob_html_cut22 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check('./encompass-elements.html">Encompass Elements' in lob_html_cut22, "lob Encompass Elements lands on its dossier")
    check(
        "../graph.html#p=encompass-elements" not in lob_html_cut22,
        "lob Encompass Elements is no longer a leftover map node",
    )
    encompass_html = (ROOT / "site" / "c" / "encompass-elements.html").read_text(encoding="utf-8")
    check("<h1>Encompass Elements</h1>" in encompass_html, "encompass-elements dossier is its own file")
    check("Official page · not on file" in encompass_html, "encompass-elements Official page stays open")
    check("https://encompasselements.com/" in encompass_html, "encompass-elements dossier cites the homepage")

    # This cut: CookieYes names G Joseph & Associates on its sub-processor
    # list (accounts and tax, Cochin). The company is G. Joseph & Associates,
    # chartered accountants at gja.co.in, the same Kadavanthra address.
    # Graph id g-joseph-associates stays the register slug. File the vetted
    # domain only. No alias. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0.
    filed_cut23 = {
        "g-joseph-associates": "gja.co.in",
    }
    for slug, domain in filed_cut23.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["g-joseph-associates"]["name"] == "G. Joseph & Associates", "G. Joseph & Associates name is G. Joseph & Associates")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "g-joseph-associates") == 1, "g-joseph-associates slug is unique")
    check(
        by_enr["g-joseph-associates"].get("official_url") == "https://www.gja.co.in/",
        "G. Joseph & Associates homepage is gja.co.in",
    )
    check(
        by_pub["g-joseph-associates"].get("official_url") == "https://www.gja.co.in/",
        "G. Joseph & Associates public homepage is gja.co.in",
    )
    check(
        match_processor("G. Joseph & Associates", by_enr)[0] == "g-joseph-associates",
        "G. Joseph & Associates matches the filed row",
    )
    gap_nodes_cut23 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut23:
        node = gap_nodes_cut23.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut23[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(node.get("name") == "G. Joseph & Associates", f"{slug} graph name is G. Joseph & Associates")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "g-joseph-associates" and e.get("from") == "cookieyes" for e in (wires.get("edges") or [])),
        "cookieyes G Joseph & Associates wire stays on g-joseph-associates",
    )
    cookieyes_html_cut23 = (ROOT / "site" / "c" / "cookieyes.html").read_text(encoding="utf-8")
    check(
        './g-joseph-associates.html">G Joseph &amp; Associates' in cookieyes_html_cut23,
        "cookieyes G Joseph & Associates lands on its dossier",
    )
    check(
        "../graph.html#p=g-joseph-associates" not in cookieyes_html_cut23,
        "cookieyes G Joseph & Associates is no longer a leftover map node",
    )
    gja_html = (ROOT / "site" / "c" / "g-joseph-associates.html").read_text(encoding="utf-8")
    check("<h1>G. Joseph &amp; Associates</h1>" in gja_html, "g-joseph-associates dossier is its own file")
    check("Official page · not on file" in gja_html, "g-joseph-associates Official page stays open")
    check("https://www.gja.co.in/" in gja_html, "g-joseph-associates dossier cites the homepage")

    # This cut: Lob names Hudson Printing Company on its sub-processor
    # list (Print / Delivery Partner, United States). The company is the
    # Salt Lake City direct mail printer at hudsonprinting.com. Graph id
    # hudson-printing-company stays the register slug. File the vetted
    # domain only. No alias. No trust URL, mark, DPA, named list, or year.
    # Completeness stays 0.
    filed_cut24 = {
        "hudson-printing-company": "hudsonprinting.com",
    }
    for slug, domain in filed_cut24.items():
        check(slug in by_pub, f"{slug} is on the register")
        check(by_pub[slug]["domain"] == domain, f"{slug} official domain is {domain}")
        check(by_enr[slug]["domain"] == domain, f"{slug} enriched domain is {domain}")
        check(by_pub[slug].get("found") is False, f"{slug} Official page stays open")
        check(not by_pub[slug].get("trust_url"), f"{slug} has no trust URL")
        check(not by_enr[slug].get("trust_url"), f"{slug} enriched trust URL stays empty")
        check(not (by_enr[slug].get("links") or {}), f"{slug} files no instrument URLs")
        check(not (by_enr[slug].get("certs") or []), f"{slug} files no marks")
        check(not by_enr[slug].get("founded_year"), f"{slug} files no year")
        check(not (by_pub[slug].get("processors") or []), f"{slug} files no named processors")
        flags = by_pub[slug].get("file") or {}
        for key in ("page", "marks", "dpa", "subprocessors", "years"):
            check(flags.get(key) in (0, False, None), f"{slug} Completeness {key} stays 0")
        check((ROOT / "site" / "c" / f"{slug}.html").exists(), f"{slug} dossier is on file")
    check(by_pub["hudson-printing-company"]["name"] == "Hudson Printing Company", "Hudson Printing Company name is Hudson Printing Company")
    check(sum(1 for c in by_enr.values() if c.get("slug") == "hudson-printing-company") == 1, "hudson-printing-company slug is unique")
    check(
        by_enr["hudson-printing-company"].get("official_url") == "https://www.hudsonprinting.com/",
        "Hudson Printing Company homepage is hudsonprinting.com",
    )
    check(
        by_pub["hudson-printing-company"].get("official_url") == "https://www.hudsonprinting.com/",
        "Hudson Printing Company public homepage is hudsonprinting.com",
    )
    check(
        match_processor("Hudson Printing Company", by_enr)[0] == "hudson-printing-company",
        "Hudson Printing Company matches the filed row",
    )
    gap_nodes_cut24 = {n.get("id"): n for n in (wires.get("nodes") or [])}
    for slug in filed_cut24:
        node = gap_nodes_cut24.get(slug) or {}
        check(node.get("in_register") is True, f"{slug} graph node is in_register")
        check(node.get("domain") == filed_cut24[slug], f"{slug} graph domain is the filed domain")
        check(node.get("kind") == "company", f"{slug} graph node is a company")
        check(node.get("name") == "Hudson Printing Company", f"{slug} graph name is Hudson Printing Company")
        check(slug not in (wires.get("aliases") or {}), f"{slug} has no alias")
    check(
        any(e.get("to") == "hudson-printing-company" and e.get("from") == "lob-com" for e in (wires.get("edges") or [])),
        "lob Hudson Printing Company wire stays on hudson-printing-company",
    )
    lob_html_cut24 = (ROOT / "site" / "c" / "lob-com.html").read_text(encoding="utf-8")
    check(
        './hudson-printing-company.html">Hudson Printing Company' in lob_html_cut24,
        "lob Hudson Printing Company lands on its dossier",
    )
    check(
        "../graph.html#p=hudson-printing-company" not in lob_html_cut24,
        "lob Hudson Printing Company is no longer a leftover map node",
    )
    hudson_html = (ROOT / "site" / "c" / "hudson-printing-company.html").read_text(encoding="utf-8")
    check("<h1>Hudson Printing Company</h1>" in hudson_html, "hudson-printing-company dossier is its own file")
    check("Official page · not on file" in hudson_html, "hudson-printing-company Official page stays open")
    check("https://www.hudsonprinting.com/" in hudson_html, "hudson-printing-company dossier cites the homepage")

    # This cut: SecurityPal first-party DPA at /dpa. Completeness DPA prints.
    check(instrument_url(by_pub["securitypal"], "dpa") == "https://www.securitypalhq.com/dpa", "securitypal DPA is securitypalhq.com/dpa")
    check((by_enr["securitypal"].get("links") or {}).get("dpa") == "https://www.securitypalhq.com/dpa", "securitypal enriched DPA stays")
    check((by_pub["securitypal"].get("file") or {}).get("dpa") == 20, "securitypal DPA prints")
    sp_html_dpa = (ROOT / "site" / "c" / "securitypal.html").read_text(encoding="utf-8")
    check("https://www.securitypalhq.com/dpa" in sp_html_dpa, "securitypal dossier cites the DPA")

    print(
        f"ok increment-dpa upper-quadrant-queue {len(expected_batch)} walked; "
        f"{len(report.get('dpa_filed') or [])} dpa {len(report.get('subprocessors_filed') or [])} lists"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
