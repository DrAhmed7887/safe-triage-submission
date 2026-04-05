# SAFE-Triage: Hybrid Deterministic-AI Emergency Triage with Arabic Dialect Support

![Cover](docs/triagegeist_cover.png)

**The first MIMIC-IV-benchmarked triage system to support Arabic input, including Egyptian colloquial dialect.**

> AI Extracts. Rules Decide. Humans Confirm.

---

## Key Results

| Benchmark | Cases | Exact Match | Critical Under-Triage | Within-1 |
|-----------|------:|------------:|----------------------:|---------:|
| **MIETIC** (primary) | 36 | **97.2%** | **0%** | 100% |
| **MIETIC Arabic** | 36 | **97.2%** | **0%** | 100% |
| **KTAS External** | 1,262 | 36.8% | 1.4% | 81.5% |
| **NHAMCS** | 10,495 | ~40% | 7.9% | -- |

**Zero critical under-triage on both English and Arabic benchmarks.**

## Architecture

```
Patient Complaint (Arabic/English)
        |
        v
+-------------------+
| Layer 1: AI       |  Gemini 2.5-Flash / Gemma 4 E4B-IT
| Feature Extraction|  -> 1 of 38 symptom categories
+-------------------+
        |
        v
+-------------------+
| Layer 2: Rules    |  NEWS2 (RCP 2017) + ESI v5 (AHRQ)
| Deterministic     |  Safety floors, age modifiers
+-------------------+
        |
        v
+-------------------+
| Layer 3: Human    |  Physician dashboard
| Confirmation      |  Accept or override
+-------------------+
        |
        v
+-------------------+
| Async QA          |  MedGemma 4B-IT batch review
+-------------------+
```

**Design principle:** The AI layer can only *classify* -- it cannot assign acuity levels. Deterministic rules always override AI output. Over-triage is explicitly preferred over under-triage.

## Arabic / Egyptian Dialect NLP

SAFE-Triage maintains **1,858 curated Arabic medical keywords** across three registers:

- **MSA (Modern Standard Arabic):** Formal medical terminology
- **Egyptian colloquial dialect:** How patients describe symptoms at triage
- **Hybrid clinical shorthand:** Used by Egyptian nurses in documentation

Examples:
| Egyptian Dialect | English | Category |
|-----------------|---------|----------|
| وشه مايل | "his face is tilted" (facial droop) | Stroke |
| مش قادر اتكلم | "cannot speak" | Stroke |
| سخونية | fever (colloquial) | Fever |
| بيلف عليه | "spinning on him" (dizziness) | Altered Consciousness |

Critical safety signals (stroke FAST, chest pain, hemorrhage) have dedicated Arabic keyword sets that trigger safety floors regardless of AI extraction success.

## Repository Structure

```
safe-triage-submission/
  README.md                  # This file
  ARCHITECTURE.md            # System architecture deep dive
  notebooks/
    triagegeist_notebook.ipynb  # Kaggle competition notebook
  docs/
    triagegeist_writeup.md      # 2,000-word competition writeup
    triagegeist_cover.png       # Cover image (560x280)
  engine/                       # Sanitized deterministic engine
    news2_calculator.py         # NEWS2 scoring (RCP 2017)
    esi_v5_engine.py            # ESI v5 protocol (AHRQ)
    arabic_keywords.py          # Arabic keyword showcase
  examples/
    demo_triage.py              # Interactive demo
  LICENSE                       # Apache 2.0
```

## Quick Start

```bash
git clone https://github.com/ahmedzayed/safe-triage-submission.git
cd safe-triage-submission
python examples/demo_triage.py
```

No cloud services, GPU, or API keys required. The deterministic engine runs fully offline.

## Tech Stack

- **Backend:** FastAPI + Python (Google Cloud Run)
- **Frontend:** React + Vite (Firebase Hosting)
- **AI Models:** Gemini 2.5-Flash (primary), Gemma 4 E4B-IT (open-weight backup), MedGemma 4B-IT (async QA)
- **Deployment:** Vertex AI Model Garden with scale-to-zero
- **Terminology:** 6,370 SNOMED-CT concepts with ICD-10 cross-references
- **Benchmarks:** 4 datasets, 11,829 total cases

## Safety Floors

Hard constraints that cannot be overridden by the AI layer:

- Life-threatening conditions locked to **ESI-1** (cardiac arrest, anaphylaxis, status epilepticus, etc.)
- High-risk presentations cannot go below **ESI-2** (chest pain cardiac, stroke FAST+, active hemorrhage)
- Low AI confidence (< 0.70) triggers automatic escalation
- Missing vitals (>= 4 parameters) cap at **ESI-3**

## Compliance

GAHAR (Egyptian Hospital Accreditation), ESI v5 (AHRQ), NEWS2 (RCP 2017), SNOMED-CT, ICD-10, CITI Program ethics certification.

## License

Apache 2.0. See [LICENSE](LICENSE).

---

*SAFE-Triage is a capstone thesis project at the American University in Cairo, AI & Business program. Designed as clinical decision support -- does not replace physician judgment.*
