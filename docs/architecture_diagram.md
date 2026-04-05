# SAFE-Triage Architecture Diagram

```
                    SAFE-Triage System Architecture
                    ================================

    Patient Input (Arabic / English)
    ================================
    Chief Complaint: "صدري بيضغط عليا"    Vitals: HR=110, SpO2=94
    (My chest is pressing on me)           SBP=90, RR=22, Temp=37.0

            |                                       |
            v                                       v
    +------------------+                 +------------------+
    |   LAYER 1: AI    |                 |   NEWS2 ENGINE   |
    |   EXTRACTION     |                 |   (Deterministic)|
    |                  |                 |                  |
    | Gemini 2.5-Flash |                 | 7 vital sign     |
    | (primary)        |                 | parameters scored|
    |        or        |                 | per RCP 2017     |
    | Gemma 4 E4B-IT   |                 | lookup tables    |
    | (open-weight)    |                 |                  |
    |                  |                 | Score: 11        |
    | Output:          |                 | Risk:  HIGH      |
    | Category =       |                 +------------------+
    | chest_pain_      |                          |
    | cardiac          |                          |
    | Confidence: 0.92 |                          |
    +------------------+                          |
            |                                     |
            v                                     v
    +=======================================================+
    |              LAYER 2: DETERMINISTIC RULES              |
    |                                                        |
    |  ESI v5 Two-Stage Algorithm (AHRQ, 2011)              |
    |  ---------------------------------------------------- |
    |                                                        |
    |  Stage 1: Life Threat Check                            |
    |    - cardiac_arrest -> ESI-1 (LOCKED)                  |
    |    - chest_pain_cardiac -> ESI-2 (FLOOR)               |
    |    - stroke_symptoms -> ESI-2 (FLOOR)                  |
    |    + 20 more life-threat categories                    |
    |                                                        |
    |  Stage 2: Resource + NEWS2 Integration                 |
    |    - Category ESI:  chest_pain_cardiac -> L2           |
    |    - NEWS2 Floor:   Score 11 (HIGH) -> L2              |
    |    - Final:         min(L2, L2) = ESI-2                |
    |                                                        |
    |  Safety Floors Applied:                                |
    |    [x] HIGH_RISK:chest_pain_cardiac -> ESI-2           |
    |    [x] ELDERLY_ESCALATION (age >= 65)                  |
    |    [x] LOW_CONFIDENCE(<0.70) -> escalate               |
    |    [x] MISSING_VITALS(>=4) -> cap ESI-3                |
    |                                                        |
    +=======================================================+
            |
            v
    +------------------+
    |   LAYER 3:       |
    |   HUMAN          |
    |   CONFIRMATION   |
    |                  |
    | Physician sees:  |
    | - ESI-2 rec.     |
    | - Full audit     |
    |   trail          |
    | - NEWS2 scores   |
    | - Safety floors  |
    | - Alerts         |
    |                  |
    | Can ACCEPT or    |
    | OVERRIDE         |
    +------------------+
            |
            v
    +------------------+
    |   ASYNC QA       |
    |   (MedGemma      |
    |    4B-IT)        |
    |                  |
    | Batch review of  |
    | completed cases  |
    | Flags potential  |
    | under-triage     |
    +------------------+


    Arabic NLP Pipeline
    ===================

    Patient says: "وشي مايل ومش قادر اتكلم"
                  (My face is drooping and I can't speak)

    +-------------------------------------------------------+
    |  1. Arabic-Aware Normalization                        |
    |     - Hamza flattening (أ/إ/آ -> ا)                   |
    |     - Alef-maqsura normalization (ى -> ي)             |
    |     - Whitespace normalization                        |
    |                                                       |
    |  2. Negation Stripping                                |
    |     - "بينفي" / "مفيش" / "مش عنده" detected          |
    |     - Negated symptoms excluded from matching         |
    |                                                       |
    |  3. Keyword Matching (1,858 terms)                    |
    |     - MSA medical terms                               |
    |     - Egyptian dialect variants                       |
    |     - Clinical shorthand hybrids                      |
    |     Match: "وشي مايل" -> stroke_symptoms (FAST)       |
    |     Match: "مش قادر اتكلم" -> stroke_symptoms (FAST)  |
    |                                                       |
    |  4. Safety Signal Detection                           |
    |     - Stroke FAST criteria: FACE + SPEECH triggered   |
    |     - Bypasses AI, locks ESI-2 floor                  |
    +-------------------------------------------------------+


    Model Stack
    ===========

    +-------------------+--------------------+------------------+
    | Model             | Role               | Deployment       |
    +-------------------+--------------------+------------------+
    | Gemini 2.5-Flash  | Primary extraction | Vertex AI API    |
    | Gemma 4 E4B-IT    | Backup extraction  | Vertex AI (L4)   |
    | MedGemma 4B-IT    | Async QA review    | Vertex AI (L4)   |
    +-------------------+--------------------+------------------+

    All models constrained to classification output only.
    No model can assign or modify ESI levels directly.
```
