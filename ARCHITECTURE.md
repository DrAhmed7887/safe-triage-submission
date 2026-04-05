# SAFE-Triage System Architecture

## Design Philosophy

**"AI Extracts, Rules Decide, Humans Confirm"**

The system deliberately constrains AI to a classification role. A language model never assigns an acuity level directly. This design choice makes the system auditable, deterministic, and safe -- false-positive escalations are recoverable; false-negative de-escalations may not be.

## Three-Layer Architecture

### Layer 1: AI Feature Extraction

The patient's chief complaint (Arabic or English) is processed by one of two AI models:

- **Gemini 2.5-Flash** (primary): Low-latency API via Vertex AI
- **Gemma 4 E4B-IT** (backup): Open-weight, deployable on a single L4 GPU for privacy-sensitive hospitals

The AI performs two constrained tasks:
1. Map free-text complaint to one of **38 predefined symptom categories**
2. Extract structured features: SNOMED-CT codes, body system, severity, onset, red flags

The output is schema-validated. Any field outside the allowed vocabulary is rejected.

### Layer 2: Deterministic Rules

Two validated clinical scoring systems run independently:

**NEWS2** (Royal College of Physicians, 2017):
- 7 vital sign parameters: HR, RR, SpO2, SBP, Temperature, Consciousness, Supplemental O2
- Maps to clinical risk: Low / Low-Medium / Medium / High
- Any single parameter scoring 3 triggers HIGH risk

**ESI v5** (AHRQ):
- Stage 1: Life threat detection and high-risk presentation check
- Stage 2: Resource consumption estimation (ESI-3 through ESI-5)

The final ESI level is the *more urgent* of:
- Complaint-derived level
- NEWS2-derived level

After applying:
- Age modifiers (pediatric < 3 years, elderly >= 65 years)
- Safety floor rules

### Layer 3: Human Confirmation

Physician dashboard presents:
- Recommended ESI level
- Full decision audit trail
- NEWS2 parameter breakdown
- Safety floors triggered
- Missing vital alerts

The physician can accept or override. Deterministic rules always take precedence over AI output.

### Async Quality Assurance

MedGemma 4B-IT (Vertex AI Model Garden) runs batch review on completed triage cases, flagging potential under-triage for retrospective audit.

## Safety Floor System

Hard constraints enforced at the rule layer:

| Condition | Floor | Examples |
|-----------|-------|---------|
| Life-threatening | ESI-1 | Cardiac arrest, anaphylaxis, status epilepticus, tension pneumothorax |
| High-risk | ESI-2 | Chest pain cardiac, stroke FAST+, active hemorrhage, sepsis |
| Low AI confidence (< 0.70) | +1 escalation | Any category with uncertain extraction |
| Missing vitals (>= 4) | ESI-3 cap | Prevents false reassurance from incomplete data |

Over-triage is explicitly preferred throughout the rule set.

## Arabic NLP Pipeline

### Three-Register Lexicon (1,858 keywords)

1. **Modern Standard Arabic (MSA)**: Formal medical terminology from Egyptian medical education
2. **Egyptian colloquial dialect**: How patients describe symptoms at triage
3. **Hybrid clinical shorthand**: Arabic-English mix used by Egyptian nurses

### Integration Points

**Deterministic engine**: Pre-compiled regex patterns with Arabic-aware normalization:
- Hamza flattening
- Alef-maqsura normalization
- Arabic negation stripping (مفيش / مش عنده / بينفي)

**AI extraction prompt**: Bilingual category descriptions so the language model maps Egyptian dialect to standardized categories.

**Safety signal keywords**: Dedicated Arabic keyword sets for stroke (FAST), chest pain, altered consciousness, and hemorrhage -- trigger safety floors independently of AI extraction.

## Deployment Architecture

```
                    Firebase Hosting
                         |
                    React Frontend
                         |
                    Cloud Run (FastAPI)
                    /    |    \
          Gemini API  Gemma 4  MedGemma
          (primary)  (backup)  (async QA)
              |         |          |
          Vertex AI  Vertex AI  Vertex AI
          (API)      (L4 GPU)  (L4 GPU)
                     scale-0   scale-0
```

- **Scale-to-zero**: GPU endpoints cost $0/hr when idle, ~$1.19/hr when active
- **Budget guard**: Hard stop at $950, auto-undeploys all endpoints
- **Offline fallback**: Deterministic engine + keyword matching runs without any AI model

## Data Flow

```
Input: "وشه مايل ومش قادر اتكلم" (Egyptian: "his face is tilted and can't speak")
  |
  +-> Arabic keyword match: stroke_cva (safety signal)
  +-> AI extraction: stroke_cva (confidence: 0.95)
  |
  +-> NEWS2 calculation from vitals -> score, risk level
  +-> ESI assignment from category -> ESI-1 (life-threat: stroke)
  +-> Safety floor check -> ESI-1 confirmed
  +-> Age modifier check -> elderly >= 65 -> no downgrade allowed
  |
Output: ESI-1, NEWS2=X, decision_path=[...], safety_floors=["life_threat_stroke"]
```

## Terminology and Compliance

- **6,370 SNOMED-CT concepts** with ICD-10 cross-references
- **GAHAR compliance** (Egyptian Hospital Accreditation Program)
- Full audit trail for every triage decision
- Documented decision rationale per accreditation requirements
