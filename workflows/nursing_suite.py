"""
workflows/nursing_suite.py — 9 additional nursing workflow chains
(vitals_trend.py already exists, making 10 total).

Workflows:
  1. braden_scale         — Pressure ulcer risk (Braden Scale)
  2. morse_fall           — Fall risk assessment (Morse Fall Scale)
  3. pain_assessment      — Comprehensive pain assessment + analgesic ladder
  4. fluid_balance        — Fluid balance monitor + IV therapy plan
  5. wound_assessment     — Wound documentation + staging (PUSH tool)
  6. care_plan_gen        — LLM nursing care plan generator (NANDA/NIC/NOC)
  7. sepsis_six           — Sepsis Six Bundle compliance monitor
  8. handover_tool        — SBAR clinical handover generator
  9. nutritional_assess   — Nutritional screening (MUST / MALNUTRITION)
"""

from __future__ import annotations
import logging
from workflows.base import ClinicalWorkflow, InputType
from llm_config import llm_completion

logger = logging.getLogger(__name__)

def _llm(system: str, prompt: str, max_tokens: int = 900) -> str:
    try:
        resp = llm_completion(
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": prompt}],
            max_tokens=max_tokens, temperature=0.2,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        return f"[LLM unavailable — demo mode. Error: {exc}]"

def _text(data: dict) -> str:
    return (data.get("clinical_note") or data.get("text") or
            data.get("uploaded_text") or str(data))[:4000]


class BradenScaleWorkflow(ClinicalWorkflow):
    workflow_id = "braden_scale"
    name        = "Braden Pressure Ulcer Risk Scale"
    icon        = "shield"
    description = ("Calculates Braden Scale score (6 subscales), classifies pressure ulcer risk, "
                   "and generates evidence-based skin care and repositioning plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Braden Scale for Predicting Pressure Sore Risk"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["patient assessment data required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an experienced registered nurse specialising in wound and pressure care.",
            f"""Perform a Braden Scale pressure ulcer risk assessment:
{note}

Provide:
1. BRADEN SUBSCORES (1-4 for each, except moisture 1-4, activity 1-4, mobility 1-4, nutrition 1-4):
   - Sensory Perception (1=completely limited to 4=no impairment)
   - Moisture (1=constantly moist to 4=rarely moist)
   - Activity (1=bedfast to 4=walks frequently)
   - Mobility (1=completely immobile to 4=no limitations)
   - Nutrition (1=very poor to 4=excellent)
   - Friction and Shear (1=problem to 3=no apparent problem)
2. TOTAL BRADEN SCORE (6-23) and RISK CATEGORY:
   - ≤9: Very High risk
   - 10-12: High risk
   - 13-14: Moderate risk
   - 15-18: Mild risk
   - ≥19: No risk
3. PRESSURE ULCER PREVENTION PLAN:
   - Repositioning frequency (2-hourly, 4-hourly) with patient positioning guide
   - Skin assessment protocol
   - Support surface recommendation (standard mattress / pressure-redistribution / dynamic air)
4. NUTRITIONAL SUPPORT for wound healing (protein/calorie targets)
5. MOISTURE MANAGEMENT (continence care, barrier creams)
6. Documentation and reassessment schedule
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MorseFallWorkflow(ClinicalWorkflow):
    workflow_id = "morse_fall"
    name        = "Morse Fall Risk Assessment"
    icon        = "alert-triangle"
    description = ("Calculates Morse Fall Scale score, classifies fall risk, "
                   "and generates individualised fall prevention care plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Morse Fall Scale (MFS) — Janice Morse 1989"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["patient history or assessment data required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical nurse specialist in falls prevention.",
            f"""Calculate Morse Fall Scale and generate fall prevention plan:
{note}

Provide:
1. MORSE FALL SCALE SCORING:
   - Fall history in last 3 months (No=0 / Yes=25)
   - Secondary diagnosis (No=0 / Yes=15)
   - Ambulatory aid (None/bedrest/wheelchair=0 / Crutches/cane/walker=15 / Furniture=30)
   - IV therapy/continuous IV line (No=0 / Yes=20)
   - Gait (Normal/bedrest/immobile=0 / Weak=10 / Impaired=20)
   - Mental status (Oriented=0 / Forgets limitations=15)
2. TOTAL SCORE and RISK LEVEL:
   - 0-24: Low risk (standard nursing care)
   - 25-50: Moderate risk (fall prevention program)
   - ≥51: High risk (intensive fall prevention)
3. INDIVIDUALISED FALL PREVENTION INTERVENTIONS:
   - Environment modifications (lighting, call bell, bed height, non-slip footwear)
   - Supervision and observation frequency
   - Continence management (toileting schedule)
   - Mobility assistance plan
   - Medication review (sedatives, antihypertensives, diuretics)
4. PATIENT + FAMILY EDUCATION
5. POST-FALL protocol triggers and incident reporting
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PainAssessmentWorkflow(ClinicalWorkflow):
    workflow_id = "pain_assessment"
    name        = "Pain Assessment & Analgesic Plan"
    icon        = "thermometer"
    description = ("Comprehensive pain assessment using SOCRATES framework. "
                   "Generates WHO analgesic ladder step with nursing monitoring plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "WHO Analgesic Ladder + NICE Chronic Pain Guidelines"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["pain history or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a pain specialist nurse and pharmacist.",
            f"""Assess the following pain presentation and create an analgesic plan:
{note}

Provide:
1. PAIN ASSESSMENT (SOCRATES):
   - Site and radiation
   - Onset and duration
   - Character (sharp/dull/burning/throbbing/aching/stabbing)
   - Relieving and aggravating factors
   - Associated symptoms
   - Timing (constant/intermittent/breakthrough)
   - Exacerbating factors
   - Severity (NRS 0-10, FLACC for non-verbal, BPS for ICU)
2. PAIN TYPE CLASSIFICATION:
   - Nociceptive (somatic/visceral) vs Neuropathic vs Mixed vs Nociplastic
3. WHO ANALGESIC LADDER STEP:
   - Step 1 (mild 1-3): Paracetamol ± NSAIDs + adjuvants
   - Step 2 (moderate 4-6): Weak opioid (codeine/tramadol) + non-opioid
   - Step 3 (severe 7-10): Strong opioid (morphine/oxycodone/fentanyl) + non-opioid
4. SPECIFIC ANALGESIC RECOMMENDATIONS with doses and routes
5. ADJUVANT THERAPY (neuropathic: amitriptyline/gabapentin/pregabalin; bone: bisphosphonates; spasm: baclofen)
6. NON-PHARMACOLOGICAL MEASURES (positioning, heat/cold, TENS, physiotherapy, relaxation)
7. NURSING MONITORING PLAN (pain score frequency, respiratory rate, sedation level, bowels)
8. OPIOID SAFETY (naloxone availability, constipation prophylaxis, nausea management)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class FluidBalanceWorkflow(ClinicalWorkflow):
    workflow_id = "fluid_balance"
    name        = "Fluid Balance & IV Therapy Monitor"
    icon        = "droplets"
    description = ("Calculates fluid balance, assesses fluid status (dehydration/overload), "
                   "and generates IV fluid therapy plan with monitoring targets.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "NICE IV Fluid Therapy in Adults (CG174)"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["intake/output data or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical nurse specialist in fluid management and critical care.",
            f"""Assess fluid balance and generate IV therapy plan:
{note}

Provide:
1. FLUID BALANCE CALCULATION (Intake - Output = Balance):
   - Intake: oral, IV fluids, blood products, enteral/parenteral
   - Output: urine (target ≥0.5 mL/kg/hr), drains, stoma, wound, insensible losses (~500-800 mL/day)
   - Cumulative balance trend
2. FLUID STATUS ASSESSMENT:
   - Hypovolaemia signs: tachycardia, hypotension, oliguria, dry mucous membranes, reduced skin turgor, flat JVP
   - Fluid overload signs: oedema, increased weight, raised JVP, fine bibasal creps, pulmonary oedema
3. FLUID RESUSCITATION vs MAINTENANCE vs REPLACEMENT decision
4. IV FLUID SELECTION (NICE SALT method):
   - 0.9% NaCl, Hartmann's/Plasmalyte, 5% dextrose
   - Colloids: indications (albumin in specific scenarios)
   - Avoid 5% dextrose for resuscitation
5. RATE AND VOLUME TARGETS
6. ELECTROLYTE SUPPLEMENTATION (K+/Mg²⁺/phosphate)
7. FLUID CHART MONITORING FREQUENCY (hourly if critically unwell)
8. DIURESIS TRIGGERS (furosemide dose, target urine output)
9. ESCALATION CRITERIA (ICU, fluid challenge response)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class WoundAssessmentWorkflow(ClinicalWorkflow):
    workflow_id = "wound_assessment"
    name        = "Wound Assessment & Management Plan"
    icon        = "bandage"
    description = ("Documents wound characteristics using PUSH/TIME tools, stages pressure ulcers "
                   "(NPUAP), and generates dressing selection + care plan.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "NPUAP/EPUAP Wound Staging + TIME Framework"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["wound description or assessment required"]

    def execute(self, data):
        note = _text(data)
        img = "\n[Wound image attached]" if data.get("uploaded_images") else ""
        report = _llm(
            "You are a wound care nurse specialist and tissue viability consultant.",
            f"""Perform a structured wound assessment:
{note}{img}

Provide:
1. WOUND CLASSIFICATION (pressure/diabetic foot/venous/arterial/surgical/traumatic/malignant/burn)
2. PRESSURE ULCER STAGING (NPUAP/EPUAP 2019):
   - Stage 1: Non-blanchable erythema
   - Stage 2: Partial thickness skin loss
   - Stage 3: Full thickness skin loss
   - Stage 4: Full thickness with bone/tendon/muscle
   - Unstageable: eschar/slough covering
   - Deep Tissue Injury
3. TIME FRAMEWORK ASSESSMENT:
   - T = Tissue type (necrotic/slough/granulation/epithelial %)
   - I = Infection/inflammation (signs: heat/erythema/oedema/pain/purulence/wound breakdown)
   - M = Moisture balance (exudate: none/low/moderate/high; consistency)
   - E = Edge of wound (advancing/stalled/undermining/tunnelling)
4. MEASUREMENTS (length x width x depth in cm; area in cm²)
5. DRESSING SELECTION:
   - Clean/granulating: foam/hydrocolloid/hydrogel
   - Infected/critical colonisation: silver/iodine impregnated
   - Heavily exuding: alginate/hydrofibre
   - Necrotic/dry: rehydrate with hydrogel
6. WOUND CARE PROCEDURE (cleansing, debridement, wound bed preparation)
7. NUTRITIONAL SUPPORT for wound healing
8. REASSESSMENT frequency
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class CarePlanGenWorkflow(ClinicalWorkflow):
    workflow_id = "care_plan_gen"
    name        = "Nursing Care Plan Generator"
    icon        = "clipboard-list"
    description = ("Generates structured nursing care plan using NANDA-I nursing diagnoses, "
                   "NIC interventions, and NOC outcome measures from clinical assessment.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NANDA-I / NIC / NOC Taxonomy (NNN Alliance)"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical assessment or admission note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an expert registered nurse and clinical educator.",
            f"""Generate a NANDA/NIC/NOC structured nursing care plan for:
{note}

For each priority nursing problem identified (list at least 3):

NURSING DIAGNOSIS FORMAT:
1. NANDA-I NURSING DIAGNOSIS LABEL (e.g., "Ineffective Airway Clearance")
   - Type: Actual / Risk / Health Promotion
   - Related to (aetiology/related factors)
   - As evidenced by (defining characteristics/cues)
   
2. NOC OUTCOMES (2-3 measurable outcomes with target scores/indicators)
   - Short-term goal (24-48h)
   - Long-term goal (discharge/1 week)
   
3. NIC INTERVENTIONS (4-6 specific nursing activities)
   - Assessment activities
   - Direct care activities
   - Teaching/education activities
   - Collaborative activities
   
4. RATIONALE for key interventions (evidence base)

5. EVALUATION CRITERIA — how to measure achievement

Additional: Priority ranking of nursing diagnoses for care planning
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class SepsisSixWorkflow(ClinicalWorkflow):
    workflow_id = "sepsis_six"
    name        = "Sepsis Six Bundle Monitor"
    icon        = "alert-octagon"
    description = ("Assesses sepsis recognition (qSOFA + SIRS), tracks Sepsis Six bundle "
                   "completion, and generates escalation alerts for non-compliance.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Surviving Sepsis Campaign 2021 + UK Sepsis Trust Sepsis Six"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical assessment or vital signs required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a critical care nurse and sepsis champion.",
            f"""Assess for sepsis and monitor Sepsis Six bundle:
{note}

Provide:
1. SEPSIS SCREENING:
   - qSOFA (confusion + RR≥22 + SBP≤100) — score /3
   - SIRS criteria (temp, HR, RR, WBC)
   - NEWS2 trigger score
   - Suspected infection source
2. SEPSIS DEFINITION MET? (suspected infection + life-threatening organ dysfunction)
3. SEPTIC SHOCK? (vasopressors + lactate >2 despite adequate fluid)
4. SEPSIS SIX BUNDLE — status for each element:
   GIVE THREE:
   a. HIGH-FLOW OXYGEN — SpO2 target >94% (not COPD); delivery device + flow rate
   b. BLOOD CULTURES — 2 sets peripherally ± CVC; timing (before antibiotics if <45 min delay)
   c. IV ANTIBIOTICS — appropriate empirical choice based on source + local protocol; timing (within 1h of recognition)
   TAKE THREE:
   d. IV FLUID BOLUS — 30 mL/kg crystalloid in first 3h if hypotension/raised lactate
   e. LACTATE — arterial or venous; target <2 mmol/L; repeat if initially elevated
   f. URINE OUTPUT — catheterise if needed; target ≥0.5 mL/kg/hr; hourly measurements
5. TIME STAMPS for each element (completed / pending / overdue)
6. ESCALATION PATHWAY (Step 1/2/3 ward–HDU–ICU triggers)
7. ORGAN SUPPORT considerations (vasopressors, mechanical ventilation, RRT)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class HandoverToolWorkflow(ClinicalWorkflow):
    workflow_id = "handover_tool"
    name        = "SBAR Clinical Handover Generator"
    icon        = "message-square"
    description = ("Generates structured SBAR (Situation-Background-Assessment-Recommendation) "
                   "clinical handover for ward rounds, nurse-to-nurse, and escalation calls.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "SBAR Communication Framework (IHI)"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["patient information or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an experienced registered nurse and clinical educator.",
            f"""Generate a clear, professional SBAR handover from the following clinical information:
{note}

Format the SBAR handover:

SITUATION (who, what, why calling):
- Patient name/ID, location, calling nurse
- One-sentence presenting problem
- Current vital signs summary and NEWS2 score
- Reason for concern / escalation trigger

BACKGROUND (relevant history):
- Admission date and admitting diagnosis
- Relevant past medical history and chronic conditions
- Current medications (key ones)
- Allergies
- Recent procedures or significant events
- Relevant test results (last 24h)

ASSESSMENT (nursing/clinical judgement):
- Clinical impression and suspected diagnosis
- Patient's trajectory (improving/deteriorating/stable)
- Key abnormal findings
- System-by-system nursing assessment summary

RECOMMENDATION (what you need):
- Specific action requested from receiving team
- Urgency level (immediate / within 1h / non-urgent)
- Agreed monitoring plan and frequency
- Safety netting and reporting back timeframe

READ-BACK SECTION (confirmation points)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class NutritionalAssessWorkflow(ClinicalWorkflow):
    workflow_id = "nutritional_assess"
    name        = "Nutritional Screening & Support Plan"
    icon        = "utensils"
    description = ("Applies MUST / NRS-2002 nutritional screening tools, classifies malnutrition "
                   "risk, and generates enteral/parenteral nutrition support plan.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.CSV]
    protocol    = "BAPEN MUST + ESPEN Nutrition Guidelines"
    specialty   = "nursing"

    def validate_input(self, data):
        return [] if _text(data) else ["anthropometric data or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a dietitian and clinical nutrition nurse specialist.",
            f"""Perform nutritional assessment and generate support plan:
{note}

Provide:
1. MUST SCREENING TOOL:
   - BMI score (0/>20 normal=0; 18.5-20=1; <18.5=2)
   - Unplanned weight loss in 3-6 months score (0=<5%; 1=5-10%; 2=>10%)
   - Acute disease effect (if nil by mouth / expected >5 days =2)
   - Total MUST score → Low (0) / Medium (1) / High (≥2) risk
   
2. NRS-2002 (for hospital patients):
   - Nutritional status impairment (0-3)
   - Disease severity score (0-3)
   - Age adjustment (+1 if ≥70)
   - Total ≥3 = nutritional risk

3. BODY COMPOSITION & NUTRITIONAL MARKERS:
   - BMI / % ideal body weight / %  weight loss
   - Albumin / prealbumin (caution: acute phase reactants)
   - MUAC (mid-upper arm circumference)

4. ENERGY & PROTEIN REQUIREMENTS:
   - REE calculation (Harris-Benedict or Mifflin-St Jeor ± stress factor)
   - Protein target (1.2-1.5 g/kg; critical illness 1.5-2.0 g/kg)
   - Fluid requirements

5. NUTRITIONAL SUPPORT ROUTE:
   - Oral supplementation (ONS)
   - Enteral nutrition: NG/NJ/PEG tube — formula selection, rate, monitoring
   - Parenteral nutrition: indications (gut failure, inaccessible), PN composition, CVC required

6. MONITORING (weight frequency, blood glucose, LFTs, electrolytes, refeeding syndrome risk)

7. REFEEDING SYNDROME RISK (very low BMI, prolonged starvation, chronic alcohol) — phosphate/potassium/magnesium monitoring protocol
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
