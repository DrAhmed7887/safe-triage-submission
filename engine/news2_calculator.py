"""
NEWS2 (National Early Warning Score 2) Calculator
==================================================

Standalone implementation of the Royal College of Physicians NEWS2 scoring
system for early detection of acute illness deterioration.

Reference:
    Royal College of Physicians. "National Early Warning Score (NEWS) 2:
    Standardising the assessment of acute-illness severity in the NHS."
    London: RCP, 2017.

Scoring Parameters:
    - Respiratory Rate
    - Oxygen Saturation (Scale 1)
    - Supplemental Oxygen
    - Systolic Blood Pressure
    - Heart Rate
    - Consciousness (AVPU / GCS)
    - Temperature (Celsius)

Risk Levels:
    - LOW:        Score 0-4, routine monitoring
    - LOW_MEDIUM: Single parameter = 3
    - MEDIUM:     Score 5-6, urgent response
    - HIGH:       Score >= 7 OR any single parameter = 3, emergency response
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Dict, List, Optional, Tuple


class NEWS2Risk(IntEnum):
    """NEWS2 clinical risk levels (RCP, 2017)."""
    LOW = 0
    LOW_MEDIUM = 1
    MEDIUM = 2
    HIGH = 3


@dataclass
class Vitals:
    """Patient vital signs for NEWS2 calculation."""
    hr: Optional[int] = None          # Heart rate (bpm)
    rr: Optional[int] = None          # Respiratory rate (/min)
    spo2: Optional[int] = None        # Oxygen saturation (%)
    sbp: Optional[int] = None         # Systolic BP (mmHg)
    dbp: Optional[int] = None         # Diastolic BP (mmHg)
    temp: Optional[float] = None      # Temperature (Celsius)
    gcs: Optional[int] = None         # Glasgow Coma Scale (3-15)
    avpu: Optional[str] = None        # Alert / Voice / Pain / Unresponsive
    on_oxygen: bool = False           # Supplemental O2


@dataclass
class NEWS2Result:
    """NEWS2 calculation output."""
    total_score: int
    risk_level: NEWS2Risk
    parameter_scores: Dict[str, int]
    missing_vitals: List[str]
    alerts_ar: List[str]
    alerts_en: List[str]


class NEWS2Calculator:
    """
    NEWS2 scoring engine.

    Each vital sign parameter is scored 0-3 per the RCP lookup tables.
    The total score and single-parameter extremes determine the clinical
    risk level, which maps to an ESI-compatible triage floor.
    """

    # ------------------------------------------------------------------
    # Individual parameter scoring (RCP lookup tables)
    # ------------------------------------------------------------------

    @staticmethod
    def score_respiratory_rate(rr: Optional[int]) -> Tuple[int, Optional[str]]:
        if rr is None:
            return 0, "rr"
        if rr <= 8:
            return 3, None
        if rr <= 11:
            return 1, None
        if rr <= 20:
            return 0, None
        if rr <= 24:
            return 2, None
        return 3, None  # >= 25

    @staticmethod
    def score_spo2_scale1(spo2: Optional[int]) -> Tuple[int, Optional[str]]:
        if spo2 is None:
            return 0, "spo2"
        if spo2 <= 91:
            return 3, None
        if spo2 <= 93:
            return 2, None
        if spo2 <= 95:
            return 1, None
        return 0, None  # >= 96

    @staticmethod
    def score_supplemental_o2(on_oxygen: bool) -> int:
        return 2 if on_oxygen else 0

    @staticmethod
    def score_systolic_bp(sbp: Optional[int]) -> Tuple[int, Optional[str]]:
        if sbp is None:
            return 0, "sbp"
        if sbp <= 90:
            return 3, None
        if sbp <= 100:
            return 2, None
        if sbp <= 110:
            return 1, None
        if sbp <= 219:
            return 0, None
        return 3, None  # >= 220

    @staticmethod
    def score_heart_rate(hr: Optional[int]) -> Tuple[int, Optional[str]]:
        if hr is None:
            return 0, "hr"
        if hr <= 40:
            return 3, None
        if hr <= 50:
            return 1, None
        if hr <= 90:
            return 0, None
        if hr <= 110:
            return 1, None
        if hr <= 130:
            return 2, None
        return 3, None  # >= 131

    @staticmethod
    def score_consciousness(
        avpu: Optional[str], gcs: Optional[int]
    ) -> Tuple[int, Optional[str]]:
        if avpu:
            return (0, None) if avpu.upper() == "A" else (3, None)
        if gcs is not None:
            return (0, None) if gcs == 15 else (3, None)
        return 0, "consciousness"

    @staticmethod
    def score_temperature(temp: Optional[float]) -> Tuple[int, Optional[str]]:
        if temp is None:
            return 0, "temp"
        if temp <= 35.0:
            return 3, None
        if temp <= 36.0:
            return 1, None
        if temp <= 38.0:
            return 0, None
        if temp <= 39.0:
            return 1, None
        return 2, None  # >= 39.1

    # ------------------------------------------------------------------
    # Main calculation
    # ------------------------------------------------------------------

    def calculate(self, vitals: Vitals) -> NEWS2Result:
        """
        Calculate total NEWS2 score and clinical risk level.

        Returns a NEWS2Result with individual parameter scores, total score,
        risk level, missing vitals list, and bilingual alert messages.
        """
        scores: Dict[str, int] = {}
        missing: List[str] = []
        alerts_ar: List[str] = []
        alerts_en: List[str] = []

        # --- Respiratory Rate ---
        score, miss = self.score_respiratory_rate(vitals.rr)
        scores["rr"] = score
        if miss:
            missing.append(miss)
            alerts_ar.append("Respiratory rate not recorded / معدل التنفس غير مسجل")
            alerts_en.append("Respiratory rate not recorded")
        elif score >= 3:
            alerts_ar.append(f"CRITICAL RR: {vitals.rr}/min / معدل التنفس خطير")
            alerts_en.append(f"Critical RR: {vitals.rr}/min")

        # --- SpO2 ---
        score, miss = self.score_spo2_scale1(vitals.spo2)
        scores["spo2"] = score
        if miss:
            missing.append(miss)
            alerts_ar.append("SpO2 not recorded / نسبة الأكسجين غير مسجلة")
            alerts_en.append("SpO2 not recorded")
        elif score >= 3:
            alerts_ar.append(f"CRITICAL SpO2: {vitals.spo2}% / نسبة الأكسجين خطيرة")
            alerts_en.append(f"Critical SpO2: {vitals.spo2}%")

        # --- Supplemental O2 ---
        scores["supplemental_o2"] = self.score_supplemental_o2(vitals.on_oxygen)

        # --- Systolic BP ---
        score, miss = self.score_systolic_bp(vitals.sbp)
        scores["sbp"] = score
        if miss:
            missing.append(miss)
            alerts_ar.append("Blood pressure not recorded / ضغط الدم غير مسجل")
            alerts_en.append("Blood pressure not recorded")
        elif score >= 3:
            alerts_ar.append(f"CRITICAL BP: {vitals.sbp} / ضغط الدم خطير")
            alerts_en.append(f"Critical BP: {vitals.sbp}")

        # --- Heart Rate ---
        score, miss = self.score_heart_rate(vitals.hr)
        scores["hr"] = score
        if miss:
            missing.append(miss)
            alerts_ar.append("Heart rate not recorded / النبض غير مسجل")
            alerts_en.append("Heart rate not recorded")
        elif score >= 3:
            alerts_ar.append(f"CRITICAL HR: {vitals.hr} / النبض خطير")
            alerts_en.append(f"Critical HR: {vitals.hr}")

        # --- Consciousness ---
        score, miss = self.score_consciousness(vitals.avpu, vitals.gcs)
        scores["consciousness"] = score
        if miss:
            missing.append(miss)
        elif score >= 3:
            alerts_ar.append("Abnormal consciousness / مستوى الوعي غير طبيعي")
            alerts_en.append("Abnormal consciousness level")

        # --- Temperature ---
        score, miss = self.score_temperature(vitals.temp)
        scores["temp"] = score
        if miss:
            missing.append(miss)
            alerts_ar.append("Temperature not recorded / درجة الحرارة غير مسجلة")
            alerts_en.append("Temperature not recorded")
        elif score >= 2:
            alerts_ar.append(
                f"Abnormal temperature: {vitals.temp}C / درجة الحرارة غير طبيعية"
            )
            alerts_en.append(f"Abnormal temperature: {vitals.temp}C")

        # --- Total and risk level ---
        total = sum(scores.values())
        has_extreme = any(s == 3 for s in scores.values())

        if total >= 7 or has_extreme:
            risk = NEWS2Risk.HIGH
        elif total >= 5:
            risk = NEWS2Risk.MEDIUM
        elif has_extreme:
            risk = NEWS2Risk.LOW_MEDIUM
        else:
            risk = NEWS2Risk.LOW

        if len(missing) >= 3:
            alerts_ar.insert(
                0, "WARNING: Incomplete vitals / تحذير: بيانات الحيوية ناقصة"
            )
            alerts_en.insert(0, "Warning: Incomplete vitals - assessment limited")

        return NEWS2Result(
            total_score=total,
            risk_level=risk,
            parameter_scores=scores,
            missing_vitals=missing,
            alerts_ar=alerts_ar,
            alerts_en=alerts_en,
        )
