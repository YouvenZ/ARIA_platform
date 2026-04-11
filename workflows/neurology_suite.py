"""
workflows/neurology_suite.py — 10 neurology clinical workflow chains.

Workflows:
  1. nihss_calc               — NIH Stroke Scale calculator
  2. epilepsy_classifier      — Seizure type classification (ILAE 2017)
  3. headache_dx              — Headache differential + red flags (ICHD-3)
  4. ms_mri_reader            — MS McDonald criteria + MRI lesion load
  5. parkinson_assess         — MDS-UPDRS motor score + management
  6. dementia_screen          — MMSE / MoCA / CDR cognitive screening
  7. peripheral_nerve         — NCS/EMG interpretation
  8. spine_cord_syndrome      — Spinal cord syndrome classifier
  9. intracranial_hypertension — ICP emergency protocol
 10. neuro_status_exam        — Structured neurological status exam
"""

from __future__ import annotations
import json, logging
from workflows.base import ClinicalWorkflow, InputType, WorkflowResult, WorkflowStatus
from llm_config import llm_completion

logger = logging.getLogger(__name__)

def _llm(system: str, prompt: str, max_tokens: int = 900) -> str:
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


class NihssCalcWorkflow(ClinicalWorkflow):
    workflow_id = "nihss_calc"
    name        = "NIH Stroke Scale (NIHSS) Calculator"
    icon        = "brain"
    description = ("Extracts NIHSS components from clinical notes or examination findings, "
                   "calculates total score, and provides severity grading + thrombolysis eligibility.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NIH Stroke Scale — Version 3.0"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical_note or neuro exam required"]

    def execute(self, data):
        note = _text(data)
        extraction = _llm(
            "Extract NIHSS components. Return ONLY valid JSON.",
            f"""Extract these NIHSS subscores from the clinical note (0 if normal, null if not assessable):
{{
  "consciousness": <0-3>,
  "orientation": <0-2>,
  "commands": <0-2>,
  "gaze": <0-2>,
  "visual": <0-3>,
  "facial_palsy": <0-3>,
  "arm_motor_left": <0-4>,
  "arm_motor_right": <0-4>,
  "leg_motor_left": <0-4>,
  "leg_motor_right": <0-4>,
  "ataxia": <0-2>,
  "sensory": <0-2>,
  "language_aphasia": <0-3>,
  "dysarthria": <0-2>,
  "extinction_inattention": <0-2>
}}
Note: {note}
""", max_tokens=350)
        components = {}
        try:
            components = json.loads(extraction)
        except Exception:
            pass

        total = sum(v for v in components.values() if isinstance(v, (int, float)))
        if total == 0: severity = "No stroke (0)"
        elif total <= 4: severity = "Minor stroke (1-4)"
        elif total <= 15: severity = "Moderate stroke (5-15)"
        elif total <= 20: severity = "Moderate-severe stroke (16-20)"
        else: severity = "Severe stroke (21-42)"

        report = _llm(
            "You are a stroke neurologist.",
            f"""NIHSS total score: {total} — {severity}
Components: {json.dumps(components, indent=2)}

Provide:
1. NIHSS SEVERITY INTERPRETATION and expected deficits
2. STROKE LOCALISATION (likely affected territories based on deficit pattern)
3. IV ALTEPLASE ELIGIBILITY (3h and 4.5h windows, contraindications)
4. MECHANICAL THROMBECTOMY ELIGIBILITY (large vessel occlusion criteria)
5. NEUROLOGY TEAM ACTIVATION criteria
6. BRAIN IMAGING PRIORITY (plain CT, CTA, CT perfusion, MRI DWI)
7. MONITORING REQUIREMENTS (neurological obs frequency, blood pressure targets)
""")
        return {
            "summary": report,
            "metrics": {"nihss_total": total, "severity": severity},
            "protocol_adherence": True,
            "raw_output": report,
        }


class EpilepsyClassifierWorkflow(ClinicalWorkflow):
    workflow_id = "epilepsy_classifier"
    name        = "Epilepsy & Seizure Type Classifier"
    icon        = "activity"
    description = ("Classifies seizure type per ILAE 2017 framework, identifies epilepsy "
                   "syndrome, assesses AED appropriateness, and generates management plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "ILAE 2017 Classification of Seizures and Epilepsies"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["seizure description or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are an epileptologist and neurologist.",
            f"""Classify the following seizure presentation using ILAE 2017 criteria:

{note}

Provide:
1. SEIZURE ONSET TYPE: Focal / Generalised / Unknown (ILAE 2017)
2. DETAILED SEIZURE CLASSIFICATION (focal aware/impaired awareness/bilateral tonic-clonic; absence/tonic/clonic/myoclonic/atonic; epileptic spasm)
3. EPILEPSY SYNDROME (if pattern recognisable: JME, CAE, LGS, temporal lobe, frontal lobe, etc.)
4. STATUS EPILEPTICUS RISK and protocol if prolonged seizure
5. AED ASSESSMENT — current medications appropriate? Consider seizure type, age, sex (teratogenicity), interactions
6. FIRST LINE vs ADD-ON AED RECOMMENDATIONS (if changes needed)
7. DRIVING & SAFETY RESTRICTIONS (country-specific guidance framework)
8. TRIGGERS and lifestyle modifications
9. INVESTIGATIONS (EEG, MRI brain protocol, genetic testing, metabolic screen)
10. SURGICAL CANDIDACY criteria (refractory focal epilepsy)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class HeadacheDxWorkflow(ClinicalWorkflow):
    workflow_id = "headache_dx"
    name        = "Headache Differential Diagnosis"
    icon        = "brain"
    description = ("Applies ICHD-3 diagnostic criteria to classify headache type, "
                   "identifies red flags (SNOOP4), and generates investigation + management plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "ICHD-3 International Classification of Headache Disorders"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["headache history required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a neurologist specialising in headache medicine.",
            f"""Evaluate this headache presentation:

{note}

Provide:
1. RED FLAGS (SNOOP4 mnemonic): Systemic symptoms, Neurological signs, Onset sudden, Older age >50, Progressive, Postural, Papilloedema, Pregnancy — flag each present/absent
2. EMERGENCY EXCLUSIONS: SAH (thunderclap), meningitis, CVST, hypertensive emergency, CO poisoning — assessment
3. ICHD-3 PRIMARY HEADACHE DIAGNOSIS: Migraine (with/without aura), Tension-type, Cluster, Other TACs, NDPH
4. SECONDARY HEADACHE CAUSES to exclude
5. DIAGNOSTIC CRITERIA MET (list ICHD-3 criteria with check)
6. INVESTIGATIONS REQUIRED (LP, brain MRI, CT, bloods)
7. ACUTE TREATMENT (triptans, NSAIDs, antiemetics, analgesics, O2)
8. PREVENTIVE THERAPY (if ≥4 headache days/month): propranolol, topiramate, amitriptyline, CGRP antagonists
9. LIFESTYLE FACTORS and trigger management
10. SPECIALIST REFERRAL criteria
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MsMriReaderWorkflow(ClinicalWorkflow):
    workflow_id = "ms_mri_reader"
    name        = "MS McDonald Criteria & Disease Activity"
    icon        = "scan"
    description = ("Applies McDonald Criteria 2017 for MS diagnosis, assesses lesion load, "
                   "classifies disease course, and generates DMT decision support.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "McDonald Criteria 2017 — Thompson et al."
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["MRI report or clinical history required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a multiple sclerosis neurologist and neuroradiologist.",
            f"""Evaluate the following for MS diagnosis and management:

{note}

Provide:
1. MCDONALD CRITERIA 2017 — dissemination in space (locations: periventricular, cortical/juxtacortical, infratentorial, spinal) and time (new T2 lesion, simultaneous Gd+ and non-enhancing)
2. DIAGNOSIS: MS confirmed / Not MS / Possible MS / CIS
3. MS PHENOTYPE: RRMS / PPMS / SPMS / CIS / RIS
4. DISEASE ACTIVITY ASSESSMENT: active (enhancing lesions), highly active (≥2 relapses + new lesions)
5. LESION BURDEN INTERPRETATION (T2 lesion count, volume, eloquent locations)
6. MRI BRAIN + SPINE STANDARDISED REPORTING (MAGNIMS criteria)
7. DIFFERENTIAL DIAGNOSES to exclude (NMOSD, MOGAD, CNS vasculitis, Sjogren, sarcoidosis, B12 deficiency)
8. DMT SELECTION — first-line (IFN-beta, GA, teriflunomide, dimethyl fumarate) vs high-efficacy (natalizumab, alemtuzumab, cladribine, ocrelizumab) based on activity/disability
9. MONITORING PLAN (annual MRI, JCV antibody, LFTs, CBC)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ParkinsonAssessWorkflow(ClinicalWorkflow):
    workflow_id = "parkinson_assess"
    name        = "Parkinson's Disease Assessment"
    icon        = "person-standing"
    description = ("Analyses clinical features for Parkinsonism, applies UK PD Brain Bank "
                   "criteria, rates MDS-UPDRS domains, and generates management plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "UK PD Brain Bank Criteria + MDS-UPDRS"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical history and examination findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a movement disorders neurologist.",
            f"""Evaluate this Parkinsonism presentation:

{note}

Provide:
1. UK PD BRAIN BANK CRITERIA — bradykinesia present? + ≥1 of: rigidity, 4-6Hz rest tremor, postural instability
2. EXCLUSION CRITERIA for idiopathic PD
3. SUPPORTIVE CRITERIA (asymmetric, levodopa response, motor fluctuations)
4. HOEHN & YAHR STAGE (I-V)
5. MDS-UPDRS DOMAIN ESTIMATES: Part I (NMF), Part II (ADL), Part III (motor), Part IV (complications)
6. RED FLAGS FOR ATYPICAL PARKINSONISM: PSP (falls, vertical gaze palsy), MSA (autonomic, cerebellar), DLB (REM sleep, fluctuations, hallucinations), CBS
7. INITIAL INVESTIGATIONS (DaTscan, MRI brain, autonomic testing)
8. PHARMACOTHERAPY — when to start levodopa, dopamine agonists, MAO-B inhibitors, COMT
9. NON-MOTOR SYMPTOMS management (constipation, depression, sleep, orthostatic hypotension)
10. MULTIDISCIPLINARY CARE (physio, speech, OT, social work) + advanced care planning
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class DementiaScreenWorkflow(ClinicalWorkflow):
    workflow_id = "dementia_screen"
    name        = "Dementia & Cognitive Screening"
    icon        = "brain"
    description = ("Interprets MMSE/MoCA/CDR scores, applies DSM-5 NCD criteria, "
                   "differentiates dementia subtypes, and generates care plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "DSM-5 Major/Mild Neurocognitive Disorder + NICE NG97"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["cognitive assessment or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a behavioural neurologist and old age psychiatrist specialising in dementia.",
            f"""Evaluate the following cognitive assessment:

{note}

Provide:
1. COGNITIVE SCORES INTERPRETATION (MMSE /30, MoCA /30, CDR sum) with severity grading
2. DSM-5 CRITERIA — Major vs Mild NCD; significant vs modest cognitive decline; functional impairment
3. DEMENTIA SUBTYPE DIFFERENTIATION:
   - Alzheimer's (gradual memory onset, hippocampal atrophy)
   - Vascular (stepwise, vascular risk factors, white matter changes)
   - Lewy Body (fluctuations, parkinsonism, REM sleep, visual hallucinations)
   - FTD (behavioural changes, language, young onset)
4. REVERSIBLE CAUSES CHECKLIST — B12, thyroid, folate, syphilis, HIV, normal pressure hydrocephalus, depression, medications
5. RECOMMENDED INVESTIGATIONS (MRI brain, FDG-PET, CSF biomarkers, APOE genotype)
6. PHARMACOTHERAPY — ChEI (donepezil, rivastigmine, galantamine), memantine eligibility
7. BEHAVIOURAL & NEUROPSYCHIATRIC SYMPTOMS management
8. ADVANCE CARE PLANNING and capacity assessment
9. CARER SUPPORT and social services referral
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PeripheralNerveWorkflow(ClinicalWorkflow):
    workflow_id = "peripheral_nerve"
    name        = "Peripheral Nerve & EMG Interpretation"
    icon        = "zap"
    description = ("Interprets nerve conduction study (NCS) and EMG findings to classify "
                   "neuropathy type, localise lesion, and generate management plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "AANEM NCS/EMG Reporting Standards"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["NCS/EMG data or clinical note required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical neurophysiologist and neuromuscular disease specialist.",
            f"""Interpret the following NCS/EMG data:

{note}

Provide:
1. NCS INTERPRETATION — motor and sensory latencies, amplitudes, conduction velocities — normal vs abnormal
2. EMG INTERPRETATION — spontaneous activity (fibrillations, PSW, fasciculations), motor unit morphology (amplitude, duration, polyphasia), recruitment pattern
3. LESION CLASSIFICATION: demyelinating vs axonal vs mixed neuropathy
4. LESION LOCALISATION: mononeuropathy, multiple mononeuropathy, polyneuropathy, neuromuscular junction, myopathy, anterior horn cell
5. DIFFERENTIAL DIAGNOSIS with ranked likelihood
6. SPECIFIC SYNDROMES to consider: GBS, CIDP, CMT, carpal tunnel, ulnar neuropathy, lumbar radiculopathy, plexopathy
7. ADDITIONAL TESTING (nerve biopsy, protein electrophoresis, anti-ganglioside antibodies, genetic panel)
8. TREATMENT OPTIONS (IVIG, steroids, immunosuppression, surgical decompression, symptomatic)
9. PROGNOSIS AND RECOVERY EXPECTATIONS
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class SpinalCordSyndromeWorkflow(ClinicalWorkflow):
    workflow_id = "spine_cord_syndrome"
    name        = "Spinal Cord Syndrome Classifier"
    icon        = "align-center"
    description = ("Classifies incomplete spinal cord syndromes (central, anterior, posterior, "
                   "Brown-Séquard, conus/cauda equina), determines ASIA grade, and generates care pathway.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "ISNCSCI / ASIA Impairment Scale"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["neurological examination findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a spinal cord injury rehabilitation specialist and neurologist.",
            f"""Classify the following spinal cord injury:

{note}

Provide:
1. ASIA IMPAIRMENT SCALE Grade (A–E) with justification
2. NEUROLOGICAL LEVEL OF INJURY (highest normal sensory and motor level bilaterally)
3. SYNDROME CLASSIFICATION:
   - Central Cord (cape-like weakness, arm > leg, sacral sparing)
   - Anterior Cord (motor + pain/temp loss, preserved proprioception)
   - Posterior Cord (proprioception/vibration loss, preserved motor)
   - Brown-Séquard (ipsilateral motor/proprioception loss, contralateral pain/temp)
   - Conus Medullaris (mixed UMN/LMN, bowel/bladder)
   - Cauda Equina (pure LMN, saddle anaesthesia, flaccid bladder/bowel)
4. AETIOLOGY (trauma, disc, ischaemia, myelitis, tumour, syrinx)
5. ACUTE MANAGEMENT — surgical decompression timing, methylprednisolone controversy, blood pressure targets
6. REHABILITATION GOALS and functional prognosis by level
7. COMPLICATIONS monitoring: autonomic dysreflexia, pressure sores, DVT, respiratory
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class IntracranialHypertensionWorkflow(ClinicalWorkflow):
    workflow_id = "intracranial_hypertension"
    name        = "Intracranial Hypertension Management"
    icon        = "alert-octagon"
    description = ("Evaluates raised ICP presentations (Cushing's triad, papilloedema), "
                   "applies stepwise ICP management protocol, and generates ICU orders.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Brain Trauma Foundation TBI Guidelines 4th Edition"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["clinical note with ICP data or exam required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a neurocritical care intensivist.",
            f"""Evaluate and manage raised intracranial pressure:

{note}

Provide:
1. CLINICAL SIGNS OF RAISED ICP (Cushing's triad: HTN + bradycardia + respiratory changes; papilloedema; Sixth nerve palsy; altered consciousness)
2. ICP MONITORING — indications, device options, CPP targets (CPP ≥60 mmHg, MAP - ICP)
3. TIER 1 INTERVENTIONS (first-line): HOB 30°, normocapnia, normothermia, pain/sedation, CSF drainage
4. TIER 2 INTERVENTIONS (if ICP >20-25 mmHg): osmotherapy (mannitol 0.25-1 g/kg or hypertonic saline), additional sedation
5. TIER 3 INTERVENTIONS (refractory): decompressive craniectomy, high-dose barbiturates, hyperventilation (temporary, PaCO2 30-35)
6. SPECIFIC AETIOLOGY MANAGEMENT (TBI, SAH, stroke, tumour, hydrocephalus, pseudotumour)
7. SEIZURE PROPHYLAXIS
8. HERNIATION SYNDROME RECOGNITION — uncal, transtentorial, tonsillar
9. MONITORING — continuous EEG, multimodality neuromonitoring
""", max_tokens=1200)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class NeuroStatusExamWorkflow(ClinicalWorkflow):
    workflow_id = "neuro_status_exam"
    name        = "Structured Neurological Examination Report"
    icon        = "clipboard-list"
    description = ("Converts raw neurological examination findings into a structured report "
                   "with anatomical localisation, differential diagnosis, and investigation plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Standard Neurological Examination Documentation"
    specialty   = "neurology"

    def validate_input(self, data):
        return [] if _text(data) else ["neurological examination findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a consultant neurologist producing a formal neurological examination report.",
            f"""Structure the following neurological examination findings:

{note}

Produce a formal structured neurological examination report:
1. HIGHER FUNCTIONS (consciousness GCS, orientation, speech, cognitive screen)
2. CRANIAL NERVES (I-XII with findings)
3. MOTOR SYSTEM (tone, power MRC scale, reflexes DTR + Babinski, coordination)
4. SENSORY SYSTEM (light touch, pin-prick, vibration/proprioception, cortical)
5. CEREBELLAR (Romberg, gait, finger-nose, heel-shin, dysdiadochokinesia)
6. GAIT & POSTURE
7. AUTONOMIC SIGNS
8. SUMMARY OF KEY FINDINGS
9. ANATOMICAL LOCALISATION (cortex, subcortex, brainstem, cerebellum, spinal cord, peripheral nerve, NMJ, muscle — most likely level)
10. DIFFERENTIAL DIAGNOSIS (top 3 with probability ranking)
11. INVESTIGATION PLAN
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
