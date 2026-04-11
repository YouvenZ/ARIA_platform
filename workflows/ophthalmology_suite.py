"""
workflows/ophthalmology_suite.py — 9 additional ophthalmology workflow chains
(retina_counter.py already exists — making 10 total).

Workflows:
  1. visual_acuity_screening    — Snellen/LogMAR VA screening + referral criteria
  2. glaucoma_risk_assess       — IOP + cup:disc ratio + risk stratification
  3. diabetic_retinopathy_grader— ETDRS/NHS Diabetic Eye Screening grading
  4. macular_degeneration_dx    — AMD classification (dry/wet) + treatment pathway
  5. red_eye_triage             — Emergency vs urgent vs routine red eye differentiation
  6. cataract_assessment        — LOCS III grading + surgical candidacy
  7. strabismus_eval            — Cover test + prism + amblyopia detection
  8. pediatric_vision_screen    — Pre-school vision screening (3-5 year)
  9. corneal_ulcer_mgmt         — Bacterial/fungal/acanthamoeba corneal ulcer protocol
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
            max_tokens=max_tokens, temperature=0.1,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        return f"[LLM unavailable — demo mode. Error: {exc}]"

def _text(data: dict) -> str:
    return (data.get("clinical_note") or data.get("text") or
            data.get("uploaded_text") or str(data))[:4000]


class VisualAcuityScreeningWorkflow(ClinicalWorkflow):
    workflow_id = "visual_acuity_screening"
    name        = "Visual Acuity Screening & Referral"
    icon        = "eye"
    description = ("Interprets Snellen/LogMAR visual acuity, pinhole test, and refraction. "
                   "Generates referral criteria based on VA impairment classification.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "WHO Visual Impairment Classification + NICE Eye Guidelines"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["visual acuity measurements required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a consultant ophthalmologist.",
            f"""Assess visual acuity and generate referral:
{note}

Provide:
1. VA CONVERSION TABLE:
   - Snellen 6/6 = LogMAR 0.0 = 20/20 (normal)
   - Snellen 6/9 = LogMAR 0.18 = 20/30
   - Snellen 6/18 = LogMAR 0.48 = 20/60 (driving threshold — UK: 6/12)
   - Snellen 6/60 = LogMAR 1.0 = 20/200 (legal blindness USA)
   - Count Fingers (CF), Hand Movements (HM), Light Perception (LP), No LP

2. WHO VISUAL IMPAIRMENT CLASSIFICATION:
   - Normal: VA ≥6/12
   - Mild impairment: VA 6/12 to 6/18
   - Moderate: VA <6/18 to 6/60
   - Severe: VA <6/60 to 3/60
   - Blindness: VA <3/60 (or VF <10° around central fixation)

3. PINHOLE TEST INTERPRETATION:
   - VA improves with pinhole → refractive error (refer optometrist)
   - No improvement → pathological cause (refer ophthalmology urgently)

4. BILATERAL vs UNILATERAL VA LOSS differential diagnosis
5. UK DRIVING FITNESS (DVLA): minimum 6/12 in better eye, 6/36 in other, adequate fields
6. OCCUPATIONAL REFERRAL (pilots: 6/6 uncorrected)
7. REFERRAL PATHWAY:
   - Routine: refractive, cataract (VA 6/18-6/60)
   - Soon (2 weeks): moderate loss, glaucoma suspect
   - Urgent (24-48h): sudden change, red eye, trauma, flashes/floaters
   - Emergency: chemical injury, central retinal artery occlusion, acute angle closure
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class GlaucomaRiskAssessWorkflow(ClinicalWorkflow):
    workflow_id = "glaucoma_risk_assess"
    name        = "Glaucoma Risk Assessment & Treatment"
    icon        = "circle"
    description = ("Stratifies glaucoma risk (ocular hypertension/POAG/secondary) using IOP, "
                   "cup:disc ratio, CCT, and visual fields. Guides treatment initiation.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NICE Glaucoma Guideline (NG81) + EGS Guidelines"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["IOP and optic disc parameters required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a consultant ophthalmologist specialising in glaucoma.",
            f"""Assess glaucoma risk and management:
{note}

Provide:
1. GLAUCOMA CLASSIFICATION:
   - Ocular Hypertension (OHT): IOP >21 mmHg, no structural damage
   - Primary Open Angle Glaucoma (POAG): IOP high or normal + optic nerve damage + field loss
   - Angle Closure: narrow angle ± IOP rise
   - Normal Tension Glaucoma (NTG): IOP ≤21, structural + field damage
   - Secondary (e.g., pigment dispersion, pseudoexfoliation, steroid-induced)

2. KEY PARAMETERS:
   - IOP normal: 10-21 mmHg (consider CCT correction — thinner cornea → underestimate IOP)
   - Central Corneal Thickness (CCT): normal 540-570 μm
   - Cup-to-Disc Ratio (CDR): >0.7 or asymmetry >0.2 suspicious
   - RNFL thinning on OCT
   - Visual field mean deviation (MD): mild <-6 dB, moderate -6 to -12 dB, severe >-12 dB

3. OCULAR HYPERTENSION RISK SCORE (Moorfields/OHTS model):
   Factors: age, IOP, VA, VF, CCT
   - Low risk (<3%/5y): observe
   - Moderate risk (3-6%/5y): consider treatment
   - High risk (>6%/5y): offer treatment

4. TARGET IOP (30% reduction from baseline or 18-21 mmHg for OHT)

5. MEDICAL TREATMENT (stepwise):
   1st line: Latanoprost 0.005% (prostaglandin analogue) once daily
   2nd line: Timolol 0.5% BD (beta-blocker, avoid in asthma/COPD)
   3rd line: Brimonidine (alpha-2, avoid if driving), Dorzolamide (CAI)
   Combination drops available (e.g., Cosopt, Ganfort)

6. MONITORING schedule: 6-12 monthly IOP, annual fields + OCT
7. SURGERY: Trabeculectomy, MIGS, tube shunt for uncontrolled IOP
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class DiabeticRetinopathyGraderWorkflow(ClinicalWorkflow):
    workflow_id = "diabetic_retinopathy_grader"
    name        = "Diabetic Retinopathy Grading"
    icon        = "grid"
    description = ("Grades diabetic retinopathy using NHS DES / ETDRS criteria. "
                   "Identifies referrable disease, maculopathy, and generates surveillance interval.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "NHS Diabetic Eye Screening Programme (DESP) + ETDRS"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["fundal examination findings or image required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a diabetic retinopathy screener and ophthalmologist.",
            f"""Grade diabetic retinopathy:
{note}

Provide:
1. NHS DES GRADING:
   R0 — No DR
   R1 — Background DR (microaneurysms, haemorrhages, hard exudates)
   R2 — Pre-proliferative DR (venous beading, IRMA, CSME signs, soft exudates)
   R3 — Proliferative DR (new vessels on disc/NVD or elsewhere/NVE, vitreous haemorrhage)
   R3S — Stable treated PDR
   
   M0 — No maculopathy
   M1 — Maculopathy (exudate within 1DD of fovea, macular oedema, or circinate)
   
   P0 — No previous laser
   P1 — Previous laser treatment

2. COMBINED GRADE:
   R0 M0 → Annual routine screening
   R1 M0 → Annual routine screening
   R1 M1 or R2 M0 → Routine ophthalmology referral (within 13 weeks)
   R2 + any M1 → Hospital eye service (4-6 weeks)
   R3 (active PDR) → Urgent ophthalmology (within 2 weeks)
   R3 + vitreous/pre-retinal haemorrhage → Same-day emergency

3. MACULAR OEDEMA DIAGNOSIS (OCT: CRT >300 μm OR CSF thickening)
4. INTRAVITREAL TREATMENT:
   - Anti-VEGF (Ranibizumab/Aflibercept/Faricimab): centre-involving DME
   - Dexamethasone implant (Ozurdex): pseudophakic/poor anti-VEGF response
   - Grid laser: non-central DME (less favoured)
5. PANRETINAL PHOTOCOAGULATION (PRP): high-risk PDR
6. GLYCAEMIC CONTROL IMPACT (HbA1c target <53 mmol/mol)
7. BLOOD PRESSURE CONTROL (target <130/80 mmHg)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MacularDegenerationDxWorkflow(ClinicalWorkflow):
    workflow_id = "macular_degeneration_dx"
    name        = "Age-Related Macular Degeneration (AMD)"
    icon        = "layers"
    description = ("Classifies AMD (dry/wet/geographic atrophy) using AREDS staging. "
                   "Generates treatment eligibility for anti-VEGF and supplement advice.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "AREDS2 Classification + NICE TA155/TA294 Anti-VEGF"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["fundal exam or OCT findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a vitreoretinal surgeon.",
            f"""Assess AMD and manage:
{note}

Provide:
1. AMD CLASSIFICATION (AREDS):
   Stage 1 (No AMD): few small drusen (<63 μm)
   Stage 2 (Early AMD): multiple small drusen OR few intermediate drusen
   Stage 3 (Intermediate AMD): extensive intermediate drusen OR ≥1 large drusen (>125 μm) OR non-central GA
   Stage 4 (Advanced AMD): neovascular AMD (wet) OR central geographic atrophy (dry)

2. DRY vs WET AMD:
   DRY (atrophic): drusen, geographic atrophy, gradual central vision loss
   WET (neovascular): choroidal neovascularisation (CNV) — rapid central vision loss
   Warning signs wet: sudden distortion (metamorphopsia), Amsler grid change, grey/dark central patch

3. OCT FEATURES:
   - Drusen: sub-RPE deposits
   - GA: loss of RPE + photoreceptors
   - CNV Types: active OCT-A features — subretinal/intraretinal fluid (SRF/IRF)
   - PED (Pigment Epithelial Detachment): drusenoid vs fibrovascular vs serous

4. ANTI-VEGF ELIGIBILITY (NICE):
   - Active neovascular AMD with best corrected VA 6/12 to 6/96 AND lesion <12 disc areas
   - Treat and Extend (T&E) or PRN regimen
   - Ranibizumab 0.5 mg, Aflibercept 2 mg, Brolucizumab, Faricimab

5. AREDS2 SUPPLEMENTS (Stage 3-4):
   Vitamin C 500mg, Vitamin E 400IU, Zinc 80mg, Copper 2mg, Lutein/Zeaxanthin
   → 25% risk reduction in progression to advanced AMD

6. LOW VISION REHABILITATION, Amsler grid home monitoring
7. GENETIC TESTING (CFH, ARMS2/HTRA1) in selected cases
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class RedEyeTriageWorkflow(ClinicalWorkflow):
    workflow_id = "red_eye_triage"
    name        = "Red Eye Emergency Triage"
    icon        = "alert-circle"
    description = ("Differentiates emergency vs urgent vs routine red eye presentations. "
                   "Covers acute angle closure, uveitis, chemical injury, scleritis, and conjunctivitis.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Royal College of Ophthalmologists Red Eye Guidance"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["red eye presentation required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a consultant ophthalmologist.",
            f"""Triage red eye presentation:
{note}

Provide:
1. EMERGENCY (see IMMEDIATELY):
   - Chemical/acid/alkali burn: immediate copious irrigation (30 min), pH check, litmus paper, urgent transfer
   - Acute angle-closure glaucoma: severe pain, halos, nausea, corneal oedema, fixed mid-dilated pupil, IOP often >40 mmHg
     → Pilocarpine 2%, Timolol, Acetazolamide 500 mg IV, IVmannitol, YAG iridotomy or surgical
   - Penetrating/perforating eye injury: shield eye, nil orally, urgent surgery
   - Endophthalmitis (post-surgery): severe pain/VA loss after surgery → vitreous tap + intravitreal antibiotics

2. URGENT (same day/24-48h):
   - Corneal ulcer (bacterial): painful, VA reduced, fluorescein stain positive → topical fluoroquinolone (ofloxacin)
   - Uveitis (iritis): photophobia, ciliary flush, keratic precipitates, cell/flare in AC → topical steroids + cycloplegic
   - Herpes simplex keratitis: dendritic/geographic ulcer → topical aciclovir 3%, NOT steroids
   - Scleritis: severe boring pain, violaceous appearance, avascular → NSAIDs ± steroids

3. NON-URGENT BUT ASSESS:
   - Episcleritis: localised, mild, sectoral, blanches with phenylephrine → reassurance/NSAIDs
   - Conjunctivitis (bacterial): purulent, bilateral → chloramphenicol drops
   - Viral conjunctivitis: watery, follicular, pre-auricular lymphadenopathy → self-limiting, hygiene advice
   - Allergic: itching, chemosis, papillae → antihistamine drops, mast-cell stabilisers
   - Subconjunctival haemorrhage: painless, blood under conjunctiva → reassurance, check BP

4. KEY DIFFERENTIATING SIGNS:
   - Pupil fixed mid-dilate → AAC
   - Hypopyon (pus in AC) → uveitis or severe keratitis
   - Dendritic ulcer → HSV
   - Nodular inflammation → scleritis

5. TREATMENT SUMMARY by diagnosis
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class CataractAssessmentWorkflow(ClinicalWorkflow):
    workflow_id = "cataract_assessment"
    name        = "Cataract Grading & Surgical Candidacy"
    icon        = "sun"
    description = ("Grades cataract severity using LOCS III. Determines surgical candidacy, "
                   "IOL power calculation, and consent checklist.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "RCOphth Cataract Surgery Guidelines + LOCS III"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["slit lamp exam and VA findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a cataract surgeon.",
            f"""Assess cataracts and surgical candidacy:
{note}

Provide:
1. LOCS III GRADING:
   - Nuclear Opalescence (NO): 0.1-6.9 (NO3-4 = clinically significant)
   - Nuclear Colour (NC): 0.1-6.9
   - Cortical (C): 0.1-5.9 (C3+ significant)
   - Posterior Subcapsular (P): 0.1-5.9 (P1+ disproportionately affects near vision)
   
2. MORPHOLOGY:
   - Nuclear sclerosis (most common, age-related)
   - Cortical spoke-wheel appearance
   - Posterior Subcapsular (PSC) — steroid use, DM, trauma
   - Anterior Subcapsular — trauma, atopic disease
   
3. FUNCTIONAL ASSESSMENT:
   - Best corrected VA (Snellen)
   - Contrast sensitivity, glare disability (Pelli-Robson)
   - Reading ability, driving, ADL impact
   - Functional Visual Score (FVS) / VFQ-25
   
4. SURGICAL CANDIDACY:
   INDICATION: VA ≤6/12 with functional impact OR co-pathology requiring clearer view
   CONTRAINDICATIONS: unable to lie flat, severe dementia, very poor fellow eye (relative)
   
5. IOL SELECTION:
   - Monofocal: standard, aim plano or -0.25 D
   - Toric: astigmatism >0.75 D
   - Extended depth of focus (EDOF)/Multifocal: motivated patients with appropriate expectations
   - IOL Power formulae: SRK/T (longer eyes), Hoffer Q (shorter), Kane/PEARL-DGS (modern AI)
   
6. PHACOEMULSIFICATION RISKS (per eye):
   - Overall serious complications: ~0.5% (PCR, vitreous loss)
   - Posterior capsule rupture (PCR): 1.8%
   - Endophthalmitis: 0.03-0.05%
   - TASS, CME, retinal detachment
   
7. BILATERAL SEQUENTIAL CATARACT SURGERY — minimum 48h between eyes typically
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class StrabismusEvalWorkflow(ClinicalWorkflow):
    workflow_id = "strabismus_eval"
    name        = "Strabismus & Amblyopia Evaluation"
    icon        = "target"
    description = ("Assesses ocular motility, deviation type and angle, and amblyopia. "
                   "Generates management plan for patching and surgical referral.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "BGS Orthoptic Guidelines + PEDIG Protocols"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["ocular alignment and motility findings required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric ophthalmologist.",
            f"""Assess strabismus and amblyopia:
{note}

Provide:
1. STRABISMUS CLASSIFICATION:
   ESOTROPIA (eye turns in):
   - Congenital ET: presents <6 months, large angle, cross-fixation
   - Accommodative ET: hyperopia causes +lens use which drives convergence (refractive type, non-refractive, mixed)
   - Acquired ET: sudden onset → urgent exclude 6th nerve palsy / raised ICP
   
   EXOTROPIA (eye turns out):
   - Intermittent XT (X(T)): most common in children
   - Decompensated exophoria
   
   VERTICAL: Hypertropia, hypotropia (check Brown, Duane, 4th nerve palsy)

2. COVER TEST INTERPRETATION:
   - Cover-uncover test: detects manifest tropia (fixating eye moves when covered)
   - Alternating cover test: detects latent phoria (eye drifts then moves to fixate on uncover)
   - Prism cover test: measures deviation in prism diopters (PD)

3. DEVIATION ANGLE and AMBLYOPIA:
   - Amblyopia: VA 2+ lines reduced in one eye without organic cause
   - Type: strabismic, anisometropic, deprivational (cataracts)
   - Critical period: <7-8 years (treatment most effective)

4. REFRACTION:
   - Cycloplegic refraction mandatory (atropine 1% in children, cyclopentolate in older)
   - Spectacles prescription first for accommodative ET

5. AMBLYOPIA TREATMENT:
   - Patching: fix dominant eye 2h/day (moderate) to 6h/day (severe)
   - Atropine penalisation: 1% once weekly as alternative
   - PEDIG data: effective up to 7-8 years

6. SURGICAL INDICATIONS:
   - Residual strabismus after spectacles
   - Cosmetically significant angle
   - Surgical options: recession (weaken), resection (strengthen) of rectus muscles
   - Botulinum toxin injection (temporary/diagnostic)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PediatricVisionScreenWorkflow(ClinicalWorkflow):
    workflow_id = "pediatric_vision_screen"
    name        = "Pre-School Vision Screening (3-5 Years)"
    icon        = "monitor"
    description = ("Structured pre-school vision screening protocol using Kay pictures, "
                   "Teller acuity cards, and cover test. Identifies amblyopia risk factors.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NESC Pre-school Vision Screening Guidelines + RNIB Guidance"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["child age and vision test results required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric orthoptist.",
            f"""Interpret pre-school vision screening:
{note}

Provide:
1. VA BY AGE (normal ranges):
   - 1 year: 6/30-6/24 (Teller cards)
   - 2 years: 6/24-6/18
   - 3 years: 6/18-6/12 (Kay/logMAR crowded)
   - 4-5 years: 6/12-6/9
   - 6+: 6/9-6/6

2. TESTS USED:
   - Kay Picture Cards (linear): for 2.5-4 years
   - Sheridan-Gardiner letter matching: 3-5 years
   - LogMAR crowded — gold standard from 4 years
   - Teller Preferential Looking: preverbal/non-cooperative

3. REFERRAL CRITERIA (any of the following):
   - VA <6/12 in either eye at age 4-5+
   - Interocular difference ≥2 lines
   - Failed test in either eye despite 2 attempts
   - Strabismus on cover test
   - Significant refractive error on Spot/PlusOptix screening
   - Parent concern, media opacity

4. AMBLYOPIA RISK FACTORS (amblyopia if not treated):
   - Significant unilateral hyperopia (>3.50 D), myopia (>6.00 D), or astigmatism (>2.00 D)
   - Anisometropia ≥1.50 D
   - Any constant strabismus from early life
   - Deprivation (cataract, ptosis, haemangioma)

5. PARENT EDUCATION:
   - Why to proceed with glasses (prevent amblyopia)
   - Importance of full-time wear
   - Patching regime compliance

6. FOLLOW-UP after referral to orthoptics/ophthalmology
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class CornealUlcerMgmtWorkflow(ClinicalWorkflow):
    workflow_id = "corneal_ulcer_mgmt"
    name        = "Corneal Ulcer Management Protocol"
    icon        = "shield"
    description = ("Differentiates bacterial, fungal, acanthamoeba, and herpetic corneal ulcers. "
                   "Generates empirical treatment, scrape protocol, and monitoring schedule.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "RCOphth Corneal Infection Guidelines + Moorfields Protocol"
    specialty   = "ophthalmology"

    def validate_input(self, data):
        return [] if _text(data) else ["corneal ulcer details required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a corneal specialist and ophthalmologist.",
            f"""Assess corneal ulcer and generate treatment:
{note}

Provide:
1. CLINICAL CLASSIFICATION:
   
   BACTERIAL ULCER:
   - Contact lens wear (Pseudomonas, coagulase-negative Staph)
   - Trauma, chronic ocular surface disease
   - Features: suppurative infiltrate, anterior chamber hypopyon
   
   FUNGAL ULCER:
   - Trauma with organic material (agriculture)
   - Immunocompromised (post topical steroid)
   - Features: feathery/satellite lesions, slow progression
   
   ACANTHAMOEBA:
   - Contact lens + water exposure (tap water, swimming)
   - Severe pain out of proportion to appearance — radial keratoneuritis pathognomonic
   - Features: ring infiltrate, perineural infiltration
   
   HERPETIC (HSV):
   - Dendritic or geographic ulcer on fluorescein staining
   - History of cold sores/fever triggers
   - Reduced corneal sensation

2. CORNEAL SCRAPE PROTOCOL:
   - Calcium alginate/Kimura spatula under slit lamp
   - Samples: culture (blood/chocolate/Sabouraud agar), Gram stain
   - Acanthamoeba: non-nutrient agar with E.coli overlay + confocal microscopy

3. EMPIRICAL TREATMENT:

   BACTERIAL (while awaiting cultures):
   - Moxifloxacin 0.5% (Vigamox) or Ciprofloxacin 0.3% — Q1H day, Q2H night (first 24-48h)
   - Large/central/hypopyon: fortified drops (tobramycin 1.3% + cefazolin 5%) alternating Q30-60min
   
   FUNGAL:
   - Natamycin 5% (filamentous, including Fusarium) Q1-2H
   - Voriconazole 1% (broad spectrum) Q1H
   - Duration 4-12 weeks
   
   ACANTHAMOEBA:
   - PHMB (polyhexamethylene biguanide 0.02%) + Chlorhexidine 0.02% (dual biguanide therapy)
   - Propamidine isethionate 0.1% (Brolene) as adjunct
   - Duration 3-4 months minimum
   
   HSV:
   - Topical aciclovir 3% ointment 5× daily (NOT steroids in active epithelial disease)
   - PO aciclovir 400 mg 5× daily if severe

4. AVOIDING TOPICAL STEROIDS until diagnosis confirmed (worsen fungal/acanthamoeba)
5. CONTACT LENS CESSATION mandatory
6. MONITORING: Daily re-examination first 48-72h, then 2-3× weekly
7. PENETRATING KERATOPLASTY threshold criteria
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
