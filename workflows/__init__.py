"""
workflows/__init__.py — Workflow registry.

Import all workflow classes and expose a WORKFLOW_REGISTRY dict
keyed by workflow_id for the UI and API routes.
"""

from workflows.retina_counter import RetinaCounterWorkflow
from workflows.stroke_risk import StrokeRiskWorkflow
from workflows.medrec_guard import MedRecGuardWorkflow
from workflows.triage_flag import TriageFlagWorkflow
from workflows.growth_plotter import GrowthPlotterWorkflow
from workflows.consult_scribe import ConsultScribeWorkflow
from workflows.qsofa_calc import QSofaCalcWorkflow
from workflows.wells_pe import WellsPEWorkflow
from workflows.meld_calc import MeldCalcWorkflow
from workflows.gcs_calc import GCSCalcWorkflow
from workflows.lab_flagr import LabFlagrWorkflow
from workflows.rx_interact import RxInteractWorkflow
from workflows.vitals_trend import VitalsTrendWorkflow
# v0.8.0 — New DL image + sequential/parallel LLM chain workflows
from workflows.chest_xray_dx import ChestXrayDxWorkflow
from workflows.path_scanner import PathScannerWorkflow
from workflows.clinical_reasoning_chain import ClinicalReasoningChainWorkflow
from workflows.parallel_dx_synthesis import ParallelDxSynthesisWorkflow

# v1.1.0 — Cardiology suite
from workflows.cardiology_suite import (
    EcgInterpreterWorkflow, HeartFailureStagingWorkflow, ChadsvascCalcWorkflow,
    HasBledCalcWorkflow, StemiProtocolWorkflow, EchoReporterWorkflow,
    HypertensionMgrWorkflow, LipidCvRiskWorkflow, CardiacArrestDebriefWorkflow,
    PericarditisDxWorkflow,
)
# v1.1.0 — Neurology suite
from workflows.neurology_suite import (
    NihssCalcWorkflow, EpilepsyClassifierWorkflow, HeadacheDxWorkflow,
    MsMriReaderWorkflow, ParkinsonAssessWorkflow, DementiaScreenWorkflow,
    PeripheralNerveWorkflow, SpinalCordSyndromeWorkflow,
    IntracranialHypertensionWorkflow, NeuroStatusExamWorkflow,
)
# v1.1.0 — Radiology suite
from workflows.radiology_suite import (
    CtHeadReaderWorkflow, MriBrainReaderWorkflow, BoneFractureDxWorkflow,
    PeCtpaReaderWorkflow, LiverLesionCharWorkflow, MammoScreenerWorkflow,
    SpineMriReaderWorkflow, ThyroidUsTiradsWorkflow, InterventionalPlanWorkflow,
)
# v1.1.0 — Pathology suite
from workflows.pathology_suite import (
    CbcInterpreterWorkflow, CoagPanelWorkflow, MetabolicPanelWorkflow,
    UrinalysisInterpWorkflow, ThyroidPanelWorkflow, CardiacBiomarkersWorkflow,
    TumorMarkersWorkflow, MicrobiologyReportWorkflow,
)
# v1.1.0 — Nursing suite
from workflows.nursing_suite import (
    BradenScaleWorkflow, MorseFallWorkflow, PainAssessmentWorkflow,
    FluidBalanceWorkflow, WoundAssessmentWorkflow, CarePlanGenWorkflow,
    SepsisSixWorkflow, HandoverToolWorkflow, NutritionalAssessWorkflow,
)
# v1.1.0 — Emergency suite
from workflows.emergency_suite import (
    TraumaPrimarySurveyWorkflow, AnaphylaxisProtocolWorkflow,
    AkiStagingWorkflow, PoisoningTriageWorkflow,
)
# v1.1.0 — Pharmacy suite
from workflows.pharmacy_suite import (
    RenalDoseAdjustWorkflow, HepaticDoseAdjustWorkflow,
    AnticoagulationMgrWorkflow, ChemotherapyDoseWorkflow,
    PainLadderRxWorkflow, AbxStewardshipWorkflow,
    TpnCalculatorWorkflow, NtiMonitoringWorkflow,
)
# v1.1.0 — Pediatrics suite
from workflows.pediatrics_suite import (
    ApgarScorerWorkflow, PewsCalcWorkflow, BroslowDosingWorkflow,
    ImmunizationTrackerWorkflow, NeonatalJaundiceWorkflow,
    DevelopmentalMilestonesWorkflow, PediatricSepsisWorkflow,
    FeverTriageChildWorkflow, NutritionUnder5Workflow,
)
# v1.1.0 — Ophthalmology suite
from workflows.ophthalmology_suite import (
    VisualAcuityScreeningWorkflow, GlaucomaRiskAssessWorkflow,
    DiabeticRetinopathyGraderWorkflow, MacularDegenerationDxWorkflow,
    RedEyeTriageWorkflow, CataractAssessmentWorkflow,
    StrabismusEvalWorkflow, PediatricVisionScreenWorkflow,
    CornealUlcerMgmtWorkflow,
)
# v1.1.0 — Research suite
from workflows.research_suite import (
    RctAppraiserWorkflow, SystematicReviewToolWorkflow, MetaAnalysisInterpWorkflow,
    DiagnosticTestEvalWorkflow, ClinicalAuditToolWorkflow, CohortStudyAppraiserWorkflow,
    DrugTrialDesignWorkflow, SurveyResultInterpWorkflow, HtaFrameworkWorkflow,
    ResearchEthicsCheckWorkflow,
)

# ── Registry: workflow_id → class ─────────────────────────────────────────────
WORKFLOW_CLASSES: dict[str, type] = {
    # ── Original workflows ──────────────────────────────────────────────────
    "retina_counter":           RetinaCounterWorkflow,
    "stroke_risk":              StrokeRiskWorkflow,
    "medrec_guard":             MedRecGuardWorkflow,
    "triage_flag":              TriageFlagWorkflow,
    "growth_plotter":           GrowthPlotterWorkflow,
    "consult_scribe":           ConsultScribeWorkflow,
    "qsofa_calc":               QSofaCalcWorkflow,
    "wells_pe":                 WellsPEWorkflow,
    "meld_calc":                MeldCalcWorkflow,
    "gcs_calc":                 GCSCalcWorkflow,
    "lab_flagr":                LabFlagrWorkflow,
    "rx_interact":              RxInteractWorkflow,
    "vitals_trend":             VitalsTrendWorkflow,
    # v0.8.0 additions
    "chest_xray_dx":            ChestXrayDxWorkflow,
    "path_scanner":             PathScannerWorkflow,
    "clinical_reasoning_chain": ClinicalReasoningChainWorkflow,
    "parallel_dx_synthesis":    ParallelDxSynthesisWorkflow,
    # ── v1.1.0: Cardiology ──────────────────────────────────────────────────
    "ecg_interpreter":          EcgInterpreterWorkflow,
    "heart_failure_staging":    HeartFailureStagingWorkflow,
    "chadsvasc_calc":           ChadsvascCalcWorkflow,
    "has_bled_calc":            HasBledCalcWorkflow,
    "stemi_protocol":           StemiProtocolWorkflow,
    "echo_reporter":            EchoReporterWorkflow,
    "hypertension_mgr":         HypertensionMgrWorkflow,
    "lipid_cv_risk":            LipidCvRiskWorkflow,
    "cardiac_arrest_debrief":   CardiacArrestDebriefWorkflow,
    "pericarditis_dx":          PericarditisDxWorkflow,
    # ── v1.1.0: Neurology ───────────────────────────────────────────────────
    "nihss_calc":               NihssCalcWorkflow,
    "epilepsy_classifier":      EpilepsyClassifierWorkflow,
    "headache_dx":              HeadacheDxWorkflow,
    "ms_mri_reader":            MsMriReaderWorkflow,
    "parkinson_assess":         ParkinsonAssessWorkflow,
    "dementia_screen":          DementiaScreenWorkflow,
    "peripheral_nerve":         PeripheralNerveWorkflow,
    "spine_cord_syndrome":      SpinalCordSyndromeWorkflow,
    "intracranial_hypertension":IntracranialHypertensionWorkflow,
    "neuro_status_exam":        NeuroStatusExamWorkflow,
    # ── v1.1.0: Radiology ───────────────────────────────────────────────────
    "ct_head_reader":           CtHeadReaderWorkflow,
    "mri_brain_reader":         MriBrainReaderWorkflow,
    "bone_fracture_dx":         BoneFractureDxWorkflow,
    "pe_ctpa_reader":           PeCtpaReaderWorkflow,
    "liver_lesion_char":        LiverLesionCharWorkflow,
    "mammo_screener":           MammoScreenerWorkflow,
    "spine_mri_reader":         SpineMriReaderWorkflow,
    "thyroid_us_tirads":        ThyroidUsTiradsWorkflow,
    "interventional_plan":      InterventionalPlanWorkflow,
    # ── v1.1.0: Pathology ───────────────────────────────────────────────────
    "cbc_interpreter":          CbcInterpreterWorkflow,
    "coag_panel":               CoagPanelWorkflow,
    "metabolic_panel":          MetabolicPanelWorkflow,
    "urinalysis_interp":        UrinalysisInterpWorkflow,
    "thyroid_panel":            ThyroidPanelWorkflow,
    "cardiac_biomarkers":       CardiacBiomarkersWorkflow,
    "tumor_markers":            TumorMarkersWorkflow,
    "microbiology_report":      MicrobiologyReportWorkflow,
    # ── v1.1.0: Nursing ─────────────────────────────────────────────────────
    "braden_scale":             BradenScaleWorkflow,
    "morse_fall":               MorseFallWorkflow,
    "pain_assessment":          PainAssessmentWorkflow,
    "fluid_balance":            FluidBalanceWorkflow,
    "wound_assessment":         WoundAssessmentWorkflow,
    "care_plan_gen":            CarePlanGenWorkflow,
    "sepsis_six":               SepsisSixWorkflow,
    "handover_tool":            HandoverToolWorkflow,
    "nutritional_assess":       NutritionalAssessWorkflow,
    # ── v1.1.0: Emergency ───────────────────────────────────────────────────
    "trauma_primary_survey":    TraumaPrimarySurveyWorkflow,
    "anaphylaxis_protocol":     AnaphylaxisProtocolWorkflow,
    "aki_staging":              AkiStagingWorkflow,
    "poisoning_triage":         PoisoningTriageWorkflow,
    # ── v1.1.0: Pharmacy ────────────────────────────────────────────────────
    "renal_dose_adjust":        RenalDoseAdjustWorkflow,
    "hepatic_dose_adjust":      HepaticDoseAdjustWorkflow,
    "anticoagulation_mgr":      AnticoagulationMgrWorkflow,
    "chemotherapy_dose":        ChemotherapyDoseWorkflow,
    "pain_ladder_rx":           PainLadderRxWorkflow,
    "abx_stewardship":          AbxStewardshipWorkflow,
    "tpn_calculator":           TpnCalculatorWorkflow,
    "nti_monitoring":           NtiMonitoringWorkflow,
    # ── v1.1.0: Pediatrics ──────────────────────────────────────────────────
    "apgar_scorer":             ApgarScorerWorkflow,
    "pews_calc":                PewsCalcWorkflow,
    "broselow_dosing":          BroslowDosingWorkflow,
    "immunization_tracker":     ImmunizationTrackerWorkflow,
    "neonatal_jaundice":        NeonatalJaundiceWorkflow,
    "developmental_milestones": DevelopmentalMilestonesWorkflow,
    "pediatric_sepsis":         PediatricSepsisWorkflow,
    "fever_triage_child":       FeverTriageChildWorkflow,
    "nutrition_under5":         NutritionUnder5Workflow,
    # ── v1.1.0: Ophthalmology ───────────────────────────────────────────────
    "visual_acuity_screening":  VisualAcuityScreeningWorkflow,
    "glaucoma_risk_assess":     GlaucomaRiskAssessWorkflow,
    "diabetic_retinopathy_grader": DiabeticRetinopathyGraderWorkflow,
    "macular_degeneration_dx":  MacularDegenerationDxWorkflow,
    "red_eye_triage":           RedEyeTriageWorkflow,
    "cataract_assessment":      CataractAssessmentWorkflow,
    "strabismus_eval":          StrabismusEvalWorkflow,
    "pediatric_vision_screen":  PediatricVisionScreenWorkflow,
    "corneal_ulcer_mgmt":       CornealUlcerMgmtWorkflow,
    # ── v1.1.0: Research ────────────────────────────────────────────────────
    "rct_appraiser":            RctAppraiserWorkflow,
    "systematic_review_tool":   SystematicReviewToolWorkflow,
    "meta_analysis_interp":     MetaAnalysisInterpWorkflow,
    "diagnostic_test_eval":     DiagnosticTestEvalWorkflow,
    "clinical_audit_tool":      ClinicalAuditToolWorkflow,
    "cohort_study_appraiser":   CohortStudyAppraiserWorkflow,
    "drug_trial_design":        DrugTrialDesignWorkflow,
    "survey_result_interp":     SurveyResultInterpWorkflow,
    "hta_framework":            HtaFrameworkWorkflow,
    "research_ethics_check":    ResearchEthicsCheckWorkflow,
}


def get_all_cards() -> list[dict]:
    """Return card_info() for every registered workflow (for the grid UI)."""
    return [cls().card_info() for cls in WORKFLOW_CLASSES.values()]


def run_workflow(workflow_id: str, data: dict) -> dict:
    """Instantiate and run a workflow by its id. Returns result dict."""
    cls = WORKFLOW_CLASSES.get(workflow_id)
    if cls is None:
        return {
            "workflow_id": workflow_id,
            "status": "error",
            "data": {"summary": f"Unknown workflow: {workflow_id}",
                     "metrics": {}, "protocol_adherence": False, "raw_output": ""},
            "artifacts": [],
        }
    wf = cls()
    result = wf.run(data)
    return result.to_dict()
