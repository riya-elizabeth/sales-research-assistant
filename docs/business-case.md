# Project Scope: AI Sales/CRM Research Assistant
### An Engineering Case Study in Right-Sizing AI Architecture

---

## 1. Business Problem

Sales Development Reps (SDRs) spend significant time — often 15–30 minutes per prospect — researching a company before outreach: digging through news, the company website, and any existing CRM notes. Despite this effort, the resulting talking points are often generic, outdated, or inconsistent from rep to rep. At a startup, this problem is amplified: SDRs need to move through a high volume of leads quickly to find product-market fit and early traction, so time spent on manual research is time not spent on outreach volume.

## 2. Business Question

Can an AI system generate accurate, personalized outreach talking points *faster* than manual research — and if so, **how much architectural sophistication is actually needed** to make those talking points trustworthy enough for an SDR to use without re-verifying them?

## 3. Target User (Phase 1)

**Persona: SDR (Sales Development Rep)** at an early-stage startup doing outbound prospecting.

Why this persona first:
- Startups seeking new clients operate in volume-and-velocity mode — many leads, fast qualification, limited time per prospect.
- Speed and cost matter more than exhaustive personalization at this stage.
- This makes the trade-off analysis sharper: it's easy to see when a more advanced tier is genuinely overkill for this use case.

*(Phase 2 — see Section 8 — extends this to the AE/Account Executive persona, where accuracy and depth are prioritized over speed.)*

## 4. Success Criteria

| Dimension | What we're measuring |
|---|---|
| **Speed** | Time-to-prep per prospect, vs. manual research baseline |
| **Accuracy / Faithfulness** | No hallucinated facts a rep could repeat to a prospect |
| **Cost** | $ per prospect researched (scales with rep count & call volume) |
| **Trust** | Would an SDR actually use this output without double-checking it? |

## 5. Approach: Three Tiers, One Problem

Rather than building a single solution, this project builds **three architectures for the same problem**, then compares them head-to-head on the same eval set.

### Tier 1 — Baseline
- Single-shot LLM call using only the model's parametric knowledge
- No retrieval, no grounding, no citations
- **Hypothesis**: fast and cheap, but prone to hallucination and staleness

### Tier 2 — Production-Ready
- Grounded RAG pipeline: retrieval over mock CRM notes + live web search
- Chunking, embeddings, vector store, source citations attached to output
- **Hypothesis**: this is the likely "sweet spot" tier for an SDR — grounded and verifiable, while still fast enough for high-volume use

### Tier 3 — Advanced
- Multi-agent orchestration (LangGraph): a research agent, a drafting agent, and a compliance/tone agent working together
- Produces a full outreach draft, not just talking points
- **Hypothesis**: meaningfully more capable output, but likely at a latency/cost premium that may not be justified for high-volume SDR use — this is the tier most likely to demonstrate *over-engineering*

## 6. Evaluation Plan

- **Fixed eval set**: 5–10 test companies, run identically through all three tiers (apples-to-apples comparison)
- **Metrics tracked per tier**: average latency, average cost per call, a hand-graded faithfulness/accuracy rubric (1–5 scale), and qualitative system complexity (# of services/LLM calls/moving parts)
- **Output**: a comparison table + written analysis of where each tier over- or under-delivers relative to the SDR's actual needs

## 7. Deliverables

- Working code for all three tiers
- `business-case.md` — the framing above, refined
- `architecture.md` — diagrams and design rationale per tier
- `results.md` — comparison table + the core engineering judgment write-up
- Top-level `README.md` summarizing the whole case study

## 8. Tech Stack & Alternatives Considered

| Layer | Choice | Why |
|---|---|---|
| LLM | Claude API (Anthropic) | Matches resume experience; avoids extra account setup |
| Embeddings | `all-MiniLM-L6-v2` (local, `sentence-transformers`) | Free, no external API dependency, keeps inference cost near-zero |
| Vector store | Chroma | Lightweight, in-process/on-disk, no external service — fits self-contained HF Spaces deployment |
| Retrieval glue | LangChain | Standard tooling matching resume; used only in production/advanced tiers where it earns its keep (not in baseline, which is a single raw API call) |
| Orchestration (advanced tier) | LangGraph | Explicit state machine between agents; supports conditional routing and bounded revision loops |
| Deployment | Gradio on Hugging Face Spaces | Free hosting, standard in AI/ML hiring contexts, supports a side-by-side tier comparison demo |

**Alternatives considered and why they weren't used (v1):**
- **Redis / RediSearch** — genuinely used in production RAG systems, but requires a hosted instance, which adds an external dependency and a potential failure point for a free, self-contained public demo. Noted here as the natural next step if this were deployed at real scale.
- **FAISS** — a legitimate, arguably more research-standard alternative to Chroma for vector search. Lower-level (pure vector search, no built-in metadata/storage layer) versus Chroma's higher-level, faster-to-build interface. At this project's scale (7 eval companies, a handful of short notes each), the lower-level control FAISS offers isn't needed — Chroma reaches the same result faster to build and maintain.
- **Azure AI Search / Azure OpenAI** — relevant for enterprise/Microsoft-stack-heavy environments, but adds cost and account setup friction that works against the goal of an instantly runnable, free public demo.

**The underlying principle**: the stack was chosen to keep the system free, self-contained, and easy for anyone to clone and run — not because these are the "best" tools available, but because they were the right-sized tools for a project meant to be evaluated by a recruiter or interviewer with zero setup friction. Where a production deployment would reasonably call for something heavier (Redis, a managed vector DB, Azure infra), that trade-off is named explicitly rather than ignored.

## 9. Phase 2 (Future Extension): AE Persona

Once the SDR-focused case study is complete, extend the **production tier** (not all three) to reflect an AE (Account Executive) persona:
- Deeper retrieval (more sources, less aggressive limits)
- Optional compliance/tone check step
- Willingness to trade latency for accuracy on high-stakes prep

Compare the SDR-tuned vs. AE-tuned configuration on the same eval companies, and document what changed and why — reinforcing the core thesis that the "right" architecture depends on who the system is built for.

## 10. Explicitly Out of Scope (v1)

- Real CRM integration (use a small synthetic/mock dataset instead)
- Production-grade auth, deployment, or scaling infrastructure
- UI polish beyond what's needed to demo the outputs
- Building the AE extension before the SDR case study is complete

---

*This project uses a fictionalized/anonymized business context inspired by general early-stage startup sales motions. No real company or internal data is used.*
