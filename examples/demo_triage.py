#!/usr/bin/env python3
"""
SAFE-Triage Demo
================

Demonstrates the deterministic triage engine on sample patients.
No AI models or cloud services required -- runs fully offline.

Usage:
    cd safe-triage-submission
    python examples/demo_triage.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add parent directory to path so we can import engine/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import triage_patient, Vitals
from engine.arabic_keywords import ARABIC_KEYWORD_SAMPLES, get_keyword_stats


def demo_cases() -> list[dict]:
    """Sample cases spanning all 5 ESI levels."""
    return [
        {
            "name": "Case 1: Cardiac Arrest (ESI-1)",
            "complaint": "Cardiac arrest, found unresponsive",
            "category": "cardiac_arrest",
            "vitals": Vitals(hr=0, rr=0, spo2=60, sbp=0, temp=36.0, gcs=3, on_oxygen=True),
            "age": 65,
        },
        {
            "name": "Case 2: Chest Pain + Abnormal Vitals (ESI-2)",
            "complaint": "Crushing chest pain radiating to left arm",
            "category": "chest_pain_cardiac",
            "vitals": Vitals(hr=110, rr=24, spo2=92, sbp=90, temp=37.0, gcs=15, on_oxygen=False),
            "age": 58,
        },
        {
            "name": "Case 3: Abdominal Pain (ESI-3)",
            "complaint": "Severe abdominal pain for 6 hours",
            "category": "abdominal_pain",
            "vitals": Vitals(hr=88, rr=18, spo2=97, sbp=130, temp=37.8, gcs=15, on_oxygen=False),
            "age": 45,
        },
        {
            "name": "Case 4: Laceration (ESI-4)",
            "complaint": "Small laceration on forearm from kitchen knife",
            "category": "minor_trauma",
            "vitals": Vitals(hr=78, rr=16, spo2=99, sbp=120, temp=36.8, gcs=15, on_oxygen=False),
            "age": 30,
        },
        {
            "name": "Case 5: Prescription Refill (ESI-5)",
            "complaint": "Needs prescription refill for blood pressure medication",
            "category": "medication_refill",
            "vitals": Vitals(hr=72, rr=14, spo2=99, sbp=128, temp=36.6, gcs=15, on_oxygen=False),
            "age": 55,
        },
        {
            "name": "Case 6: Egyptian Dialect - Stroke (ESI-1/2)",
            "complaint": "وشه مايل ومش قادر اتكلم وإيده مبتتحركش",
            "category": "stroke_cva",
            "vitals": Vitals(hr=95, rr=20, spo2=95, sbp=180, temp=37.2, gcs=12, on_oxygen=False),
            "age": 70,
        },
    ]


def main() -> None:
    print("=" * 70)
    print("  SAFE-Triage: Deterministic Engine Demo")
    print("  'AI Extracts -> Rules Decide -> Humans Confirm'")
    print("=" * 70)
    print()

    for case in demo_cases():
        result = triage_patient(
            chief_complaint=case["complaint"],
            category=case["category"],
            vitals=case["vitals"],
            age=case["age"],
        )

        print(f"  {case['name']}")
        print(f"  Complaint: {case['complaint']}")
        print(f"  -> ESI Level: {result['esi_level']}")
        print(f"     NEWS2 Score: {result['news2_score']} ({result['news2_risk']})")
        if result["safety_floors"]:
            print(f"     Safety Floors: {', '.join(result['safety_floors'])}")
        if result["alerts_en"]:
            print(f"     Alerts: {'; '.join(result['alerts_en'][:3])}")
        print()

    # Arabic keyword showcase
    print("-" * 70)
    print("  Arabic / Egyptian Dialect Keywords")
    print("-" * 70)
    stats = get_keyword_stats()
    print(f"  Sample: {stats['total_sample']} keywords across {stats['categories']} categories")
    print(f"  Production lexicon: {stats['production_total']} total keywords")
    print()

    for domain, entries in list(ARABIC_KEYWORD_SAMPLES.items())[:4]:
        print(f"  [{domain}]")
        for kw in entries[:3]:
            print(f"    {kw['ar']:>30s}  ->  {kw['en']}  ({kw['register']})")
        print()


if __name__ == "__main__":
    main()
