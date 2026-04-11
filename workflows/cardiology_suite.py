"""
workflows/cardiology_suite.py — 10 cardiology clinical workflow chains.

Workflows:
  1. ecg_interpreter          — 12-lead ECG rhythm & morphology analysis
  2. heart_failure_staging     — NYHA / ACC-AHA heart failure staging
  3. chadsvasc_calc            — CHA2DS2-VASc score for AF stroke risk
  4. has_bled_calc             — HAS-BLED bleeding risk score
  5. stemi_protocol            — STEMI identification + management pathway
  6. echo_reporter             — Echocardiography findings reporter
  7. hypertension_mgr          — Hypertension staging & management plan
  8. lipid_cv_risk             — Lipid panel + Framingham CV risk
  9. cardiac_arrest_debrief    — Post-cardiac arrest care plan (ROSC)
  10. pericarditis_dx          — Pericarditis/myocarditis diagnostic support

Each workflow accepts text, PDF, or structured JSON via the standard
`clinical_note` / `data` input keys (see InputType metadata).
All LLM steps use litellm via llm_config.llm_completion().
"""

from __future__ import annotations
import json, logging
from workflows.base import ClinicalWorkflow, InputType, WorkflowResult, WorkflowStatus
from llm_config import llm_completion

logger = logging.getLogger(__name__)

# ── Shared helper ─────────────────────────────────────────────────────────────
def _llm(system: str, prompt: str, max_tokens: int = 900) -> str:
    try:
        resp = llm_completion(
            messages=[{"role": "system", "content": system},
                      {"role": "user",   "content": prompt}],
            max_tokens=max_tokens, temperature=0.1,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        logger.warning("LLM call failed: %s", exc)
        return f"[LLM unavailable — demo mode. Error: {exc}]"


def _text(data: dict) -> str:
    return (data.get("clinical_note") or data.get("text") or
            data.get("uploaded_text") or str(data))[:4000]


# ════════════════════════════════════════════════════════════════════════════════
# 1. ECG Interpreter
# ════════════════════════════════════════════════════════════════════════════════
class EcgInterpreterWorkflow(ClinicalWorkflow):
    workflow_id  = "ecg_interpreter"
    name         = "ECG Interpreter"
    icon         = "heart-pulse"
    description  = ("Analyses 12-lead ECG findings — rhythm, rate, axis, intervals, "
                    "morphology, ST changes — and generates a structured cardiology report.")
    input_types  = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol     = "AHA / ESC ECG Interpretation Standards"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if (_text(data) or data.get("uploaded_images")) else ["clinical_note or ecg image required"]

    def execute(self, data):
        content = _text(data)
        if data.get("uploaded_images"):
            content = f"[ECG image attached — {len(data['uploaded_images'])} image(s)]\n{content}"
        report = _llm(
            "You are a specialist cardiologist and ECG expert. Analyse ECG findings precisely.",
            f"""Analyse the following ECG description or image description and provide a structured report:

{content}

Return a structured ECG report with these sections:
1. HEART RATE & RHYTHM (rate, regular/irregular, rhythm diagnosis)
2. AXIS (P-wave, QRS, T-wave axes)
3. INTERVALS (PR, QRS, QT/QTc)
4. WAVEFORM ANALYSIS (P waves, QRS complexes, ST segments, T waves)
5. KEY FINDINGS (list the 3-5 most important findings)
6. DIAGNOSIS (primary ECG diagnosis)
7. CLINICAL SIGNIFICANCE & URGENCY (routine / urgent / emergent)
8. RECOMMENDED ACTIONS
""", max_tokens=1200)
        return {
            "summary": report,
            "metrics": {"urgency": "see_report"},
            "protocol_adherence": True,
            "raw_output": report,
        }


# ════════════════════════════════════════════════════════════════════════════════
# 2. Heart Failure Staging
# ════════════════════════════════════════════════════════════════════════════════
class HeartFailureStagingWorkflow(ClinicalWorkflow):
    workflow_id  = "heart_failure_staging"
    name         = "Heart Failure Staging"
    icon         = "heart-pulse"
    description  = ("NYHA functional class + ACC/AHA stage assessment for heart failure. "
                    "Generates management summary and goal-directed therapy checklist.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "ACC/AHA Heart Failure Guidelines 2022"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical_note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a heart failure specialist cardiologist.",
            f"""Based on the following clinical information, stage this heart failure patient:

{note}

Provide:
1. NYHa FUNCTIONAL CLASS (I-IV) with justification
2. ACC/AHA STAGE (A/B/C/D) with justification
3. LEFT VENTRICULAR EJECTION FRACTION category (HFrEF/HFmrEF/HFpEF) if known
4. CURRENT MEDICATIONS — assess for GDMT gaps (ACE-I/ARB/ARNi, beta-blocker, MRA, SGLT2i)
5. KEY MANAGEMENT PRIORITIES (top 3-5 actions)
6. DEVICE THERAPY consideration (ICD/CRT, LVAD criteria)
7. PROGNOSIS & ESCALATION TRIGGERS
8. PATIENT EDUCATION KEY POINTS
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


# ════════════════════════════════════════════════════════════════════════════════
# 3. CHA2DS2-VASc Calculator
# ════════════════════════════════════════════════════════════════════════════════
class ChadsvascCalcWorkflow(ClinicalWorkflow):
    workflow_id  = "chadsvasc_calc"
    name         = "CHA2DS2-VASc Score (AF Stroke Risk)"
    icon         = "calculator"
    description  = ("Calculates CHA2DS2-VASc score for atrial fibrillation stroke risk, "
                    "HAS-BLED bleeding risk, and provides evidence-based anticoagulation recommendation.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "ESC AF Guidelines 2020"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical_note required"]

    def execute(self, data):
        note = _text(data)
        # Step 1: extract parameters
        extraction = _llm(
            "You are a clinical data extraction engine. Extract structured data accurately.",
            f"""Extract the following parameters from this clinical note for CHA2DS2-VASc scoring.
Return ONLY valid JSON:
{{
  "chf": <true/false/null>,
  "hypertension": <true/false/null>,
  "age_75_plus": <true/false/null>,
  "age_65_74": <true/false/null>,
  "diabetes": <true/false/null>,
  "stroke_tia_history": <true/false/null>,
  "vascular_disease": <true/false/null>,
  "female": <true/false/null>,
  "age": <number or null>
}}

Clinical note:
{note}
""", max_tokens=300)
        # Parse extracted params
        params = {}
        try:
            params = json.loads(extraction)
        except Exception:
            pass

        # Calculate score
        score = 0
        score += 1 if params.get("chf") else 0
        score += 1 if params.get("hypertension") else 0
        score += 2 if params.get("age_75_plus") else 0
        score += 1 if params.get("diabetes") else 0
        score += 2 if params.get("stroke_tia_history") else 0
        score += 1 if params.get("vascular_disease") else 0
        score += 1 if params.get("age_65_74") else 0
        score += 1 if params.get("female") else 0

        # Interpretation
        if score == 0:
            risk_cat = "Low risk"
            ac_rec   = "No anticoagulation recommended"
        elif score == 1:
            risk_cat = "Low-moderate risk"
            ac_rec   = "Consider anticoagulation (especially if male)"
        else:
            risk_cat = "High risk"
            ac_rec   = "Anticoagulation recommended (DOAC preferred over warfarin)"

        report = _llm(
            "You are a cardiologist specialising in atrial fibrillation management.",
            f"""For a patient with CHA2DS2-VASc score of {score} ({risk_cat}):
Extracted parameters: {json.dumps(params, indent=2)}
Recommendation: {ac_rec}

Provide:
1. CHADSVASC BREAKDOWN (each component and points)
2. ANNUAL STROKE RISK (approximate % from literature)
3. ANTICOAGULATION RECOMMENDATION with drug choice rationale (DOAC vs warfarin)
4. CONTRAINDICATIONS to check
5. ADDITIONAL CONSIDERATIONS (rate vs rhythm control, cardioversion)
""")
        return {
            "summary": report,
            "metrics": {"chadsvasc_score": score, "risk_category": risk_cat},
            "protocol_adherence": True,
            "raw_output": report,
        }


# ════════════════════════════════════════════════════════════════════════════════
# 4. HAS-BLED Bleeding Risk
# ════════════════════════════════════════════════════════════════════════════════
class HasBledCalcWorkflow(ClinicalWorkflow):
    workflow_id  = "has_bled_calc"
    name         = "HAS-BLED Bleeding Risk Score"
    icon         = "droplets"
    description  = ("Calculates HAS-BLED score for major bleeding risk on anticoagulation "
                    "and provides modifiable risk factor recommendations.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "ESC Guidelines — HAS-BLED Score"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical_note required"]

    def execute(self, data):
        note = _text(data)
        extraction = _llm(
            "Extract clinical parameters accurately. Return ONLY JSON.",
            f"""Extract HAS-BLED parameters from this note. Return ONLY valid JSON:
{{
  "hypertension_uncontrolled": <true/false/null>,
  "renal_dysfunction": <true/false/null>,
  "liver_dysfunction": <true/false/null>,
  "stroke_history": <true/false/null>,
  "bleeding_history_or_anemia": <true/false/null>,
  "labile_inr": <true/false/null>,
  "elderly_over65": <true/false/null>,
  "antiplatelet_nsaid_use": <true/false/null>,
  "alcohol_excess": <true/false/null>
}}
Note: {note}
""", max_tokens=250)
        params = {}
        try:
            params = json.loads(extraction)
        except Exception:
            pass

        score = sum([
            1 if params.get("hypertension_uncontrolled") else 0,
            1 if params.get("renal_dysfunction") else 0,
            1 if params.get("liver_dysfunction") else 0,
            1 if params.get("stroke_history") else 0,
            1 if params.get("bleeding_history_or_anemia") else 0,
            1 if params.get("labile_inr") else 0,
            1 if params.get("elderly_over65") else 0,
            1 if params.get("antiplatelet_nsaid_use") else 0,
            1 if params.get("alcohol_excess") else 0,
        ])

        risk_cat = "Low" if score <= 1 else ("Intermediate" if score == 2 else "High")
        report = _llm(
            "You are a cardiologist and haematologist.",
            f"""HAS-BLED score = {score} ({risk_cat} bleeding risk).
Parameters: {json.dumps(params)}
Clinical note context: {note[:500]}

Provide:
1. HAS-BLED SCORE BREAKDOWN
2. ANNUAL MAJOR BLEEDING RISK (% estimate)
3. MODIFIABLE RISK FACTORS and how to address each
4. ANTICOAGULATION DECISION — balance against CHA2DS2-VASc
5. MONITORING AND SAFETY PLAN
""")
        return {
            "summary": report,
            "metrics": {"has_bled_score": score, "risk_category": risk_cat},
            "protocol_adherence": True,
            "raw_output": report,
        }


# ════════════════════════════════════════════════════════════════════════════════
# 5. STEMI Protocol
# ════════════════════════════════════════════════════════════════════════════════
class StemiProtocolWorkflow(ClinicalWorkflow):
    workflow_id  = "stemi_protocol"
    name         = "STEMI Recognition & Reperfusion Protocol"
    icon         = "alert-triangle"
    description  = ("Identifies STEMI criteria from ECG description, calculates door-to-balloon "
                    "time targets, and generates immediate management checklist.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "ACC/AHA STEMI Guidelines 2013 (Updated 2022)"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical_note or ECG description required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an interventional cardiologist and emergency medicine expert.",
            f"""Evaluate the following for STEMI and generate a management protocol:

{note}

Provide:
1. STEMI CRITERIA (met/not met/equivocal) — ST elevation thresholds, lead groups, LBBB
2. INFARCT TERRITORY (anterior/inferior/lateral/posterior/RV based on lead distribution)
3. CULPRIT VESSEL (likely LAD/RCA/LCx)
4. STEMI MIMICS to exclude (LVH, pericarditis, BER, Brugada, Takotsubo)
5. IMMEDIATE MANAGEMENT (first 10 minutes) — Aspirin + P2Y12, anticoagulation, oxygen
6. REPERFUSION STRATEGY — Primary PCI (preferred) vs thrombolysis criteria
7. DOOR-TO-BALLOON TIME TARGET and escalation actions
8. ICU/CCU ADMISSION ORDERS
9. CARDIOGENIC SHOCK SCREENING (Killip classification)
10. SECONDARY PREVENTION checklist
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


# ════════════════════════════════════════════════════════════════════════════════
# 6. Echo Reporter
# ════════════════════════════════════════════════════════════════════════════════
class EchoReporterWorkflow(ClinicalWorkflow):
    workflow_id  = "echo_reporter"
    name         = "Echocardiography Report Generator"
    icon         = "scan-line"
    description  = ("Structures raw echocardiography measurements into a formal ASE-compliant "
                    "report with interpretation, grading, and clinical recommendations.")
    input_types  = [InputType.TEXT, InputType.PDF, InputType.CSV]
    protocol     = "ASE Guidelines for Cardiac Chamber Quantification 2015"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["echo measurements or report text required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a specialist echocardiographer and cardiologist.",
            f"""Structure the following echocardiography data into a formal report:

{note}

Provide an ASE-format echo report:
1. STUDY QUALITY (image quality, windows)
2. LEFT VENTRICLE — dimensions (LVEDD, LVESD), wall thickness (IVS, PW), EF (biplane), wall motion
3. RIGHT VENTRICLE — size, function (TAPSE, S'), pressure (RVSP/estimated PASP)
4. LEFT ATRIUM — size (volume index), appendage
5. RIGHT ATRIUM — size, IVC
6. VALVES — AV (area, gradient, AR), MV (area, gradient, MR), TV (TR, RVSP), PV
7. PERICARDIUM — effusion, constrictive features
8. DIASTOLIC FUNCTION — grade (I/II/III), E/A, DT, e'/E/e'
9. SUMMARY & IMPRESSION
10. CLINICAL RECOMMENDATIONS
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


# ════════════════════════════════════════════════════════════════════════════════
# 7. Hypertension Manager
# ════════════════════════════════════════════════════════════════════════════════
class HypertensionMgrWorkflow(ClinicalWorkflow):
    workflow_id  = "hypertension_mgr"
    name         = "Hypertension Staging & Management"
    icon         = "gauge"
    description  = ("Stages hypertension per ACC/AHA 2017, identifies secondary causes, "
                    "calculates target-organ damage, and generates management plan.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "ACC/AHA 2017 Hypertension Guidelines"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["blood pressure values or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a hypertension specialist cardiologist.",
            f"""Evaluate and manage the following hypertension presentation:

{note}

Provide:
1. BP STAGING (ACC/AHA 2017): Normal / Elevated / Stage 1 / Stage 2 / Hypertensive Crisis
2. HYPERTENSIVE URGENCY vs EMERGENCY assessment
3. SECONDARY HYPERTENSION SCREENING — red flags for renovascular, primary aldosteronism, phaeochromocytoma, sleep apnoea, drug-induced
4. TARGET ORGAN DAMAGE — heart, kidneys, eyes, brain, vessels
5. 10-YEAR ASCVD RISK (Pooled Cohort Equation factors)
6. TREATMENT TARGETS — BP goal based on risk profile
7. LIFESTYLE MODIFICATIONS (DASH diet, sodium, weight, exercise, alcohol, smoking)
8. PHARMACOTHERAPY SELECTION — first-line agents + compelling indications/contraindications
9. BP MONITORING PLAN & FOLLOW-UP SCHEDULE
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


# ════════════════════════════════════════════════════════════════════════════════
# 8. Lipid & CV Risk
# ════════════════════════════════════════════════════════════════════════════════
class LipidCvRiskWorkflow(ClinicalWorkflow):
    workflow_id  = "lipid_cv_risk"
    name         = "Lipid Panel & Cardiovascular Risk Stratification"
    icon         = "trending-up"
    description  = ("Interprets lipid panel results, calculates ASCVD risk, assigns ACC/AHA "
                    "statin benefit group, and generates treatment plan.")
    input_types  = [InputType.TEXT, InputType.PDF, InputType.CSV]
    protocol     = "ACC/AHA 2019 Cholesterol Guidelines"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["lipid panel values or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a preventive cardiologist and lipidologist.",
            f"""Analyse the following lipid panel and cardiovascular risk data:

{note}

Provide:
1. LIPID PANEL INTERPRETATION
   - Total Cholesterol (normal range), LDL-C (primary target), HDL-C, Triglycerides, Non-HDL-C
   - LDL/HDL ratio
2. CARDIOVASCULAR RISK CATEGORY — Very High / High / Borderline / Low (ACC/AHA)
3. 10-YEAR ASCVD RISK (if age/sex/BP/smoking/diabetes available)
4. PRIMARY vs SECONDARY PREVENTION context
5. LDL-C TARGET (based on risk category)
6. STATIN BENEFIT GROUP and intensity recommendation
7. ADDITIONAL LIPID-LOWERING THERAPY — ezetimibe, PCSK9 inhibitors (thresholds)
8. SECONDARY CAUSES to exclude (hypothyroidism, DM, renal/hepatic disease, drugs)
9. LIFESTYLE + DIETARY RECOMMENDATIONS
10. MONITORING PLAN (repeat panel timing, liver function, CK)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


# ════════════════════════════════════════════════════════════════════════════════
# 9. Post-Cardiac Arrest Care Plan
# ════════════════════════════════════════════════════════════════════════════════
class CardiacArrestDebriefWorkflow(ClinicalWorkflow):
    workflow_id  = "cardiac_arrest_debrief"
    name         = "Post-Cardiac Arrest (ROSC) Care Plan"
    icon         = "heart-handshake"
    description  = ("Generates comprehensive post-ROSC care bundle: targeted temperature management, "
                    "coronary angiography decision, neurological prognostication plan.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "AHA 2020 Post-Cardiac Arrest Care Guidelines"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["arrest summary or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an intensivist and cardiologist specialising in post-cardiac arrest care.",
            f"""Generate a post-ROSC (Return of Spontaneous Circulation) care plan based on:

{note}

Include:
1. ARREST SUMMARY (shockable vs non-shockable, duration, bystander CPR, downtime)
2. HAEMODYNAMIC STABILISATION — MAP targets, vasopressors, fluid resuscitation
3. AIRWAY & VENTILATION — intubation, oxygen targets (SpO2 94-98%), protective ventilation
4. TARGETED TEMPERATURE MANAGEMENT (TTM) — 32-36°C indication, duration, rewarming
5. CORONARY ANGIOGRAPHY DECISION — STEMI, NSTEMI/shock, empiric cath
6. BRAIN PROTECTION — CT head, avoid hypoxia, normocapnia, glucose, seizure prophylaxis
7. 72-HOUR NEUROLOGICAL PROGNOSTICATION PLAN — EEG, SSEP, brain MRI timing, exam findings
8. ICU BUNDLE (pneumonia prevention, DVT, stress ulcer, glycaemic control)
9. FAMILY COMMUNICATION and prognosis discussion framework
10. IMPLANTABLE DEFIBRILLATOR CONSIDERATION
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


# ════════════════════════════════════════════════════════════════════════════════
# 10. Pericarditis / Myocarditis Diagnostic Support
# ════════════════════════════════════════════════════════════════════════════════
class PericarditisDxWorkflow(ClinicalWorkflow):
    workflow_id  = "pericarditis_dx"
    name         = "Pericarditis / Myocarditis Diagnostic Support"
    icon         = "shield-alert"
    description  = ("Applies ESC diagnostic criteria for pericarditis and myocarditis. "
                    "Generates differential diagnosis, risk stratification, and treatment plan.")
    input_types  = [InputType.TEXT, InputType.PDF]
    protocol     = "ESC Guidelines on Pericardial Diseases 2015"
    specialty    = "cardiology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical note with symptoms and investigations required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a cardiologist specialising in pericardial and myocardial diseases.",
            f"""Evaluate the following for pericarditis/myocarditis:

{note}

Provide:
1. ESC DIAGNOSTIC CRITERIA for PERICARDITIS (typical chest pain, pericardial rub, ECG changes, effusion) — criteria met?
2. ESC LAKE LOUISE CRITERIA for MYOCARDITIS (if cardiac MRI data available)
3. DIFFERENTIAL DIAGNOSIS ranked by likelihood (ACS, GORD, pleuritis, PE, aortic dissection, costochondritis)
4. HIGH-RISK FEATURES requiring hospitalisation (fever >38°C, subacute onset, oral anticoagulation, trauma, effusion >20mm, troponin elevation, failure to respond to NSAID)
5. INVESTIGATIONS REQUIRED (ECG serial, echo, cardiac MRI, troponin, CRP/ESR, viral serology)
6. TREATMENT PLAN — NSAID + colchicine + PPI, duration, steroid indications, exercise restriction
7. MONITORING & FOLLOW-UP
8. COMPLICATIONS to watch: constrictive pericarditis, cardiac tamponade, relapse
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
