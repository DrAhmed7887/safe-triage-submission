"""
ESI v5 Deterministic Triage Engine (Simplified)
================================================

Two-stage Emergency Severity Index assignment with safety floors,
NEWS2 integration, and confidence-aware escalation.

Reference:
    Gilboy N, Tanabe T, Travers D, Rosenau AM. "Emergency Severity Index
    (ESI): A Triage Tool for Emergency Department Care, Version 4."
    AHRQ Publication No. 12-0014. Rockville, MD: AHRQ, 2011.

Safety Principle:
    AI extracts features -> Rules assign ESI -> Human confirms.
    Over-triage is always preferred over under-triage.
"""

from __future__ import annotations

from enum import IntEnum
from typing import Dict, List, Set, Tuple

from engine.news2_calculator import NEWS2Result, NEWS2Risk


class ESILevel(IntEnum):
    RESUSCITATION = 1
    EMERGENT = 2
    URGENT = 3
    LESS_URGENT = 4
    NON_URGENT = 5


# -------------------------------------------------------------------------
# Safety floor definitions
# -------------------------------------------------------------------------

LIFE_THREATENING_CONDITIONS: Set[str] = {
    "cardiac_arrest",
    "respiratory_arrest",
    "unconscious_unresponsive",
    "active_seizure",
    "severe_trauma",
    "anaphylaxis",
    "poisoning_overdose",
    "choking_airway",
    "status_epilepticus",
    "major_trauma",
    "hemodynamic_instability",
}

HIGH_RISK_PRESENTATIONS: Set[str] = {
    "chest_pain_cardiac",
    "stroke_symptoms",
    "respiratory_distress",
    "severe_bleeding",
    "altered_mental_status",
    "psychiatric_emergency",
    "obstetric_emergency",
    "severe_pain",
    "diabetic_emergency",
}

# -------------------------------------------------------------------------
# Symptom categories with base ESI levels
# -------------------------------------------------------------------------

SYMPTOM_CATEGORIES: Dict[str, Tuple[int, str, str]] = {
    # (ESI Level, Arabic Description, English Description)

    # Level 1 - Resuscitation
    "cardiac_arrest":             (1, "توقف القلب", "Cardiac arrest"),
    "respiratory_arrest":         (1, "توقف التنفس", "Respiratory arrest"),
    "unconscious_unresponsive":   (1, "فاقد الوعي / لا يستجيب", "Unconscious/Unresponsive"),
    "active_seizure":             (1, "تشنجات نشطة", "Active seizure"),
    "severe_trauma":              (1, "إصابة شديدة / حادث خطير", "Severe trauma"),
    "anaphylaxis":                (1, "صدمة حساسية", "Anaphylaxis"),
    "poisoning_overdose":         (1, "تسمم / جرعة زائدة", "Poisoning/Overdose"),
    "choking_airway":             (1, "انسداد مجرى الهواء / شرقة", "Choking/Airway obstruction"),

    # Level 2 - Emergent
    "chest_pain_cardiac":         (2, "ألم صدر قلبي", "Cardiac chest pain"),
    "stroke_symptoms":            (2, "أعراض جلطة دماغية", "Stroke symptoms"),
    "respiratory_distress":       (2, "ضيق تنفس شديد", "Severe respiratory distress"),
    "severe_bleeding":            (2, "نزيف شديد", "Severe bleeding"),
    "altered_mental_status":      (2, "تغير في الوعي", "Altered mental status"),
    "psychiatric_emergency":      (2, "حالة نفسية طارئة", "Psychiatric emergency"),
    "obstetric_emergency":        (2, "طوارئ حمل / نزيف مهبلي", "Obstetric emergency"),
    "severe_pain":                (2, "ألم شديد جدا (>=8/10)", "Severe pain"),
    "diabetic_emergency":         (2, "طوارئ سكر", "Diabetic emergency"),
    "allergic_reaction_moderate": (2, "حساسية متوسطة", "Moderate allergic reaction"),

    # Level 3 - Urgent
    "abdominal_pain_moderate":    (3, "ألم بطن متوسط", "Moderate abdominal pain"),
    "moderate_trauma":            (3, "إصابة متوسطة", "Moderate trauma"),
    "headache_severe":            (3, "صداع شديد", "Severe headache"),
    "fever_with_symptoms":        (3, "سخونية مع أعراض أخرى", "Fever with other symptoms"),
    "vomiting_diarrhea_dehydration": (3, "قيء/إسهال مع جفاف", "Vomiting/Diarrhea with dehydration"),
    "urinary_symptoms_severe":    (3, "أعراض بولية شديدة", "Severe urinary symptoms"),
    "pediatric_moderate":         (3, "طفل يحتاج تقييم عاجل", "Pediatric needs urgent evaluation"),

    # Level 4 - Less Urgent
    "minor_trauma":               (4, "إصابة بسيطة", "Minor trauma"),
    "fever_simple":               (4, "سخونية بسيطة", "Simple fever"),
    "mild_pain":                  (4, "ألم خفيف", "Mild pain"),
    "skin_rash_stable":           (4, "طفح جلدي مستقر", "Stable skin rash"),
    "minor_bleeding":             (4, "نزيف بسيط / جرح", "Minor bleeding/laceration"),
    "cold_flu_symptoms":          (4, "أعراض برد/إنفلونزا", "Cold/Flu symptoms"),
    "ear_eye_throat":             (4, "مشاكل أذن/عين/حلق", "Ear/Eye/Throat problems"),

    # Level 5 - Non-Urgent
    "chronic_refill":             (5, "تجديد علاج مزمن", "Chronic medication refill"),
    "minor_complaint":            (5, "شكوى بسيطة", "Minor complaint"),
    "medical_certificate":        (5, "شهادة طبية / تقرير", "Medical certificate"),

    # Fallback
    "unclear_needs_evaluation":   (3, "يحتاج تقييم طبي", "Needs medical evaluation"),
}


class ESIEngine:
    """
    Deterministic ESI assignment engine.

    Stage 1: Check life threats and high-risk presentations.
    Stage 2: Combine category-based ESI with NEWS2 vitals floor.
    Modifiers: Age, missing vitals, AI confidence.
    """

    @staticmethod
    def _news2_to_esi(news2: NEWS2Result) -> int:
        """Map NEWS2 risk to ESI-compatible floor."""
        if news2.risk_level == NEWS2Risk.HIGH:
            return 2
        if news2.risk_level in (NEWS2Risk.MEDIUM, NEWS2Risk.LOW_MEDIUM):
            return 3
        return 4

    def assign(
        self,
        category: str,
        news2_result: NEWS2Result,
        age: int = 30,
        ai_confidence: float = 0.85,
    ) -> dict:
        """
        Assign ESI level using deterministic rules.

        Returns dict with esi_level, decision_path, safety_floors.
        """
        reasoning: List[str] = []
        safety_floors: List[str] = []

        # Resolve category ESI
        cat_info = SYMPTOM_CATEGORIES.get(category, SYMPTOM_CATEGORIES["unclear_needs_evaluation"])
        category_esi = cat_info[0]

        # NEWS2-based vitals floor
        vitals_esi = self._news2_to_esi(news2_result)

        # Stage 1: Life-threatening -> ESI-1
        if category in LIFE_THREATENING_CONDITIONS:
            safety_floors.append(f"LIFE_THREAT:{category}->ESI-1")
            category_esi = 1

        # Stage 1b: High-risk -> ESI-2 ceiling
        elif category in HIGH_RISK_PRESENTATIONS:
            if category_esi > 2:
                safety_floors.append(f"HIGH_RISK:{category}->ESI-2")
                category_esi = 2

        # Combine: take the more urgent
        base_esi = min(category_esi, vitals_esi)
        reasoning.append(f"Category={category}->L{category_esi}")
        reasoning.append(f"NEWS2={news2_result.total_score}->L{vitals_esi}")

        # --- Modifiers ---

        # Pediatric (< 3 years)
        if age < 3 and news2_result.total_score >= 3 and base_esi > 2:
            base_esi = 2
            safety_floors.append("PEDIATRIC_ESCALATION->ESI-2")

        # Elderly (>= 65 years)
        if age >= 65:
            if category in ("chest_pain_cardiac", "fever_with_symptoms", "altered_mental_status"):
                if base_esi > 2:
                    base_esi = 2
                    safety_floors.append("ELDERLY_ESCALATION->ESI-2")

        # Low AI confidence -> escalate one level
        if ai_confidence < 0.70 and base_esi > 1:
            base_esi = max(1, base_esi - 1)
            safety_floors.append(f"LOW_CONFIDENCE({ai_confidence:.2f})->escalate")

        # Missing vitals -> cap at ESI-3
        if len(news2_result.missing_vitals) >= 4 and base_esi > 3:
            base_esi = 3
            safety_floors.append("MISSING_VITALS(>=4)->cap_ESI-3")

        decision_path = ", ".join(reasoning) + f", Final=L{base_esi}"

        return {
            "esi_level": base_esi,
            "decision_path": decision_path,
            "safety_floors": safety_floors,
        }
