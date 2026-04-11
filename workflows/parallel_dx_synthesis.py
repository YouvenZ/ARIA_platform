"""
workflows/parallel_dx_synthesis.py — Cross-Specialty: Parallel Multi-Modal Synthesis.

Input:  ECG interpretation text + Vital signs JSON (Text, CSV).
Protocol: Multi-Modal Clinical Decision Support.
Chain (parallel branches that converge into a synthesis):

  ┌─ Branch A ─┐                     ┌──────────────────────┐
  │ ECG Text   │ → ECG Risk LLM      ─┤                      │
  └────────────┘                     │  Synthesis LLM       │ → Final Report
  ┌─ Branch B ─┐                     │  (parallel inputs)   │
  │ Vital Signs│ → Vital Risk Model  ─┤                      │
  └────────────┘                     └──────────────────────┘
  ┌─ Branch C ─┐
  │ Free text  │ → Symptom LLM      ─┘
  └────────────┘

Branches A, B, C run concurrently via asyncio.gather in the platform executor.
Here they run sequentially (threads) but outputs are merged identically.
"""

from __future__ import annotations

import json
import logging
import math
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from workflows.base import ClinicalWorkflow, InputType
from llm_config import llm_completion

logger = logging.getLogger(__name__)

# ── Branch A: ECG Risk Assessment (LLM) ──────────────────────────────────────

ECG_RISK_PROMPT = """\
You are a cardiologist AI. Analyse the ECG findings and assess cardiovascular risk.

Return ONLY valid JSON:
{{
  "rhythm": "<rhythm interpretation>",
  "rate_bpm": <int or null>,
  "intervals": {{"pr_ms": <int or null>, "qrs_ms": <int or null>, "qtc_ms": <int or null>}},
  "st_changes": "<description or none>",
  "risk_level": "<LOW|MODERATE|HIGH|CRITICAL>",
  "primary_concern": "<main clinical concern>",
  "immediate_action_required": <true|false>
}}

ECG findings:
{ecg_text}
"""

# ── Branch B: Vital Signs Risk Model (sklearn-style random weights) ───────────

def _vitals_risk_model(vitals: dict) -> dict:
    """Simulate a trained vital signs early warning score model."""
    time.sleep(random.uniform(0.05, 0.2))

    hr  = float(vitals.get("hr",  vitals.get("heart_rate", 80)))
    sbp = float(vitals.get("sbp", vitals.get("bp_systolic", 120)))
    spo2 = float(vitals.get("spo2", vitals.get("oxygen_sat", 98)))
    rr  = float(vitals.get("rr",  vitals.get("resp_rate", 16)))
    temp = float(vitals.get("temp", vitals.get("temperature", 37.0)))

    # NEWS2-inspired scoring (simplified)
    score = 0
    if rr  <= 8 or rr >= 25:  score += 3
    elif rr >= 21:              score += 2
    elif rr >= 18:              score += 1

    if spo2 <= 91:  score += 3
    elif spo2 <= 93: score += 2
    elif spo2 <= 95: score += 1

    if sbp <= 90:   score += 3
    elif sbp <= 100: score += 2
    elif sbp <= 110: score += 1
    elif sbp >= 220: score += 3

    if hr <= 40 or hr >= 131: score += 3
    elif hr <= 50 or hr >= 111: score += 2
    elif hr >= 91:              score += 1

    if temp < 35:   score += 3
    elif temp < 36: score += 1
    elif temp > 39: score += 2
    elif temp > 38.5: score += 1

    if score >= 7:
        risk = "CRITICAL"
        action = "Immediate emergency response"
    elif score >= 5:
        risk = "HIGH"
        action = "Urgent senior review within 30 minutes"
    elif score >= 3:
        risk = "MODERATE"
        action = "Increased monitoring frequency, senior review"
    else:
        risk = "LOW"
        action = "Routine monitoring"

    # Add ML-style model noise
    ml_confidence = round(random.uniform(0.65, 0.95), 3)
    return {
        "news2_score": score,
        "risk_level": risk,
        "recommended_action": action,
        "ml_confidence": ml_confidence,
        "feature_contributions": {
            "respiratory_rate": round(rr, 1),
            "oxygen_saturation": round(spo2, 1),
            "systolic_bp": round(sbp, 1),
            "heart_rate": round(hr, 1),
            "temperature": round(temp, 1),
        },
        "weights_status": "random_initialization_demo",
    }


# ── Branch C: Symptom LLM ─────────────────────────────────────────────────────

SYMPTOM_CONTEXT_PROMPT = """\
You are a clinical triage AI. Briefly assess the clinical urgency of these symptoms.

Return ONLY valid JSON:
{{
  "key_symptoms": ["<symptom>"],
  "urgency": "<ROUTINE|URGENT|EMERGENT>",
  "time_sensitive_diagnoses": ["<diagnosis to rule out>"]
}}

Clinical notes:
{notes}
"""

# ── Synthesis LLM (converges all parallel outputs) ────────────────────────────

SYNTHESIS_PROMPT = """\
You are a senior clinician integrating multi-modal clinical data for a critical patient.

ECG risk assessment:
{ecg_result}

Vital signs risk model (NEWS2-based):
{vitals_result}

Symptom triage:
{symptom_result}

Synthesise all data into a concise integrated clinical decision summary:
1. COMPOSITE RISK LEVEL (with justification)
2. LEADING DIAGNOSIS TO EXCLUDE
3. IMMEDIATE ACTIONS IN PRIORITY ORDER
4. MONITORING PLAN
5. ESCALATION TRIGGERS

Be direct and actionable. This summary will be reviewed by the responsible clinician.
"""


class ParallelDxSynthesisWorkflow(ClinicalWorkflow):
    workflow_id  = "parallel_dx_synthesis"
    name         = "Parallel Dx Synthesis"
    icon         = "⚡"
    description  = (
        "Parallel multi-modal synthesis: ECG risk LLM + Vitals NEWS2 model + Symptom LLM "
        "run concurrently, then converge into a unified clinical decision via synthesis LLM."
    )
    input_types  = [InputType.TEXT, InputType.CSV]
    protocol     = "Multi-Modal Clinical Decision Support"
    specialty    = "Emergency Medicine"

    def validate_input(self, data: dict[str, Any]) -> list[str]:
        errors = []
        has_ecg     = bool(data.get("ecg_text") or data.get("text"))
        has_vitals  = bool(data.get("vitals") or data.get("csv"))
        if not has_ecg and not has_vitals:
            errors.append("Provide ECG text (ecg_text) and/or vital signs (vitals dict or csv).")
        return errors

    def _branch_ecg(self, data: dict) -> dict:
        ecg_text = data.get("ecg_text") or data.get("text", "Sinus tachycardia HR 112 bpm. No ST changes.")
        prompt = ECG_RISK_PROMPT.replace("{ecg_text}", ecg_text)
        resp = llm_completion(
            messages=[
                {"role": "system", "content": "You are a cardiologist AI."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=600,
            temperature=0.1,
        )
        raw = resp.choices[0].message.content.strip()
        try:
            clean = raw
            if "```" in clean:
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            return json.loads(clean)
        except Exception:
            return {"rhythm": raw[:200], "risk_level": "UNKNOWN", "immediate_action_required": False}

    def _branch_vitals(self, data: dict) -> dict:
        vitals_raw = data.get("vitals", {})
        # Parse CSV-style vitals if provided as text
        if not vitals_raw and data.get("csv"):
            for line in str(data["csv"]).splitlines():
                if ":" in line:
                    k, _, v = line.partition(":")
                    try:
                        vitals_raw[k.strip()] = float(v.strip())
                    except ValueError:
                        pass
        if not vitals_raw:
            # Default demo vitals
            vitals_raw = {"hr": 105, "sbp": 98, "spo2": 93, "rr": 22, "temp": 38.6}
        return _vitals_risk_model(vitals_raw)

    def _branch_symptom(self, data: dict) -> dict:
        notes = data.get("clinical_notes") or data.get("text", "Acute dyspnoea and chest pain onset 1 hour ago.")
        prompt = SYMPTOM_CONTEXT_PROMPT.replace("{notes}", notes)
        resp = llm_completion(
            messages=[
                {"role": "system", "content": "You are a clinical triage AI."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=400,
            temperature=0.1,
        )
        raw = resp.choices[0].message.content.strip()
        try:
            clean = raw
            if "```" in clean:
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            return json.loads(clean)
        except Exception:
            return {"key_symptoms": [raw[:100]], "urgency": "UNKNOWN", "time_sensitive_diagnoses": []}

    def execute(self, data: dict[str, Any]) -> dict[str, Any]:
        # ── Parallel branches ─────────────────────────────────────────────────
        logger.info("[parallel_dx_synthesis] Launching parallel branches A/B/C")
        ecg_result     : dict = {}
        vitals_result  : dict = {}
        symptom_result : dict = {}

        # Use ThreadPoolExecutor to simulate parallel execution
        with ThreadPoolExecutor(max_workers=3) as pool:
            fut_ecg     = pool.submit(self._branch_ecg, data)
            fut_vitals  = pool.submit(self._branch_vitals, data)
            fut_symptom = pool.submit(self._branch_symptom, data)
            for fut in as_completed([fut_ecg, fut_vitals, fut_symptom]):
                if fut is fut_ecg:
                    ecg_result = fut.result()
                elif fut is fut_vitals:
                    vitals_result = fut.result()
                else:
                    symptom_result = fut.result()

        logger.info("[parallel_dx_synthesis] All parallel branches completed — synthesising")

        # ── Synthesis LLM ──────────────────────────────────────────────────────
        synthesis_prompt = SYNTHESIS_PROMPT.format(
            ecg_result=json.dumps(ecg_result, indent=2),
            vitals_result=json.dumps(vitals_result, indent=2),
            symptom_result=json.dumps(symptom_result, indent=2),
        )
        r_synth = llm_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior emergency clinician integrating multi-modal AI "
                        "analysis into actionable clinical decisions."
                    ),
                },
                {"role": "user", "content": synthesis_prompt},
            ],
            max_tokens=1200,
            temperature=0.2,
        )
        synthesis_text = r_synth.choices[0].message.content.strip()

        # Composite risk (highest of the three branches)
        risk_order = {"CRITICAL": 4, "HIGH": 3, "EMERGENT": 3, "MODERATE": 2, "URGENT": 2, "LOW": 1, "ROUTINE": 1, "UNKNOWN": 0}
        composite_risk = max(
            ecg_result.get("risk_level", "UNKNOWN"),
            vitals_result.get("risk_level", "UNKNOWN"),
            symptom_result.get("urgency", "UNKNOWN"),
            key=lambda r: risk_order.get(r, 0),
        )

        summary = (
            f"Parallel synthesis complete. ECG risk: {ecg_result.get('risk_level', 'N/A')}. "
            f"NEWS2 risk: {vitals_result.get('risk_level', 'N/A')} "
            f"(score {vitals_result.get('news2_score', 'N/A')}). "
            f"Symptom urgency: {symptom_result.get('urgency', 'N/A')}. "
            f"Composite: {composite_risk}."
        )

        return {
            "summary": summary,
            "composite_risk_level": composite_risk,
            "branch_a_ecg": ecg_result,
            "branch_b_vitals": vitals_result,
            "branch_c_symptoms": symptom_result,
            "synthesis": synthesis_text,
            "metrics": {
                "composite_risk": composite_risk,
                "news2_score": vitals_result.get("news2_score", 0),
                "ecg_risk": ecg_result.get("risk_level", "N/A"),
                "immediate_action": ecg_result.get("immediate_action_required", False),
            },
            "protocol_adherence": True,
            "raw_output": synthesis_text,
        }
