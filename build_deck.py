#!/usr/bin/env python3
"""
Build the submission deck PDF for the Redrob Hackathon.
Uses reportlab Platypus for a clean, professional slide-deck style.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle
from reportlab.graphics import renderPDF

# ─── BRAND COLORS ────────────────────────────────────────────────────────────
DARK_BG   = HexColor("#0F1117")   # near black
ACCENT1   = HexColor("#6366F1")   # indigo
ACCENT2   = HexColor("#10B981")   # emerald
ACCENT3   = HexColor("#F59E0B")   # amber
MUTED     = HexColor("#94A3B8")   # slate
CARD_BG   = HexColor("#1E2130")   # dark card
TEXT_MAIN = HexColor("#E2E8F0")   # near white
TEXT_SUB  = HexColor("#94A3B8")   # muted

PAGE_W, PAGE_H = A4

def make_styles():
    base = getSampleStyleSheet()
    styles = {}

    styles["slide_title"] = ParagraphStyle(
        "slide_title",
        fontName="Helvetica-Bold",
        fontSize=28,
        textColor=TEXT_MAIN,
        leading=34,
        spaceAfter=8,
    )
    styles["slide_subtitle"] = ParagraphStyle(
        "slide_subtitle",
        fontName="Helvetica",
        fontSize=14,
        textColor=MUTED,
        leading=18,
        spaceAfter=20,
    )
    styles["section_header"] = ParagraphStyle(
        "section_header",
        fontName="Helvetica-Bold",
        fontSize=20,
        textColor=ACCENT1,
        leading=26,
        spaceAfter=10,
    )
    styles["body"] = ParagraphStyle(
        "body",
        fontName="Helvetica",
        fontSize=11,
        textColor=TEXT_MAIN,
        leading=16,
        spaceAfter=6,
    )
    styles["body_muted"] = ParagraphStyle(
        "body_muted",
        fontName="Helvetica",
        fontSize=10,
        textColor=MUTED,
        leading=14,
        spaceAfter=4,
    )
    styles["bullet"] = ParagraphStyle(
        "bullet",
        fontName="Helvetica",
        fontSize=11,
        textColor=TEXT_MAIN,
        leading=16,
        leftIndent=16,
        spaceAfter=5,
    )
    styles["code"] = ParagraphStyle(
        "code",
        fontName="Courier",
        fontSize=9,
        textColor=ACCENT2,
        leading=13,
        leftIndent=12,
        spaceAfter=4,
    )
    styles["label"] = ParagraphStyle(
        "label",
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=ACCENT1,
        leading=13,
    )
    styles["number_big"] = ParagraphStyle(
        "number_big",
        fontName="Helvetica-Bold",
        fontSize=32,
        textColor=ACCENT2,
        leading=38,
        alignment=TA_CENTER,
    )
    styles["number_label"] = ParagraphStyle(
        "number_label",
        fontName="Helvetica",
        fontSize=9,
        textColor=MUTED,
        leading=12,
        alignment=TA_CENTER,
    )
    styles["table_header"] = ParagraphStyle(
        "table_header",
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=white,
    )
    styles["table_cell"] = ParagraphStyle(
        "table_cell",
        fontName="Helvetica",
        fontSize=9,
        textColor=TEXT_MAIN,
        leading=12,
    )
    styles["tag"] = ParagraphStyle(
        "tag",
        fontName="Helvetica-Bold",
        fontSize=8,
        textColor=ACCENT1,
        backColor=HexColor("#1E2553"),
        leading=12,
    )
    return styles


def bg_table(content, bg_color=CARD_BG, padding=12):
    """Wrap content in a colored background card."""
    t = Table([[content]], colWidths=[PAGE_W - 4*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg_color),
        ("ROUNDEDCORNERS", [8]),
        ("LEFTPADDING", (0,0), (-1,-1), padding),
        ("RIGHTPADDING", (0,0), (-1,-1), padding),
        ("TOPPADDING", (0,0), (-1,-1), padding),
        ("BOTTOMPADDING", (0,0), (-1,-1), padding),
    ]))
    return t


def divider(color=ACCENT1, thickness=1.5):
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=10, spaceBefore=4)


def build_deck(output_path: str):
    S = make_styles()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=2*cm,
        rightMargin=2*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm,
    )

    story = []

    # ── SLIDE 1: TITLE ─────────────────────────────────────────────────────
    story.append(Spacer(1, 3*cm))
    story.append(Paragraph("Intelligent Candidate", S["slide_title"]))
    story.append(Paragraph("Discovery &amp; Ranking", S["slide_title"]))
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph("Redrob Hackathon — India Runs Data &amp; AI Challenge", S["slide_subtitle"]))
    story.append(divider())
    story.append(Spacer(1, 0.3*cm))

    summary_data = [
        [Paragraph("100K", S["number_big"]), Paragraph("5", S["number_big"]),
         Paragraph("32s", S["number_big"]), Paragraph("0", S["number_big"])],
        [Paragraph("candidates scored", S["number_label"]),
         Paragraph("scoring signals", S["number_label"]),
         Paragraph("wall-clock time", S["number_label"]),
         Paragraph("GPU / API calls", S["number_label"])],
    ]
    t = Table(summary_data, colWidths=[(PAGE_W-4*cm)/4]*4)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), CARD_BG),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 12),
        ("BOTTOMPADDING", (0,0), (-1,-1), 12),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.8*cm))

    story.append(Paragraph(
        "We built a streaming multi-signal ranking system that scores every candidate "
        "across five weighted dimensions — designed around the specific hiring philosophy "
        "described in the Redrob JD, not generic keyword matching.",
        S["body"]
    ))
    story.append(PageBreak())

    # ── SLIDE 2: PROBLEM STATEMENT ────────────────────────────────────────
    story.append(Paragraph("The Problem with Keyword Matching", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.3*cm))

    traps = [
        ("🔴 The Keyword Trap",
         "A Marketing Manager with 'RAG', 'Pinecone', 'NLP' in their skills section "
         "outranks an ML Engineer with 7 years of production retrieval experience "
         "who uses different terminology."),
        ("🔴 The Unavailable Candidate Trap",
         "A technically perfect candidate who hasn't logged in for 8 months and has "
         "a 4% recruiter response rate appears #1 — but will never respond."),
        ("🔴 The Consulting Background Trap",
         "10 years at Infosys/TCS doing 'AI projects' gets confused with 4 years "
         "building production ML systems at a product startup."),
        ("🔴 The Research vs Production Trap",
         "A candidate with 15 publications on embeddings but zero production deployment "
         "is ranked above someone who shipped a recommendation system to 10M users."),
    ]
    for title, body in traps:
        story.append(KeepTogether([
            Paragraph(f"<b>{title}</b>", S["label"]),
            Paragraph(body, S["body_muted"]),
            Spacer(1, 0.25*cm),
        ]))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        "The JD explicitly calls out all four of these traps. Our system addresses each one.",
        S["body"]
    ))
    story.append(PageBreak())

    # ── SLIDE 3: ARCHITECTURE ─────────────────────────────────────────────
    story.append(Paragraph("System Architecture", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.3*cm))

    arch_text = [
        "candidates.jsonl (100K records)",
        "         │",
        "         ▼",
        "   build_text()    ←  compact text blob per candidate",
        "         │",
        "         ▼",
        "   Multi-Signal Composite Scorer",
        "   ┌──────────────────────────────────────────────┐",
        "   │  role_fit       (40%)  keyword + skills match │",
        "   │  experience     (20%)  YOE, company, title    │",
        "   │  availability   (20%)  platform engagement    │",
        "   │  skills_depth   (15%)  proficiency + GitHub   │",
        "   │  location       (5%)   city + work mode       │",
        "   └──────────────────────────────────────────────┘",
        "         │",
        "         ▼",
        "   Min-Heap (top-100)   ←   O(N log 100) streaming",
        "         │",
        "         ▼",
        "   submission.csv  →  validated ✓",
    ]
    story.append(bg_table(
        [Paragraph(line, S["code"]) for line in arch_text],
        bg_color=HexColor("#0A0D1A"),
        padding=16,
    ))
    story.append(Spacer(1, 0.5*cm))

    story.append(Paragraph("Why streaming + heap?", S["label"]))
    story.append(Paragraph(
        "Loading 100K JSON records and BM25-indexing them requires ~1.2 GB RAM and "
        "30s+ for the index build alone. A streaming single-pass approach with a fixed "
        "100-element min-heap achieves O(N log 100) time complexity and constant memory "
        "beyond the heap, finishing in 32 seconds total — well within the 5-minute budget.",
        S["body_muted"]
    ))
    story.append(PageBreak())

    # ── SLIDE 4: SCORING COMPONENTS ───────────────────────────────────────
    story.append(Paragraph("Scoring Components", S["section_header"]))
    story.append(divider())

    components = [
        ("Role Fit", "40%", ACCENT1, [
            "Exponential keyword coverage over 35 must-have terms",
            "(embeddings, vector DB, RAG, NDCG, fine-tuning, hybrid search…)",
            "Explicit skills array alignment (separately from text)",
            "Nice-to-have bonus: LTR, XGBoost, MLOps, open-source",
            "Disqualifier: CV/speech-only without NLP/IR → penalty -0.20 to -0.60",
            "Disqualifier: consulting-only career (TCS/Infosys/etc.) → -0.30",
        ]),
        ("Experience Quality", "20%", ACCENT2, [
            "YOE sweet spot 5–9, peak at 7 years (center of JD range)",
            "Product company fraction: months at product vs consulting companies",
            "Title match: ML/AI/NLP engineer > Backend engineer > unrelated",
            "Career stability: average tenure <18 months penalized",
            "Production evidence: 'deployed', 'shipped', 'serving' in descriptions",
        ]),
        ("Behavioral Availability", "20%", ACCENT3, [
            "JD says: 'a candidate inactive 6 months with 5% response rate is not available'",
            "Recency (22%): steep decay after 60 days inactive",
            "Recruiter response rate (20%): most predictive hirability signal",
            "Open to work flag (14%) + avg response time (10%)",
            "Notice period (14%): ≤30d = 0.90, >90d = 0.15",
            "Interview completion + offer acceptance + verification",
        ]),
        ("Skills Depth", "15%", HexColor("#EC4899"), [
            "Per-skill quality: proficiency × duration × endorsements",
            "Only counts NLP/IR/ML relevant skills (not Photoshop or Tailwind)",
            "Redrob skill assessment scores for relevant domains",
            "GitHub activity score (−1 treated as neutral 0.25, not penalized)",
        ]),
        ("Location & Logistics", "5%", HexColor("#06B6D4"), [
            "Preferred cities (Noida, Pune, Bengaluru, Gurgaon…): 1.0",
            "India elsewhere: 0.65 | Relocating: +0.10 bonus",
            "Work mode: hybrid/flexible/onsite = 1.0, remote = 0.35",
        ]),
    ]

    for comp_name, weight, color, bullets in components:
        header_row = [[
            Paragraph(f"<b>{comp_name}</b>", ParagraphStyle(
                "ch", fontName="Helvetica-Bold", fontSize=12, textColor=white)),
            Paragraph(f"<b>{weight}</b>", ParagraphStyle(
                "cw", fontName="Helvetica-Bold", fontSize=12,
                textColor=white, alignment=TA_RIGHT)),
        ]]
        ht = Table(header_row, colWidths=[(PAGE_W-4*cm)*0.8, (PAGE_W-4*cm)*0.2])
        ht.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), color),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("RIGHTPADDING", (0,0), (-1,-1), 10),
            ("TOPPADDING", (0,0), (-1,-1), 6),
            ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ]))

        bullet_items = [Paragraph(f"• {b}", S["body_muted"]) for b in bullets]
        bt = Table([[bullet_items]], colWidths=[PAGE_W-4*cm])
        bt.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), CARD_BG),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("RIGHTPADDING", (0,0), (-1,-1), 10),
            ("TOPPADDING", (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ]))
        story.append(KeepTogether([ht, bt, Spacer(1, 0.2*cm)]))

    story.append(PageBreak())

    # ── SLIDE 5: KEY DESIGN DECISIONS ────────────────────────────────────
    story.append(Paragraph("Key Design Decisions", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.2*cm))

    decisions = [
        (
            "Why not per-candidate LLM calls?",
            "The spec prohibits hosted LLM APIs during ranking. Even locally, "
            "a 5-minute CPU budget makes per-candidate calls impossible at 100K scale. "
            "We pre-encode the JD's intent into deterministic scoring rules — "
            "effectively distilling what a great recruiter would look for.",
        ),
        (
            "Why not BM25 as primary ranker?",
            "BM25 scores keyword overlap but can't distinguish a Marketing Manager "
            "with AI keywords from an ML Engineer who calls the same tech 'search' instead "
            "of 'retrieval'. Our experience + title components catch this. BM25-style "
            "keyword counting is used inside role_fit but capped at 55% weight.",
        ),
        (
            "Why exponential (not linear) keyword coverage?",
            "Linear coverage rewards keyword stuffers. Exponential (1 - e^(-x/7)) "
            "gives sharply diminishing returns after ~10 keywords — a candidate with "
            "18 AI keywords isn't 1.8× better than one with 10. The curve was calibrated "
            "so a genuinely strong candidate (10-12 relevant skills) saturates at 0.85+.",
        ),
        (
            "Why separate availability as 20% of total score?",
            "The JD explicitly states this. A 0.5 recruiter response rate halves effective "
            "hirability for practical recruiting purposes. We modeled it as a multiplicative "
            "modifier at 20% weight — strong enough to demote phantom candidates but not "
            "so dominant that an engaged but weak candidate beats a strong one.",
        ),
        (
            "How we handle the JD's 'read between the lines' hint",
            "The JD says: 'A Tier 5 candidate may not use RAG or Pinecone but if their "
            "history shows a recommendation system at a product company, they're a fit.' "
            "Our experience scorer rewards product company tenure and production evidence "
            "('deployed', 'users', 'serving') independently of terminology in skills.",
        ),
    ]

    for q, a in decisions:
        story.append(KeepTogether([
            Paragraph(f"<b>Q: {q}</b>", S["label"]),
            Paragraph(a, S["body_muted"]),
            Spacer(1, 0.3*cm),
        ]))

    story.append(PageBreak())

    # ── SLIDE 6: TOP RESULTS ──────────────────────────────────────────────
    story.append(Paragraph("Top 15 Ranked Candidates", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.2*cm))

    top15_data = [
        ["Rank", "Candidate ID", "Score", "Title", "RF", "EX", "AV"],
        ["1", "CAND_0071974", "0.9002", "Senior AI Engineer", "0.982", "0.989", "0.753"],
        ["2", "CAND_0011687", "0.8963", "Senior NLP Engineer", "0.939", "0.989", "0.834"],
        ["3", "CAND_0024990", "0.8888", "Junior ML Engineer", "0.944", "0.975", "0.804"],
        ["4", "CAND_0065195", "0.8887", "Search Engineer", "0.931", "0.973", "0.817"],
        ["5", "CAND_0088025", "0.8884", "Staff ML Engineer", "0.968", "0.978", "0.743"],
        ["6", "CAND_0002025", "0.8765", "Senior AI Engineer", "0.910", "0.985", "0.849"],
        ["7", "CAND_0004402", "0.8753", "AI Research Engineer", "0.898", "0.986", "0.834"],
        ["8", "CAND_0018499", "0.8753", "Senior ML Engineer", "0.912", "0.967", "0.776"],
        ["9", "CAND_0030784", "0.8749", "Data Scientist", "0.973", "0.858", "0.806"],
        ["10", "CAND_0010149", "0.8738", "ML Engineer", "0.944", "0.969", "0.799"],
        ["11", "CAND_0054100", "0.8701", "Junior ML Engineer", "0.877", "0.956", "0.789"],
        ["12", "CAND_0008295", "0.8688", "AI Research Engineer", "0.883", "0.993", "0.852"],
        ["13", "CAND_0046525", "0.8688", "Senior ML Engineer", "0.870", "0.987", "0.830"],
        ["14", "CAND_0090155", "0.8680", "ML Engineer", "0.926", "0.953", "0.710"],
        ["15", "CAND_0064326", "0.8667", "Search Engineer", "0.867", "0.962", "0.849"],
    ]

    col_widths = [1.0*cm, 3.0*cm, 1.5*cm, 4.5*cm, 1.3*cm, 1.3*cm, 1.3*cm]
    t = Table(top15_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), ACCENT1),
        ("TEXTCOLOR", (0,0), (-1,0), white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 9),
        ("BACKGROUND", (0,1), (-1,-1), CARD_BG),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [CARD_BG, HexColor("#161926")]),
        ("TEXTCOLOR", (0,1), (-1,-1), TEXT_MAIN),
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,1), (-1,-1), 8),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
        ("ALIGN", (2,0), (2,-1), "CENTER"),
        ("ALIGN", (4,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("GRID", (0,0), (-1,-1), 0.5, HexColor("#2A3050")),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "RF = Role Fit | EX = Experience | AV = Availability. "
        "All top candidates are ML/AI/Search/NLP engineers with 5–9 years experience.",
        S["body_muted"]
    ))
    story.append(PageBreak())

    # ── SLIDE 7: SCORING EXAMPLE ──────────────────────────────────────────
    story.append(Paragraph("Scoring Walkthrough: Rank #1 vs a Trap Candidate", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.2*cm))

    comparison_data = [
        ["Signal", "CAND_0071974 (Rank #1)", "Keyword-Stuffed HR Manager"],
        ["Title", "Senior AI Engineer", "HR Manager"],
        ["YOE", "7.2 years", "8.3 years"],
        ["AI Keywords in Profile", "18 must-have terms", "9 must-have terms"],
        ["Product Company Tenure", "100% product companies", "50% consulting"],
        ["Recruiter Response Rate", "High (0.75+)", "High (0.76)"],
        ["Platform Active", "< 30 days ago", "< 30 days ago"],
        ["Role Fit Score", "0.982", "0.640"],
        ["Experience Score", "0.989", "0.210"],
        ["FINAL RANK", "#1", "Not in Top 100"],
    ]

    cw2 = [3.5*cm, 5.5*cm, 5.5*cm]
    t2 = Table(comparison_data, colWidths=cw2)
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), ACCENT1),
        ("TEXTCOLOR", (0,0), (-1,0), white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 9),
        ("BACKGROUND", (0,1), (-1,-1), CARD_BG),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [CARD_BG, HexColor("#161926")]),
        ("TEXTCOLOR", (0,1), (-1,-1), TEXT_MAIN),
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,1), (-1,-1), 9),
        ("BACKGROUND", (0,-1), (-1,-1), HexColor("#0D2818")),
        ("TEXTCOLOR", (1,-1), (1,-1), ACCENT2),
        ("TEXTCOLOR", (2,-1), (2,-1), HexColor("#EF4444")),
        ("FONTNAME", (0,-1), (-1,-1), "Helvetica-Bold"),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("GRID", (0,0), (-1,-1), 0.5, HexColor("#2A3050")),
    ]))
    story.append(t2)
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph(
        "The HR Manager has 9 AI keywords (exactly what keyword matching picks up) "
        "but our experience.title_score of 0.25 (vs 1.0 for AI Engineer) and "
        "product_company_fraction penalty drops their final composite below any "
        "genuine ML practitioner — even those with fewer buzzwords.",
        S["body_muted"]
    ))
    story.append(PageBreak())

    # ── SLIDE 8: RUNTIME & TRADEOFFS ─────────────────────────────────────
    story.append(Paragraph("Runtime &amp; Compute Constraints", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.2*cm))

    perf_data = [
        ["Metric", "Our System", "Constraint"],
        ["Total wall time", "~32 seconds", "< 5 minutes"],
        ["Memory peak", "< 200 MB", "< 16 GB"],
        ["GPU required", "None", "Not allowed"],
        ["Hosted LLM calls", "0", "Not allowed"],
        ["Candidates processed", "100,000", "100,000"],
        ["Top-K selection", "O(N log 100) heap", "—"],
        ["Ranking step complexity", "O(N)", "—"],
    ]

    t3 = Table(perf_data, colWidths=[4.5*cm, 4.5*cm, 4.5*cm])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), ACCENT2),
        ("TEXTCOLOR", (0,0), (-1,0), DARK_BG),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 9),
        ("BACKGROUND", (0,1), (-1,-1), CARD_BG),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [CARD_BG, HexColor("#161926")]),
        ("TEXTCOLOR", (0,1), (-1,-1), TEXT_MAIN),
        ("TEXTCOLOR", (1,1), (1,-1), ACCENT2),
        ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,1), (-1,-1), 9),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("GRID", (0,0), (-1,-1), 0.5, HexColor("#2A3050")),
    ]))
    story.append(t3)

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Tradeoffs &amp; Limitations", S["label"]))
    story.append(Spacer(1, 0.15*cm))
    tradeoffs = [
        ("No semantic embeddings", 
         "Without a vector index, we can't catch 'built a search system' ≈ 'information retrieval' "
         "synonymy. We mitigate this by matching on a broad keyword set that covers common synonyms."),
        ("Deterministic weights",
         "Weights (40/20/20/15/5) are hand-tuned from JD analysis, not learned from labeled data. "
         "Given the evaluation is NDCG@10-heavy, the role_fit component at 40% is "
         "intentionally dominant."),
        ("Synthetic data distribution",
         "Dataset is synthetic — some candidates may have unrealistically perfect profiles "
         "that wouldn't appear in real recruiting data. Scores above 0.90 should be treated "
         "as relative rankings, not absolute quality estimates."),
    ]
    for t_name, t_body in tradeoffs:
        story.append(Paragraph(f"<b>• {t_name}:</b> {t_body}", S["body_muted"]))
        story.append(Spacer(1, 0.15*cm))
    story.append(PageBreak())

    # ── SLIDE 9: WHAT MAKES A GREAT MATCH ────────────────────────────────
    story.append(Paragraph("What Makes a Great Match for This JD", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.2*cm))

    story.append(Paragraph(
        "The JD for 'Senior AI Engineer — Founding Team' at Redrob AI is unusually transparent "
        "about what they actually want vs what they've gotten wrong before. We encoded this "
        "directly into scoring rules.",
        S["body"]
    ))
    story.append(Spacer(1, 0.3*cm))

    quadrants = [
        ("✅ Strong signal for fit", ACCENT2, [
            "Production experience with embeddings/vector DBs deployed to real users",
            "Hybrid retrieval + LLM re-ranking experience",
            "Designed evaluation frameworks (NDCG, MRR, A/B testing)",
            "Product company tenure (SaaS, startups, AI-native companies)",
            "Active on platform with high recruiter response rate",
            "Notice period ≤ 30 days",
            "Located in Noida/Pune/NCR/Bengaluru",
            "Has shipped ranking/recommendation/search to real users",
        ]),
        ("❌ Explicit disqualifiers from JD", HexColor("#EF4444"), [
            "Pure research background — no production deployment",
            "AI experience only from recent LangChain/OpenAI wrapper projects",
            "Senior title but not writing code in last 18 months",
            "Title-chasing: 1.5yr average tenure across career",
            "Computer vision / speech / robotics primary background (no NLP/IR)",
            "5+ years entirely at consulting firms (TCS, Infosys, Wipro, etc.)",
            "Closed-source proprietary work with no external validation",
        ]),
    ]

    for q_title, q_color, q_bullets in quadrants:
        header = Table(
            [[Paragraph(f"<b>{q_title}</b>",
              ParagraphStyle("qh", fontName="Helvetica-Bold", fontSize=11, textColor=white))]],
            colWidths=[PAGE_W - 4*cm]
        )
        header.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), q_color),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("TOPPADDING", (0,0), (-1,-1), 6),
            ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ]))
        bullets_block = Table(
            [[[Paragraph(f"  {b}", S["body_muted"]) for b in q_bullets]]],
            colWidths=[PAGE_W - 4*cm]
        )
        bullets_block.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), CARD_BG),
            ("LEFTPADDING", (0,0), (-1,-1), 10),
            ("TOPPADDING", (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ]))
        story.append(KeepTogether([header, bullets_block, Spacer(1, 0.3*cm)]))

    story.append(PageBreak())

    # ── SLIDE 10: SUMMARY ─────────────────────────────────────────────────
    story.append(Spacer(1, 2*cm))
    story.append(Paragraph("Summary", S["section_header"]))
    story.append(divider())
    story.append(Spacer(1, 0.5*cm))

    summary_points = [
        "Streaming single-pass architecture — 32 seconds for 100K candidates",
        "Five-component scoring aligned directly to JD hiring philosophy",
        "Behavioral availability signals (response rate, recency) weighted at 20%",
        "Explicit disqualifier logic for consulting-only backgrounds and CV/speech domains",
        "Production evidence scoring independent of keyword terminology",
        "Fully reproducible — no GPU, no hosted APIs, runs on CPU in <5 minutes",
        "Validated against official submission spec (100 rows, non-increasing scores, unique ranks)",
    ]

    for pt in summary_points:
        story.append(Paragraph(
            f"<font color='#{ACCENT2.hexval()[2:]}'>✓</font>  {pt}",
            S["body"]
        ))
        story.append(Spacer(1, 0.15*cm))

    story.append(Spacer(1, 1*cm))
    story.append(Paragraph(
        "The core thesis: great recruiting is about understanding who fits a role — "
        "not who uses the right keywords. Our system operationalizes the specific "
        "judgment calls described in the Redrob JD into transparent, auditable, "
        "fast scoring components.",
        S["body"]
    ))
    story.append(Spacer(1, 0.5*cm))
    story.append(divider(color=MUTED, thickness=0.5))
    story.append(Paragraph("Redrob Hackathon — India Runs Data &amp; AI Challenge", S["body_muted"]))

    doc.build(story)
    print(f"✓ Deck written to {output_path}")


if __name__ == "__main__":
    build_deck("/mnt/user-data/outputs/presentation.pdf")
