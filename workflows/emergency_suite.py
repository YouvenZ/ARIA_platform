"""
workflows/emergency_suite.py — 4 additional emergency medicine workflow chains
(triage_flag, qsofa, wells_pe, gcs_calc, clinical_reasoning_chain, parallel_dx_synthesis
already exist — making 10 total for the category).

Workflows:
  1. trauma_primary_survey     — ATLS primary survey + resuscitation
  2. anaphylaxis_protocol      — Anaphylaxis grading + epinephrine protocol
  3. aki_staging               — KDIGO AKI staging + management
  4. poisoning_triage          — Overdose/poisoning assessment + antidotes
"""

from __future__ import annotations
import logging
from workflows.base import ClinicalWorkflow, InputType
from llm_config import llm_completion

logger = logging.getLogger(__name__)

def _llm(system: str, prompt: str, max_tokens: int = 1000) -> str:
    try:
        resp = llm_completion(
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": prompt}],
            max_tokens=max_tokens, temperature=0.1,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        return f"[LLM unavailable — demo mode. Error: {exc}]"

def _text(data: dict) -> str:
    return (data.get("clinical_note") or data.get("text") or
            data.get("uploaded_text") or str(data))[:4000]


class TraumaPrimarySurveyWorkflow(ClinicalWorkflow):
    workflow_id = "trauma_primary_survey"
    name        = "ATLS Trauma Primary Survey"
    icon        = "siren"
    description = ("Structures ATLS primary survey (ABCDE), identifies life-threatening injuries, "
                   "generates resuscitation priorities and secondary survey checklist.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Advanced Trauma Life Support (ATLS) 10th Edition"
    specialty   = "emergency"

    def validate_input(self, data):
        return [] if _text(data) else ["trauma presentation or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a trauma surgeon and emergency physician trained in ATLS.",
            f"""Conduct an ATLS primary survey for the following trauma presentation:
{note}

Structured Primary Survey Report:
A — AIRWAY (with C-spine protection):
   - Airway patent/compromised/lost
   - Interventions: positioning, chin lift, jaw thrust, suction, airway adjunct, RSI criteria
   - C-spine immobilisation status

B — BREATHING AND VENTILATION:
   - Life-threatening chest injuries: tension pneumothorax, open pneumothorax, massive haemothorax, flail chest, cardiac tamponade
   - RR, SpO2, air entry bilateral, trachea deviation
   - Interventions: O2, needle decompression, chest drain, thoracotomy

C — CIRCULATION AND HAEMORRHAGE CONTROL:
   - Haemorrhagic shock class (I-IV by HR/BP/RR/GCS/urine output)
   - External haemorrhage control (direct pressure, tourniquet, wound packing)
   - IV access (2x large-bore IVC or IO)
   - Massive haemorrhage protocol: 1:1:1 pRBC:FFP:platelets
   - FAST ultrasound findings

D — DISABILITY (NEUROLOGICAL STATUS):
   - GCS, pupils (PERLA), limb movement
   - Blood glucose
   - Herniation signs

E — EXPOSURE AND ENVIRONMENT:
   - Full exposure with hypothermia prevention
   - Log roll and posterior assessment
   - AMPLE history (Allergies, Meds, PMH, Last meal, Events)

LIFE-THREATENING INJURY PRIORITY LIST (ranked)
RESUSCITATION TARGETS (MAP, HR, SpO2, Temp, lactate)
DAMAGE CONTROL SURGERY triggers
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class AnaphylaxisProtocolWorkflow(ClinicalWorkflow):
    workflow_id = "anaphylaxis_protocol"
    name        = "Anaphylaxis Recognition & Management"
    icon        = "alert-triangle"
    description = ("Grades anaphylaxis severity (Ring & Messmer), generates immediate "
                   "adrenaline protocol, and provides post-anaphylaxis care plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "WAO / Resuscitation Council UK Anaphylaxis Guidelines 2021"
    specialty   = "emergency"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical presentation required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an emergency physician and allergist.",
            f"""Assess and manage the following anaphylaxis presentation:
{note}

Provide:
1. ANAPHYLAXIS DIAGNOSIS CRITERIA (Sampson criteria — any of 3 scenarios met?)
2. RING & MESSMER GRADING:
   - Grade I: Cutaneous only (urticaria, angioedema)
   - Grade II: Moderate (cutaneous + hypotension/tachy + mild bronchospasm + GI)
   - Grade III: Severe (cardiovascular collapse, severe bronchospasm, loss of consciousness)
   - Grade IV: Cardiac/respiratory arrest
3. TRIGGER IDENTIFICATION (food/drug/venom/latex/idiopathic/exercise)
4. IMMEDIATE MANAGEMENT (ABCDE approach):
   a. POSITION: supine with legs elevated (unless pregnant/breathing difficulty → sitting)
   b. ADRENALINE (EPINEPHRINE): IM into outer thigh
      - Adult: 0.5 mg (500 mcg) IM = 0.5 mL of 1:1000 (1 mg/mL)
      - Child 6-12y: 0.3 mg | 6mo-6y: 0.15 mg | <6mo: 0.1 mg
      - Repeat after 5 min if no improvement
      - IV adrenaline: only Grade III-IV, titrated infusion, resuscitation setting
   c. OXYGEN: High-flow 15L/min non-rebreather
   d. IV ACCESS + FLUIDS: 500-1000 mL 0.9% NaCl bolus
   e. ANTIHISTAMINES (chlorphenamine) + H2 blocker — second line, not first
   f. STEROIDS (hydrocortisone IV) — second line, prevent biphasic
5. MONITORING (HR, BP, SpO2, peak flow/spirometry EVERY 5 MINUTES)
6. BIPHASIC REACTION (observation period: 6-12h for grade II-III, 24h for grade III)
7. POST-ANAPHYLAXIS DISCHARGE PLAN:
   - Prescribe 2x adrenaline auto-injectors (EpiPen/Emerade/Jext) — train patient and family
   - Allergen avoidance counselling
   - Medic-Alert bracelet
   - Referral to allergy specialist (skin prick testing/RAST within 4-6 weeks)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class AkiStagingWorkflow(ClinicalWorkflow):
    workflow_id = "aki_staging"
    name        = "Acute Kidney Injury (AKI) KDIGO Staging"
    icon        = "activity"
    description = ("Applies KDIGO 2012 AKI staging criteria, differentiates pre-renal/intrinsic/post-renal, "
                   "and generates management pathway including RRT criteria.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "KDIGO Clinical Practice Guideline for AKI 2012"
    specialty   = "emergency"

    def validate_input(self, data):
        return [] if _text(data) else ["renal function or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a nephrologist and intensivist specialising in acute kidney injury.",
            f"""Stage and manage the following AKI presentation:
{note}

Provide:
1. KDIGO AKI STAGING (based on creatinine or urine output):
   - Stage 1: Creatinine ×1.5-1.9 baseline or +0.3 mg/dL within 48h; OR urine output <0.5 mL/kg/h for 6-12h
   - Stage 2: Creatinine ×2.0-2.9 baseline; OR urine output <0.5 mL/kg/h >12h
   - Stage 3: Creatinine ×3.0 baseline or ≥4 mg/dL; OR urine output <0.3 mL/kg/h >24h or anuria >12h; OR started on RRT
2. BASELINE CREATININE estimation (prior values, hospital records, CKD-EPI back-calculation)
3. AKI AETIOLOGY CATEGORISATION:
   - Pre-renal (hypovolaemia, cardiac, sepsis, renal artery stenosis) — FENa <1%, FEUREA <35%
   - Intrinsic renal (ATN, GN, AIN, vascular) — FENa >2%
   - Post-renal (obstruction) — ultrasound findings, residual post-void
4. AKI AETIOLOGY — most likely cause with clinical reasoning
5. IMMEDIATE MANAGEMENT:
   - Stop nephrotoxins (NSAIDs, aminoglycosides, contrast, ACE-I if pre-renal)
   - If pre-renal: fluid resuscitation (type and volume)
   - If post-renal: catheterisation, urological consult
   - If intrinsic: specific therapy (steroids for AIN, plasma exchange for TTP)
6. MONITORING (creatinine frequency, fluid balance, electrolytes, acid-base)
7. RENAL REPLACEMENT THERAPY INDICATIONS (AEIOU mnemonic: Acidosis, Electrolytes, Ingestion, Overload, Uraemia)
8. DIALYSIS MODALITY (CVVHDF vs IHD vs SLED — haemodynamic stability criteria)
9. NEPHROLOGY REFERRAL CRITERIA
10. AKI RECOVERY MONITORING and follow-up
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PoisoningTriageWorkflow(ClinicalWorkflow):
    workflow_id = "poisoning_triage"
    name        = "Poisoning & Overdose Assessment"
    icon        = "flask-conical"
    description = ("Identifies toxidrome, guides decontamination and antidote selection, "
                   "monitors vital signs for specific drug classes, and generates toxicology management plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "TOXBASE / Clinical Toxicology Guidelines"
    specialty   = "emergency"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical presentation or substance history required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical toxicologist and emergency physician.",
            f"""Assess and manage the following poisoning/overdose:
{note}

Provide:
1. TOXIDROME IDENTIFICATION:
   - Sympathomimetic (tachycardia, hypertension, hyperthermia, mydriasis, agitation)
   - Cholinergic / SLUDGE-M (salivation, lacrimation, urination, defaecation, GI, emesis, miosis, bradycardia, bronchospasm)
   - Opioid (miosis, bradypnoea, coma, bradycardia)
   - Sedative-hypnotic / anticholinergic / serotonin syndrome / neuroleptic malignant syndrome
2. SUBSTANCE IDENTIFIED or SUSPECTED (drug name, dose, time of ingestion, route)
3. RISK STRATIFICATION (minimal/mild/moderate/severe toxicity based on likely dose)
4. DECONTAMINATION:
   - Activated charcoal: within 1h of ingestion, substance adsorbs (not iron/Li/alcohol/caustics), no airway compromise
   - Gastric lavage: rarely indicated, specific scenarios
   - Enhanced elimination: urine alkalinisation (salicylates), haemodialysis (Li, metformin, valproate), haemoperfusion
5. SPECIFIC ANTIDOTES:
   - Paracetamol: N-acetylcysteine (treatment line from Rumack-Matthew nomogram)
   - Opioids: Naloxone IV/IM/IN (repeated doses, continuous infusion for long-acting opioids)
   - Benzodiazepines: Flumazenil (caution: seizure risk)
   - Organophosphates: Atropine + Pralidoxime
   - Beta-blockers: Glucagon/High-dose insulin + lipid emulsion
   - TCAs: Sodium bicarbonate (QRS >120ms, arrhythmias)
   - Digoxin: DigiFab (Fab fragments)
   - CO: 100% O2, hyperbaric O2 criteria
   - Iron: Desferrioxamine
6. MONITORING (ECG, serial bloods — paracetamol level at 4h, renal, LFTs, acid-base)
7. PSYCHIATRIC ASSESSMENT (intent, safety plan, Mental Health Act)
8. NATIONAL POISONS INFORMATION SERVICE consultation triggers
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
