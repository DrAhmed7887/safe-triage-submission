"""
Arabic Medical Keywords Showcase
=================================

A curated sample of SAFE-Triage's 1,858 Arabic medical keywords spanning
three registers: Modern Standard Arabic (MSA), Egyptian colloquial dialect,
and hybrid clinical shorthand.

This is the system's primary differentiator -- no other MIMIC-IV-benchmarked
triage system handles Arabic input, let alone Egyptian dialect.
"""

from __future__ import annotations


# Representative sample organized by clinical domain.
# Full production lexicon contains 1,858 entries with SNOMED-CT mappings.

ARABIC_KEYWORD_SAMPLES: dict[str, list[dict[str, str]]] = {
    "chest_pain_cardiac": [
        {"ar": "ألم في الصدر", "en": "chest pain", "register": "MSA"},
        {"ar": "وجع في صدره", "en": "pain in his chest", "register": "Egyptian"},
        {"ar": "صدري بيوجعني", "en": "my chest hurts", "register": "Egyptian"},
        {"ar": "حاسس بضغط على صدري", "en": "feeling pressure on my chest", "register": "Egyptian"},
    ],
    "stroke_fast": [
        {"ar": "سكتة دماغية", "en": "stroke", "register": "MSA"},
        {"ar": "وشه مايل", "en": "his face is tilted (facial droop)", "register": "Egyptian"},
        {"ar": "مش قادر اتكلم", "en": "cannot speak", "register": "Egyptian"},
        {"ar": "إيده مبتتحركش", "en": "his hand won't move", "register": "Egyptian"},
        {"ar": "رجله وقعت منه", "en": "his leg gave out", "register": "Egyptian"},
    ],
    "respiratory_distress": [
        {"ar": "ضيق تنفس", "en": "dyspnea", "register": "MSA"},
        {"ar": "مش قادر اتنفس", "en": "cannot breathe", "register": "Egyptian"},
        {"ar": "بيتنهج", "en": "panting/gasping", "register": "Egyptian"},
        {"ar": "نفسه ضيق", "en": "short of breath", "register": "Egyptian"},
    ],
    "altered_consciousness": [
        {"ar": "فقدان الوعي", "en": "loss of consciousness", "register": "MSA"},
        {"ar": "مش فايق", "en": "not alert", "register": "Egyptian"},
        {"ar": "بيغيب عن الوعي", "en": "losing consciousness", "register": "Egyptian"},
        {"ar": "بيلف عليه", "en": "feels dizzy (spinning on him)", "register": "Egyptian"},
    ],
    "fever": [
        {"ar": "حمى", "en": "fever", "register": "MSA"},
        {"ar": "سخونية", "en": "fever (colloquial)", "register": "Egyptian"},
        {"ar": "حرارته عالية", "en": "his temperature is high", "register": "Egyptian"},
    ],
    "hemorrhage": [
        {"ar": "نزيف", "en": "hemorrhage/bleeding", "register": "MSA"},
        {"ar": "بينزف كتير", "en": "bleeding a lot", "register": "Egyptian"},
        {"ar": "الدم مش بيوقف", "en": "the blood won't stop", "register": "Egyptian"},
    ],
    "abdominal_pain": [
        {"ar": "ألم بطني", "en": "abdominal pain", "register": "MSA"},
        {"ar": "بطني بتوجعني", "en": "my stomach hurts", "register": "Egyptian"},
        {"ar": "وجع في بطنه", "en": "pain in his belly", "register": "Egyptian"},
    ],
    "negation_patterns": [
        {"ar": "مفيش ألم", "en": "no pain (negation: mafīsh)", "register": "Egyptian"},
        {"ar": "مش عنده سخونية", "en": "doesn't have fever", "register": "Egyptian"},
        {"ar": "بينفي أي وجع", "en": "denies any pain", "register": "Egyptian"},
    ],
}


def get_keyword_stats() -> dict[str, int]:
    """Return counts for the sample keyword set."""
    total = sum(len(v) for v in ARABIC_KEYWORD_SAMPLES.values())
    egyptian = sum(
        1
        for entries in ARABIC_KEYWORD_SAMPLES.values()
        for e in entries
        if e["register"] == "Egyptian"
    )
    msa = sum(
        1
        for entries in ARABIC_KEYWORD_SAMPLES.values()
        for e in entries
        if e["register"] == "MSA"
    )
    return {
        "total_sample": total,
        "egyptian_dialect": egyptian,
        "msa_formal": msa,
        "categories": len(ARABIC_KEYWORD_SAMPLES),
        "production_total": 1858,
    }
