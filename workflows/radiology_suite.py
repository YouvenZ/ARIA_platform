"""
workflows/radiology_suite.py — 9 additional radiology workflow chains
(chest_xray_dx.py already exists, making 10 total for the category).

Workflows:
  1. ct_head_reader        — CT head interpretation (stroke, trauma, ICH)
  2. mri_brain_reader      — MRI brain lesion analysis
  3. bone_fracture_dx      — X-ray fracture detection + management
  4. pe_ctpa_reader        — CTPA for pulmonary embolism
  5. liver_lesion_char     — Liver CT/MRI lesion characterisation
  6. mammo_screener        — Mammography BI-RADS + management
  7. spine_mri_reader      — Spinal MRI pathology report
  8. thyroid_us_tirads     — Thyroid ultrasound TI-RADS scoring
  9. interventional_plan   — Interventional radiology procedure planning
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
                      {"role": "user",   "content": prompt}],
            max_tokens=max_tokens, temperature=0.1,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        return f"[LLM unavailable — demo mode. Error: {exc}]"

def _text(data: dict) -> str:
    return (data.get("clinical_note") or data.get("text") or
            data.get("uploaded_text") or str(data))[:4000]


class CtHeadReaderWorkflow(ClinicalWorkflow):
    workflow_id = "ct_head_reader"
    name        = "CT Head Interpreter"
    icon        = "scan"
    description = ("Interprets CT head findings for haemorrhage, ischaemia, trauma, "
                   "mass effect. Generates structured radiology report with ACR Appropriateness.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "ACR Appropriateness Criteria + ASPECTS scoring"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["CT head findings or image required"]

    def execute(self, data):
        note = _text(data)
        img_info = f"\n[Image attached: {len(data.get('uploaded_images', []))} image(s)]" if data.get("uploaded_images") else ""
        report = _llm(
            "You are a consultant neuroradiologist.",
            f"""Interpret the following CT head findings and generate a structured radiology report:
{note}{img_info}

Structured Report:
1. CLINICAL INDICATION & STUDY
2. TECHNICAL QUALITY
3. PARENCHYMAL FINDINGS
   - Haemorrhage (epidural/subdural/subarachnoid/intracerebral/intraventricular — volume/location)
   - Ischaemia (ASPECTS score if MCA territory, DWI restriction correlation)
   - Mass lesion (size, density, enhancement, ring/solid, oedema, vasogenic vs cytotoxic)
   - White matter changes (Fazekas grade)
4. VENTRICULAR SYSTEM (size, hydrocephalus, transependymal flow)
5. EXTRA-AXIAL SPACES
6. BONES & CALVARIUM (fracture, pneumocephalus)
7. MIDLINE SHIFT (mm) and HERNIATION pattern
8. IMPRESSION — primary diagnosis + secondary findings
9. IMMEDIATE MANAGEMENT (neurosurgery notification criteria)
10. FURTHER IMAGING RECOMMENDATIONS (MRI, CTA, CTP, MRA)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MriBrainReaderWorkflow(ClinicalWorkflow):
    workflow_id = "mri_brain_reader"
    name        = "MRI Brain Analysis"
    icon        = "scan-line"
    description = ("Structured interpretation of MRI brain sequences (T1, T2, FLAIR, DWI, GRE, "
                   "T1+Gd). Generates formal neuroradiology report with differential diagnosis.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "ACR/ASNR MRI Brain Reporting Standards"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["MRI brain findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a specialist neuroradiologist.",
            f"""Generate a structured MRI brain report from the following findings:
{note}

Structured MRI Brain Report:
1. SEQUENCES REVIEWED (T1, T2, FLAIR, DWI, ADC, GRE/SWI, T1+Gd, MRS, fMRI if applicable)
2. CORTICAL/SUBCORTICAL ASSESSMENT — atrophy pattern (frontal/temporal/global), asymmetry
3. WHITE MATTER (T2/FLAIR changes: distribution, Fazekas grade, MS pattern, vascular)
4. GREY MATTER LESIONS (signal characteristics on each sequence, location, enhancement)
5. DIFFUSION WEIGHTED IMAGING (restricted diffusion: acute infarct, abscess, lymphoma)
6. GADOLINIUM ENHANCEMENT PATTERN (leptomeningeal, blood-brain barrier, ring, gyral, carcinomatous)
7. VASCULAR STRUCTURES (flow voids, MRA findings if available)
8. POSTERIOR FOSSA (cerebellum, brainstem, cranial nerve assessment)
9. VENTRICULAR SYSTEM & CSF SPACES
10. SKULL BASE & CALVARIUM
11. IMPRESSION — primary diagnosis + differentials ranked
12. RECOMMENDATIONS (follow-up MRI interval, biopsy criteria, MRS, perfusion)
""", max_tokens=1400)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class BoneFractureDxWorkflow(ClinicalWorkflow):
    workflow_id = "bone_fracture_dx"
    name        = "Fracture Detection & Management"
    icon        = "bone"
    description = ("Classifies fractures from X-ray description, applies AO/OTA classification, "
                   "assesses neurovascular status, and generates management decision.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "AO/OTA Fracture Classification + BOAST guidelines"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["X-ray findings or clinical description required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an orthopaedic radiologist and trauma surgeon.",
            f"""Evaluate the following for fracture assessment:
{note}

Provide:
1. FRACTURE IDENTIFICATION (present/absent, bone, location)
2. AO/OTA CLASSIFICATION (type, subtype — e.g. 32-A2.2 for tibial shaft)
3. FRACTURE DESCRIPTORS:
   - Orientation (transverse/oblique/spiral/comminuted/segmental)
   - Displacement (angulation in degrees, translation, shortening/distraction in mm)
   - Articular involvement (intra-articular, Salter-Harris in children)
   - Open or closed fracture (Gustilo-Anderson for open)
4. ASSOCIATED INJURIES (ligament, vessel, nerve, compartment syndrome risk)
5. NEUROVASCULAR STATUS (distal pulses, sensation, motor below fracture)
6. MANAGEMENT: Conservative vs operative (absolute/relative indications)
7. IF OPERATIVE — technique (IM nail, ORIF, ex-fix, arthroplasty) with rationale
8. SPECIAL CONSIDERATIONS (osteoporosis, pathological fracture, child physeal injury)
9. REHABILITATION timeline
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PeCtpaReaderWorkflow(ClinicalWorkflow):
    workflow_id = "pe_ctpa_reader"
    name        = "CTPA Pulmonary Embolism Interpreter"
    icon        = "lungs"
    description = ("Interprets CTPA findings for PE: location, clot burden (Qanadli/RV-LV ratio), "
                   "severity stratification (ESC), and anticoagulation + thrombolysis decision.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "ESC PE Guidelines 2019"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["CTPA report or findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a chest radiologist and pulmonologist.",
            f"""Interpret the following CTPA study:
{note}

Provide:
1. STUDY QUALITY (contrast bolus timing, respiratory motion, coverage)
2. PE DIAGNOSIS (present/absent/indeterminate)
3. LOCATION: Saddle / main PA / lobar / segmental / subsegmental / bilateral vs unilateral
4. CLOT BURDEN:
   - Qanadli Score (obstruction index / 40)
   - RV:LV ratio on axial window (normal <0.9; >1.0 = RV strain)
   - McConnell's sign
5. ADDITIONAL CHEST FINDINGS (infarction, pleural effusion, consolidation, malignancy)
6. ESC RISK STRATIFICATION: High (massive), Intermediate-high, Intermediate-low, Low
7. HAEMODYNAMIC STATUS (cardiogenic shock, pre-syncope, syncope)
8. TREATMENT DECISION PATHWAY:
   - High risk: systemic thrombolysis vs surgical embolectomy vs EKOS catheter-directed
   - Intermediate-high: anticoagulation + ICU monitoring + escalation plan
   - Low risk: early discharge PESI score, DOAC
9. ANTICOAGULATION CHOICE (UFH, LMWH, fondaparinux, DOAC — rivaroxaban or apixaban)
10. FOLLOW-UP IMAGING timing
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class LiverLesionCharWorkflow(ClinicalWorkflow):
    workflow_id = "liver_lesion_char"
    name        = "Liver Lesion Characterisation (LI-RADS)"
    icon        = "activity"
    description = ("Characterises liver lesions on CT/MRI using LI-RADS v2018, "
                   "identifies hepatocellular carcinoma, and generates management algorithm.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "ACR LI-RADS v2018 + AASLD HCC Guidelines"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["liver imaging report or findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a hepatobiliary radiologist.",
            f"""Characterise the following liver lesion(s):
{note}

Provide:
1. LESION INVENTORY (number, segment, size, morphology)
2. LI-RADS MAJOR FEATURES (arterial phase hyperenhancement, washout appearance, enhancing capsule, threshold growth, non-peripheral nodule-in-nodule)
3. LI-RADS ANCILLARY FEATURES (favouring/against malignancy)
4. LI-RADS CATEGORY for each lesion: LR-1 (definitely benign) to LR-5 (definitively HCC) + LR-M (malignancy not specific for HCC)
5. DIFFERENTIAL DIAGNOSIS for each lesion (HCC, FNH, haemangioma, metastasis, adenoma, abscess, cholangiocarcinoma)
6. UNDERLYING LIVER DISEASE CONTEXT (cirrhosis, chronic hepatitis, normal)
7. BARCELONA CLINIC LIVER CANCER (BCLC) STAGING if HCC confirmed
8. MANAGEMENT PATHWAY (surveillance / LI-RADS follow-up interval / biopsy / curative [resection, ablation, transplant] / palliative [TACE, SIRT, sorafenib])
9. MULTIDISCIPLINARY TEAM (hepatology, oncology, transplant) referral criteria
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MammoScreenerWorkflow(ClinicalWorkflow):
    workflow_id = "mammo_screener"
    name        = "Mammography BI-RADS Assessment"
    icon        = "scan"
    description = ("Applies ACR BI-RADS 5th edition to mammography findings, "
                   "assigns assessment category, and generates management recommendation.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "ACR BI-RADS 5th Edition 2013"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["mammography findings or imaging report required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a specialist breast radiologist.",
            f"""Assess the following mammography findings:
{note}

Provide:
1. BREAST COMPOSITION (ACR density: a/b/c/d)
2. FINDINGS INVENTORY:
   - Masses (shape: round/oval/irregular; margin: circumscribed/obscured/microlobulated/indistinct/spiculated; density: high/iso/low/fat)
   - Calcifications (morphology: typically benign/intermediate concern/high suspicion; distribution: diffuse/grouped/segmental/linear/regional)
   - Architectural distortion / Asymmetries / Lymph nodes / Skin changes
3. ACR BI-RADS ASSESSMENT CATEGORY (0-6) with justification
4. CANCER LIKELIHOOD (% estimate by category)
5. MANAGEMENT RECOMMENDATION:
   - 0: Additional imaging (US, MRI, spot compression)
   - 1/2: Routine screening interval
   - 3: 6-month short-interval follow-up
   - 4 (A/B/C): Tissue sampling (core biopsy or VAB)
   - 5: Biopsy + malignant expected management
6. HIGH-RISK FEATURES — BRCA, dense breasts, supplemental screening with MRI
7. COMPARISON WITH PRIOR IMAGING (new/stable/resolved)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class SpineMriReaderWorkflow(ClinicalWorkflow):
    workflow_id = "spine_mri_reader"
    name        = "Spinal MRI Pathology Report"
    icon        = "layers"
    description = ("Structures cervical/thoracic/lumbar spine MRI findings into a formal "
                   "report: disc pathology, stenosis grading, cord changes, instability.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "Pfirrmann Disc Grading + NASCET/Stenosis Classification"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["spine MRI findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a specialist musculoskeletal and spine radiologist.",
            f"""Generate a structured spinal MRI report:
{note}

Structured Spine MRI Report:
1. STUDY & LEVELS REVIEWED (C/T/L spine, sequences: T1/T2 sag + axial, STIR, T1+Gd)
2. ALIGNMENT (lordosis/kyphosis, anterolisthesis/retrolisthesis by Meyerding grade)
3. VERTEBRAL BODIES (height, bone marrow signal, VCFs, Modic changes)  
4. DISC LEVELS — for each level:
   - Pfirrmann disc degeneration grade (I-V)
   - Disc herniation type (bulge/protrusion/extrusion/sequestration) and direction
   - Osteophyte complex
5. SPINAL CANAL: central stenosis (mild/moderate/severe — Schizas grade for lumbar)
6. NEURAL FORAMINA: gating stenosis — affected nerve roots
7. POSTERIOR ELEMENTS: facet arthrosis, ligamentum flavum hypertrophy, laminar changes
8. SPINAL CORD (cord compression level, T2 signal change — myelomalacia, oedema, transverse myelitis)
9. CAUDA EQUINA SYNDROME red flags
10. IMPRESSION — primary diagnosis + clinical correlation recommendations
11. NEUROSURGICAL / ORTHOPAEDIC REFERRAL criteria
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ThyroidUsTiradsWorkflow(ClinicalWorkflow):
    workflow_id = "thyroid_us_tirads"
    name        = "Thyroid Ultrasound TI-RADS Assessment"
    icon        = "scan"
    description = ("Applies ACR TI-RADS 2017 to thyroid nodules, scores features, "
                   "assigns category, and generates FNA/biopsy recommendation.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "ACR Thyroid Imaging Reporting & Data System (TI-RADS) 2017"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["thyroid US findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a specialist thyroid/endocrine radiologist.",
            f"""Assess the following thyroid ultrasound findings:
{note}

Apply ACR TI-RADS 2017:
1. GLAND ASSESSMENT (size, echotexture, vascularity, extrathyroidal extension)
2. NODULE INVENTORY — for each nodule:
   a. COMPOSITION (cystic 0 / spongiform 0 / mixed cystic-solid 1 / solid 2 / hyperechoic 3)
   b. ECHOGENICITY (anechoic 0 / hyperechoic/isoechoic 1 / hypoechoic 2 / very hypoechoic 3)
   c. SHAPE (wider-than-tall 0 / taller-than-wide 3)
   d. MARGIN (smooth/poorly-defined 0 / lobulated/irregular 2 / extrathyroidal extension 3)
   e. ECHOGENIC FOCI (none/large comet-tail 0 / macrocalcification 1 / peripheral incomplete rim 2 / punctate 3)
   f. TI-RADS SCORE = sum of above → Category: TR1-TR5
3. FNA INDICATIONS (TR3: ≥2.5cm; TR4: ≥1.5cm; TR5: ≥1cm)
4. LYMPH NODE ASSESSMENT (cervical stations)
5. DIFFERENTIAL DIAGNOSIS (goitre, adenoma, thyroiditis, carcinoma type)
6. MANAGEMENT: FNA / surveillance US interval / referral to endocrinology
7. THYROID FUNCTION TEST correlation
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class InterventionalPlanWorkflow(ClinicalWorkflow):
    workflow_id = "interventional_plan"
    name        = "Interventional Radiology Procedure Planner"
    icon        = "target"
    description = ("Plans IR procedures: image-guided biopsy, drain insertion, embolisation, "
                   "TIPS, vascular intervention. Generates consent, risk, and post-procedure notes.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "CIRSE / SIR Standards of Practice"
    specialty   = "radiology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical indication and imaging findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a consultant interventional radiologist.",
            f"""Plan the following interventional radiology procedure:
{note}

Provide:
1. PROCEDURE IDENTIFICATION (type: biopsy/drainage/embolisation/stenting/ablation/TIPS/thrombolysis)
2. IMAGING GUIDANCE MODALITY (US / CT / fluoroscopy / MRI guidance)
3. PRE-PROCEDURE ASSESSMENT:
   - INR target (<1.5), platelet threshold (>50,000 for solid organ biopsy)
   - Anticoagulation bridging plan
   - Renal function (creatinine/GFR) if contrast needed
   - Fasting requirements
   - Consent key points (success rate, alternatives, risks)
4. TECHNICAL APPROACH (access route, needle gauge, catheter selection, embolic agent)
5. ANAESTHESIA / SEDATION requirements
6. ANTICIPATED RISKS AND COMPLICATION RATES (literature-based %)
7. EQUIPMENT CHECKLIST
8. POST-PROCEDURE MONITORING (vital observations frequency, drain output goals, re-imaging timing)
9. DISCHARGE CRITERIA
10. FOLLOW-UP (outcome assessment, repeat procedure triggers)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
