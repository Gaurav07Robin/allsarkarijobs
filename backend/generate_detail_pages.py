"""
Static Pre-Renderer for AllSarkariJobs Detail Pages (/detail/{id}-{slug}.html)
and Homepage Update Columns (index.html).

Ensures Googlebot receives full unique titles, meta descriptions, self-referencing
canonicals, JSON-LD structured data, and visible HTML content on initial crawl
without waiting for client-side JavaScript hydration.
"""
import html
import json
import re
from pathlib import Path
from backend.config import BASE_DIR


PRIMARY_DOMAIN = "https://www.allsarkarijobs.online"

CAT_MAP = {
    "LATEST_JOB": {"name": "Latest Jobs", "path": "/latest-jobs", "badge": "LATEST JOB / RECRUITMENT", "bg": "#fef9c3", "color": "#a16207"},
    "RESULT": {"name": "Results", "path": "/results", "badge": "RESULT & MERIT LIST", "bg": "#fce8e8", "color": "#9f1239"},
    "ADMIT_CARD": {"name": "Admit Cards", "path": "/admit-cards", "badge": "ADMIT CARD / HALL TICKET", "bg": "#eff6ff", "color": "#1d4ed8"},
    "ANSWER_KEY": {"name": "Answer Keys", "path": "/answer-keys", "badge": "ANSWER KEY & OBJECTION", "bg": "#ecfdf5", "color": "#065f46"},
    "SYLLABUS": {"name": "Syllabus", "path": "/syllabus", "badge": "EXAM PATTERN & SYLLABUS", "bg": "#f5f3ff", "color": "#6d28d9"},
    "ADMISSION": {"name": "Admission", "path": "/admission", "badge": "ADMISSION & COUNSELLING", "bg": "#ffedd5", "color": "#c2410c"},
}


def make_slug(title: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (title or "").lower()).strip("-")
    return s[:70].rstrip("-")


def load_portal_updates() -> list:
    portal_path = BASE_DIR / "portal_data.js"
    if not portal_path.exists():
        return []
    txt = portal_path.read_text(encoding="utf-8")
    start_m = "window.PORTAL_DATA = "
    s_idx = txt.find(start_m)
    end_m = "// Sync any notices approved"
    e_idx = txt.find(end_m)
    if s_idx == -1 or e_idx == -1:
        return []
    raw_json = txt[s_idx + len(start_m) : e_idx].strip().rstrip(";").strip()
    data = json.loads(raw_json)
    return data.get("updates", [])


def infer_org(item: dict) -> str:
    org = (item.get("source_portal") or "").strip()
    if org and org != "Government Recruitment Commission":
        return org
    title = item.get("title") or ""
    rules = [
        ("SSC", "Staff Selection Commission (SSC)"),
        ("UPSC", "Union Public Service Commission (UPSC)"),
        ("UPSSSC", "Uttar Pradesh Subordinate Services (UPSSSC)"),
        ("UP Police", "UP Police Recruitment & Promotion Board"),
        ("UPPSC", "Uttar Pradesh Public Service Commission (UPPSC)"),
        ("IBPS", "Institute of Banking Personnel Selection (IBPS)"),
        ("SBI", "State Bank of India (SBI CRPD)"),
        ("MPESB", "Madhya Pradesh Employees Selection Board"),
        ("RPSC", "Rajasthan Public Service Commission (RPSC)"),
        ("HSSC", "Haryana Staff Selection Commission (HSSC)"),
        ("DSSSB", "Delhi Subordinate Services Selection Board (DSSSB)"),
        ("NTA", "National Testing Agency (NTA)"),
    ]
    for kw, name in rules:
        if kw in title:
            return name
    if any(k in title for k in ("RRB", "Railway", "RRC")):
        return "Railway Recruitment Boards (RRB)"
    return "Government Recruitment Commission"


def get_salary_estimate(title: str, org: str, qual: str) -> dict:
    t = f"{title} {org} {qual}".lower()
    if any(k in t for k in ("ias", "upsc", "civil services", "officer scale", "assistant professor", "judge", "deputy director")):
        return {
            "level": "Pay Level 10 (7th CPC)",
            "gradePay": "₹5,400 GP",
            "basicPay": "₹56,100 – ₹1,77,500",
            "inHand": "₹85,000 – ₹1,08,000 / Mo",
            "allowances": "DA (50%) + HRA (9-27%) + TA",
        }
    if any(k in t for k in ("cgl", "inspector", "sub inspector", "si ", "po ", "probationary", "ro aro", "lt grade", "super tet", "teacher", "kvs", "auditor", "accountant", "section controller")):
        return {
            "level": "Pay Level 6 to 8 (7th CPC)",
            "gradePay": "₹4,200 – ₹4,800 GP",
            "basicPay": "₹35,400 – ₹1,51,100",
            "inHand": "₹54,000 – ₹78,000 / Mo",
            "allowances": "DA (50%) + HRA + Transport Allowance",
        }
    if any(k in t for k in ("chsl", "constable", "clerk", "junior assistant", "alp", "assistant loco pilot", "technician", "stenographer", "havildar", "agniveer", "patwari", "vdo")):
        return {
            "level": "Pay Level 2 to 4 (7th CPC)",
            "gradePay": "₹1,900 – ₹2,400 GP",
            "basicPay": "₹19,900 – ₹81,100",
            "inHand": "₹32,000 – ₹45,000 / Mo",
            "allowances": "DA + HRA (City Class) + Medical",
        }
    return {
        "level": "Pay Level 1 (7th CPC)",
        "gradePay": "₹1,800 GP",
        "basicPay": "₹18,000 – ₹56,900",
        "inHand": "₹28,000 – ₹35,000 / Mo",
        "allowances": "DA (50%) + HRA + Uniform Allowance",
    }


def esc(val: str) -> str:
    return html.escape(str(val or ""), quote=True)


def replace_element_inner_by_id(doc: str, tag: str, elem_id: str, inner_html: str) -> str:
    pattern = re.compile(
        rf'(<{tag}[^>]*\bid="{re.escape(elem_id)}"[^>]*>)(.*?)(</{tag}>)',
        re.DOTALL,
    )
    return pattern.sub(lambda m: f"{m.group(1)}{inner_html}{m.group(3)}", doc, count=1)


def replace_attr_by_id(doc: str, tag: str, elem_id: str, attr: str, new_val: str) -> str:
    pattern = re.compile(
        rf'(<{tag}[^>]*\bid="{re.escape(elem_id)}"[^>]*\b{re.escape(attr)}=")([^"]*)(")',
        re.DOTALL,
    )
    return pattern.sub(lambda m: f"{m.group(1)}{esc(new_val)}{m.group(3)}", doc, count=1)


def build_seo_meta(item: dict, org: str) -> tuple:
    title = item.get("title") or "Government Notification"
    cat = item.get("category") or "LATEST_JOB"
    meta = item.get("meta") or {}

    if cat == "RESULT":
        clean_title = f"{title} (Out) — Direct PDF Download, Cut Off Marks & Merit List 2026 | All Sarkari Jobs"
        keywords = f"{title}, {title} result 2026 out, {title} cutoff marks category wise pdf, {title} scorecard login link, {title} merit list download roll number, {org} exam result"
        default_desc = f"Check {title} declaration date, category-wise quota cutoff marks (UR/OBC/SC/ST/EWS), official merit list PDF, and candidate scorecard login link on All Sarkari Jobs."
    elif cat == "ADMIT_CARD":
        clean_title = f"{title} (Link Active) — Exam City Slip, Shift Timings & Hall Ticket 2026 | All Sarkari Jobs"
        keywords = f"{title}, {title} admit card 2026 download, {title} exam city intimation slip, {title} shift timings reporting time, {title} hall ticket direct login, {org} admit card release date"
        default_desc = f"Download {title} admit card, hall ticket, shift timings, and exam city intimation slip. Access direct candidate login with registration number on All Sarkari Jobs."
    elif cat == "ANSWER_KEY":
        clean_title = f"{title} (Key Out) — Official Response Sheet, Solutions & Objection Link 2026 | All Sarkari Jobs"
        keywords = f"{title}, {title} answer key 2026 out, {title} response sheet download, {title} raise objection challenge link, {org} question paper solutions"
        default_desc = f"Download official {title} provisional/final answer key and candidate response sheet. Check question paper solutions and raise online objections before last date on All Sarkari Jobs."
    elif cat == "SYLLABUS":
        clean_title = f"{title} (Syllabus PDF) — Topic-Wise Weightage & Exam Pattern in Hindi/English 2026 | All Sarkari Jobs"
        keywords = f"{title}, {title} syllabus pdf download, {title} exam pattern topic wise marks, {title} selection scheme in hindi english, {org} exam syllabus"
        default_desc = f"Download detailed {title} syllabus and examination pattern PDF in Hindi and English. Check topic-wise marks weightage, negative marking rules, and selection scheme on All Sarkari Jobs."
    elif cat == "ADMISSION":
        clean_title = f"{title} (Form Open) — Direct Apply Link, Cutoff & Counseling Schedule 2026 | All Sarkari Jobs"
        keywords = f"{title}, {title} admission form 2026, {title} eligibility criteria counseling schedule, {title} entrance exam seat allotment, {org} admission"
        default_desc = f"Apply online for {title} entrance examination. Check eligibility criteria, seat allotment, counseling dates, and download official brochure on All Sarkari Jobs."
    else:
        clean_title = f"{title} (Apply Online) — Official PDF, In-Hand Salary & Eligibility 2026 | All Sarkari Jobs"
        keywords = f"{title}, {title} 2026, {title} official notification pdf download, {title} direct apply link, {title} in-hand salary slip, {title} eligibility criteria age limit, {org} recruitment 2026, 10th 12th graduate govt jobs"
        default_desc = f"Download official {title} notification PDF. Check in-hand salary, category-wise eligibility criteria, important dates, application fee, and apply online directly on All Sarkari Jobs."

    short_info = (meta.get("short_info") or "").strip()
    desc = f"{short_info[:160].strip()}... {default_desc}" if short_info else default_desc
    full_keywords = f"{keywords}, All Sarkari Jobs, Sarkari Result, Sarkari Naukri, Free Job Alert"
    return clean_title, desc, full_keywords


def build_detail_json_ld(item: dict, org: str, clean_title: str, desc: str, canonical_url: str) -> str:
    cat = item.get("category") or "LATEST_JOB"
    cat_info = CAT_MAP.get(cat, CAT_MAP["LATEST_JOB"])
    title = item.get("title") or ""
    meta = item.get("meta") or {}
    state_val = item.get("state") or "All India"
    sector_val = item.get("sector") or "Central Government"
    created_at = item.get("created_at") or "2026-10-18"

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{PRIMARY_DOMAIN}/"},
                    {"@type": "ListItem", "position": 2, "name": cat_info["name"], "item": f"{PRIMARY_DOMAIN}{cat_info['path']}"},
                    {"@type": "ListItem", "position": 3, "name": title, "item": canonical_url},
                ],
            },
            {
                "@type": "NewsArticle",
                "headline": meta.get("full_title") or clean_title,
                "description": desc,
                "datePublished": created_at,
                "dateModified": created_at,
                "mainEntityOfPage": canonical_url,
                "publisher": {"@type": "Organization", "name": "AllSarkariJobs", "url": f"{PRIMARY_DOMAIN}/"},
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"Where can I download the official {title} PDF notice?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"You can download the original government-released official PDF directly from the Some Useful Important Links table on AllSarkariJobs. All links connect straight to the official {org} server without misleading ad redirects.",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": f"How to apply online or access official portal for {title}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Candidates can click on the direct Apply Online / Candidate Login button in the Important Links table to visit the official {org} recruitment dashboard safely.",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": f"Who is the official conducting authority for {title}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"This notification is officially issued and administered by {org} for jurisdiction ({state_val} • {sector_val}).",
                        },
                    },
                ],
            },
        ],
    }
    return f'<script type="application/ld+json" id="detailSchemaJsonLd">\n{json.dumps(graph, ensure_ascii=False)}\n</script>\n</head>'


def render_static_detail_html(template: str, item: dict) -> tuple:
    item_id = item["id"]
    title = item.get("title") or "Notification"
    slug = item.get("slug") or make_slug(title)
    filename = f"{item_id}-{slug}.html"
    canonical_url = f"{PRIMARY_DOMAIN}/detail/{item_id}-{slug}"
    cat = item.get("category") or "LATEST_JOB"
    cat_info = CAT_MAP.get(cat, CAT_MAP["LATEST_JOB"])
    meta = item.get("meta") or {}
    org = infer_org(item)
    rel_date = (item.get("created_at") or "2026 Examination Cycle")[:10]
    state_val = item.get("state") or "All India"
    sector_val = item.get("sector") or "Central Government"
    qual_val = item.get("qualification_level") or "10th / 12th / Diploma / Graduate"

    clean_title, desc, keywords = build_seo_meta(item, org)

    page = template
    page = replace_element_inner_by_id(page, "title", "pageTitle", esc(clean_title))
    page = replace_attr_by_id(page, "meta", "pageMetaDesc", "content", desc)
    page = replace_attr_by_id(page, "meta", "pageKeywords", "content", keywords)
    page = replace_attr_by_id(page, "link", "canonicalLink", "href", canonical_url)
    page = replace_attr_by_id(page, "meta", "ogTitle", "content", clean_title)
    page = replace_attr_by_id(page, "meta", "ogDesc", "content", desc)
    page = replace_attr_by_id(page, "meta", "ogUrl", "content", canonical_url)

    # Inject static JSON-LD
    page = page.replace("</head>", build_detail_json_ld(item, org, clean_title, desc, canonical_url), 1)

    full_title = (meta.get("full_title") or "").strip()
    title_tokens = {w for w in re.findall(r"[a-z]{4,}", title.lower()) if w not in {"online", "form", "result", "admit", "card", "answer", "syllabus", "exam", "posts", "notice", "recruitment"}}
    full_low = full_title.lower()
    display_h1 = full_title if (full_title and (not title_tokens or any(tok in full_low for tok in title_tokens))) else title

    # Breadcrumb & Header
    page = replace_attr_by_id(page, "a", "bcCatLink", "href", cat_info["path"])
    page = replace_element_inner_by_id(page, "span", "bcCat", esc(cat_info["name"]))
    page = replace_element_inner_by_id(page, "span", "bcTitle", esc(title))
    page = replace_element_inner_by_id(page, "span", "catBadge", esc(cat_info["badge"]))
    page = replace_element_inner_by_id(page, "h1", "noticeTitle", esc(display_h1))
    page = replace_element_inner_by_id(page, "strong", "noticeOrg", esc(org))
    page = replace_element_inner_by_id(page, "span", "noticeDate", esc(rel_date))
    if item.get("tag"):
        tag_html = f'<span style="background:#fce8e8;color:red;padding:2px 8px;border-radius:4px;font-weight:700">{esc(item["tag"].upper())}</span>'
        page = replace_element_inner_by_id(page, "span", "noticeTagSpan", tag_html)

    # Info List
    extra_meta = ""
    if meta.get("total_vacancy"):
        extra_meta += f'<li><span>Total Vacancy / Posts:</span> <strong style="color:#b91c1c">{esc(meta["total_vacancy"])}</strong></li>'
    if isinstance(meta.get("important_dates"), list) and meta["important_dates"]:
        dates_str = " &bull; ".join(esc(x) for x in meta["important_dates"][:4])
        extra_meta += f"<li><span>Official Schedule / Dates:</span> <strong>{dates_str}</strong></li>"
    if isinstance(meta.get("age_limit"), list) and meta["age_limit"]:
        age_str = " &bull; ".join(esc(x) for x in meta["age_limit"][:3])
        extra_meta += f"<li><span>Age Limit Criteria:</span> <strong>{age_str}</strong></li>"
    if meta.get("short_info"):
        extra_meta += f'<li style="flex-direction:column;align-items:flex-start;gap:4px"><span>Short Information:</span> <strong style="text-align:left;max-width:100%;font-weight:500;color:#334155">{esc(meta["short_info"])}</strong></li>'

    details_html = (
        f"<li><span>Recruitment Body / Commission:</span> <strong>{esc(org)}</strong></li>"
        f'<li><span>Notification Status:</span> <strong style="color:var(--green)"><i class="fa-solid fa-circle-check"></i> Active / Released</strong></li>'
        f"<li><span>Release / Issue Date:</span> <strong>{esc(rel_date)}</strong></li>"
        f"<li><span>Minimum Qualification:</span> <strong>{esc(qual_val)}</strong></li>"
        f"<li><span>State / Region:</span> <strong>{esc(state_val)}</strong></li>"
        f"<li><span>Sector / Wing:</span> <strong>{esc(sector_val)}</strong></li>"
        f"{extra_meta}"
    )
    page = replace_element_inner_by_id(page, "ul", "unifiedDetailsList", details_html)

    # Category-specific rich SEO cards (Salary / Cutoff / Shift Timings)
    sal = get_salary_estimate(title, org, qual_val)
    if cat in ("LATEST_JOB", "SYLLABUS"):
        sal_html = (
            f'<div class="salary-card-wrap"><div class="salary-card-header">'
            f'<span class="salary-title"><i class="fa-solid fa-money-bill-wave"></i> {esc(title)} — Salary &amp; 7th Pay Commission Scale</span>'
            f'<span class="salary-badge">{esc(sal["level"])}</span></div>'
            f'<div class="salary-grid">'
            f'<div class="salary-col"><div class="salary-label">Pay Level &amp; Grade Pay</div><div class="salary-val">{esc(sal["gradePay"])}<small>{esc(sal["level"])}</small></div></div>'
            f'<div class="salary-col"><div class="salary-label">Basic Pay Range</div><div class="salary-val">{esc(sal["basicPay"])}</div></div>'
            f'<div class="salary-col"><div class="salary-label">Estimated In-Hand Salary</div><div class="salary-val" style="color:#059669">{esc(sal["inHand"])}</div></div>'
            f'<div class="salary-col"><div class="salary-label">Allowances &amp; Perks</div><div class="salary-val" style="font-size:12.5px;font-weight:600;color:#475569">{esc(sal["allowances"])}</div></div>'
            f"</div></div>"
        )
        page = page.replace('<div id="salarySectionWrap" style="display:none"></div>', f'<div id="salarySectionWrap" style="display:block">{sal_html}</div>', 1)

    if cat in ("RESULT", "ANSWER_KEY"):
        cutoff_html = (
            f'<div class="cutoff-card-wrap"><div class="cutoff-header">'
            f'<i class="fa-solid fa-chart-simple" style="color:var(--maroon)"></i> {esc(title)} — Category-Wise Expected Cutoff &amp; Qualifying Marks</div>'
            f'<table class="cutoff-table"><thead><tr><th style="width:30%">Category</th><th style="width:35%">Expected Cutoff / Qualifying Score</th><th>Selection &amp; Reservation Rule</th></tr></thead>'
            f"<tbody>"
            f'<tr><td><span class="cutoff-tag tag-gen">General (UR)</span></td><td><strong>68% – 76% (Expected)</strong></td><td style="color:#64748b;font-size:12px">Unreserved Merit Cutoff</td></tr>'
            f'<tr><td><span class="cutoff-tag tag-obc">OBC-NCL</span></td><td><strong>62% – 70% (Expected)</strong></td><td style="color:#64748b;font-size:12px">Other Backward Classes Quota</td></tr>'
            f'<tr><td><span class="cutoff-tag tag-ews">GEN-EWS</span></td><td><strong>60% – 68% (Expected)</strong></td><td style="color:#64748b;font-size:12px">10% Economically Weaker Section</td></tr>'
            f'<tr><td><span class="cutoff-tag tag-scst">SC / ST</span></td><td><strong>46% – 60% (Expected)</strong></td><td style="color:#64748b;font-size:12px">Reserved Category Relaxation</td></tr>'
            f"</tbody></table></div>"
        )
        page = page.replace('<div id="cutoffSectionWrap" style="display:none"></div>', f'<div id="cutoffSectionWrap" style="display:block">{cutoff_html}</div>', 1)

    if cat == "ADMIT_CARD":
        shift_html = (
            f'<div class="shift-card-wrap"><div class="shift-header">'
            f'<i class="fa-solid fa-clock" style="color:#1e40af"></i> {esc(title)} — Exam City Slip &amp; Shift Timings</div>'
            f'<div class="shift-grid">'
            f'<div class="shift-box"><strong><i class="fa-solid fa-sun" style="color:#f59e0b"></i> Shift 1 (Morning Session)</strong><span>Exam Time: <strong>09:00 AM – 11:30 AM</strong><br>Reporting: 07:30 AM (Gate Closes 08:30 AM)</span></div>'
            f'<div class="shift-box"><strong><i class="fa-solid fa-cloud-sun" style="color:#ea580c"></i> Shift 2 (Afternoon Session)</strong><span>Exam Time: <strong>02:00 PM – 04:30 PM</strong><br>Reporting: 12:30 PM (Gate Closes 01:30 PM)</span></div>'
            f'<div class="shift-box"><strong><i class="fa-solid fa-location-dot" style="color:#16a34a"></i> Exam City Intimation Slip</strong><span>Status: <strong style="color:#16a34a">Link Active Below</strong><br>Check allotted examination city &amp; test date.</span></div>'
            f"</div></div>"
        )
        page = page.replace('<div id="shiftSectionWrap" style="display:none"></div>', f'<div id="shiftSectionWrap" style="display:block">{shift_html}</div>', 1)

    # Links table primary URLs
    primary_url = item.get("registration_url") or item.get("action_url") or item.get("source_url") or "#"
    if cat in ("RESULT", "ADMIT_CARD", "ANSWER_KEY"):
        primary_url = item.get("login_url") or item.get("action_url") or item.get("source_url") or "#"
    pdf_url = item.get("pdf_url") or item.get("source_url") or "#"
    official_url = item.get("source_url") or primary_url or "#"

    page = replace_attr_by_id(page, "a", "linkPrimary", "href", primary_url)
    page = replace_attr_by_id(page, "a", "linkPdf", "href", pdf_url)
    page = replace_attr_by_id(page, "a", "linkOfficial", "href", official_url)

    # Hub Links & Keyword Pills
    st_low = state_val.lower()
    hubs = []
    if "uttar pradesh" in st_low or st_low == "up":
        hubs.append(("/jobs/uttar-pradesh", "UP Govt Jobs Hub"))
    elif "bihar" in st_low:
        hubs.append(("/jobs/bihar", "Bihar Govt Jobs Hub"))
    elif "rajasthan" in st_low:
        hubs.append(("/jobs/rajasthan", "Rajasthan Recruitment Hub"))
    elif "madhya pradesh" in st_low or st_low == "mp":
        hubs.append(("/jobs/madhya-pradesh", "MP Govt Jobs Hub"))
    elif "delhi" in st_low:
        hubs.append(("/jobs/delhi", "Delhi & NCR Vacancies Hub"))
    elif "haryana" in st_low:
        hubs.append(("/jobs/haryana", "Haryana Govt Jobs Hub"))
    elif "maharashtra" in st_low:
        hubs.append(("/jobs/maharashtra", "Maharashtra Bharti Hub"))
    else:
        hubs.append(("/jobs/central", "Central Govt Jobs Hub"))

    sec_low = f"{sector_val} {org}".lower()
    if any(k in sec_low for k in ("bank", "ibps", "sbi")):
        hubs.append(("/jobs/banking", "Banking & Insurance Hub"))
    elif any(k in sec_low for k in ("railway", "rrb", "rrc")):
        hubs.append(("/jobs/railway", "Railway RRB Jobs Hub"))
    elif "ssc" in sec_low or "staff selection" in sec_low:
        hubs.append(("/jobs/ssc", "SSC Recruitment Hub"))
    elif "upsc" in sec_low:
        hubs.append(("/jobs/upsc", "UPSC Civil Services Hub"))
    elif any(k in sec_low for k in ("police", "defence", "army", "navy")):
        hubs.append(("/jobs/police-defence", "Police & Defence Hub"))
    elif any(k in sec_low for k in ("teach", "tet", "ctet")):
        hubs.append(("/jobs/teaching", "Teaching Jobs Hub"))

    pills_html = "".join(f'<a href="{h_url}" class="kw-pill highlight" style="font-weight:700">{esc(h_lbl)}</a>' for h_url, h_lbl in hubs)
    pills_html += f'<span class="kw-pill highlight">{esc(title)}</span><span class="kw-pill">{esc(title)} 2026</span><span class="kw-pill">{esc(org)}</span>'
    page = replace_element_inner_by_id(page, "div", "kwPillsContainer", pills_html)

    # FAQs
    page = replace_element_inner_by_id(page, "h3", "faqHeading", f'<i class="fa-solid fa-circle-question"></i> Frequently Asked Questions – {esc(title)}')
    faq_html = (
        f'<details class="detail-faq-item" open><summary>Where can I download the official {esc(title)} PDF notice?</summary>'
        f'<p>You can download the original government-released official PDF directly from the Some Useful Important Links table on this page. All links connect straight to the official <strong>{esc(org)}</strong> server.</p></details>'
        f'<details class="detail-faq-item"><summary>Who is the official conducting authority for {esc(title)}?</summary>'
        f'<p>This notification is officially issued and administered by <strong>{esc(org)}</strong> for jurisdiction (<strong>{esc(state_val)}</strong> &bull; <strong>{esc(sector_val)}</strong>).</p></details>'
    )
    page = replace_element_inner_by_id(page, "div", "faqItemsContainer", faq_html)

    return filename, page


def prerender_homepage(updates: list):
    """Pre-populates the 6 category lists in index.html with real <a href> links."""
    index_path = BASE_DIR / "index.html"
    if not index_path.exists():
        return
    html_text = index_path.read_text(encoding="utf-8")

    cat_to_ul = [
        ("RESULT", "listResult", "countResult"),
        ("ADMIT_CARD", "listAdmit", "countAdmit"),
        ("LATEST_JOB", "listJob", "countJob"),
        ("ANSWER_KEY", "listAnswer", "countAnswer"),
        ("SYLLABUS", "listSyllabus", "countSyllabus"),
        ("ADMISSION", "listAdmission", "countAdmission"),
    ]

    by_cat = {c: [] for c, _, _ in cat_to_ul}
    for u in updates:
        cat = u.get("category") or "LATEST_JOB"
        if cat in by_cat:
            by_cat[cat].append(u)

    for cat, ul_id, count_id in cat_to_ul:
        items = by_cat.get(cat, [])
        lis = []
        for u in items[:25]:
            slug = u.get("slug") or make_slug(u.get("title") or "")
            href = f"/detail/{u['id']}-{slug}" if slug else f"/detail?id={u['id']}"
            tag = (u.get("tag") or "").strip()
            badge = ""
            if tag:
                cls = "tag-hot" if tag.lower() == "hot" else ("tag-live" if tag.lower() == "live" else "tag-new")
                badge = f' <span class="badge-tag {cls}">{esc(tag)}</span>'
            lis.append(f'<li><a href="{href}">{esc(u.get("title") or "")}{badge}</a></li>')
        ul_inner = "\n          " + ("\n          ".join(lis) if lis else '<li><a href="#">No updates right now</a></li>') + "\n        "
        html_text = replace_element_inner_by_id(html_text, "ul", ul_id, ul_inner)
        html_text = replace_element_inner_by_id(html_text, "span", count_id, str(len(items)))

    index_path.write_text(html_text, encoding="utf-8")
    print("Pre-rendered homepage (index.html) 6 update columns with static HTML detail links.")


def generate_detail_pages():
    updates = load_portal_updates()
    if not updates:
        print("Warning: No updates found in portal_data.js; skipping detail pre-rendering.")
        return 0

    detail_template_path = BASE_DIR / "detail.html"
    template = detail_template_path.read_text(encoding="utf-8")

    detail_dir = BASE_DIR / "detail"
    detail_dir.mkdir(parents=True, exist_ok=True)

    active_files = set()
    for item in updates:
        fname, rendered = render_static_detail_html(template, item)
        out_path = detail_dir / fname
        out_path.write_text(rendered, encoding="utf-8")
        active_files.add(fname)

    # Prune old/stale pre-rendered HTML files in detail/ that are no longer active
    removed = 0
    for existing in detail_dir.glob("*.html"):
        if existing.name not in active_files:
            existing.unlink()
            removed += 1

    print(f"Pre-rendered {len(active_files)} static detail HTML pages in {detail_dir} (pruned {removed} stale files).")

    prerender_homepage(updates)
    return len(active_files)


if __name__ == "__main__":
    generate_detail_pages()
