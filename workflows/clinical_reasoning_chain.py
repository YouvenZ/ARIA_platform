"""
workflows/clinical_reasoning_chain.py — Cross-Specialty: Sequential Clinical Reasoning.

Input:  Patient presentation text (Text).
Protocol: Clinical Reasoning Framework (symptom analysis → differential → management).
Chain (strictly sequential, each step builds on the previous):
  Step 1: Symptom Extractor LLM  — identify & structure presenting symptoms.
  Step 2: Differential Dx LLM   — generate ranked differential diagnoses.
  Step 3: Investigation LLM      — recommend targeted investigations.
  Step 4: Management Plan LLM    — produce actionable management plan.

All four LLM steps run via LiteLLM — provider switchable via env vars.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from workflows.base import ClinicalWorkflow, InputType
from llm_config import llm_completion

logger = logging.getLogger(__name__)

# ── Prompts ────────────────────────────────────────────────────────────────────

SYMPTOM_PROMPT = """\
You are a senior clinician. Extract and structure the presenting symptoms from the patient text below.

Return ONLY valid JSON:
{{
  "chief_complaint": "<one-line chief complaint>",
  "symptoms": [
    {{"name": "<symptom>", "duration": "<duration>", "severity": "<mild|moderate|severe>",
     "qualifier": "<any qualifier, e.g. pleuritic, positional>"}}
  ],
  "vital_signs": {{"bp": "<if mentioned>", "hr": "<if mentioned>", "spo2": "<if mentioned>",
                   "temp": "<if mentioned>", "rr": "<if mentioned>"}},
  "positive_history": ["<relevant PMH>"],
  "negative_history": ["<relevant negatives>"],
  "risk_factors": ["<risk factors>"]
}}

Patient text:
---
{text}
---
"""

DIFFERENTIAL_PROMPT = """\
You are a diagnostic specialist. Based on the structured symptom data below, generate a
ranked differential diagnosis list with supporting evidence.

Return ONLY valid JSON:
{{
  "differentials": [
    {{
      "rank": 1,
      "diagnosis": "<diagnosis name>",
      "icd10": "<ICD-10 code>",
      "probability": "<high|moderate|low>",
      "supporting_features": ["<feature>"],
      "against_features": ["<feature>"]
    }}
  ],
  "most_likely": "<top diagnosis>",
  "red_flags": ["<any red flag symptoms present>"]
}}

Symptom data:
{symptoms_json}
"""

INVESTIGATION_PROMPT = """\
You are a clinician ordering targeted investigations. Based on the differential diagnoses below,
recommend the most appropriate investigations in priority order.

Return ONLY valid JSON:
{{
  "urgent_investigations": [
    {{"test": "<test name>", "rationale": "<reason>", "expected_result": "<what you expect>"}}
  ],
  "routine_investigations": [
    {{"test": "<test name>", "rationale": "<reason>"}}
  ],
  "imaging": [
    {{"modality": "<CXR|CT|MRI|Echo|etc>", "indication": "<reason>", "urgency": "<STAT|routine>"}}
  ],
  "specialist_referrals": ["<specialty + reason>"]
}}

Differentials:
{differentials_json}
"""

MANAGEMENT_PROMPT = """\
You are a senior clinician. Synthesise the full clinical picture and produce a complete
management plan.

Patient presentation: {chief_complaint}
Most likely diagnosis: {most_likely}
Red flags: {red_flags}

Investigations planned:
{investigations_json}

Return a concise, structured management plan with:
1. IMMEDIATE ACTIONS (resuscitation, monitoring, acute interventions)
2. MEDICAL MANAGEMENT (medications with doses where appropriate)
3. NURSING CARE PLAN
4. ESCALATION CRITERIA
5. DISPOSITION (admit to ward/ICU/ED observation/discharge with safety net)
6. PATIENT EDUCATION POINTS
"""


def _parse_json_safe(raw: str, fallback: dict) -> dict:
    """Strip markdown fences and parse JSON, returning fallback on failure."""
    try:
        clean = raw.strip()
        if "```" in clean:
            parts = clean.split("```")
            clean = parts[1] if len(parts) > 1 else parts[0]
            if clean.startswith("json"):
                clean = clean[4:]
        return json.loads(clean)
    except (json.JSONDecodeError, IndexError, ValueError):
        return fallback


class ClinicalReasoningChainWorkflow(ClinicalWorkflow):
    workflow_id  = "clinical_reasoning_chain"
    name         = "Clinical Reasoning Chain"
    icon         = "🧩"
    description  = (
        "Sequential 4-step LLM reasoning chain: symptom extraction → ranked differentials → "
        "targeted investigations → full management plan. Fully provider-agnostic via LiteLLM."
    )
    input_types  = [InputType.TEXT]
    protocol     = "Clinical Reasoning Framework"
    specialty    = "General Practice"

    def validate_input(self, data: dict[str, Any]) -> list[str]:
        errors = []
        if not data.get("text"):
            errors.append("Patient presentation text is required.")
        if len(data.get("text", "")) < 30:
            errors.append("Please provide a more detailed clinical presentation (at least 30 characters).")
        return errors

    def execute(self, data: dict[str, Any]) -> dict[str, Any]:
        text = data["text"]

        # ── Step 1: Symptom Extraction ─────────────────────────────────────────
        logger.info("[clinical_reasoning_chain] Step 1: symptom extraction")
        symptom_prompt = SYMPTOM_PROMPT.replace("{text}", text)
        r1 = llm_completion(
            messages=[
                {"role": "system", "content": "You are a senior clinical data extraction engine."},
                {"role": "user", "content": symptom_prompt},
            ],
            max_tokens=800,
            temperature=0.1,
        )
        symptoms_raw = r1.choices[0].message.content.strip()
        symptoms = _parse_json_safe(symptoms_raw, {
            "chief_complaint": "Unspecified presentation",
            "symptoms": [{"name": text[:60], "duration": "unknown", "severity": "unknown", "qualifier": ""}],
            "vital_signs": {}, "positive_history": [], "negative_history": [], "risk_factors": [],
        })

        # ── Step 2: Differential Diagnosis ────────────────────────────────────
        logger.info("[clinical_reasoning_chain] Step 2: differential diagnosis")
        diff_prompt = DIFFERENTIAL_PROMPT.replace("{symptoms_json}", json.dumps(symptoms, indent=2))
        r2 = llm_completion(
            messages=[
                {"role": "system", "content": "You are a specialist diagnostic AI."},
                {"role": "user", "content": diff_prompt},
            ],
            max_tokens=900,
            temperature=0.2,
        )
        differentials_raw = r2.choices[0].message.content.strip()
        differentials = _parse_json_safe(differentials_raw, {
            "differentials": [{"rank": 1, "diagnosis": "Unspecified", "icd10": "R69",
                                "probability": "low", "supporting_features": [], "against_features": []}],
            "most_likely": "Unspecified",
            "red_flags": [],
        })

        # ── Step 3: Investigations ────────────────────────────────────────────
        logger.info("[clinical_reasoning_chain] Step 3: investigations")
        inv_prompt = INVESTIGATION_PROMPT.replace("{differentials_json}", json.dumps(differentials, indent=2))
        r3 = llm_completion(
            messages=[
                {"role": "system", "content": "You are a clinician appropriately ordering investigations."},
                {"role": "user", "content": inv_prompt},
            ],
            max_tokens=700,
            temperature=0.15,
        )
        investigations_raw = r3.choices[0].message.content.strip()
        investigations = _parse_json_safe(investigations_raw, {
            "urgent_investigations": [],
            "routine_investigations": [],
            "imaging": [],
            "specialist_referrals": [],
        })

        # ── Step 4: Management Plan ───────────────────────────────────────────
        logger.info("[clinical_reasoning_chain] Step 4: management plan")
        management_prompt = MANAGEMENT_PROMPT.format(
            chief_complaint=symptoms.get("chief_complaint", "unspecified"),
            most_likely=differentials.get("most_likely", "unspecified"),
            red_flags=", ".join(differentials.get("red_flags", [])) or "none identified",
            investigations_json=json.dumps(investigations, indent=2),
        )
        r4 = llm_completion(
            messages=[
                {"role": "system", "content": "You are a senior clinician producing a comprehensive management plan."},
                {"role": "user", "content": management_prompt},
            ],
            max_tokens=1200,
            temperature=0.2,
        )
        management_plan = r4.choices[0].message.content.strip()

        # ── Assemble result ────────────────────────────────────────────────────
        most_likely = differentials.get("most_likely", "Unspecified")
        red_flags   = differentials.get("red_flags", [])
        n_diffs     = len(differentials.get("differentials", []))

        summary = (
            f"Chain complete: {n_diffs} differentials generated. "
            f"Most likely: {most_likely}. "
            + (f"RED FLAGS: {', '.join(red_flags)}." if red_flags else "No red flags.")
        )

        return {
            "summary": summary,
            "chain_steps": 4,
            "step_1_symptom_extraction": symptoms,
            "step_2_differentials": differentials,
            "step_3_investigations": investigations,
            "step_4_management_plan": management_plan,
            "most_likely_diagnosis": most_likely,
            "red_flags": red_flags,
            "metrics": {
                "differentials_generated": n_diffs,
                "red_flags_count": len(red_flags),
                "most_likely": most_likely,
            },
            "protocol_adherence": True,
            "raw_output": management_plan,
        }
