"""
workflows/pharmacy_suite.py — 8 additional pharmacy workflow chains
(medrec_guard.py and rx_interact.py already exist — making 10 total).

Workflows:
  1. renal_dose_adjust     — Renal dose adjustment (CrCl/eGFR)
  2. hepatic_dose_adjust   — Hepatic dose adjustment (Child-Pugh)
  3. anticoagulation_mgr   — Warfarin/DOAC management
  4. chemotherapy_dose     — Chemo dose calculation (BSA/AUC)
  5. pain_ladder_rx        — WHO analgesic ladder + opioid rotation
  6. abx_stewardship       — Antibiotic stewardship advisor
  7. tpn_calculator        — Total parenteral nutrition formulation
  8. nti_monitoring        — Narrow therapeutic index drug monitoring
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


class RenalDoseAdjustWorkflow(ClinicalWorkflow):
    workflow_id = "renal_dose_adjust"
    name        = "Renal Dose Adjustment Calculator"
    icon        = "calculator"
    description = ("Calculates CrCl (Cockcroft-Gault) and eGFR, applies renal dosing "
                   "adjustments for key drug classes, and flags renally-cleared medications.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "Cockcroft-Gault / CKD-EPI + Renal Drug Database"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["patient demographics and creatinine required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical pharmacist specialising in renal drug dosing.",
            f"""Calculate renal function and adjust medications:
{note}

Provide:
1. RENAL FUNCTION CALCULATION:
   - Cockcroft-Gault CrCl = (140-age) × weight(kg) × [0.85 if female] / (72 × SCr mg/dL)
   - CKD-EPI eGFR (for classification)
   - KDIGO CKD Stage (G1-G5 based on eGFR + A1-A3 for albuminuria)
2. MEDICATIONS REQUIRING DOSE ADJUSTMENT (for each drug listed):
   - Drug name
   - Normal dose
   - Adjusted dose based on CrCl/eGFR
   - Dosing interval change
   - Additional monitoring requirements
3. MEDICATIONS TO AVOID in severe renal impairment:
   - NSAIDs, metformin (<30 mL/min), SGLT2i (<45), direct thrombin inhibitors, some DOACs
   - Contrast agents (nephrotoxicity risk, hydration protocol)
4. DRUGS REQUIRING THERAPEUTIC DRUG MONITORING in CKD:
   - Digoxin, vancomycin, aminoglycosides, lithium
5. NEPHROTOXIN REVIEW — identify and recommend alternatives
6. DIALYSIS SUPPLEMENTAL DOSING (HD-cleared drugs: give after dialysis session)
7. MONITORING PLAN (creatinine + electrolyte frequency, signs of drug toxicity)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class HepaticDoseAdjustWorkflow(ClinicalWorkflow):
    workflow_id = "hepatic_dose_adjust"
    name        = "Hepatic Dose Adjustment (Child-Pugh)"
    icon        = "calculator"
    description = ("Calculates Child-Pugh score, determines hepatic dose adjustments "
                   "for CYP450-metabolised drugs, and flags hepatotoxic medications.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "Child-Pugh Classification + Hepatic Drug Dosing Guidelines"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["liver function tests and clinical data required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical pharmacist and hepatologist.",
            f"""Calculate Child-Pugh score and adjust medications for hepatic impairment:
{note}

Provide:
1. CHILD-PUGH SCORING (points 1-3 for each):
   - Total Bilirubin (<34=1, 34-51=2, >51=3 μmol/L)
   - Albumin (>35=1, 28-35=2, <28=3 g/L)
   - INR/PT (<1.7=1, 1.7-2.3=2, >2.3=3)
   - Ascites (none=1, mild/controlled=2, severe=3)
   - Hepatic Encephalopathy grade (none=1, grade I-II=2, grade III-IV=3)
2. CHILD-PUGH CLASS: A=5-6, B=7-9, C=10-15 (with 1-2yr survival estimates)
3. MELD SCORE if available (6.43×[lnBilirubin + lnCreatinine + lnINR] + 9.57)
4. DRUG DOSE ADJUSTMENTS by hepatic class:
   - Child-Pugh A: usually full dose
   - Child-Pugh B: moderate reductions (25-50%) for high first-pass CYP metabolised drugs
   - Child-Pugh C: major reductions or avoid (morphine/opioids, statins, antifungals, antiretrovirals)
5. DRUGS TO AVOID in significant hepatic impairment (NSAIDs, methotrexate, valproate, isoniazid, paracetamol high dose)
6. HEPATOTOXICITY MONITORING (LFT baseline + repeat at 1-2 weeks after new medication)
7. PARACETAMOL maximum dose recommendation (2g/day max in significant liver disease)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class AnticoagulationMgrWorkflow(ClinicalWorkflow):
    workflow_id = "anticoagulation_mgr"
    name        = "Anticoagulation Management"
    icon        = "pill"
    description = ("Manages warfarin (TTR/INR targets, dose adjustment, bridging) and "
                   "DOAC dosing (indication-specific). Generates bleeding protocol and reversal agents.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "ACCP Antithrombotic Therapy Guidelines 10th Edition"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["anticoagulation data or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical pharmacist specialising in thrombosis and haemostasis.",
            f"""Provide anticoagulation management guidance:
{note}

Provide:
1. INDICATION FOR ANTICOAGULATION (VTE acute/extended/secondary prevention; AF; mechanical valve; ACS; other)
2. WARFARIN MANAGEMENT:
   - INR target range (VTE/AF: 2.0-3.0; mechanical mitral: 2.5-3.5; aortic: 2.0-3.0)
   - TTR (time in therapeutic range) — target >70%
   - Dose adjustment algorithm (Fennerty nomogram or institutional protocol)
   - Drug and food interactions (CYP2C9 inhibitors: fluconazole, metronidazole, amiodarone; inducers: rifampicin, carbamazepine, St John's Wort)
   - Supratherapeutic INR management (hold, Vitamin K dose by INR + bleeding status)
3. DOAC GUIDANCE (apixaban/rivaroxaban/dabigatran/edoxaban):
   - Indication-specific dosing (AF dose vs VTE dose — different for each DOAC)
   - Renal function requirements (eGFR thresholds for each DOAC)
   - Drug interactions (P-gp and CYP3A4 inhibitors/inducers)
   - Monitoring (annual renal function; no routine drug levels except dabigatran in specific scenarios)
4. BRIDGING THERAPY guidance (warfarin interruption for procedures — based on bleeding risk vs thrombotic risk)
5. BLEEDING MANAGEMENT:
   - Minor: hold, apply pressure, supportive
   - Major: DOAC reversal agents (Andexanet alfa for FXa inhibitors; idarucizumab for dabigatran; 4F-PCC)
   - Warfarin reversal: 4F-PCC ± Vitamin K IV
6. PERIOPERATIVE HOLD PERIODS (each DOAC by renal function and procedure bleeding risk)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ChemoDoseWorkflow(ClinicalWorkflow):
    workflow_id = "chemotherapy_dose"
    name        = "Chemotherapy Dose Calculator"
    icon        = "calculator"
    description = ("Calculates BSA (DuBois/Mosteller), carboplatin AUC dose (Calvert), "
                   "checks protocol-specific dose modifications, and generates toxicity monitoring plan.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "UKONS / ASCO Chemotherapy Safety Standards"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["patient demographics and chemotherapy protocol required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an oncology clinical pharmacist and haematologist.",
            f"""Calculate chemotherapy doses and generate safety plan:
{note}

Provide:
1. BSA CALCULATION:
   - DuBois: BSA = 0.007184 × Height(cm)^0.725 × Weight(kg)^0.425
   - Mosteller: BSA = sqrt([Height(cm) × Weight(kg)] / 3600)
   - Capped vs uncapped BSA (actual vs adjusted body weight for obese patients)

2. PROTOCOL-SPECIFIC DOSE CALCULATIONS:
   - Flat dose: as prescribed
   - Per m² dose: Drug dose (mg/m²) × BSA
   - CARBOPLATIN (Calvert formula): Dose = Target AUC × (GFR + 25)
     GFR estimation: Cockcroft-Gault CrCl, max CrCl = 125 mL/min
     AUC targets: 2 (palliative), 5 (adjuvant), 6 (curative)

3. DOSE MODIFICATION CRITERIA:
   - Haematological toxicity (ANC <1.5, platelets <100 → delay/reduce)
   - Renal impairment adjustments per drug (cisplatin/carboplatin)
   - Hepatic impairment (bilirubins, transaminases thresholds)
   - Performance status (ECOG/KPS cutoff for treatment)
   - Prior treatment (cumulative dose limits: anthracyclines 450 mg/m² doxorubicin)

4. TOXICITY MONITORING (drug-specific):
   - CBC + differential, renal, hepatic — frequency
   - Specific monitoring: platinum neurotoxicity, anthracycline cardiotoxicity (LVEF), 5FU DPD deficiency
   - Anti-emetic protocol

5. PREMEDICATION checklist (steroid, antiemetic, prophylactic GCSF criteria, hydration)
6. HYPERSENSITIVITY REACTION protocol for platinum/taxane
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PainLadderRxWorkflow(ClinicalWorkflow):
    workflow_id = "pain_ladder_rx"
    name        = "Opioid Dose Optimisation & Rotation"
    icon        = "pill"
    description = ("Positions analgesic on WHO ladder, calculates oral morphine equivalents, "
                   "guides opioid rotation between agents, and generates breakthrough dose plan.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "WHO Analgesic Ladder + EAPC Opioid Guidelines"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["pain assessment and current medications required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical pharmacist and palliative medicine specialist.",
            f"""Optimise analgesic therapy and calculate opioid rotation:
{note}

Provide:
1. ORAL MORPHINE EQUIVALENT (OME) CALCULATION for all opioids listed:
   - Codeine: OME = codeine dose ÷ 10
   - Tramadol: OME = tramadol dose ÷ 5
   - Oxycodone: OME = oxycodone dose × 1.5
   - Hydromorphone: OME = hydromorphone dose × 5
   - Fentanyl patch (mcg/h): OME = patch dose × 2.4 (per 24h)
   - Buprenorphine patch (mcg/h): OME = patch dose × 0.075
   - Total 24h OME

2. WHO ANALGESIC LADDER STEP PLACEMENT (current + recommended)

3. OPIOID ROTATION — If rotating to new opioid:
   - Indication for rotation (toxicity, inadequate analgesia, route change)
   - New opioid starting dose = 50-75% of calculated equianalgesic dose (incomplete cross-tolerance)
   - Immediate-release vs modified-release balance (⅔ MR, ⅓ IR for breakthrough)

4. BREAKTHROUGH DOSE CALCULATION:
   - PRN dose = 1/6 of total 24h regular opioid dose (OME)
   - Maximum frequency (4-hourly, oral; 1-2 hourly if IV)
   - Reassessment: if ≥3 breakthroughs in 24h → increase regular dose by 30-50%

5. LAXATIVE PROPHYLAXIS (mandatory with all opioids: co-danthramer/senna+lactulose)

6. ANTI-EMETIC for opioid initiation (metoclopramide/cyclizine, first 2 weeks)

7. OPIOID TOXICITY SIGNS and naloxone protocol (respiratory rate, sedation score, pin-point pupils)

8. ADJUVANT THERAPY for specific pain types (neuropathic/bone/visceral)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class AbxStewardshipWorkflow(ClinicalWorkflow):
    workflow_id = "abx_stewardship"
    name        = "Antibiotic Stewardship Advisor"
    icon        = "shield"
    description = ("Reviews antibiotic appropriateness against infection source + sensitivities. "
                   "Recommends IV-to-oral switch, de-escalation, and duration optimisation.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "NICE AMRS / PHE Antibiotic Stewardship Guidelines"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["infection details or antibiotic prescription required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an antimicrobial pharmacist and infectious disease specialist.",
            f"""Review antibiotic therapy and provide stewardship recommendations:
{note}

Provide:
1. INFECTION SOURCE & SUSPECTED/CONFIRMED PATHOGEN
2. ANTIBIOTIC APPROPRIATENESS REVIEW:
   - Current antibiotic(s): dose, route, frequency, duration
   - Appropriate for indication? (guideline concordance)
   - Spectrum appropriate (not too broad/narrow)?
3. IV-TO-ORAL SWITCH CRITERIA assessment:
   - Patient tolerating oral, absorbing adequately
   - Not high-risk infection (endocarditis, meningitis, bone/joint, neutropenic)
   - Clinically improving (afebrile >24h, WBC trending down, haemodynamically stable)
   - Equivalent oral option available
4. DE-ESCALATION RECOMMENDATION:
   - Steps down from broad-spectrum based on culture results
   - Avoid continuing meropenem/pip-tazo if narrow-spectrum covers the organism
5. DURATION RECOMMENDATION:
   - Evidence-based durations for identified indication
   - Short course vs standard vs extended course criteria
6. TREATMENT FAILURE ASSESSMENT:
   - Clinical response at 48-72h
   - Consider source control, changed sensitivity, PK/PD issues, SSTI vs bacteraemia
7. ALLERGY ASSESSMENT — cross-reactivity: penicillin/cephalosporin (1-2% true cross-reactivity); de-labelling opportunities
8. RENAL/HEPATIC DOSE REVIEW
9. PATIENT COUNSELLING POINTS (complete course, side effects, C.diff risk)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class TpnCalculatorWorkflow(ClinicalWorkflow):
    workflow_id = "tpn_calculator"
    name        = "Total Parenteral Nutrition (TPN) Formulation"
    icon        = "flask"
    description = ("Calculates TPN macro/micronutrient requirements, generates formulation bag, "
                   "plans vascular access, and sets monitoring targets.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "ESPEN Guidelines on Parenteral Nutrition 2018"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["patient demographics and nutritional assessment required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical pharmacist and dietitian specialising in parenteral nutrition.",
            f"""Formulate a TPN regimen:
{note}

Provide:
1. PATIENT ASSESSMENT:
   - Height, weight, BMI, ideal body weight
   - Indication for TPN (non-functional gut, inadequate enteral intake, severe malabsorption)
   - Metabolic stress level (minor/moderate/severe surgery, sepsis, burns, trauma)

2. ENERGY REQUIREMENTS:
   - REE: Harris-Benedict or Mifflin-St Jeor × stress factor (1.2-1.5)
   - Non-protein calories (NPC): standard 25-30 kcal/kg/day
   - ICU: permissive underfeeding phase 1 (15-20 kcal/kg/day)

3. MACRONUTRIENT TARGETS:
   - PROTEIN: 1.2-1.5 g/kg/day (ICU: 1.5-2.0); nitrogen = protein ÷ 6.25
   - CARBOHYDRATE: 3-5 g/kg/day glucose; max glucose infusion rate <4 mg/kg/min
   - LIPID: 1-1.5 g/kg/day; included in NPC; omega-3 consideration if systemic inflammation

4. ELECTROLYTES (standard TPN additions per litre):
   - Sodium 60-100 mmol
   - Potassium 40-60 mmol
   - Phosphate 10-20 mmol
   - Calcium 5-10 mmol
   - Magnesium 8-12 mmol
   - Chloride adjust for acid-base status

5. TRACE ELEMENTS AND VITAMINS: Trace element and vitamin ampoule additions

6. TPN BAG COMPOSITION SUMMARY (per 24h bag):
   - Volume (mL), glucose (g), amino acids (g), lipid (g), total calories (kcal)

7. VASCULAR ACCESS: CVC / PICC line requirement; osmolarity >900 mOsm/L = CVC mandatory

8. MONITORING PLAN:
   - Blood glucose 6-hourly (target 6-10 mmol/L); insulin protocol
   - Electrolytes daily (refeeding syndrome risk: K/Phos/Mg)
   - LFTs and TG weekly
   - Trace elements monthly if long-term

9. COMPLICATIONS to monitor: line sepsis, hyperglycaemia, steatosis, cholelithiasis
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class NtiMonitoringWorkflow(ClinicalWorkflow):
    workflow_id = "nti_monitoring"
    name        = "Narrow Therapeutic Index Drug Monitoring"
    icon        = "gauge"
    description = ("Interprets drug levels for NTI drugs (vancomycin, phenytoin, lithium, "
                   "digoxin, aminoglycosides). Calculates dose adjustments using PK/PD principles.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "PK/PD Monitoring — BNF + Aronson & Hardman NTI Guidelines"
    specialty   = "pharmacy"

    def validate_input(self, data):
        return [] if _text(data) else ["drug level and clinical data required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical pharmacist specialising in therapeutic drug monitoring.",
            f"""Interpret drug levels and adjust doses for NTI drug monitoring:
{note}

Provide guidance for each drug listed:

VANCOMYCIN:
- AUC-guided dosing (target AUC/MIC 400-600 mg·h/L preferred over trough-only)
- Trough target: 15-20 mg/L (serious infections); 10-15 mg/L (less severe)
- Infusion-related reactions (Red Man Syndrome — slow infusion, not allergy)
- Nephrotoxicity risk (concurrent nephrotoxins, AKI monitoring)

AMINOGLYCOSIDES (gentamicin, amikacin, tobramycin):
- Hartmann-Jones or Hartford nomogram for dose individualisation
- Peak (30 min post-infusion): gentamicin 5-10 mg/L; amikacin 20-30 mg/L
- Pre-dose trough: gentamicin <1 mg/L; amikacin <5 mg/L (extended interval)
- Audiometry and nephrotoxicity monitoring

PHENYTOIN:
- Therapeutic range: 10-20 mg/L (total); free phenytoin in hypoalbuminaemia (Sheiner-Tozer)
- Non-linear (Michaelis-Menten) kinetics — small dose changes = large level changes
- Drug interactions (inducers/inhibitors of CYP2C9/CYP2C19)

DIGOXIN:
- Therapeutic range: 0.5-2.0 ng/mL (HF: 0.5-0.9)
- Toxicity features: bradycardia, AV block, nausea/vomiting, xanthopsia
- Interactions: amiodarone, verapamil, macrolides (↑ levels); rifampicin (↓ levels)

LITHIUM:
- 12-hour trough: 0.6-1.0 mmol/L (maintenance); acute mania: 0.8-1.2
- Toxicity at >1.5 mmol/L; severe >2.0 (dialysis may be needed)
- Interactions: NSAIDs, thiazides, ACE-I (all ↑ lithium levels — dangerous)

WARFARIN INR MONITORING — see anticoagulation_mgr workflow

DOSE ADJUSTMENT CALCULATIONS based on measured levels
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
