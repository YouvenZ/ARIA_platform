"""
workflows/research_suite.py — 10 clinical research & evidence synthesis workflow chains.

Workflows:
  1.  rct_appraiser          — RCT critical appraisal (CONSORT / Cochrane RoB2)
  2.  systematic_review_tool — Systematic review protocol & PRISMA checklist
  3.  meta_analysis_interp   — Meta-analysis forest plot & heterogeneity interpretation
  4.  diagnostic_test_eval   — Sensitivity/specificity/LR/ROC AUC calculation
  5.  clinical_audit_tool    — Clinical audit data analysis & QI report
  6.  cohort_study_appraiser — STROBE / Newcastle-Ottawa cohort appraisal
  7.  drug_trial_design      — Phase I-III trial design framework
  8.  survey_result_interp   — Survey methodology & Likert scale analysis
  9.  hta_framework          — Health Technology Assessment (GRADE/economic model)
  10. research_ethics_check  — Ethics application screening (Helsinki + ICH-GCP)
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


class RctAppraiserWorkflow(ClinicalWorkflow):
    workflow_id = "rct_appraiser"
    name        = "RCT Critical Appraisal (CONSORT/RoB2)"
    icon        = "check-square"
    description = ("Critically appraises randomised controlled trials using CONSORT 2010 "
                   "and Cochrane RoB2 tools. Generates evidence quality summary.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "CONSORT 2010 + Cochrane RoB 2.0"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["RCT abstract or full-text required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical epidemiologist and evidence synthesis expert.",
            f"""Critically appraise this RCT using CONSORT and RoB2:
{note}

Provide:
1. STUDY OVERVIEW:
   - Trial registration, PICO (Population/Intervention/Comparator/Outcome)
   - Study design: parallel/crossover/factorial/cluster RCT
   - Sample size and power calculation

2. COCHRANE RoB 2.0 ASSESSMENT:
   Domain 1 — Randomisation process:
     Low: adequate sequence generation (computer randomisation) + allocation concealment (sealed envelopes, central)
     High: predictable allocation sequence, no concealment
   
   Domain 2 — Deviations from intended interventions:
     Low: per-protocol analysis not primary, no performance bias
     High: open label without justification, cross-contamination
   
   Domain 3 — Missing outcome data:
     Low: <10% missing, imputed appropriately / ITT analysis
     High: >20% missing, patterns differ between arms
   
   Domain 4 — Outcome measurement:
     Low: objective primary outcome / blinded assessors
     High: self-reported, no blinding, outcome assessor aware of allocation
   
   Domain 5 — Selection of reported results:
     Low: pre-registered primary outcome reported as registered
     High: outcome switching, selective reporting
   
   OVERALL RoB: Low / Some Concerns / High risk

3. CONSORT CHECKLIST ADHERENCE (key items):
   - Title/abstract identifies RCT
   - Protocol and sample size
   - Randomisation + concealment detail
   - CONSORT flow diagram
   - Baseline characteristics (Table 1)
   - ITT vs per-protocol definition clear

4. STATISTICAL ANALYSIS CRITIQUE:
   - Primary outcome effect size (RR, OR, HR, MD, SMD) with 95% CI
   - p-value interpretation (statistical vs clinical significance)
   - Subgroup analyses: pre-specified? Multiple comparisons?
   - Missing data handling (MCAR/MAR/MNAR)

5. CLINICAL APPLICABILITY:
   - External validity (pragmatic vs explanatory)
   - Population representativeness
   - Industry funding bias assessment

6. EVIDENCE QUALITY RATING and clinical bottom line
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class SystematicReviewToolWorkflow(ClinicalWorkflow):
    workflow_id = "systematic_review_tool"
    name        = "Systematic Review Protocol (PRISMA)"
    icon        = "book-open"
    description = ("Generates a systematic review protocol including PICO, search strategy, "
                   "inclusion/exclusion criteria, and PRISMA 2020 flow diagram template.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "PRISMA 2020 + Cochrane Handbook 6.4"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["research question or protocol draft required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a systematic review methodologist.",
            f"""Develop a systematic review protocol:
{note}

Provide:
1. RESEARCH QUESTION (PICO/PICOS):
   - Population, Intervention, Comparator, Outcomes, Study types
   - PROSPERO registration template

2. SYSTEMATIC SEARCH STRATEGY:
   - Databases: MEDLINE (PubMed), EMBASE, Cochrane CENTRAL, CINAHL, Web of Science, SCOPUS
   - Hand-searching: grey literature (WHO, ClinicalTrials.gov, NICE), reference lists
   - Search terms: MeSH terms + free text synonyms, Boolean operators (AND/OR/NOT)
   - Language and date limits

3. INCLUSION / EXCLUSION CRITERIA:
   - Study design eligibility
   - Population eligibility
   - Intervention/exposure eligibility
   - Outcome eligibility (primary and secondary)
   - Publication type exclusions

4. STUDY SELECTION PROCESS (PRISMA 2020):
   - Identification: records identified from databases + other sources
   - Screening: titles/abstracts screened (2 reviewers independently)
   - Eligibility: full-text assessed
   - Included: studies in review
   - Reasons for exclusion documented

5. DATA EXTRACTION FORM (template):
   Author, year, country, study design, population demographics, sample size,
   intervention details, control details, outcomes measured, effect sizes, funding

6. RISK OF BIAS TOOLS:
   - RCTs: Cochrane RoB 2.0
   - Observational: Newcastle-Ottawa Scale
   - Diagnostics: QUADAS-2
   - Prognostic: PROBAST

7. STATISTICAL ANALYSIS PLAN:
   - Meta-analysis eligibility criteria (clinical + statistical homogeneity)
   - Effect measure: RR, OR, HR, MD, SMD
   - Heterogeneity: I² statistic, Cochran's Q, τ²
   - Random vs fixed effects model justification
   - Subgroup and sensitivity analyses

8. GRADE EVIDENCE QUALITY assessment template
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class MetaAnalysisInterpWorkflow(ClinicalWorkflow):
    workflow_id = "meta_analysis_interp"
    name        = "Meta-Analysis Interpretation"
    icon        = "bar-chart-2"
    description = ("Interprets meta-analysis results including forest plots, heterogeneity, "
                   "funnel plots, and publication bias. Generates GRADE evidence rating.")
    input_types = [InputType.TEXT, InputType.PDF, InputType.IMAGE]
    protocol    = "Cochrane Handbook 6.4 + GRADE framework"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["meta-analysis results or forest plot data required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a biostatistician and systematic review expert.",
            f"""Interpret meta-analysis results:
{note}

Provide:
1. OVERALL EFFECT ESTIMATE:
   - Pooled effect size (OR/RR/HR/MD/SMD) with 95% CI
   - Fixed-effects model: assume common true effect
   - Random-effects model (DerSimonian-Laird / REML): appropriate when heterogeneity present
   - Statistical significance (p-value) vs clinical significance (CID/MCID)

2. HETEROGENEITY ASSESSMENT:
   - I² statistic interpretation:
     0-25%: Low heterogeneity (meta-analysis appropriate)
     25-50%: Moderate heterogeneity (explore subgroups)
     50-75%: Substantial (meta-analysis cautioned)
     >75%: Considerable heterogeneity (narrative synthesis)
   - Cochran's Q statistic (p<0.10 considered significant)
   - τ² (tau-squared): between-study variance
   - H² statistic

3. PUBLICATION BIAS:
   - Funnel plot symmetry (visually and statistically)
   - Egger's test (regression asymmetry, p<0.05 = significant asymmetry)
   - Begg's test (rank correlation)
   - Trim-and-fill method (estimates missing studies)

4. SUBGROUP ANALYSES:
   - Population subgroups (age, sex, disease severity)
   - Methodological subgroups (study quality, blinding)
   - Interpretation: hypothesis generating, not confirmatory

5. SENSITIVITY ANALYSES:
   - Remove lowest quality studies → effect stable?
   - One-study-removed analysis
   - Fixed vs random effects model comparison

6. GRADE EVIDENCE QUALITY:
   ⊕⊕⊕⊕ High: RCT-based, low risk, consistent, precise
   ⊕⊕⊕○ Moderate: Downgraded once (risk of bias OR inconsistency OR imprecision)
   ⊕⊕○○ Low: Downgraded twice
   ⊕○○○ Very Low: Downgraded 3+ (observational, very imprecise)

7. CLINICAL BOTTOM LINE and NNT/NNH calculation
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class DiagnosticTestEvalWorkflow(ClinicalWorkflow):
    workflow_id = "diagnostic_test_eval"
    name        = "Diagnostic Test Accuracy Evaluation"
    icon        = "crosshair"
    description = ("Calculates diagnostic test accuracy metrics: sensitivity, specificity, "
                   "LR+/LR-, PPV, NPV, AUC, ROC analysis. Applies QUADAS-2 appraisal.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "QUADAS-2 + STARD 2015"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["diagnostic test data (TP/FP/TN/FN) or study required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical measurement expert and diagnostic accuracy researcher.",
            f"""Evaluate diagnostic test accuracy:
{note}

Provide:
1. 2×2 CONFUSION MATRIX:
                    Disease+    Disease-
   Test+    TP          FP      (PPV = TP/(TP+FP))
   Test-    FN          TN      (NPV = TN/(TN+FN))
   
   Sensitivity = TP/(TP+FN) — probability of positive test given disease present
   Specificity = TN/(TN+FP) — probability of negative test given disease absent

2. LIKELIHOOD RATIOS (disease-prevalence independent):
   LR+ = Sensitivity / (1 - Specificity)
     >10: strongly positive test
     2-10: moderately positive
   LR- = (1 - Sensitivity) / Specificity
     <0.1: strongly rules out
     0.1-0.5: moderately rules out

3. PRE-TEST and POST-TEST PROBABILITY:
   - Bayes theorem: Post-test odds = Pre-test odds × LR
   - Fagan nomogram interpretation
   - Clinical prevalence determines pre-test probability

4. ROC ANALYSIS:
   - AUC interpretation:
     0.5: no discrimination (random)
     0.6-0.7: poor
     0.7-0.8: acceptable
     0.8-0.9: excellent
     0.9-1.0: outstanding
   - Optimal cut-off: Youden index (Sens + Spec - 1 maximised)

5. CLINICAL UTILITY:
   - Number needed to screen/test (NNS/NNT for treatment)
   - Net Reclassification Improvement (NRI)
   - Decision curve analysis concept

6. QUADAS-2 APPRAISAL:
   Domain 1: Patient selection (consecutive/random? Avoid case-control)
   Domain 2: Index test (pre-specified threshold? Blinded to reference?)
   Domain 3: Reference standard (accurate? Blinded to index test?)
   Domain 4: Flow and timing (all patients followed? Same reference standard?)

7. CONFIDENCE INTERVALS for all metrics (Wilson score method)
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ClinicalAuditToolWorkflow(ClinicalWorkflow):
    workflow_id = "clinical_audit_tool"
    name        = "Clinical Audit Analysis & QI Report"
    icon        = "clipboard"
    description = ("Analyses clinical audit data against NICE/local standards. "
                   "Generates gap analysis and QI recommendations using PDSA cycle.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "NICE Clinical Audit Framework + PDSA Cycle"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["audit data or standards required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical governance officer and quality improvement specialist.",
            f"""Analyse audit data and generate QI report:
{note}

Provide:
1. AUDIT STANDARD:
   - Source: NICE guideline / BTS standard / local protocol / national dataset
   - Standard criterion (measurable, specific, achievable)
   - Expected performance: 100% (mandatory) vs aspirational target

2. AUDIT DATA SUMMARY:
   - Sample size and data collection period
   - Denominator (eligible cases), numerator (cases meeting standard)
   - Compliance rate = (numerator/denominator) × 100%
   - Data completeness rate

3. GAP ANALYSIS:
   - Current performance vs standard
   - Subgroup analysis (by ward, clinician, time period, case mix)
   - Exceptions and their justifications

4. ROOT CAUSE ANALYSIS (if compliant <80%):
   - Fishbone / Ishikawa diagram categories:
     People: knowledge gap, training, attitudes
     Process: pathway unclear, complex steps
     Systems: IT, documentation, reminders
     Equipment: lack of tools/resources
     Environment: time pressure, staffing

5. PDSA IMPROVEMENT CYCLE:
   PLAN: Aim (SMART), change idea, prediction
   DO: Implement on small scale, measure
   STUDY: Analyse data, compare to prediction
   ACT: Standardise or abandon, scale up

6. RECOMMENDATIONS (SMART):
   - Specific: What change?
   - Measurable: How will you measure?
   - Achievable: Feasible given resources?
   - Relevant: Linked to the gap
   - Timely: Re-audit in 6-12 months

7. RE-AUDIT PLAN and CLOSING THE LOOP requirement
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class CohortStudyAppraiserWorkflow(ClinicalWorkflow):
    workflow_id = "cohort_study_appraiser"
    name        = "Cohort Study Appraisal (STROBE/NOS)"
    icon        = "users"
    description = ("Critically appraises cohort and case-control studies using STROBE "
                   "checklist and Newcastle-Ottawa Scale. Identifies bias and confounding.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "STROBE 2007 + Newcastle-Ottawa Scale v10"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["cohort or case-control study required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical epidemiologist.",
            f"""Critically appraise observational study:
{note}

Provide:
1. STUDY DESIGN CLASSIFICATION:
   - Prospective cohort (exposure ascertained before outcome)
   - Retrospective cohort (historical records)
   - Case-control (cases selected AFTER outcome — efficient for rare outcomes)
   - Cross-sectional (no temporal sequence)
   - Nested case-control (within cohort — more efficient)

2. NEWCASTLE-OTTAWA SCALE (NOS):

   SELECTION domain (out of 4 stars):
   ★ Representativeness of exposed cohort (truly representative, or selected group?)
   ★ Selection of non-exposed cohort (from same community as exposed)
   ★ Ascertainment of exposure (secure record vs self-report)
   ★ Absence of outcome at start of study

   COMPARABILITY domain (out of 2 stars):
   ★ Cohorts comparable on basis of design or analysis (most important confounder controlled)
   ★ Cohorts comparable on additional confounder

   OUTCOME domain (out of 3 stars):
   ★ Assessment of outcome (independent blind assessment or record linkage)
   ★ Follow-up long enough for outcomes to occur
   ★ Adequacy of follow-up (completeness ≥80% or no difference between groups)

   TOTAL /9 stars: ≥7 = high quality, 4-6 = moderate, <4 = low quality

3. BIAS ASSESSMENT:
   Selection bias: non-representative, healthy worker effect, survivor bias
   Information/measurement bias: recall bias (case-control), observer bias, non-differential misclassification
   Attrition bias: differential loss to follow-up

4. CONFOUNDING ASSESSMENT:
   - Confounders listed: age, sex, SES, comorbidities, co-exposures
   - Methods used: restriction, matching, multivariable adjustment, propensity score
   - Residual confounding (unmeasured)

5. STATISTICAL ANALYSIS CRITIQUE:
   - Effect measure: RR (cohort), OR (case-control), HR (time-to-event)
   - Multivariable regression appropriateness
   - Time-varying exposures handled?
   - Multiple comparisons adjustment

6. EVIDENCE GRADE and clinical applicability
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class DrugTrialDesignWorkflow(ClinicalWorkflow):
    workflow_id = "drug_trial_design"
    name        = "Clinical Drug Trial Design Framework"
    icon        = "flask"
    description = ("Guides Phase I–III clinical trial design including sample size calculation, "
                   "randomisation, blinding, and GCP compliance framework.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "ICH E9 / ICH E10 + CONSORT + GCP Guidelines"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["trial concept or drug information required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a clinical trial design expert and regulatory affairs specialist.",
            f"""Design a clinical drug trial framework:
{note}

Provide:
1. PHASE DETERMINATION:
   Phase I: Safety/tolerability/PK/PD, 20-80 healthy volunteers or patients
     - 3+3 dose escalation design (or mTPI/BOIN)
     - MTD (Maximum Tolerated Dose) and RPIID determination
     - DLT (Dose-Limiting Toxicity) window: 28 days typically
   
   Phase II: Efficacy signal + dose, 100-300 patients
     - Single arm (Simon 2-stage design) or randomised
     - Hypothesis-generating, ORR/PFS endpoints often used
   
   Phase III: Confirmatory efficacy + safety, 300-3000+ patients
     - Parallel-group RCT, non-inferiority, or superiority design
     - Regulatory registration endpoints (OS, DFS, PROs)
   
   Phase IV: Post-marketing safety (PASS/PAES per regulators)

2. SAMPLE SIZE CALCULATION:
   - Primary endpoint type: binary (proportion), continuous (mean difference), time-to-event (log-rank)
   - Alpha (type I error): typically 0.05 (two-sided), 0.025 (one-sided)
   - Power (1 - beta): typically 0.80 or 0.90
   - Effect size (minimum clinically important difference / MCID)
   - Expected dropout/attrition: inflate by ÷(1-dropout rate)

3. RANDOMISATION METHOD:
   - Simple: coin flip / random number table
   - Block: permuted blocks (ensure balance)
   - Stratified: by prognostic factors (centre, stage, biomarker)
   - Adaptive: minimisation, response-adaptive

4. BLINDING:
   - Open label: appropriate for surgery, radiation
   - Single blind: patient blinded only
   - Double blind: patient + assessor
   - PROBE design: open label, blinded endpoint assessment

5. PRIMARY & SECONDARY ENDPOINTS (SMART criteria)
   - Surrogate vs patient-relevant outcomes
   - PROs: EQ-5D, SF-36, disease-specific tools

6. GCP COMPLIANCE CHECKLIST:
   - Ethics committee approval (ICH E6 R2 / ISO 14155)
   - Informed consent process
   - Protocol v registration (ClinicalTrials.gov / EudraCT)
   - DSMB/IDMC review
   - SAE reporting (within 24h-15 days)

7. REGULATORY PATHWAY (MHRA/EMA/FDA IND-NDA-BLA) and trial master file
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class SurveyResultInterpWorkflow(ClinicalWorkflow):
    workflow_id = "survey_result_interp"
    name        = "Survey Methodology & Results Analysis"
    icon        = "list"
    description = ("Evaluates survey design, response rates, Likert scale validity, "
                   "and statistical analysis of mixed-method research data.")
    input_types = [InputType.TEXT, InputType.CSV, InputType.PDF]
    protocol    = "Dillman TDM + CHERRIES Checklist"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["survey data or methodology description required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a survey methodology expert.",
            f"""Analyse survey design and results:
{note}

Provide:
1. SURVEY DESIGN ASSESSMENT:
   - Type: self-administered, interviewer-administered, web (CAWI), postal (PAPI), telephone (CATI)
   - Sampling method: probability (simple/stratified/cluster) vs non-probability (convenience/purposive/snowball)
   - Target population and sampling frame (CHERRIES checklist for online surveys)

2. RESPONSE RATE ANALYSIS:
   - AAPOR Response Rate 1-6 definitions
   - Typical expectations: postal 30-40%, web 20-30%, physician surveys <20%
   - Non-response bias: compare early vs late responders, or survey non-respondents

3. QUESTIONNAIRE VALIDITY:
   - Face validity (expert panel review)
   - Content validity (domain coverage)
   - Construct validity (convergent/discriminant)
   - Criterion validity (concurrent/predictive)

4. RELIABILITY:
   - Internal consistency: Cronbach's alpha (>0.7 acceptable, >0.8 good)
   - Test-retest reliability: ICC (>0.75 good)
   - Inter-rater: Cohen's Kappa (>0.6 good)

5. LIKERT SCALE ANALYSIS:
   - 5-point: Strongly Disagree (1) to Strongly Agree (5)
   - Mean + SD acceptable for ≥5-point approximate interval treatment
   - Ordinal data: median + IQR, Mann-Whitney, Kruskal-Wallis
   - Factor analysis for multi-item scales

6. REPORTING BIASES:
   - Acquiescence bias (tendency to agree)
   - Social desirability bias
   - Central tendency bias (avoid central option/midpoint)
   - Recency/primacy effects in ordering

7. MIXED METHODS INTEGRATION (triangulation, convergent parallel design)
8. REPORTING framework: SRQR (qualitative), STROBE-SIHR
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class HtaFrameworkWorkflow(ClinicalWorkflow):
    workflow_id = "hta_framework"
    name        = "Health Technology Assessment (HTA/GRADE)"
    icon        = "dollar-sign"
    description = ("Generates a structured HTA framework including GRADE evidence quality, "
                   "cost-effectiveness analysis, and NICE decision framework.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "NICE DSU / GRADE Framework + EUnetHTA Core HTA"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["intervention and disease context required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a health economist and HTA analyst.",
            f"""Conduct health technology assessment:
{note}

Provide:
1. IDENTIFICATION AND SCOPE:
   - Technology: drug / device / diagnostic / procedure / programme
   - Indication and target population (subgroups)
   - Comparators (standard of care / best supportive care)
   - Relevant outcomes (clinical + economic + patient-reported)

2. CLINICAL EFFECTIVENESS (GRADE framework):
   - Evidence base identified (systematic review)
   - GRADE quality assessment:
     ⊕⊕⊕⊕ High: further research unlikely to change confidence
     ⊕⊕⊕○ Moderate: further research likely to have impact
     ⊕⊕○○ Low: further research very likely to change estimate
     ⊕○○○ Very Low: any estimate very uncertain
   - Evidence downgrade criteria: risk of bias, inconsistency, indirectness, imprecision, publication bias
   - Evidence upgrade criteria: large effect, dose-response, plausible confounding

3. COST-EFFECTIVENESS ANALYSIS:
   - Type: cost-minimisation, cost-effectiveness, cost-utility, cost-benefit
   - ICER = (Cost A - Cost B) / (Effectiveness A - Effectiveness B)
   - NICE threshold: £20,000-£30,000 per QALY (standard), up to £50,000 (end-of-life)
   - QALY calculation: utility weight × time in health state
   - Discount rate: 3.5% per year for costs and health outcomes (NICE UK)

4. BUDGET IMPACT ANALYSIS:
   - Eligible patient population size
   - Uptake curve (years 1-5)
   - Incremental budget impact per annum
   - Comparator drug cost (net price after rebates)

5. EQUITY CONSIDERATIONS:
   - QALY fairness weighting (EQ-5D vs condition-specific)
   - Population likely to benefit (access, deprivation)
   - Equality Impact Assessment

6. NICE DECISION FRAMEWORK:
   - Recommended (unconditioned)
   - Recommended within managed access
   - Recommend with further evidence (CDF/Cancer Drugs Fund mechanism)
   - Not recommended

7. SENSITIVITY ANALYSES (one-way, PSA, scenario)

8. VALUE OF INFORMATION analysis (EVPI, EVPPI) — priority areas for further research
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}


class ResearchEthicsCheckWorkflow(ClinicalWorkflow):
    workflow_id = "research_ethics_check"
    name        = "Research Ethics Screening & Application"
    icon        = "shield-check"
    description = ("Screens clinical research protocols for ethical compliance against "
                   "Helsinki principles, ICH-GCP, and generates ethics application checklist.")
    input_types = [InputType.TEXT, InputType.PDF]
    protocol    = "Declaration of Helsinki (2013) + ICH-GCP E6(R3)"
    specialty   = "research"

    def validate_input(self, data):
        return [] if _text(data) else ["research protocol or study description required"]

    def execute(self, data):
        note = _text(data)
        report = _llm(
            "You are a research ethics and regulatory affairs expert.",
            f"""Conduct research ethics screening:
{note}

Provide:
1. ETHICAL FRAMEWORK ASSESSMENT:
   - Belmont Report Principles: Respect for Persons, Beneficence, Justice
   - Helsinki Declaration 2013 key articles:
     Art.4: physician duty to protect health of participants
     Art.8: privacy and data protection
     Art.15: protocol review by ethics committee
     Art.26: vulnerable populations (children, prisoners, cognitively impaired)
     Art.27: informed consent elements

2. REQUIRES ETHICS REVIEW? DETERMINE:
   - Full ethics review: interventional research, biological sample collection, data linkage
   - Service evaluation: comparing existing services, not changing patient treatment
   - Audit: measuring against standards
   - Decision tool: HRA online decision tool checklist

3. INFORMED CONSENT REQUIREMENTS (ICH-GCP E6 Item 8.2):
   - Research nature and purpose clearly explained
   - Experimental aspects identified
   - Risks and discomforts
   - Expected benefits (or no benefit)
   - Alternative procedures/treatments
   - Confidentiality maintained
   - Compensation for injury
   - Voluntary participation + right to withdraw
   - Contact person
   - Duration of participation

4. VULNERABLE POPULATIONS SAFEGUARDS:
   - Children: assent (age-appropriate) + parent/guardian consent; Gillick competence >16y
   - Pregnant women: additional risk-benefit assessment
   - Cognitive impairment: capacity assessment; consultee/personal representative
   - Prisoners: voluntary participation safeguards (no coercion)

5. DATA PROTECTION (UK GDPR / EU GDPR):
   - Lawful basis: public task or legitimate interests
   - Pseudonymisation vs anonymisation
   - Data Processing Agreement if sharing with industry
   - Retention period and destruction

6. ETHICS APPLICATION CHECKLIST:
   □ Full protocol (with version date)
   □ Patient-facing documents (PIS, consent form, GP letter)
   □ Investigator CV and GCP training certificate
   □ Insurance/indemnity certificate
   □ Statistical analysis plan
   □ DPIA (Data Protection Impact Assessment)
   □ Site capacity assessment

7. HRA APPROVAL TIMELINE (UK): IRAS submission → HRA assessment → REC review → 60-day turnaround
""")
        return {"summary": report, "metrics": {}, "protocol_adherence": True, "raw_output": report}
