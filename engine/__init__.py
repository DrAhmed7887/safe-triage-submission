"""
SAFE-Triage Deterministic Engine
================================

Standalone, auditable triage logic based on NEWS2 + ESI v5 clinical protocols.
No AI model dependencies -- pure deterministic rules.

Usage:
    from engine import triage_patient, NEWS2Calculator, ESIEngine

Architecture:
    AI Extracts -> Rules Decide -> Humans Confirm
"""

from engine.news2_calculator import (
    NEWS2Calculator,
    NEWS2Result,
    NEWS2Risk,
    Vitals,
)
from engine.esi_v5_engine import (
    ESIEngine,
    ESILevel,
    LIFE_THREATENING_CONDITIONS,
    HIGH_RISK_PRESENTATIONS,
    SYMPTOM_CATEGORIES,
)
from engine.arabic_keywords import ARABIC_KEYWORD_SAMPLES


def triage_patient(
    chief_complaint: str,
    category: str,
    vitals: Vitals,
    age: int = 30,
    ai_confidence: float = 0.85,
) -> dict:
    """
    Run a complete triage assessment.

    Args:
        chief_complaint: Free-text complaint (Arabic or English).
        category: Symptom category from AI extraction (one of SYMPTOM_CATEGORIES keys).
        vitals: Patient vital signs.
        age: Patient age in years.
        ai_confidence: AI extraction confidence (0.0-1.0).

    Returns:
        Dict with esi_level, news2_score, news2_risk, decision_path, alerts.
    """
    news2 = NEWS2Calculator()
    news2_result = news2.calculate(vitals)

    esi_engine = ESIEngine()
    esi_result = esi_engine.assign(
        category=category,
        news2_result=news2_result,
        age=age,
        ai_confidence=ai_confidence,
    )

    return {
        "esi_level": esi_result["esi_level"],
        "news2_score": news2_result.total_score,
        "news2_risk": news2_result.risk_level.name,
        "category": category,
        "decision_path": esi_result["decision_path"],
        "safety_floors": esi_result["safety_floors"],
        "alerts_en": news2_result.alerts_en,
        "alerts_ar": news2_result.alerts_ar,
        "missing_vitals": news2_result.missing_vitals,
    }
