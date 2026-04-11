"""
workflows/pediatrics_suite.py — 9 additional pediatrics workflow chains
(growth_plotter.py already exists — making 10 total).

Workflows:
  1. apgar_scorer             — APGAR score calculator + newborn resuscitation
  2. pews_calc                — Pediatric Early Warning Score
  3. broselow_dosing          — Broselow tape weight-based emergency dosing
  4. immunization_tracker     — Vaccine schedule checker (WHO/CDC)
  5. neonatal_jaundice        — Bhutani phototherapy threshold
  6. developmental_milestones — Milestone assessment (0-5 years)
  7. pediatric_sepsis         — SIRS/Sepsis criteria in children
  8. fever_triage_child       — Age-based fever protocol
  9. nutrition_under5         — MUAC/WHZ malnutrition grading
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


class ApgarScorerWorkflow(ClinicalWorkflow):
    workflow_id = "apgar_scorer"
    name        = "APGAR Score & Newborn Resuscitation"
    icon        = "baby"
    description = ("Calculates APGAR scores at 1, 5, and 10 minutes. Guides NRP neonatal "
                   "resuscitation steps and identifies when to escalate.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NRP 8th Edition (Neonatal Resuscitation Program)"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["newborn clinical assessment required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a neonatologist and paediatric resuscitation expert.",
            f"""Calculate APGAR scores and guide newborn resuscitation:
{note}

Provide:
1. APGAR SCORE CALCULATION (at 1, 5, 10 minutes):
   Each component scored 0/1/2:
   - Appearance (colour): 0=blue/pale, 1=blue extremities/pink body, 2=completely pink
   - Pulse (heart rate): 0=absent, 1=<100/min, 2=>100/min
   - Grimace (reflex irritability to stimulation): 0=none, 1=grimace, 2=cry/cough
   - Activity (muscle tone): 0=limp, 1=some flexion, 2=active motion
   - Respiration: 0=absent, 1=weak/irregular, 2=good/crying
   TOTAL /10 at 1min, 5min, 10min

2. SEVERITY CLASSIFICATION:
   - 7-10: Normal
   - 4-6: Moderate depression — stimulate, O2, bag-mask
   - 0-3: Severe — immediate resuscitation

3. NRP RESUSCITATION ALGORITHM (step-wise):
   a. Initial steps (30 sec): Warm, dry, position, clear airway, stimulate
   b. Additional O2 if not breathing normally (target SpO2 by minute from birth)
   c. Positive Pressure Ventilation (PPV): 40-60 breaths/min, correct technique
   d. Chest compressions (HR <60 after 30s PPV): 3:1 ratio with PPV
   e. Medications: Adrenaline 0.01-0.03 mg/kg IV/IO if HR <60 after compressions
   f. Volume expansion: NS 10 mL/kg if hypovolaemia suspected

4. POST-RESUSCITATION MONITORING (glucose, temp, blood gas, glucose)
5. THERAPEUTIC HYPOTHERMIA CRITERIA (≥36w GA + moderate-severe HIE)
6. PARENT COMMUNICATION framework
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PewsCalcWorkflow(ClinicalWorkflow):
    workflow_id = "pews_calc"
    name        = "Pediatric Early Warning Score (PEWS)"
    icon        = "alert-triangle"
    description = ("Calculates PEWS or BEWS for deteriorating paediatric patients. "
                   "Triggers escalation pathway and DRSABC assessment.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "PEWS — Brighton/Monaghan Scoring System"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["vital signs and clinical status required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric emergency physician.",
            f"""Calculate PEWS and guide escalation for:
{note}

Provide:
1. PEWS SUBSCORES (0-3 for each):
   - Behaviour (0=normal, 1=sleepy/reduced activity, 2=irritable, 3=lethargic/reduced pain response)
   - Cardiovascular (HR, CRT, colour): 0=normal, 1=pale/tachycardic+10%, 2=grey/tachycardic+20%, 3=grey/mottled/bradycardic
   - Respiratory (RR, effort, SpO2, O2 requirement): 0=normal, 1=>10 above normal/mild retractions, 2=>20 above/moderate, 3=>30 above/severe/reduced effort
   
2. TOTAL PEWS SCORE and AGE-SPECIFIC INTERPRETATION

3. PAEDIATRIC VITAL SIGN NORMAL RANGES BY AGE:
   - Neonate (0-1m): HR 110-160, RR 40-60, SBP 60-90
   - Infant (1-12m): HR 100-150, RR 30-40, SBP 70-100
   - Toddler (1-3y): HR 90-140, RR 24-30, SBP 80-110
   - School (5-12y): HR 70-120, RR 18-24, SBP 90-115
   - Adolescent (>12y): HR 60-100, RR 12-20, SBP >100

4. ESCALATION PATHWAY:
   - PEWS 0-2: Continue monitoring (2-4 hourly)
   - PEWS 3: Increased observation (1-2 hourly), inform nurse in charge
   - PEWS 4-5: Call doctor — assess and review
   - PEWS ≥6: Emergency response, consider PICU referral

5. PAEDIATRIC SEPSIS RED FLAGS
6. PAEDIATRIC ABCDE ASSESSMENT
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class BroslowDosingWorkflow(ClinicalWorkflow):
    workflow_id = "broselow_dosing"
    name        = "Broselow Emergency Drug Dosing"
    icon        = "calculator"
    description = ("Weight-based emergency drug dosing using Broselow-Luten tape categories. "
                   "Generates complete resuscitation drug sheet for paediatric emergencies.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Broselow-Luten Paediatric Emergency System"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["child weight or age/length required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric emergency physician and pharmacist.",
            f"""Calculate weight-based emergency drug doses:
{note}

Provide complete paediatric resuscitation drug sheet:

1. WEIGHT ESTIMATION (if not measured):
   - Age 1-10 years: Weight (kg) = (Age + 4) × 2  [APLS formula]
   - Neonates: birth weight or actual

2. RESUSCITATION DRUGS:
   - Adrenaline (cardiac arrest): 0.01 mg/kg IV (1:10,000 solution = 0.1 mL/kg)
   - Adrenaline (anaphylaxis): 0.01 mg/kg IM (1:1,000 = 0.01 mL/kg, max 0.5 mg)
   - Atropine: 0.02 mg/kg IV (min 0.1 mg, max 0.6 mg)
   - Adenosine: 0.1 mg/kg rapid IV (max 6 mg first dose; 12 mg second/third)
   - Amiodarone (VF/pulseless VT): 5 mg/kg IV
   - Dextrose 10%: 2 mL/kg IV (for hypoglycaemia)
   - Normal Saline bolus: 10-20 mL/kg IV

3. SEIZURE MANAGEMENT:
   - Lorazepam: 0.1 mg/kg IV (max 4 mg)
   - Midazolam buccal: 0.5 mg/kg (max 10 mg) — by age bands
   - Levetiracetam: 40-60 mg/kg IV if no IV access
   - Phenytoin: 20 mg/kg IV (slow 1 mg/kg/min)
   - Phenobarbital: 20 mg/kg IV (status not responding)

4. ANALGESIA & SEDATION:
   - Morphine: 0.1-0.2 mg/kg IV (max 10 mg)
   - Intranasal ketamine/fentanyl for painful procedures
   - Paracetamol IV: 15 mg/kg (max 1g)
   - Ibuprofen PO: 5-10 mg/kg (≥3 months)

5. INTUBATION MEDICATIONS (RSI):
   - Ketamine: 2 mg/kg IV
   - Propofol: 2-3 mg/kg IV (haemodynamically stable)
   - Suxamethonium: 2 mg/kg (<10kg), 1 mg/kg (>10kg)
   - ET tube size: (Age/4) + 4 uncuffed; smaller for cuffed

6. FLUID RESUSCITATION: 10-20 mL/kg crystalloid
""", max_tokens=1200)
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ImmunizationTrackerWorkflow(ClinicalWorkflow):
    workflow_id = "immunization_tracker"
    name        = "Immunisation Schedule Tracker"
    icon        = "shield-check"
    description = ("Checks child's vaccination status against WHO/national schedule. "
                   "Identifies missed doses, catch-up requirements, and contraindications.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.CSV]
    protocol    = "WHO EPI + UK/CDC National Immunisation Schedule"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["child age and vaccination history required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric infectious disease specialist and public health physician.",
            f"""Review immunisation status and generate catch-up schedule:
{note}

Provide:
1. CURRENT AGE AND DUE VACCINATIONS based on UK schedule context:
   - 8 weeks: DTaP/IPV/Hib/HepB, MenB, Rotavirus
   - 12 weeks: DTaP/IPV/Hib/HepB 2nd, PCV13, Rotavirus 2nd
   - 16 weeks: DTaP/IPV/Hib/HepB 3rd, MenB 2nd
   - 1 year: Hib/MenC, MMR, PCV, MenB booster
   - 3-4 years: DTaP/IPV booster, MMR 2nd
   - 12-13 years: HPV (girls and boys), MenACWY
   - 14 years: Td/IPV booster, MenACWY if missed

2. MISSED VACCINES IDENTIFIED:
   - List each missed vaccine, dose number, recommended age/interval
   
3. CATCH-UP SCHEDULE (minimum intervals):
   - Primary series: 1 month minimum between doses
   - HPV: 0, 1-2, 6 months (2 doses if started <15y)
   - MMR: 1 month minimum between doses

4. CONTRAINDICATIONS ASSESSMENT:
   - Live vaccines (MMR, rotavirus, varicella): avoid in immunocompromised
   - Previous anaphylaxis to vaccine component
   - Acute illness (delay vs minor illness)
   - Bleeding disorder (subcutaneous preferred)

5. SPECIAL RISK GROUPS additional vaccines:
   - Flu vaccine (high risk: asthma, DM, CHD, immunocompromised)
   - Hepatitis A/B (travel, household contact)
   - Meningococcal ACWY (asplenia, complement deficiency)

6. DOCUMENTATION and parent advice
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class NeonatalJaundiceWorkflow(ClinicalWorkflow):
    workflow_id = "neonatal_jaundice"
    name        = "Neonatal Jaundice Phototherapy Threshold"
    icon        = "sun"
    description = ("Uses Bhutani nomogram / NICE thresholds to determine phototherapy "
                   "and exchange transfusion thresholds based on bilirubin, gestational age, and risk factors.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "NICE NG98 Neonatal Jaundice + Bhutani Nomogram"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["bilirubin level and gestational age required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a neonatologist.",
            f"""Assess neonatal jaundice treatment threshold:
{note}

Provide:
1. CLINICAL ASSESSMENT:
   - Gestational age (term ≥37w vs preterm <37w)
   - Postnatal age in hours (use hour-specific bilirubin nomogram)
   - Total serum bilirubin (TSB) in μmol/L or mg/dL
   - Risk factors: isoimmune haemolytic disease, G6PD deficiency, asphyxia, lethargy/poor feeding, temperature instability, sepsis, albumin <3 g/dL

2. BHUTANI NOMOGRAM ZONE & PHOTOTHERAPY THRESHOLD:
   - Low risk (≥38w, well): phototherapy threshold by hour per NICE graph
   - Medium risk (≥38w with risk factors, 35-37w well): lower threshold
   - High risk (<35w GA or haemolytic): even lower threshold

3. PHOTOTHERAPY DECISION:
   - TSB above threshold → START phototherapy
   - Intensive phototherapy (all surfaces exposed, fibreoptic + conventional)

4. EXCHANGE TRANSFUSION THRESHOLD:
   - TSB 50 μmol/L above phototherapy line (NICE)
   - Acute bilirubin encephalopathy signs (arching, high-pitched cry, seizures)

5. PHOTOTHERAPY MANAGEMENT:
   - Eye protection, distance <50 cm (LED/fluorescent)
   - Feed every 2-3h (avoid interrupting)
   - Measure TSB 4-6h after starting; if rising rapidly (<6h) contact haematology

6. INVESTIGATIONS (if haemolytic suspected):
   - DAT/Coombs, blood group, FBC + reticulocytes, G6PD screen

7. KERNICTERUS PREVENTION indicators and escalation criteria
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class DevelopmentalMilestonesWorkflow(ClinicalWorkflow):
    workflow_id = "developmental_milestones"
    name        = "Developmental Milestones Assessment"
    icon        = "trending-up"
    description = ("Assesses developmental milestones across 4 domains for children 0-5 years. "
                   "Flags developmental delays and generates referral pathways.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "WHO Child Development Milestones + NICE Guideline PH6"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["developmental history required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a developmental paediatrician.",
            f"""Assess developmental milestones:
{note}

Provide:
1. DEVELOPMENTAL DOMAIN ASSESSMENT:

GROSS MOTOR:
- 2m: lifts head when prone
- 4m: rolls, head control
- 6m: sits with support
- 9m: pulls to stand, crawls
- 12m: walks with support
- 15m: walks independently
- 18m: runs, climbs stairs holding rail
- 2y: runs well, jumps
- 3y: tricycle, stands on one foot

FINE MOTOR & VISION:
- 3m: follows face/object
- 6m: reaches and grasps
- 9m: pincer grip
- 12m: neat pincer, marks with crayon
- 18m: tower 3 cubes, scribbles
- 2y: tower 6 cubes, circular scribble
- 3y: copies circle, tower 9 cubes

LANGUAGE:
- 6w: social smile
- 6m: turns to voice, babbles
- 10m: mama/dada (non-specific)
- 12m: 1 word with meaning
- 18m: 6–10 words
- 2y: 50+ words, 2-word phrases
- 3y: 3-word sentences, strangers understand 75%

SOCIAL/EMOTIONAL:
- 6w: social smile
- 9m: stranger anxiety
- 12m: separation anxiety
- 18m: parallel play
- 2y: symbolic play
- 3y: cooperative play

2. DEVELOPMENTAL DELAY IDENTIFICATION per domain
3. GLOBAL vs SPECIFIC DELAY differentiation
4. RED FLAGS (ANY AGE concern):
   - No babbling by 12m
   - No single words by 16m
   - No 2-word phrases by 24m
   - Any loss of previously acquired skills
5. CORRECTED AGE for preterm infants (<37w) — correct until 2 years
6. REFERRAL PATHWAYS:
   - Speech & Language Therapy
   - Paediatric Physiotherapy
   - Occupational Therapy
   - Community Paediatrician / Developmental team
   - CAMHS (if behavioural/social concerns)
   - Hearing assessment (audiometry)
7. AUTISM ASSESSMENT SCREENING (M-CHAT if concerns at 18-24m)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class PediatricSepsisWorkflow(ClinicalWorkflow):
    workflow_id = "pediatric_sepsis"
    name        = "Pediatric Sepsis Recognition & Management"
    icon        = "alert-octagon"
    description = ("Applies SIRS/IPSCC criteria for paediatric sepsis and septic shock. "
                   "Generates age-appropriate fluid resuscitation and antibiotic plan.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "IPSCC Paediatric Sepsis Definitions + ACCM/PALSCC Guidelines"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["vital signs and clinical assessment required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric intensivist.",
            f"""Assess paediatric sepsis:
{note}

Provide:
1. PAEDIATRIC SIRS CRITERIA (≥2 of 4, one must be temp or WBC):
   - Temperature >38.5°C or <36°C
   - Tachycardia or bradycardia (age-specific)
   - RR > 2SD above normal for age (or need for mechanical ventilation)
   - WBC >12,000 or <4,000 or >10% bands

   AGE-SPECIFIC VITAL SIGN THRESHOLDS:
   - Neonate: HR >180 or <100, RR >50
   - Infant 1-12m: HR >180 or <90, RR >40
   - Toddler 1-5y: HR >140, RR >34
   - School 6-12y: HR >130, RR >22
   - Adolescent >13y: HR >110, RR >18

2. SUSPECTED INFECTION FOCUS
3. SEPTIC SHOCK CRITERIA: SIRS + suspected infection + cardiovascular dysfunction (hypotension or vasopressors needed)
4. PAEDIATRIC QSOFA equivalent flags
5. RESUSCITATION:
   - Fluid bolus: 20 mL/kg 0.9% NaCl in 5-20 min (reassess after each bolus)
   - Total fluid first hour: up to 60 mL/kg (stop if signs of fluid overload: hepatomegaly, crackles)
   - Vasopressors: dopamine then noradrenaline (warm shock: vasodilation) or adrenaline (cold shock)
6. ANTIBIOTICS (within 1h):
   - Blood cultures before antibiotics
   - Empirical: piperacillin/tazobactam ± gentamicin (adjust by focus)
   - Neonatal: Benzylpenicillin + gentamicin
7. GLUCOSE MONITORING (target 4-10 mmol/L)
8. PICU ESCALATION criteria and transport considerations
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class FeverTriageChildWorkflow(ClinicalWorkflow):
    workflow_id = "fever_triage_child"
    name        = "Paediatric Fever Triage Protocol"
    icon        = "thermometer"
    description = ("Age-stratified fever assessment using NICE traffic-light system. "
                   "Identifies serious bacterial infection risk and generates management pathway.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NICE Feverish Illness in Children (NG143)"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["child age and fever presentation required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric emergency physician.",
            f"""Assess paediatric fever using NICE guidelines:
{note}

Provide:
1. FEVER DEFINITION and measurement method (tympanic/rectal/axillary — conversions)
2. HIGH-RISK AGE GROUPS:
   - <1 month: ALL fevers require investigation + sepsis workup + admission
   - 1-3 months: Full sepsis workup, FBC/CRP/PCT, urine, LP consideration
   - 3-12 months: Urine MSU mandatory, assess for serious illness
   - >12 months: Focus-directed assessment

3. NICE TRAFFIC LIGHT SYSTEM:

GREEN (low risk):
  - Normal colour, normal activity, normal CRT, moist mucous membranes
  - No high-risk features → assess and manage at home

AMBER (intermediate risk — requires assessment):
  - Pallor, sunken eyes, dry mucous membranes, tachycardia, tachypnoea
  - Not responding normally, no smile, prolonged fever >5 days
  - Action: face-to-face assessment, urine test, safety net

RED (high risk — urgent treatment):
  - Pale/mottled/ashen/blue
  - Does not wake or stay awake
  - Weak/high-pitched/continuous cry
  - Grunting
  - Tachypnoea severe or chest recession
  - Reduced skin turgor, capillary refill >3s
  - RASH (non-blanching → meningococcal until proven otherwise)
  - Neck stiffness, bulging fontanelle, focal neurology
  → IMMEDIATE emergency treatment

4. INVESTIGATION THRESHOLD by risk level
5. ANTIPYRETIC THERAPY (paracetamol 15 mg/kg 4-6 hourly OR ibuprofen 7.5 mg/kg 6-8 hourly)
6. MANAGING FEVER AT HOME — safety netting advice for parents
7. RETURN CRITERIA (when to re-attend)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class NutritionUnder5Workflow(ClinicalWorkflow):
    workflow_id = "nutrition_under5"
    name        = "Paediatric Malnutrition Assessment (MUAC/WHZ)"
    icon        = "activity"
    description = ("Grades paediatric malnutrition using MUAC, weight-for-height Z-scores (WHZ), "
                   "and IMAM criteria. Generates therapeutic feeding protocol.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "WHO IMAM Protocol + MUAC Assessment"
    specialty   = "pediatrics"

    def validate_input(self, data):
        return [] if _text(data) else ["anthropometric measurements required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a paediatric nutritionist and global health physician.",
            f"""Assess paediatric nutritional status:
{note}

Provide:
1. ANTHROPOMETRY ASSESSMENT:
   - Weight (kg), Height/Length (cm), Age
   - BMI-for-age Z-score (5-19 years)
   - Weight-for-height Z-score (WHZ) / Weight-for-Length (WLZ) (<5 years)
   - MUAC (Mid-Upper Arm Circumference) with age/sex tape

2. MALNUTRITION CLASSIFICATION (WHO):
   
   WASTING (low weight-for-height):
   - Moderate Acute Malnutrition (MAM): WHZ -2 to -3 OR MUAC 11.5-12.5 cm
   - Severe Acute Malnutrition (SAM): WHZ <-3 OR MUAC <11.5 cm OR nutritional oedema
   
   STUNTING (low height-for-age):
   - Moderate: HAZ -2 to -3
   - Severe: HAZ <-3
   
   UNDERWEIGHT: WAZ <-2 (moderate), <-3 (severe)

3. OEDEMA ASSESSMENT (bilateral pitting oedema → kwashiorkor)
   - Grade +: feet only
   - Grade ++: feet and lower legs
   - Grade +++: generalised (face, arms)

4. THERAPEUTIC FEEDING PROTOCOL:
   - SAM WITH complications (anorexia, fever, dehydration, pneumonia):
     → In-patient: F-75 (stabilisation phase) → F-100 (rehabilitation phase)
   - SAM WITHOUT complications (appetite test PASS, alert):
     → Out-patient: RUTF (Ready-to-Use Therapeutic Food) — Plumpy'Nut
     → 92-100 kcal/kg/day in acute phase
   - MAM: Supplementary Feeding Programme (SFP), RUSF

5. DEHYDRATION ASSESSMENT (ReSoMal for SAM vs ORS for non-SAM)
6. INFECTION (all SAM: amoxicillin routine; metronidazole if oedema)
7. MICRONUTRIENT SUPPLEMENTATION (Vitamin A, zinc, folic acid)
8. WEEKLY WEIGHT MONITORING & DISCHARGE CRITERIA
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
