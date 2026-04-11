"""
workflows/pathology_suite.py — 8 additional pathology & lab workflow chains
(lab_flagr.py and path_scanner.py already exist, making 10 total).

Workflows:
  1. cbc_interpreter       — Complete Blood Count interpretation
  2. coag_panel            — Coagulation panel (PT/APTT/fibrinogen/D-dimer)
  3. metabolic_panel       — Comprehensive metabolic panel + ABG
  4. urinalysis_interp     — Urinalysis + urine culture interpretation
  5. thyroid_panel         — Thyroid function test series
  6. cardiac_biomarkers    — Troponin / BNP / CK-MB / LDH panel
  7. tumor_markers         — Tumour marker interpretation (CEA/CA125/PSA/AFP/Ca19-9)
  8. microbiology_report   — Culture + sensitivity report interpretation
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


class CbcInterpreterWorkflow(ClinicalWorkflow):
    workflow_id = "cbc_interpreter"
    name        = "Complete Blood Count Interpreter"
    icon        = "droplets"
    description = ("Interprets CBC with differential: anaemia classification (MCV-based), "
                   "leucocytosis/leucopenia workup, thrombocytopenia/thrombocytosis DDx.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "WHO / BSH CBC Reference Ranges"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["CBC values or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a consultant haematologist and clinical pathologist.",
            f"""Interpret the following Complete Blood Count (CBC):
{note}

Provide:
1. HAEMOGLOBIN — severity (mild/moderate/severe anaemia; polycythaemia)
2. ANAEMIA CLASSIFICATION by MCV:
   - Microcytic (MCV <80): IDA vs thalassaemia (Mentzer index) vs sideroblastic vs ACD
   - Normocytic (MCV 80-100): ACD, haemolysis, bone marrow failure, renal, mixed
   - Macrocytic (MCV >100): B12/folate, hypothyroid, alcohol, drug-induced, MDS
3. MCV/MCH/MCHC/RDW pattern interpretation
4. WHITE CELL COUNT & DIFFERENTIAL:
   - Neutrophilia (infection, steroids, malignancy, stress)
   - Neutropenia (drug, viral, autoimmune, marrow failure — ANC <0.5 = severe)
   - Lymphocytosis / lymphopenia
   - Eosinophilia / basophilia (haematological malignancy screening)
   - Left shift, toxic granulation, Pelger-Huet
5. PLATELETS — thrombocytopenia DDx (ITP, HIT, DIC, TTP, HUS, marrow failure); thrombocytosis (reactive vs essential)
6. FLAGS FOR HAEMATOLOGICAL MALIGNANCY (blasts, pancytopenia, lymphocytosis >10)
7. RECOMMENDED INVESTIGATIONS
8. URGENCY (routine / urgent / emergency referral to haematology)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class CoagPanelWorkflow(ClinicalWorkflow):
    workflow_id = "coag_panel"
    name        = "Coagulation Panel Interpreter"
    icon        = "activity"
    description = ("Interprets PT/INR, APTT, fibrinogen, D-dimer, thrombin time. "
                   "Identifies coagulopathy type, DIC criteria, and correction plan.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "ISTH DIC Scoring Criteria + BSH Guidelines"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["coagulation results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a haematologist and transfusion medicine specialist.",
            f"""Interpret the following coagulation studies:
{note}

Provide:
1. PT/INR INTERPRETATION (normal range, prolonged: warfarin, liver disease, vitamin K deficiency, factor deficiency, DIC)
2. APTT INTERPRETATION (prolonged: heparin, lupus anticoagulant, factor VIII/IX/XI deficiency, von Willebrand, DIC)
3. FIBRINOGEN (low: DIC, liver disease; elevated: acute phase)
4. D-DIMER (PE/DVT probability, DIC, malignancy, surgery — age-adjusted threshold)
5. THROMBIN TIME (fibrinogen quality, heparin, dabigatran)
6. COAGULOPATHY PATTERN:
   - Isolated PT prolongation: extrinsic pathway (Factor VII, warfarin, liver)
   - Isolated APTT prolongation: intrinsic pathway (factor VIII/IX/XI/XII, lupus anticoagulant)
   - Both prolonged: common pathway (factor X/V/II/I) or combined/DIC
7. ISTH DIC SCORE (if applicable) with overt vs non-overt classification
8. CORRECTION PLAN: FFP / PCC / Vitamin K / fibrinogen concentrate / cryoprecipitate / platelet transfusion
9. PERIOPERATIVE BLEEDING RISK ASSESSMENT
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MetabolicPanelWorkflow(ClinicalWorkflow):
    workflow_id = "metabolic_panel"
    name        = "Comprehensive Metabolic Panel & ABG"
    icon        = "flask"
    description = ("Interprets renal function (eGFR/CKD staging), liver enzymes, electrolytes, "
                   "glucose, and ABG acid-base status using Stewart/Boston approach.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "KDIGO CKD Staging + Boston ABG Rules"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["metabolic panel or blood results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical biochemist, nephrologist, and intensivist.",
            f"""Interpret the following comprehensive metabolic panel:
{note}

Provide:
1. RENAL FUNCTION:
   - Creatinine + eGFR (CKD-EPI formula) → CKD Stage (G1-G5/A1-A3 KDIGO)
   - Urea/BUN ratio (pre-renal vs intrinsic)
   - Acute vs chronic kidney disease features
2. ELECTROLYTES:
   - Na+ (hypo/hypernatraemia — severity, type, correction rate)
   - K+ (hypo/hyperkalaemia — ECG urgency, causes, correction)
   - Cl-/CO2 bicarbonate
   - Anion gap = Na - (Cl + HCO3); normal 8-12; elevated: MUDPILES mnemonic
   - Corrected calcium + phosphate + magnesium
3. LIVER ENZYMES:
   - Hepatocellular pattern (ALT/AST elevated > ALP/GGT)
   - Cholestatic pattern (ALP/GGT > ALT/AST)
   - Mixed pattern
   - Albumin + bilirubin (synthetic function)
4. GLUCOSE (fasting/random, HbA1c correlation)
5. ABG ACID-BASE (if provided):
   - Step 1: pH (acidosis/alkalosis)
   - Step 2: pCO2 primary vs compensation
   - Step 3: HCO3 metabolic component
   - Step 4: Delta gap (triple acid-base disorder detection)
   - Oxygenation: PaO2, A-a gradient, P:F ratio
6. CLINICAL CORRELATIONS and management priorities
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class UrinalysisInterpWorkflow(ClinicalWorkflow):
    workflow_id = "urinalysis_interp"
    name        = "Urinalysis & Urine Culture Interpreter"
    icon        = "test-tube"
    description = ("Interprets urinalysis dipstick, microscopy, and urine culture/sensitivity "
                   "results. Diagnoses UTI type and generates antibiotic management plan.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "EUCAST / NICE UTI Guidelines"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["urinalysis or culture results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical microbiologist and urologist.",
            f"""Interpret the following urinary analysis:
{note}

Provide:
1. DIPSTICK INTERPRETATION (nitrites, leucocyte esterase, blood, protein, glucose, ketones, pH, specific gravity)
2. MICROSCOPY FINDINGS (WBC count/hpf, RBC, casts [hyaline/granular/RBC/WBC], bacteria, yeast, crystals)
3. CULTURE RESULT (organism identified, colony count — >100,000 CFU/mL significant for MSU)
4. UTI CLASSIFICATION:
   - Uncomplicated lower UTI (cystitis) vs upper (pyelonephritis)
   - Complicated UTI (male, pregnancy, catheter-associated, structural abnormality, immunocompromised)
   - Asymptomatic bacteriuria (when to treat vs not)
5. SENSITIVITY PATTERN interpretation (ESBL, MRSA, resistant organisms)
6. ANTIBIOTIC SELECTION:
   - First-line (trimethoprim/nitrofurantoin for uncomplicated)
   - Complicated: fluoroquinolone, co-amoxiclav, cephalosporin, IV options
   - Duration (3 days uncomplicated, 7-14 days complicated/pyelonephritis)
7. FURTHER INVESTIGATION (renal tract US, CT KUB, cystoscopy indications)
8. ISOLATION & INFECTION CONTROL considerations
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ThyroidPanelWorkflow(ClinicalWorkflow):
    workflow_id = "thyroid_panel"
    name        = "Thyroid Function Test Interpreter"
    icon        = "activity"
    description = ("Interprets TSH, FT4, FT3, antibodies. Diagnoses thyroid dysfunction, "
                   "classifies type/severity, and generates management pathway.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "ATA/ETA Thyroid Guidelines"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["thyroid function results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an endocrinologist and clinical biochemist.",
            f"""Interpret the following thyroid function tests:
{note}

Provide:
1. TSH INTERPRETATION (primary gland function indicator):
   - Suppressed (<0.1): hyperthyroidism or exogenous excess
   - Low-normal / mildly low: subclinical hyperthyroidism
   - Normal range
   - Mildly elevated: subclinical hypothyroidism
   - Markedly elevated: overt hypothyroidism or non-compliance
2. FT4 + FT3 assessment (overt vs subclinical dysfunction)
3. THYROID ANTIBODIES:
   - TPO-Ab (Hashimoto's, Graves')
   - TgAb (Hashimoto's, thyroid cancer monitoring)
   - TSH receptor Ab (TRAb/TSI — Graves' disease)
4. THYROID DYSFUNCTION DIAGNOSIS:
   - Overt vs subclinical hypo/hyperthyroidism
   - Primary vs secondary/central hypothyroidism (TSH low + FT4 low)
   - Sick euthyroid syndrome / non-thyroidal illness
   - Thyroid storm or myxoedema coma criteria
5. AETIOLOGY (Graves', Hashimoto's, toxic adenoma/MNG, thyroiditis, drug-induced)
6. TARGETED MANAGEMENT:
   - Hypothyroidism: levothyroxine starting dose + target TSH
   - Hyperthyroidism: carbimazole/propylthiouracil, beta-blocker, RAI, surgery criteria
7. MONITORING schedule
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class CardiacBiomarkersWorkflow(ClinicalWorkflow):
    workflow_id = "cardiac_biomarkers"
    name        = "Cardiac Biomarker Panel Interpreter"
    icon        = "heart-pulse"
    description = ("Interprets troponin I/T/hs-cTn kinetics, BNP/NT-proBNP, CK-MB, BNP, "
                   "LDH. Applies ESC 0h/2h algorithm for ACS rule-in/rule-out.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "ESC 0h/2h hs-cTn Algorithm 2020 + ACC/AHA Biomarker Guidelines"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["cardiac biomarker results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a cardiologist and emergency medicine physician.",
            f"""Interpret the following cardiac biomarkers in clinical context:
{note}

Provide:
1. HIGH-SENSITIVITY TROPONIN KINETICS:
   - Absolute value vs 99th percentile URL (upper reference limit)
   - Serial delta (absolute delta at 1h, 2h, 3h — ESC 0h/2h algorithm)
   - ESC classification: Rule-out / Observe / Rule-in based on delta
   - Causes of elevated troponin beyond ACS (myocarditis, PE, heart failure, sepsis, renal failure)
2. BNP / NT-proBNP:
   - Heart failure probability (age-adjusted thresholds for NT-proBNP)
   - Acute decompensated vs chronic stable HF
   - NYHA class correlation
   - Alternative causes (AF, PE, AKI, severe valvular disease)
3. CK-MB (if available) — ACS specificity, reinfarction detection
4. LDH ISOENZYMES (if available)
5. CLINICAL CONTEXT INTEGRATION (chest pain typicality, ECG changes, risk scores: TIMI, GRACE)
6. MANAGEMENT PATHWAY:
   - NSTEMI: dual antiplatelet, anticoagulation, timing of angiography (very high/high/intermediate risk)
   - Unstable angina: no troponin rise, ECG changes
   - Myocarditis: cardiac MRI, rest, monitoring
7. MONITORING PLAN (serial troponins, echo, stress test timing)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class TumorMarkersWorkflow(ClinicalWorkflow):
    workflow_id = "tumor_markers"
    name        = "Tumour Marker Panel Interpreter"
    icon        = "microscope"
    description = ("Interprets oncological tumour markers (CEA, CA-125, PSA, AFP, Ca19-9, "
                   "CA15-3, LDH, hCG, calcitonin) in clinical context for diagnosis and monitoring.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "ESMO / ASCO Tumour Marker Guidelines"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["tumour marker values or clinical history required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an oncologist and clinical biochemist specialising in tumour markers.",
            f"""Interpret the following tumour marker results:
{note}

Provide interpretation for each marker present:
1. CEA — colorectal cancer (staging/monitoring), also: gastric, lung, breast, panc; non-specific: smoking, IBD, cirrhosis
2. CA 19-9 — pancreatic cancer sensitivity/specificity; biliary, gastric; false positive: pancreatitis, cholestasis
3. CA 125 — ovarian cancer (epithelial) diagnosis/monitoring; false positive: endometriosis, PID, ascites, liver disease
4. AFP — hepatocellular carcinoma, germ cell tumours, pregnancy; normal in adults (<10 ng/mL)
5. PSA (total + free:total ratio) — prostate: PSA density, velocity, benign vs malignant pattern; Gleason correlation
6. CA 15-3 / CA 27.29 — breast cancer monitoring (not screening)
7. LDH — NHL, testicular GCT, melanoma; non-specific marker of cell turnover
8. Beta-hCG — testicular GCT (non-seminoma), trophoblastic disease
9. Calcitonin — medullary thyroid carcinoma screening (MEN2)
10. CLINICAL INTEGRATION — pre-test probability, false positive rates, utility (diagnosis vs monitoring)
11. RECOMMENDED IMAGING and oncology referral triggers
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MicrobiologyReportWorkflow(ClinicalWorkflow):
    workflow_id = "microbiology_report"
    name        = "Microbiology Culture & Sensitivity Interpreter"
    icon        = "microscope"
    description = ("Interprets blood/wound/respiratory/CSF culture results with sensitivities. "
                   "Guides antibiotic selection using ASP principles and escalation/de-escalation.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.CSV]
    protocol    = "EUCAST Breakpoints + Antibiotic Stewardship Program"
    specialty   = "pathology"

    def validate_input(self, data):
        return [] if _text(data) else ["culture and sensitivity results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical microbiologist and infectious disease specialist.",
            f"""Interpret the following microbiology culture results:
{note}

Provide:
1. ORGANISM IDENTIFICATION and clinical significance
2. SPECIMEN TYPE INTERPRETATION (blood culture contamination vs true bacteraemia, skin commensals, colony count significance)
3. RESISTANCE MECHANISMS IDENTIFIED:
   - MRSA / MSSA
   - ESBL / AmpC / carbapenemase-producing organisms (CPO)
   - VRE (vancomycin-resistant enterococcus)
   - CRAB / CRKP (carbapenem-resistant Acinetobacter/Klebsiella)
4. SENSITIVITY PATTERN INTERPRETATION (S/I/R by EUCAST/CLSI)
5. ANTIBIOTIC SELECTION:
   - Empirical to targeted de-escalation
   - Drug of choice, dose, route, duration
   - Combination therapy indications
   - IV to oral switch criteria
6. INFECTION SOURCE CONTROL (drain, remove line, debride)
7. INFECTION CONTROL MEASURES (isolation, contact precautions, screening contacts)
8. MONITORING (repeat cultures timing, drug levels — vancomycin/aminoglycosides, renal function)
9. ANTIMICROBIAL STEWARDSHIP CONSIDERATIONS
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
