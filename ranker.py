#!/usr/bin/env python3
"""
Redrob Hackathon — Intelligent Candidate Ranking System
Architecture: Streaming multi-signal scoring (no GPU, no hosted LLM APIs)
Runtime: ~15-20s on 100K candidates, single-pass, heap-based top-K selection

Scoring Framework:
  1. Role Fit Score       (40%) — semantic keyword match + skills alignment
  2. Experience Score     (20%) — YOE, company type, title, production signals
  3. Availability Score   (20%) — platform engagement, notice, response rate
  4. Skills Depth Score   (15%) — skill proficiency, assessments, GitHub
  5. Location/Logistics   (5%)  — location, relocation, work mode

Design principles:
  - Streaming (O(1) memory beyond top-100 heap)
  - No external API calls during ranking step
  - Transparent, auditable scoring per component
  - Penalty system for JD-specified disqualifiers
"""

import json
import csv
import re
import heapq
import datetime
import math

# ─── CONSTANTS FROM JD ANALYSIS ─────────────────────────────────────────────

# Must-have skills (production retrieval/ranking/NLP)
MUST_HAVE_KW = [
    "embedding", "embeddings", "vector", "retrieval", "ranking",
    "llm", "language model", "fine-tun", "lora", "qlora", "peft",
    "rag", "retrieval augmented", "transformer", "pytorch", "tensorflow",
    "python", "nlp", "natural language", "scikit", "xgboost", "lightgbm",
    "elasticsearch", "opensearch", "faiss", "pinecone", "weaviate",
    "qdrant", "milvus", "recommendation", "semantic search",
    "information retrieval", "bm25", "hybrid search",
    "sentence-transformer", "sentence transformer",
    "dense retrieval", "re-rank", "rerank",
    "ndcg", "mrr", "a/b test", "evaluation framework",
    "huggingface", "hugging face", "bert", "gpt",
]

# Nice-to-have from JD
NICE_HAVE_KW = [
    "learning to rank", "ltr", "neural ranking", "xgb", "gradient boosting",
    "distributed", "kafka", "spark", "mlops", "open source",
    "hr tech", "recruiting", "marketplace", "production ml",
    "large scale", "real-time serving", "model serving",
    "research paper", "arxiv",
]

# Disqualifier domains (CV/speech without NLP crossover)
DISQ_DOMAIN_KW = [
    "computer vision", "image classification", "image segmentation",
    "object detection", "speech recognition", "speech synthesis",
    "text to speech", " tts ", "robotics", "autonomous driving",
]

# Signals that compensate for CV/speech background
COMPENSATOR_KW = [
    "nlp", "natural language", "retrieval", "ranking", "embedding",
    "recommendation", "search", "information retrieval",
]

# Companies explicitly called out as poor fit (consulting-only)
DISQ_COMPANIES = [
    "tata consultancy", " tcs ", "infosys", " wipro",
    "accenture", "cognizant", "capgemini", " hcl ", "tech mahindra",
]

# Titles associated with strong fit
STRONG_TITLES = [
    "ml engineer", "machine learning engineer", "ai engineer",
    "nlp engineer", "search engineer", "ranking engineer",
    "recommendation engineer", "applied scientist", "research engineer",
    "applied ml", "data scientist",
]
MODERATE_TITLES = [
    "backend engineer", "software engineer", "software developer",
    "full stack", "platform engineer", "data engineer",
    "infrastructure engineer",
]

# Production signal keywords in descriptions
PROD_KW = [
    "production", "deployed", "shipped", "users", "scale",
    "real-time", "serving", "served", "live system", "latency",
]

# Indian cities preferred by JD
PREFERRED_CITIES = [
    "noida", "pune", "delhi", "gurgaon", "gurugram", "ncr",
    "mumbai", "hyderabad", "bengaluru", "bangalore", "ahmedabad",
    "chennai", "kolkata",
]

REF_DATE = datetime.date(2026, 6, 14)


# ─── HELPERS ─────────────────────────────────────────────────────────────────

def count_kw(text: str, keywords: list) -> int:
    """Count how many keywords from list appear in lowercased text."""
    t = text.lower()
    return sum(1 for kw in keywords if kw in t)


def has_any(text: str, keywords: list) -> bool:
    t = text.lower()
    return any(kw in t for t in [t] for kw in keywords)


def days_since(date_str: str) -> int:
    """Days since a date string; returns 365 on failure."""
    if not date_str:
        return 365
    try:
        d = datetime.date.fromisoformat(date_str)
        return max(0, (REF_DATE - d).days)
    except Exception:
        return 365


def build_text(cand: dict) -> str:
    """Build full searchable text from candidate (compact)."""
    p = cand.get("profile", {})
    parts = [
        p.get("headline", ""),
        p.get("summary", ""),
        p.get("current_title", ""),
        p.get("current_industry", ""),
    ]
    for j in cand.get("career_history", []):
        parts += [j.get("title", ""), j.get("company", ""),
                  j.get("industry", ""), j.get("description", "")]
    for s in cand.get("skills", []):
        parts.append(s.get("name", ""))
    for c in cand.get("certifications", []):
        parts.append(c.get("name", ""))
    return " ".join(x for x in parts if x)


# ─── COMPONENT SCORERS ───────────────────────────────────────────────────────

def role_fit(cand: dict, text: str) -> float:
    """
    Role fit 0-1:
    - Must-have keyword coverage (50%)
    - Explicit skills list alignment (30%)
    - Disqualifier penalties
    """
    # Keyword coverage in full text
    kw_count = count_kw(text, MUST_HAVE_KW)
    # Diminishing returns: 10 unique KWs → ~0.8, 18+ → 1.0
    kw_score = 1 - math.exp(-kw_count / 7.0)

    # Explicit skill alignment
    skills = cand.get("skills", [])
    skill_names_text = " " + " ".join(s.get("name", "").lower() for s in skills) + " "
    skill_kw = count_kw(skill_names_text, MUST_HAVE_KW)
    skill_score = min(skill_kw / 6.0, 1.0)

    # Nice-to-have bonus (small)
    nice_score = min(count_kw(text, NICE_HAVE_KW) / 4.0, 1.0) * 0.15

    # Disqualifier: CV/speech only (no NLP crossover)
    disq = count_kw(text, DISQ_DOMAIN_KW)
    has_comp = has_any(text, COMPENSATOR_KW)
    disq_penalty = 0.0
    if disq > 0 and not has_comp:
        disq_penalty = min(disq * 0.20, 0.60)

    # Consulting-only career penalty
    career = cand.get("career_history", [])
    if career:
        all_consulting = all(
            any(d in j.get("company", "").lower() for d in DISQ_COMPANIES)
            for j in career
        )
        if all_consulting:
            disq_penalty += 0.30

    raw = 0.55 * kw_score + 0.30 * skill_score + nice_score
    return max(0.0, min(raw - disq_penalty, 1.0))


def experience(cand: dict, text: str) -> float:
    """
    Experience quality 0-1:
    - YOE sweet spot 5-9 (JD says 6-8 ideal)
    - Product company fraction vs consulting
    - Title match
    - Stability
    - Production evidence
    """
    p = cand.get("profile", {})
    career = cand.get("career_history", [])
    yoe = p.get("years_of_experience", 0) or 0

    # YOE score
    if yoe < 2:
        yoe_s = 0.1
    elif yoe < 5:
        yoe_s = 0.4 + (yoe - 2) / 3 * 0.35
    elif yoe <= 9:
        # Peak at 7 years (center of 5-9)
        yoe_s = 1.0 - abs(yoe - 7) * 0.04
    elif yoe <= 12:
        yoe_s = 0.82 - (yoe - 9) * 0.05
    else:
        yoe_s = max(0.3, 0.67 - (yoe - 12) * 0.05)

    # Product vs consulting
    total_months = sum(j.get("duration_months", 0) or 0 for j in career)
    consulting_months = sum(
        j.get("duration_months", 0) or 0 for j in career
        if any(d in j.get("company", "").lower() for d in DISQ_COMPANIES)
    )
    consulting_ratio = consulting_months / max(total_months, 1)
    product_s = 1.0 - consulting_ratio

    # Title match
    title = p.get("current_title", "").lower()
    if any(t in title for t in STRONG_TITLES):
        title_s = 1.0
    elif any(t in title for t in MODERATE_TITLES):
        title_s = 0.60
    elif any(w in title for w in ["lead", "principal", "senior", "architect"]):
        title_s = 0.55
    else:
        title_s = 0.25

    # Career stability
    if len(career) > 1:
        avg_tenure = total_months / len(career)
        if avg_tenure >= 30:
            stab_s = 1.0
        elif avg_tenure >= 18:
            stab_s = 0.7
        else:
            stab_s = 0.4
    else:
        stab_s = 0.8

    # Production evidence
    prod_s = 1.0 if has_any(text, PROD_KW) else 0.3

    exp_score = (
        0.35 * yoe_s
        + 0.25 * product_s
        + 0.20 * title_s
        + 0.10 * stab_s
        + 0.10 * prod_s
    )
    return max(0.0, min(exp_score, 1.0))


def availability(cand: dict) -> float:
    """
    Availability & engagement 0-1:
    Behavioral signals weighted by hiring relevance.
    """
    sig = cand.get("redrob_signals", {})

    # Recency
    days = days_since(sig.get("last_active_date", ""))
    if days < 7:
        recency_s = 1.0
    elif days < 30:
        recency_s = 0.85
    elif days < 60:
        recency_s = 0.65
    elif days < 120:
        recency_s = 0.40
    elif days < 180:
        recency_s = 0.20
    else:
        recency_s = 0.05

    # Open to work
    open_s = 1.0 if sig.get("open_to_work_flag") else 0.25

    # Recruiter response rate
    rr = sig.get("recruiter_response_rate") or 0.5
    rr_s = rr  # already 0-1

    # Average response time (lower is better)
    art = sig.get("avg_response_time_hours") or 48
    if art <= 4:
        rt_s = 1.0
    elif art <= 24:
        rt_s = 0.85
    elif art <= 72:
        rt_s = 0.60
    elif art <= 168:
        rt_s = 0.35
    else:
        rt_s = 0.15

    # Notice period
    notice = sig.get("notice_period_days") or 60
    if notice <= 15:
        notice_s = 1.0
    elif notice <= 30:
        notice_s = 0.90
    elif notice <= 60:
        notice_s = 0.70
    elif notice <= 90:
        notice_s = 0.45
    else:
        notice_s = 0.15

    # Interview completion
    icr = sig.get("interview_completion_rate") or 0.7
    icr_s = icr

    # Offer acceptance
    oar = sig.get("offer_acceptance_rate")
    if oar is None or oar == -1:
        oar_s = 0.55  # no history → neutral
    else:
        oar_s = oar

    # Profile completeness
    pc = (sig.get("profile_completeness_score") or 70) / 100

    # Verified signals (trust)
    trust_s = 0.5 * int(sig.get("verified_email", False)) + \
               0.5 * int(sig.get("verified_phone", False))

    avail = (
        0.22 * recency_s
        + 0.14 * open_s
        + 0.20 * rr_s
        + 0.10 * rt_s
        + 0.14 * notice_s
        + 0.08 * icr_s
        + 0.05 * oar_s
        + 0.04 * pc
        + 0.03 * trust_s
    )
    return max(0.0, min(avail, 1.0))


def skills_depth(cand: dict, text: str) -> float:
    """
    Skills depth 0-1:
    - Core skill proficiency & duration
    - Skill assessment scores on relevant skills
    - Endorsements
    - GitHub activity
    """
    skills = cand.get("skills", [])
    sig = cand.get("redrob_signals", {})

    prof_weights = {"advanced": 1.0, "intermediate": 0.6, "beginner": 0.25}

    # Core relevant skills
    relevant_skills = []
    for s in skills:
        name = s.get("name", "").lower()
        if count_kw(" " + name + " ", MUST_HAVE_KW) > 0 or count_kw(name, [
            "nlp", "ml", "ai", "deep learning", "neural", "data science",
            "recommender", "search", "ranking",
        ]) > 0:
            prof = prof_weights.get(s.get("proficiency", "beginner"), 0.25)
            dur = min((s.get("duration_months") or 0) / 30, 1.0)
            end = min((s.get("endorsements") or 0) / 25, 1.0)
            relevant_skills.append(0.5 * prof + 0.3 * dur + 0.2 * end)

    if relevant_skills:
        avg_skill = sum(relevant_skills) / len(relevant_skills)
        breadth = min(len(relevant_skills) / 5.0, 1.0)
        skill_s = 0.6 * avg_skill + 0.4 * breadth
    else:
        skill_s = 0.0

    # Skill assessment scores (per-skill)
    assessments = sig.get("skill_assessment_scores") or {}
    rel_assessments = []
    for name, score in assessments.items():
        if count_kw(name.lower(), MUST_HAVE_KW + ["ml", "nlp", "deep learning"]) > 0:
            rel_assessments.append(score / 100.0)
    assessment_s = sum(rel_assessments) / len(rel_assessments) if rel_assessments else 0.5

    # GitHub
    gh = sig.get("github_activity_score")
    if gh is None or gh == -1:
        gh_s = 0.25
    else:
        gh_s = gh / 100.0

    depth = 0.55 * skill_s + 0.30 * assessment_s + 0.15 * gh_s
    return max(0.0, min(depth, 1.0))


def location_logistics(cand: dict) -> float:
    """Location and work-mode alignment."""
    p = cand.get("profile", {})
    sig = cand.get("redrob_signals", {})

    loc = (p.get("location") or "").lower()
    country = (p.get("country") or "").lower()

    if any(c in loc for c in PREFERRED_CITIES):
        loc_s = 1.0
    elif "india" in country or "india" in loc:
        loc_s = 0.65
    elif sig.get("willing_to_relocate"):
        loc_s = 0.50
    else:
        loc_s = 0.15

    relocate_bonus = 0.1 if sig.get("willing_to_relocate") else 0.0

    mode = (sig.get("preferred_work_mode") or "hybrid").lower()
    mode_s = 1.0 if mode in ("hybrid", "flexible", "onsite") else 0.35

    return max(0.0, min(0.60 * loc_s + 0.10 * relocate_bonus + 0.30 * mode_s, 1.0))


# ─── COMPOSITE & REASONING ───────────────────────────────────────────────────

WEIGHTS = [
    ("role_fit",    0.40),
    ("experience",  0.20),
    ("availability",0.20),
    ("skills_depth",0.15),
    ("location",    0.05),
]


def score_candidate(cand: dict) -> tuple[float, dict]:
    text = build_text(cand)
    comps = {
        "role_fit":     role_fit(cand, text),
        "experience":   experience(cand, text),
        "availability": availability(cand),
        "skills_depth": skills_depth(cand, text),
        "location":     location_logistics(cand),
    }
    total = sum(w * comps[k] for k, w in WEIGHTS)
    return round(total, 6), comps


def generate_reasoning(cand: dict, comps: dict) -> str:
    p = cand.get("profile", {})
    sig = cand.get("redrob_signals", {})

    title = p.get("current_title", "N/A")
    yoe = p.get("years_of_experience", 0)
    loc = p.get("location", "Unknown")
    company = p.get("current_company", "")

    text = build_text(cand).lower()

    # Find top matching must-have keywords
    found = [kw for kw in MUST_HAVE_KW if kw in text]
    # Deduplicate similar ones
    seen_stems = set()
    deduped = []
    for kw in found:
        stem = kw[:6]
        if stem not in seen_stems:
            deduped.append(kw)
            seen_stems.add(stem)
    key_kws = deduped[:4]

    parts = []
    # Identity
    desc = f"{yoe:.1f}yr {title}"
    if company:
        desc += f" ({company})"
    parts.append(desc)

    # Role alignment
    if key_kws:
        parts.append(f"key matches: {', '.join(key_kws)}")

    # Availability signals
    rr = sig.get("recruiter_response_rate", 0) or 0
    notice = sig.get("notice_period_days", 60) or 60
    open_flag = sig.get("open_to_work_flag", False)
    last_active = days_since(sig.get("last_active_date", ""))

    avail_parts = []
    if open_flag:
        avail_parts.append("open to work")
    if last_active < 30:
        avail_parts.append(f"active {last_active}d ago")
    elif last_active > 120:
        avail_parts.append(f"inactive {last_active}d — risk")
    if rr >= 0.65:
        avail_parts.append(f"response rate {rr:.0%}")
    elif rr < 0.25:
        avail_parts.append(f"low response {rr:.0%}")
    if notice <= 30:
        avail_parts.append(f"notice ≤30d")
    elif notice > 90:
        avail_parts.append(f"notice {notice}d — concern")
    if avail_parts:
        parts.append("; ".join(avail_parts))

    # Location
    loc_lower = loc.lower()
    if any(c in loc_lower for c in PREFERRED_CITIES):
        parts.append(f"{loc} (preferred city)")
    elif sig.get("willing_to_relocate"):
        parts.append(f"relocating from {loc}")

    # Weakness flags
    flags = []
    if comps["role_fit"] < 0.30:
        flags.append("weak JD alignment")
    if comps["experience"] < 0.35:
        flags.append("experience gap")
    if comps["availability"] < 0.35:
        flags.append("availability concern")
    if flags:
        parts.append("flags: " + ", ".join(flags))

    return "; ".join(parts)


# ─── MAIN ────────────────────────────────────────────────────────────────────

def main():
    import time
    t0 = time.time()

    data_dir = (
        "/home/claude/challenge_data/"
        "[PUB] India_runs_data_and_ai_challenge/"
        "India_runs_data_and_ai_challenge"
    )
    candidates_path = f"{data_dir}/candidates.jsonl"
    output_path = "/mnt/user-data/outputs/submission.csv"

    print("Streaming 100K candidates through multi-signal ranker...")

    # Use a min-heap to track top-100 efficiently (O(N log 100))
    # Heap entries: (score, tiebreaker_str, candidate_dict, components_dict)
    heap = []  # min-heap
    TOPK = 100
    count = 0

    with open(candidates_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            cand = json.loads(line)
            score, comps = score_candidate(cand)
            cid = cand["candidate_id"]

            entry = (score, cid, cand, comps)
            if len(heap) < TOPK:
                heapq.heappush(heap, entry)
            elif score > heap[0][0]:
                heapq.heapreplace(heap, entry)
            count += 1

    print(f"Scored {count:,} candidates in {time.time()-t0:.1f}s")

    # Sort descending, stable secondary by candidate_id ascending (numeric)
    def cid_num(cid):
        import re
        m = re.search(r"(\d+)", cid)
        return int(m.group(1)) if m else 0

    ranked = sorted(heap, key=lambda x: (-x[0], cid_num(x[1])))

    # Enforce non-increasing scores
    prev_score = ranked[0][0]
    final_scores = []
    for entry in ranked:
        s = min(entry[0], prev_score)
        final_scores.append(s)
        prev_score = s

    # Write output
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for rank_i, (entry, score_out) in enumerate(zip(ranked, final_scores), 1):
            _, cid, cand, comps = entry
            reasoning = generate_reasoning(cand, comps)
            writer.writerow([cid, rank_i, f"{score_out:.4f}", reasoning])

    elapsed = time.time() - t0
    print(f"\n✓ Finished in {elapsed:.1f}s  |  Output → {output_path}")
    print(f"\n{'─'*70}")
    print(f"{'Rank':>4}  {'Score':>6}  {'Candidate':12}  {'RF':>5} {'EX':>5} {'AV':>5} {'SK':>5} {'LO':>5}  Title")
    print(f"{'─'*70}")
    for rank_i, (entry, score_out) in enumerate(zip(ranked[:15], final_scores[:15]), 1):
        _, cid, cand, comps = entry
        p = cand["profile"]
        t = p.get("current_title", "?")[:22]
        print(
            f"{rank_i:>4}  {score_out:.4f}  {cid}  "
            f"{comps['role_fit']:.3f} {comps['experience']:.3f} "
            f"{comps['availability']:.3f} {comps['skills_depth']:.3f} "
            f"{comps['location']:.3f}  {t}"
        )


if __name__ == "__main__":
    main()
