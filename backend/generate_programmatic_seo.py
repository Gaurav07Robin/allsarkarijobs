import html as html_lib
import re
import json
from pathlib import Path
from backend.config import BASE_DIR
from backend.generate_detail_pages import load_portal_updates, make_slug, replace_element_inner_by_id, esc

LANDING_PAGES = [
    # Qualifications
    {
        "slug": "10th-pass",
        "title": "10th Pass Govt Jobs 2026–2027 – Post Office GDS, Railway Group D, MTS & Constable | All Sarkari Jobs",
        "desc": "Find active 10th pass government job vacancies 2026–2027. Apply online for India Post GDS, SSC MTS, Railway Group D, and State Police Constable with eligibility criteria and direct links.",
        "keywords": "10th pass govt jobs 2026 2027, 10वीं पास सरकारी नौकरी 2026, 10th pass sarkari naukri, 10th pass salary 7th cpc in hand, india post gds apply online, ssc mts vacancy, railway group d 10th pass, police constable 10th pass, All Sarkari Jobs",
        "heading": "10th Pass Government Jobs 2026–2027",
        "filter_pill": "10th",
        "search_term": ""
    },
    {
        "slug": "12th-pass",
        "title": "12th Pass Sarkari Naukri 2026–2027 – SSC CHSL, Police Constable, Clerk & Defence | All Sarkari Jobs",
        "desc": "Latest 12th pass government vacancies 2026–2027. Check SSC CHSL, State Police Constable, Army Agniveer, and Clerk jobs with direct apply portals.",
        "keywords": "12th pass govt jobs 2026 2027, 12वीं पास सरकारी नौकरी 2026, 12th pass sarkari vacancy, 12th pass in hand salary, ssc chsl apply online, up police constable 12th pass, clerk recruitment, defence 12th pass agniveer, All Sarkari Jobs",
        "heading": "12th Pass Government Jobs 2026–2027",
        "filter_pill": "10th",
        "search_term": "12th"
    },
    {
        "slug": "graduate",
        "title": "Graduate Govt Jobs 2026–2027 – SSC CGL, UPSC IAS, Bank PO & Sub-Inspector | All Sarkari Jobs",
        "desc": "Find central and state government jobs for graduates 2026–2027. Apply online for SSC CGL, Bank PO, UPSC Civil Services, and State SI vacancies.",
        "keywords": "graduate govt jobs 2026 2027, स्नातक सरकारी नौकरी 2026, govt jobs for graduates, graduate salary 7th pay commission, ssc cgl recruitment, bank po vacancy, upsc civil services, state sub inspector, All Sarkari Jobs",
        "heading": "Graduate Government Jobs 2026–2027",
        "filter_pill": "graduate",
        "search_term": ""
    },
    {
        "slug": "engineering-iti",
        "title": "Engineering, Diploma & ITI Govt Jobs 2026–2027 – Railway JE, BHEL & Apprentice | All Sarkari Jobs",
        "desc": "Latest government vacancies for B.Tech, Diploma, and ITI pass aspirants. Check Railway JE, BHEL Artisan, PSUs, and Trade Apprentice recruitment notices.",
        "keywords": "engineering govt jobs 2026 2027, आईटीआई सरकारी नौकरी, iti sarkari naukri, diploma apprentice vacancies, railway je recruitment, bhel artisan online form, psu engineering jobs salary, All Sarkari Jobs",
        "heading": "Engineering, Diploma & ITI Jobs 2026–2027",
        "filter_pill": "all",
        "search_term": "apprentice"
    },
    {
        "slug": "teaching",
        "title": "Teaching Govt Jobs 2026–2027 – CTET, UPTET, Super TET, KVS & Assistant Teacher | All Sarkari Jobs",
        "desc": "Find active government teacher vacancies 2026–2027. Check CTET, UPTET, Super TET, KVS, NVS, and state assistant teacher recruitment notices and eligibility.",
        "keywords": "teaching govt jobs 2026 2027, शिक्षक भर्ती 2026, teacher recruitment 2026, primary teacher salary 7th cpc, ctet exam apply online, uptet notification, super tet vacancy, kvs teacher recruitment, All Sarkari Jobs",
        "heading": "Teaching & Education Jobs 2026–2027",
        "filter_pill": "teaching",
        "search_term": ""
    },

    # Major Recruitment Boards
    {
        "slug": "ssc",
        "title": "SSC Recruitment 2026–2027 – SSC CGL, CHSL, GD Constable & MTS Notification | All Sarkari Jobs",
        "desc": "Latest Staff Selection Commission (SSC) job notifications 2026–2027. Download exam calendar, syllabus PDFs, and candidate login links for CGL, CHSL, GD, and MTS.",
        "keywords": "ssc recruitment 2026 2027, एसएससी भर्ती 2026, ssc cgl apply online, ssc cgl post wise in hand salary, ssc chsl online form, ssc gd constable cutoff marks category wise, ssc mts result, ssc calendar, All Sarkari Jobs",
        "heading": "Staff Selection Commission (SSC) 2026–2027",
        "filter_pill": "railway",
        "search_term": "ssc"
    },
    {
        "slug": "railway",
        "title": "Railway RRB Recruitment 2026–2027 – RRB NTPC, ALP, Technician & Group D | All Sarkari Jobs",
        "desc": "Complete list of Railway Recruitment Board (RRB & RRC) vacancies 2026–2027. Download notification PDFs, check exam dates, and apply online.",
        "keywords": "railway rrb recruitment 2026 2027, रेलवे भर्ती 2026, rrb ntpc apply online, rrb alp technician salary 7th cpc, rrb group d online form, railway cutoff marks category wise, rrb exam city slip download, All Sarkari Jobs",
        "heading": "Railway Recruitment Boards (RRB) 2026–2027",
        "filter_pill": "railway",
        "search_term": "rrb"
    },
    {
        "slug": "upsc",
        "title": "UPSC Recruitment 2026–2027 – Civil Services IAS, IFS, NDA, CDS & CMS | All Sarkari Jobs",
        "desc": "Union Public Service Commission (UPSC) recruitment notices 2026–2027. Check IAS exam dates, NDA selection lists, CDS results, and download official notifications.",
        "keywords": "upsc recruitment 2026 2027, यूपीएससी भर्ती 2026, upsc civil services ias, ias officer salary 7th pay commission, upsc nda cds online form, upsc prelims cutoff marks, upsc admit card direct link, All Sarkari Jobs",
        "heading": "Union Public Service Commission (UPSC) 2026–2027",
        "filter_pill": "all",
        "search_term": "upsc"
    },
    {
        "slug": "banking",
        "title": "Bank Jobs 2026–2027 – IBPS PO, Clerk, SO, SBI & RBI Bank Recruitment | All Sarkari Jobs",
        "desc": "Latest banking and insurance vacancies 2026–2027. Apply online for IBPS PO, SBI Clerk, RBI Grade B, UIIC, and LIC recruitment notices.",
        "keywords": "bank jobs 2026 2027, बैंक भर्ती 2026, ibps po apply online, bank po in hand salary, sbi clerk recruitment, rbi assistant vacancy, bank cutoff marks gen obc sc st, All Sarkari Jobs",
        "heading": "Banking & Insurance Recruitment 2026–2027",
        "filter_pill": "all",
        "search_term": "bank"
    },
    {
        "slug": "police-defence",
        "title": "Police & Defence Jobs 2026–2027 – State Police Constable, SI, Army & Navy | All Sarkari Jobs",
        "desc": "Find active Police and Defence force vacancies 2026–2027. Check UP Police, Bihar Police, Indian Army Agniveer, Air Force, and Navy recruitment.",
        "keywords": "police jobs 2026 2027, पुलिस भर्ती 2026, defence recruitment, up police constable online form, police constable salary in hand, bihar police vacancy, army agniveer bharti, All Sarkari Jobs",
        "heading": "Police & Defence Forces 2026–2027",
        "filter_pill": "police",
        "search_term": ""
    },

    # States & Regions
    {
        "slug": "uttar-pradesh",
        "title": "UP Govt Jobs 2026–2027 – Uttar Pradesh Sarkari Naukri, UPSSSC & Police | All Sarkari Jobs",
        "desc": "Find latest UP Govt Jobs 2026–2027. Apply online for UPSSSC, UP Police, UPPSC, and Assistant Teacher vacancies in Uttar Pradesh on All Sarkari Jobs.",
        "keywords": "up govt jobs 2026 2027, यूपी सरकारी नौकरी 2026, uttar pradesh sarkari naukri, uppsc ro aro online form, upsssc pet vacancy, up police constable bharti, All Sarkari Jobs",
        "heading": "Uttar Pradesh (UP) Govt Jobs 2026–2027",
        "filter_pill": "up",
        "search_term": ""
    },
    {
        "slug": "bihar",
        "title": "Bihar Govt Jobs 2026–2027 – BPSC, BSSC, Bihar Police Vacancy & STET | All Sarkari Jobs",
        "desc": "Latest Bihar Sarkari Naukri 2026–2027. Check active BPSC, BSSC, Bihar Police Constable/SI, and STET teacher vacancies with direct apply links.",
        "keywords": "bihar govt jobs 2026 2027, बिहार सरकारी नौकरी 2026, bihar sarkari naukri, bpsc teacher recruitment, bssc cgl online form, bihar police constable, All Sarkari Jobs",
        "heading": "Bihar Government Vacancies 2026–2027",
        "filter_pill": "bihar",
        "search_term": ""
    },
    {
        "slug": "telangana",
        "title": "Telangana Govt Jobs 2026–2027 – TSPSC, Police & Forest Department Recruitment | All Sarkari Jobs",
        "desc": "Explore Telangana State government job notifications 2026–2027. Check TSPSC Group 1, 2, 3, 4, Police, and Singareni Collieries vacancies.",
        "keywords": "telangana govt jobs 2026 2027, telangana sarkari naukri, tspsc apply online, telangana police constable, ts group 1 2 3 4 vacancies, All Sarkari Jobs",
        "heading": "Telangana State Govt Jobs 2026–2027",
        "filter_pill": "all",
        "search_term": "telangana"
    },
    {
        "slug": "central",
        "title": "Central Govt Jobs 2026–2027 – All India Vacancies, MHA, Defence & Railways | All Sarkari Jobs",
        "desc": "Active Central Government job vacancies across India 2026–2027. Check MHA, Intelligence Bureau, Railways, Supreme Court, and Central PSU recruitments.",
        "keywords": "central govt jobs 2026 2027, केंद्र सरकार की नौकरियां 2026, all india govt vacancies, ssc upsc rrb recruitments, 7th pay commission central jobs salary, All Sarkari Jobs",
        "heading": "Central Govt / All India Jobs 2026–2027",
        "filter_pill": "all",
        "search_term": "central"
    },
    {
        "slug": "delhi",
        "title": "Delhi Govt Jobs 2026–2027 – DSSSB, Delhi High Court & DDA Vacancies | All Sarkari Jobs",
        "desc": "Latest government vacancies in Delhi NCR 2026–2027. Apply online for DSSSB TGT/PGT, Delhi Judicial Service, and MCD recruitment.",
        "keywords": "delhi govt jobs 2026 2027, दिल्ली सरकारी नौकरी 2026, dsssb apply online, delhi high court recruitment, dsssb teacher vacancy, All Sarkari Jobs",
        "heading": "Delhi & NCR Vacancies 2026–2027",
        "filter_pill": "all",
        "search_term": "delhi"
    },
    {
        "slug": "rajasthan",
        "title": "Rajasthan & MP Govt Jobs 2026–2027 – RPSC, RSMSSB & MPESB Vacancies | All Sarkari Jobs",
        "desc": "Find government job recruitments in Rajasthan and Madhya Pradesh 2026–2027. Check RPSC, RSMSSB Patwari, and MPESB notifications.",
        "keywords": "rajasthan govt jobs 2026 2027, राजस्थान सरकारी नौकरी 2026, rpsc apply online, rsmssb cet vacancy, rajasthan police constable, All Sarkari Jobs",
        "heading": "Rajasthan & MP Recruitment 2026–2027",
        "filter_pill": "all",
        "search_term": "rajasthan"
    },
    {
        "slug": "madhya-pradesh",
        "title": "MP Govt Jobs 2026–2027 – MPESB, MP Police Constable & Patwari | All Sarkari Jobs",
        "desc": "Find active government jobs in Madhya Pradesh 2026–2027. Apply online for MPESB, MP Police Constable, MPPSC, and Patwari vacancies with direct links.",
        "keywords": "mp govt jobs 2026 2027, मध्य प्रदेश सरकारी नौकरी 2026, mpesb online form, mp police constable, mp vyapam vacancy, All Sarkari Jobs",
        "heading": "Madhya Pradesh Recruitment 2026–2027",
        "filter_pill": "all",
        "search_term": "mp"
    },
    {
        "slug": "haryana",
        "title": "Haryana Govt Jobs 2026–2027 – HSSC Group C, D, CET & Police | All Sarkari Jobs",
        "desc": "Latest Haryana government vacancies 2026–2027. Check HSSC CET Group C and D, Haryana Police Constable, and HPSC recruitment notices.",
        "keywords": "haryana govt jobs 2026 2027, हरियाणा सरकारी नौकरी 2026, hssc cet apply online, hpsc recruitment, haryana police bharti, All Sarkari Jobs",
        "heading": "Haryana Government Jobs 2026–2027",
        "filter_pill": "all",
        "search_term": "haryana"
    },
    {
        "slug": "maharashtra",
        "title": "Maharashtra Govt Jobs 2026–2027 – MPSC, Police Bharti & Talathi | All Sarkari Jobs",
        "desc": "Find government job recruitments in Maharashtra 2026–2027. Apply online for MPSC Civil Services, Maharashtra Police Bharti, and Talathi vacancies.",
        "keywords": "maharashtra govt jobs 2026 2027, महाराष्ट्र सरकारी नोकरी 2026, mpsc online form, maharashtra police recruitment, maha talathi vacancy, All Sarkari Jobs",
        "heading": "Maharashtra Recruitment 2026–2027",
        "filter_pill": "all",
        "search_term": "maharashtra"
    },
    {
        "slug": "apprentice",
        "title": "Railway & PSU Apprentice Jobs 2026–2027 – RRC, BHEL, IOCL 10th/ITI | All Sarkari Jobs",
        "desc": "Latest trade apprentice vacancies 2026–2027 for 10th and ITI pass. Apply online for Railway RRC Apprentice, BHEL, IOCL, and ONGC with merit lists.",
        "keywords": "railway apprentice 2026 2027, ट्रेड अपरेंटिस भर्ती 2026, rrc apprentice apply online, iti trade apprentice stipend per month, apprentice merit list pdf, All Sarkari Jobs",
        "heading": "Railway & PSU Apprentice Jobs 2026–2027",
        "filter_pill": "all",
        "search_term": "apprentice"
    }
]

PORTAL_HUBS = [
    {
        "dir": "results",
        "category": "RESULT",
        "canonical_path": "/results",
        "title": "Sarkari Result 2026 – Check Latest Exam Results, Cutoff Marks & Merit List | All Sarkari Jobs",
        "desc": "Check latest Sarkari Result 2026, exam cutoff marks, score cards, and selection merit lists. Direct official server links with roll number and name-wise search.",
        "keywords": "sarkari result 2026, sarkari result hindi, govt exam results 2026, sarkari result direct link, cut off marks 2026, merit list pdf download, score card login, All Sarkari Jobs",
        "heading": "Results & Merit Lists",
        "filter_pill": "all",
        "search_term": ""
    },
    {
        "dir": "latest-jobs",
        "category": "LATEST_JOB",
        "canonical_path": "/latest-jobs",
        "title": "Latest Sarkari Jobs 2026 – Apply Online for 10th, 12th, Graduate Vacancies | All Sarkari Jobs",
        "desc": "Find all latest government job vacancies 2026 across India. Apply online for central and state recruitments with eligibility, syllabus, and notification PDFs.",
        "keywords": "latest sarkari jobs 2026, sarkari naukri apply online, 10th pass govt jobs, 12th pass sarkari vacancy, graduate govt jobs 2026, railway ssc upsc recruitment, All Sarkari Jobs",
        "heading": "Latest Government Jobs",
        "filter_pill": "all",
        "search_term": ""
    },
    {
        "dir": "admit-cards",
        "category": "ADMIT_CARD",
        "canonical_path": "/admit-cards",
        "title": "Sarkari Admit Card 2026 – Download Hall Ticket & Exam City Slip Direct Link | All Sarkari Jobs",
        "desc": "Download official government exam admit cards, hall tickets, and exam city intimation slips 2026. Direct candidate login with registration number, date of birth, and examination center guidelines.",
        "keywords": "sarkari admit card 2026, download hall ticket registration number wise, exam city intimation slip download, call letter direct login portal, ssc admit card download link, railway rrb hall ticket 2026, exam date schedule notice pdf, All Sarkari Jobs",
        "heading": "Admit Cards & Hall Tickets",
        "filter_pill": "all",
        "search_term": ""
    },
    {
        "dir": "admit-card",
        "category": "ADMIT_CARD",
        "canonical_path": "/admit-cards",
        "title": "Sarkari Admit Card 2026 – Download Hall Ticket & Exam City Slip Direct Link | All Sarkari Jobs",
        "desc": "Download official government exam admit cards, hall tickets, and exam city intimation slips 2026. Direct candidate login with registration number, date of birth, and examination center guidelines.",
        "keywords": "sarkari admit card 2026, download hall ticket registration number wise, exam city intimation slip download, call letter direct login portal, ssc admit card download link, railway rrb hall ticket 2026, exam date schedule notice pdf, All Sarkari Jobs",
        "heading": "Admit Cards & Hall Tickets",
        "filter_pill": "all",
        "search_term": ""
    },
    {
        "dir": "answer-keys",
        "category": "ANSWER_KEY",
        "canonical_path": "/answer-keys",
        "title": "Sarkari Answer Key 2026 – Official Response Sheet & Challenge Objection Portal | All Sarkari Jobs",
        "desc": "Download official provisional and final exam answer keys with question papers 2026. Access candidate response sheet login and raise online challenge objections before the deadline.",
        "keywords": "sarkari answer key 2026, candidate response sheet download, official question paper with answer key pdf, raise objection challenge answer key link, provisional answer key marks calculation, final answer key release date, All Sarkari Jobs",
        "heading": "Answer Keys & Objections",
        "filter_pill": "all",
        "search_term": ""
    },
    {
        "dir": "syllabus",
        "category": "SYLLABUS",
        "canonical_path": "/syllabus",
        "title": "Sarkari Exam Syllabus 2026 – Topic Wise Syllabus & Exam Pattern PDF | All Sarkari Jobs",
        "desc": "Download latest government exam syllabus in Hindi & English PDF. Check topic-wise marks weightage, Tier 1 and Tier 2 examination pattern, negative marking rules, and selection schemes.",
        "keywords": "sarkari exam syllabus 2026, topic wise exam pattern pdf download, govt exam scheme hindi english, negative marking details tier 1 tier 2, selection process marks distribution, ssc rrb upsc syllabus pdf, All Sarkari Jobs",
        "heading": "Exam Syllabus & Pattern",
        "filter_pill": "all",
        "search_term": ""
    }
]

def _matches_hub_filter(item: dict, category: str, filter_pill: str, search_term: str) -> bool:
    if (item.get("category") or "LATEST_JOB") != category:
        return False
    title = (item.get("title") or "").lower()
    q = (item.get("qualification_level") or item.get("qualification") or "").lower()
    sec = (item.get("sector") or "").lower()
    st = (item.get("state") or "").lower()
    portal = (item.get("source_portal") or "").lower()

    if search_term:
        sv = search_term.lower().strip()
        if not any(sv in field for field in (title, sec, st, portal, q)):
            return False

    if filter_pill == "10th":
        return any(k in q or k in title for k in ("10th", "12th", "10+2", "chsl", "mts", "constable", "apprentice", "gd"))
    if filter_pill == "graduate":
        return "graduate" in q or any(k in title for k in ("cgl", "degree", "po", "assistant", "officer", "inspector"))
    if filter_pill == "railway":
        return "railway" in sec or "railway" in portal or "ssc" in portal or any(k in title for k in ("rrb", "rrc", "ssc", "cgl", "ntpc"))
    if filter_pill == "police":
        return "police" in sec or "defence" in sec or "police" in portal or "defence" in portal or any(k in title for k in ("police", "army", "navy", "constable", "agniveer"))
    if filter_pill == "teaching":
        return "teaching" in sec or "education" in sec or "teaching" in portal or any(k in title for k in ("tet", "teacher", "pgt", "tgt"))
    if filter_pill == "up":
        return "uttar pradesh" in st or "up " in title or "upsssc" in title or "up " in portal or "uttar pradesh" in portal
    if filter_pill == "bihar":
        return "bihar" in st or "bihar" in portal or any(k in title for k in ("bpsc", "csbc", "bssc"))
    return True


def _render_notice_cards_html(items: list, category: str) -> str:
    btn_map = {
        "RESULT": "View Result & Scorecard",
        "ADMIT_CARD": "Download Admit Card",
        "ANSWER_KEY": "Download Answer Key",
        "SYLLABUS": "View Syllabus PDF",
        "ADMISSION": "Apply Online",
        "LATEST_JOB": "Apply Online & View PDF",
    }
    btn_text = btn_map.get(category, "View Details")
    if not items:
        return '<div style="background:#fff;border:1px solid var(--border);border-radius:8px;padding:30px;text-align:center;color:var(--muted)">Updated daily from official commission portals. Use filters above to explore active notices.</div>'

    cards = []
    for item in items:
        title = item.get("title") or ""
        slug = item.get("slug") or make_slug(title)
        target_url = f"/detail/{item['id']}-{slug}" if slug else f"/detail?id={item['id']}"
        tag = (item.get("tag") or "").strip()
        tag_html = ""
        if tag:
            cls = "tag-hot" if tag.lower() == "hot" else ("tag-live" if tag.lower() == "live" else "tag-new")
            tag_html = f'<span class="notice-tag {cls}">{esc(tag.upper())}</span>'
        rel_date = (item.get("created_at") or "Active Today")[:10]
        qual = item.get("qualification_level") or item.get("qualification") or "All Candidates"
        state_val = item.get("state") or "All India"
        sector_val = item.get("sector") or "Central Govt"
        cards.append(
            f'<div class="notice-card"><div class="notice-main">'
            f'<div class="notice-tag-wrap">{tag_html}<span class="notice-org"><i class="fa-solid fa-building-columns"></i> {esc(sector_val)} &bull; {esc(state_val)}</span></div>'
            f'<a href="{target_url}" class="notice-heading" style="text-decoration:none;display:block">{esc(title)}</a>'
            f'<div class="notice-meta"><span><i class="fa-regular fa-calendar-check"></i> {esc(rel_date)}</span>'
            f'<span><i class="fa-solid fa-graduation-cap"></i> {esc(qual)}</span>'
            f'<span><i class="fa-solid fa-location-dot"></i> {esc(state_val)}</span></div>'
            f'</div><a href="{target_url}" class="notice-action-btn">{esc(btn_text)} <i class="fa-solid fa-arrow-right"></i></a></div>'
        )
    return "\n    ".join(cards)


def render_page(template, title, desc, keywords, heading, canonical_url, category, filter_pill, search_term, updates=None):
    page_html = template

    # Replace Title
    page_html = re.sub(r'<title[^>]*>.*?</title>', f'<title id="metaTitle">{esc(title)}</title>', page_html)
    # Replace Meta Description
    page_html = re.sub(r'<meta[^>]*name="description"[^>]*>', f'<meta name="description" id="metaDesc" content="{esc(desc)}">', page_html)
    # Replace Meta Keywords
    page_html = re.sub(r'<meta[^>]*name="keywords"[^>]*>', f'<meta name="keywords" id="metaKeywords" content="{esc(keywords)}">', page_html)
    # Replace Canonical
    page_html = re.sub(r'<link[^>]*rel="canonical"[^>]*>', f'<link rel="canonical" id="canonicalLink" href="{canonical_url}">', page_html)
    # Replace OG Tags
    page_html = re.sub(r'<meta[^>]*property="og:title"[^>]*>', f'<meta property="og:title" id="ogTitle" content="{esc(title)}">', page_html)
    page_html = re.sub(r'<meta[^>]*property="og:description"[^>]*>', f'<meta property="og:description" id="ogDesc" content="{esc(desc)}">', page_html)
    page_html = re.sub(r'<meta[^>]*property="og:url"[^>]*>', f'<meta property="og:url" content="{canonical_url}">', page_html)

    # Replace H1 heading and breadcrumb text in initial HTML
    page_html = page_html.replace('Loading Category...', esc(heading))
    page_html = page_html.replace('Official government notices, direct links, and verified application portals.', esc(desc))
    page_html = replace_element_inner_by_id(page_html, "strong", "bcCategoryName", esc(heading))

    # Pre-render static notice cards & links for Googlebot first-pass indexing
    if updates is not None:
        matched = [u for u in updates if _matches_hub_filter(u, category, filter_pill, search_term)]
        if not matched and search_term:
            # Fallback for specialized hub filters: include all items matching search_term across any category
            sv = search_term.lower().strip()
            matched = [u for u in updates if sv in (u.get("title") or "").lower() or sv in (u.get("state") or "").lower() or sv in (u.get("source_portal") or "").lower()]
        page_html = replace_element_inner_by_id(page_html, "span", "catCount", f"({len(matched)} Active Notices)")
        cards_html = _render_notice_cards_html(matched, category)
        page_html = replace_element_inner_by_id(page_html, "section", "noticesContainer", "\n    " + cards_html + "\n  ")

    # Inject FAQPage schema and default filter state script right before </head>
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f"What are the latest {heading} notifications active in 2026–2027?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"Candidates can check all active {heading} recruitment notifications, exam schedules, and direct application links updated daily on AllSarkariJobs. All links connect straight to official commission portals with zero ad spam."
                }
            },
            {
                "@type": "Question",
                "name": f"What is the eligibility criteria and salary for {heading}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"Educational qualifications, minimum/maximum age limits, and 7th Pay Commission in-hand salary estimates are detailed in each job posting card above. Click any notice to view category-wise cutoff marks and pay scale breakdowns."
                }
            },
            {
                "@type": "Question",
                "name": f"How to apply online or download official notice PDF for {heading}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"Select any active recruitment card above to access the direct 'Apply Online', 'Download Official PDF', and 'Candidate Login' portals without registration fees on AllSarkariJobs."
                }
            }
        ]
    }
    faq_json_str = json.dumps(faq_schema, ensure_ascii=False)
    visible_faq_html = "".join(
        f'<details style="margin-bottom:10px;border:1px solid var(--border);border-radius:6px;padding:10px 14px;background:#f8fafc;">'
        f'<summary style="font-weight:700;cursor:pointer;color:var(--navy)">{esc(q["name"])}</summary>'
        f'<p style="margin-top:8px;font-size:13.5px;color:#475569">{esc(q["acceptedAnswer"]["text"])}</p></details>'
        for q in faq_schema["mainEntity"]
    )
    page_html = replace_element_inner_by_id(page_html, "div", "catFaqContainer", visible_faq_html)

    preset_script = f"""
  <script type="application/ld+json">
{faq_json_str}
  </script>
  <script>
    window.INITIAL_PAGE_CONFIG = {{
      category: '{category}',
      filterPill: '{filter_pill}',
      searchTerm: '{search_term}',
      pageTitle: {json.dumps(title)},
      pageDesc: {json.dumps(desc)},
      pageHeading: {json.dumps(heading)},
      canonical: '{canonical_url}'
    }};
  </script>
</head>"""
    page_html = page_html.replace('</head>', preset_script, 1)
    return page_html

def generate_all_pages():
    template_path = BASE_DIR / "category.html"
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    updates = load_portal_updates()

    # 1. Generate 20 Programmatic Sub-pages in jobs/*/
    for item in LANDING_PAGES:
        slug = item["slug"]
        out_dir = BASE_DIR / "jobs" / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "index.html"
        canonical_url = f"https://www.allsarkarijobs.online/jobs/{slug}"

        html = render_page(
            template,
            title=item["title"],
            desc=item["desc"],
            keywords=item["keywords"],
            heading=item["heading"],
            canonical_url=canonical_url,
            category="LATEST_JOB",
            filter_pill=item["filter_pill"],
            search_term=item["search_term"],
            updates=updates,
        )
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(html)

    print(f"Generated {len(LANDING_PAGES)} programmatic landing pages in jobs/*/")

    # 2. Pre-render 6 Core Portal Hubs
    for hub in PORTAL_HUBS:
        out_dir = BASE_DIR / hub["dir"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "index.html"
        canonical_url = f"https://www.allsarkarijobs.online{hub['canonical_path']}"

        html = render_page(
            template,
            title=hub["title"],
            desc=hub["desc"],
            keywords=hub["keywords"],
            heading=hub["heading"],
            canonical_url=canonical_url,
            category=hub["category"],
            filter_pill=hub["filter_pill"],
            search_term=hub["search_term"],
            updates=updates,
        )
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(html)

    print(f"Pre-rendered {len(PORTAL_HUBS)} core portal hub index.html pages with dedicated titles and canonicals.")

if __name__ == "__main__":
    generate_all_pages()
