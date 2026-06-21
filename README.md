# Redrob Hackathon — Intelligent Candidate Ranking System

**Challenge:** India Runs Data & AI Challenge — Intelligent Candidate Discovery & Ranking  
**Task:** Rank 100 best-fit candidates from a 100K pool for the Senior AI Engineer JD

---

## Architecture

```
candidates.jsonl (100K)
        │
        ▼
  build_text()           ← compact text blob per candidate
        │
        ▼
  Multi-Signal Scorer    ← 5 weighted components
  ┌─────────────────────────────────────────────────────────┐
  │  role_fit       (40%)  keyword match + skills alignment  │
  │  experience     (20%)  YOE, product co., title, prod.   │
  │  availability   (20%)  platform engagement, notice, RR  │
  │  skills_depth   (15%)  proficiency, assessments, GitHub  │
  │  location       (5%)   city match, relocation, mode     │
  └─────────────────────────────────────────────────────────┘
        │
        ▼
  Min-Heap (top-100)     ← O(N log 100) streaming
        │
        ▼
  submission.csv         ← ranked, validated
```

## Design Decisions

### Why not per-candidate LLM calls?
The submission spec prohibits calling hosted LLM APIs during the ranking step, and a 5-minute CPU-only budget makes per-candidate calls impossible at 100K scale. We designed a fast deterministic scorer instead (~32 seconds total).

### Why not BM25 as primary ranker?
BM25 scores well for keyword overlap but ignores:
- Behavioral availability (a perfect-on-paper candidate with 5% response rate is practically unhireable)
- Career trajectory quality (product company vs consulting)
- The JD's explicit disqualifier signals

We use BM25-inspired keyword matching as the role_fit signal but combine it with four other signal groups.

### Scoring framework

#### role_fit (40%)
- **Keyword coverage** (55%): exponential coverage over 35 must-have terms (embeddings, vector DB, RAG, NDCG, fine-tuning, etc.). Diminishing returns — penalizes keyword stuffers.
- **Explicit skills alignment** (30%): same keywords checked against the `skills` array, not just text.
- **Nice-to-have bonus** (15%): LTR, XGBoost, MLOps, open-source, etc.
- **Disqualifiers**: CV/speech-only backgrounds without NLP/IR crossover: -0.20-0.60. Consulting-only career (TCS, Infosys, etc.): -0.30.

#### experience (20%)
- **YOE** (35%): sweet spot 5–9, peak at 7 years (center of JD range)
- **Product company fraction** (25%): months at product vs consulting companies
- **Title match** (20%): strong titles (ML/AI/NLP engineer, Applied Scientist) vs moderate vs unrelated
- **Career stability** (10%): average tenure < 18 months penalized
- **Production evidence** (10%): keywords like "shipped", "deployed", "serving" in descriptions

#### availability (20%)
Directly implements the JD's own guidance: *"A perfect-on-paper candidate who hasn't logged in for 6 months and has a 5% response rate is not actually available."*
- **Recency** (22%): days since last_active_date — steep decay after 60 days
- **Recruiter response rate** (20%): most predictive signal for actual hirability
- **Open to work flag** (14%)
- **Response time** (10%): avg_response_time_hours, <24h preferred
- **Notice period** (14%): ≤30 days gets 0.9, >90 days gets 0.15
- **Interview completion** (8%), offer acceptance (5%), profile completeness (4%), verification (3%)

#### skills_depth (15%)
- **Relevant skill quality** (55%): proficiency × duration × endorsements for NLP/IR/ML skills
- **Skill assessment scores** (30%): Redrob's per-skill assessment for relevant domains
- **GitHub activity** (15%): gh score, -1 treated as 0.25 (neutral, no GitHub linked)

#### location (5%)
- Preferred cities (Noida, Pune, Bengaluru, Gurgaon, Hyderabad, Mumbai): 1.0
- India elsewhere: 0.65
- Willing to relocate: +0.10 bonus
- Work mode: hybrid/flexible/onsite: 1.0, remote: 0.35

## Runtime Characteristics

| Metric | Value |
|--------|-------|
| Candidates processed | 100,000 |
| Wall time | ~32 seconds |
| Memory peak | < 200 MB |
| GPU required | No |
| External API calls | None |
| Python version | 3.10+ |

## Usage

```bash
pip install rank-bm25
python3 ranker.py
```

Output: `/mnt/user-data/outputs/submission.csv` (or modify `output_path` in `main()`)

## Validation

```bash
python3 validate_submission.py submission.csv
# → Submission is valid.
```

## Key Insight: Why Keyword Matching Alone Fails

The JD explicitly warns: *"A Tier 5 candidate may not use 'RAG' or 'Pinecone' but if their career history shows they built a recommendation system at a product company, they're a fit."*

Our `experience` component captures this: a candidate whose career history shows production deployment of search/recommendation systems at product companies scores well even if their skills section doesn't list exact buzzwords.

Conversely, *"A candidate who has all AI keywords in skills but whose title is 'Marketing Manager' is not a fit."* Our `experience` title_match component handles this — a Marketing Manager scores 0.25 on title regardless of skills.
