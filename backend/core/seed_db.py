"""Seed script to populate the database with demo data.

v0.8.0: 12 workflows total — 8 original + 4 new v0.8.0 additions:
  - Workflow 9:  Chest X-Ray Multi-Label DX (DenseNet-121, 15 classes, GradCAM)
  - Workflow 10: WSI Pathology Slide Analyser (ResNet-50, CLAM attention maps)
  - Workflow 11: 4-Step Clinical Reasoning Chain (sequential LLM, LiteLLM-powered)
  - Workflow 12: Sepsis Early Warning 3-Branch Parallel (qSOFA + sklearn + LLM → synthesis)

All LLM nodes now use LiteLLM (provider-agnostic).
"""
import asyncio
import random as _rnd
from app.database import async_session, init_db
from app.models import (
    User, Institution, Department, Workflow, WorkflowNode, WorkflowEdge,
    MarketplaceListing, Review, WorkflowStatus, WorkflowVisibility,
    UserRole, PricingModel,
)
from app.auth import hash_password


DEMO_WORKFLOWS = [
    # ── 1. Chest X-Ray AI Pre-Screening ──────────────────────────────────────
    {
        "name": "Chest X-Ray AI Pre-Screening",
        "slug": "chest-xray-ai-pre-screening",
        "description": (
            "Automated pre-screening of chest X-rays for pneumonia, nodules, and cardiomegaly. "
            "Uses CheXNet classification, GradCAM explainability, and Claude for report generation."
        ),
        "category": "radiology",
        "tags": ["radiology", "chest-xray", "screening", "pneumonia", "AI"],
        "labels": ["Peer-Reviewed", "Published"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "dicom_in", "type": "dicom_op", "label": "DICOM Input",
                 "config": {"operation": "read", "source": "pacs", "modality": "CR"}},
                {"id": "preprocess", "type": "python", "label": "Preprocess Image",
                 "config": {"script": "normalize_cxr.py", "description": "DICOM → normalised tensor"}},
                {"id": "inference", "type": "pytorch_model", "label": "CheXNet Inference",
                 "config": {
                     "model": "chexnet-v2",
                     "task": "classification",
                     "class_names": ["Normal", "Pneumonia", "Nodule", "Cardiomegaly", "Pleural Effusion"],
                     "generate_heatmap": True,
                 }},
                {"id": "xai", "type": "captum", "label": "GradCAM Explanation",
                 "config": {"method": "GradCAM"}},
                {"id": "report", "type": "llm", "label": "Generate Radiology Report",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are an expert radiologist AI assistant generating concise, "
                         "structured radiology report drafts."
                     ),
                     "prompt": (
                         "Based on these chest X-ray AI analysis results, generate a brief "
                         "structured radiology report in clinical format:"
                     ),
                     "template": "radiology_report",
                 }},
                {"id": "priority", "type": "rule_engine", "label": "Priority Flag",
                 "config": {
                     "rules": [
                         {"condition": "confidence > 0.85", "action": "flag_urgent"},
                         {"condition": "confidence > 0.6",  "action": "flag_review"},
                     ]
                 }},
            ],
            "edges": [
                {"source": "dicom_in",  "target": "preprocess"},
                {"source": "preprocess", "target": "inference"},
                {"source": "preprocess", "target": "xai"},
                {"source": "inference",  "target": "report"},
                {"source": "inference",  "target": "priority"},
                {"source": "xai",        "target": "report"},
            ],
        },
        "nodes": [
            {"node_id": "dicom_in",  "type": "dicom_op",       "label": "DICOM Input",           "position_x": 50,  "position_y": 200, "config": {"operation": "read"}},
            {"node_id": "preprocess","type": "python",          "label": "Preprocess Image",       "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "inference", "type": "pytorch_model",   "label": "CheXNet Inference",      "position_x": 490, "position_y": 130, "config": {}},
            {"node_id": "xai",       "type": "captum",          "label": "GradCAM Explanation",    "position_x": 490, "position_y": 290, "config": {}},
            {"node_id": "report",    "type": "llm",             "label": "Generate Report",        "position_x": 710, "position_y": 200, "config": {}},
            {"node_id": "priority",  "type": "rule_engine",     "label": "Priority Flag",          "position_x": 930, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "dicom_in",  "target": "preprocess"},
            {"source": "preprocess","target": "inference"},
            {"source": "preprocess","target": "xai"},
            {"source": "inference", "target": "report"},
            {"source": "inference", "target": "priority"},
            {"source": "xai",       "target": "report"},
        ],
    },

    # ── 2. Diabetic Retinopathy Grader ───────────────────────────────────────
    {
        "name": "Diabetic Retinopathy Grader",
        "slug": "diabetic-retinopathy-grader",
        "description": (
            "Grades diabetic retinopathy severity from retinal fundus images using AI "
            "classification, GradCAM explainability, and automated clinical note generation."
        ),
        "category": "ophthalmology",
        "tags": ["ophthalmology", "diabetic-retinopathy", "fundus", "screening"],
        "labels": ["Published", "Approved by: Ophthalmology Dept"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "img_in",    "type": "dicom_op",      "label": "Fundus Image Input",
                 "config": {"operation": "read", "formats": ["dicom", "jpeg", "png"]}},
                {"id": "preprocess","type": "python",         "label": "Image Preprocessing",
                 "config": {"script": "preprocess_fundus.py"}},
                {"id": "dr_model",  "type": "pytorch_model",  "label": "DR Grading Model (RETFound)",
                 "config": {
                     "model": "retfound-dr-grading",
                     "task": "classification",
                     "class_names": ["No DR", "Mild NPDR", "Moderate NPDR", "Severe NPDR", "PDR"],
                 }},
                {"id": "xai",       "type": "captum",         "label": "GradCAM Heatmap",
                 "config": {"method": "GradCAM"}},
                {"id": "note",      "type": "llm",            "label": "Clinical Note (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are an ophthalmology AI assistant specialised in diabetic "
                         "retinopathy assessment and clinical documentation."
                     ),
                     "prompt": (
                         "Given these retinal analysis results, generate a short clinical note "
                         "for the referring physician, including grading, key findings, and "
                         "follow-up recommendations:"
                     ),
                     "template": "ophthalmology_note",
                 }},
            ],
            "edges": [
                {"source": "img_in",    "target": "preprocess"},
                {"source": "preprocess","target": "dr_model"},
                {"source": "preprocess","target": "xai"},
                {"source": "dr_model",  "target": "note"},
                {"source": "xai",       "target": "note"},
            ],
        },
        "nodes": [
            {"node_id": "img_in",    "type": "dicom_op",    "label": "Fundus Image Input",    "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "preprocess","type": "python",      "label": "Image Preprocessing",   "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "dr_model",  "type": "pytorch_model","label": "DR Grading Model",     "position_x": 490, "position_y": 130, "config": {}},
            {"node_id": "xai",       "type": "captum",      "label": "GradCAM Heatmap",       "position_x": 490, "position_y": 290, "config": {}},
            {"node_id": "note",      "type": "llm",         "label": "Clinical Note",         "position_x": 710, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "img_in",    "target": "preprocess"},
            {"source": "preprocess","target": "dr_model"},
            {"source": "preprocess","target": "xai"},
            {"source": "dr_model",  "target": "note"},
            {"source": "xai",       "target": "note"},
        ],
    },

    # ── 3. Clinical Document Summarizer ──────────────────────────────────────
    {
        "name": "Clinical Document Summarizer",
        "slug": "clinical-document-summarizer",
        "description": (
            "Summarises long clinical notes, discharge summaries, or referral letters into "
            "concise briefs using Claude. Supports FHIR DocumentReference input."
        ),
        "category": "cross_specialty",
        "tags": ["NLP", "summarization", "clinical-notes", "LLM"],
        "labels": ["Published", "Open Source"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "fhir_in",   "type": "hl7_fhir",   "label": "FHIR Document Input",
                 "config": {"resource": "DocumentReference", "operation": "read"}},
                {"id": "extract",   "type": "python",      "label": "Text Extraction",
                 "config": {"script": "extract_clinical_text.py"}},
                {"id": "summarize", "type": "llm",         "label": "LLM Summarisation (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a clinical documentation AI. Summarise the provided clinical "
                         "text into a clear, structured brief suitable for rapid clinician review."
                     ),
                     "prompt": (
                         "Summarise the following clinical document in 3–5 bullet points, "
                         "highlighting chief complaint, key findings, medications, and "
                         "follow-up actions:"
                     ),
                     "template": "summarization",
                 }},
                {"id": "notify",    "type": "notification","label": "Send Summary",
                 "config": {"channels": ["in_app", "email"]}},
            ],
            "edges": [
                {"source": "fhir_in",  "target": "extract"},
                {"source": "extract",  "target": "summarize"},
                {"source": "summarize","target": "notify"},
            ],
        },
        "nodes": [
            {"node_id": "fhir_in",  "type": "hl7_fhir",   "label": "FHIR Document Input",  "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "extract",  "type": "python",      "label": "Text Extraction",       "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "summarize","type": "llm",         "label": "LLM Summarisation",     "position_x": 490, "position_y": 200, "config": {}},
            {"node_id": "notify",   "type": "notification","label": "Send Summary",           "position_x": 710, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "fhir_in",  "target": "extract"},
            {"source": "extract",  "target": "summarize"},
            {"source": "summarize","target": "notify"},
        ],
    },

    # ── 4. Triage Severity Scorer ─────────────────────────────────────────────
    {
        "name": "Triage Severity Scorer",
        "slug": "triage-severity-scorer",
        "description": (
            "Calculates Emergency Severity Index (ESI) level from patient vital signs and "
            "chief complaint using a scikit-learn classifier with rule-based escalation."
        ),
        "category": "nursing",
        "tags": ["nursing", "triage", "emergency", "ESI", "scoring"],
        "labels": ["Published"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "vitals_in", "type": "hl7_fhir",      "label": "Patient Vitals (FHIR)",
                 "config": {"resources": ["Observation", "Condition"]}},
                {"id": "extract",   "type": "python",          "label": "Feature Extraction",
                 "config": {"script": "extract_triage_features.py"}},
                {"id": "esi_model", "type": "sklearn_model",   "label": "ESI Classifier",
                 "config": {
                     "model_type": "gradient_boosting",
                     "task": "classification",
                     "class_names": [
                         "ESI-1 Immediate", "ESI-2 Emergent", "ESI-3 Urgent",
                         "ESI-4 Less Urgent", "ESI-5 Non-urgent",
                     ],
                     "features": ["heart_rate", "spo2", "resp_rate", "temp", "bp_systolic", "gcs"],
                 }},
                {"id": "rules",     "type": "rule_engine",     "label": "Escalation Rules",
                 "config": {
                     "rules": [
                         {"condition": "confidence > 0.8", "action": "flag_immediate"},
                         {"condition": "confidence > 0.5", "action": "flag_urgent"},
                     ]
                 }},
            ],
            "edges": [
                {"source": "vitals_in","target": "extract"},
                {"source": "extract",  "target": "esi_model"},
                {"source": "esi_model","target": "rules"},
            ],
        },
        "nodes": [
            {"node_id": "vitals_in","type": "hl7_fhir",    "label": "Patient Vitals",      "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "extract",  "type": "python",      "label": "Feature Extraction",  "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "esi_model","type": "sklearn_model","label": "ESI Classifier",     "position_x": 490, "position_y": 200, "config": {}},
            {"node_id": "rules",    "type": "rule_engine", "label": "Escalation Rules",    "position_x": 710, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "vitals_in","target": "extract"},
            {"source": "extract",  "target": "esi_model"},
            {"source": "esi_model","target": "rules"},
        ],
    },

    # ── 5. ECG Anomaly Detector ───────────────────────────────────────────────
    {
        "name": "ECG Anomaly Detector",
        "slug": "ecg-anomaly-detector",
        "description": (
            "Classifies 12-lead ECGs for arrhythmias and conduction abnormalities using a "
            "Transformer-based model with IntegratedGradients attribution and Claude report."
        ),
        "category": "cardiology",
        "tags": ["cardiology", "ECG", "arrhythmia", "anomaly-detection"],
        "labels": ["Published", "Peer-Reviewed"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "ecg_in",    "type": "dicom_op",     "label": "ECG Data Input",
                 "config": {"operation": "read", "modality": "ECG", "leads": 12}},
                {"id": "signal",    "type": "python",        "label": "Signal Processing",
                 "config": {"script": "process_ecg.py", "filters": ["bandpass", "notch"]}},
                {"id": "ecg_model", "type": "pytorch_model", "label": "ECG Transformer",
                 "config": {
                     "model": "ecg-transformer-v1",
                     "task": "classification",
                     "class_names": [
                         "Normal Sinus Rhythm", "Atrial Fibrillation", "ST Depression",
                         "ST Elevation (STEMI)", "LBBB", "RBBB",
                     ],
                 }},
                {"id": "xai",       "type": "captum",        "label": "IntegratedGradients Attribution",
                 "config": {"method": "IntegratedGradients"}},
                {"id": "ecg_report","type": "llm",           "label": "ECG Report (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a cardiologist AI assistant interpreting ECG results "
                         "generated by an automated analysis pipeline."
                     ),
                     "prompt": (
                         "Generate a concise ECG interpretation report based on these AI findings. "
                         "Include rhythm analysis, key abnormalities, and clinical recommendations:"
                     ),
                     "template": "ecg_report",
                 }},
            ],
            "edges": [
                {"source": "ecg_in",   "target": "signal"},
                {"source": "signal",   "target": "ecg_model"},
                {"source": "signal",   "target": "xai"},
                {"source": "ecg_model","target": "ecg_report"},
                {"source": "xai",      "target": "ecg_report"},
            ],
        },
        "nodes": [
            {"node_id": "ecg_in",    "type": "dicom_op",    "label": "ECG Data Input",          "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "signal",    "type": "python",      "label": "Signal Processing",        "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "ecg_model", "type": "pytorch_model","label": "ECG Transformer",         "position_x": 490, "position_y": 130, "config": {}},
            {"node_id": "xai",       "type": "captum",      "label": "IntegratedGradients",      "position_x": 490, "position_y": 290, "config": {}},
            {"node_id": "ecg_report","type": "llm",         "label": "ECG Report",               "position_x": 710, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "ecg_in",   "target": "signal"},
            {"source": "signal",   "target": "ecg_model"},
            {"source": "signal",   "target": "xai"},
            {"source": "ecg_model","target": "ecg_report"},
            {"source": "xai",      "target": "ecg_report"},
        ],
    },

    # ── 6. Skin Lesion Classifier ─────────────────────────────────────────────
    {
        "name": "Skin Lesion Classifier",
        "slug": "skin-lesion-classifier",
        "description": (
            "Classifies dermoscopic images for melanoma, BCC, SCC, and benign lesions using "
            "EfficientNet with GradCAM visualisation and automated dermatology note."
        ),
        "category": "dermatology",
        "tags": ["dermatology", "skin-lesion", "melanoma", "classification"],
        "labels": ["Published"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "img_in",   "type": "dicom_op",    "label": "Dermoscopy Image Input",
                 "config": {"operation": "read", "formats": ["dicom", "jpeg", "png"]}},
                {"id": "preprocess","type": "python",      "label": "Image Preprocessing",
                 "config": {"script": "preprocess_derm.py", "resize": [224, 224]}},
                {"id": "lesion",   "type": "pytorch_model","label": "EfficientNet Lesion Classifier",
                 "config": {
                     "model": "efficientnet-isic-2024",
                     "task": "classification",
                     "class_names": [
                         "Melanoma", "Basal Cell Carcinoma", "Squamous Cell Carcinoma",
                         "Benign Keratosis", "Melanocytic Nevus", "Vascular Lesion",
                     ],
                 }},
                {"id": "xai",      "type": "captum",      "label": "GradCAM Visualisation",
                 "config": {"method": "GradCAM"}},
                {"id": "derm_note","type": "llm",         "label": "Dermatology Note (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a dermatology AI assistant providing clinical recommendations "
                         "based on automated skin lesion analysis."
                     ),
                     "prompt": (
                         "Based on these skin lesion classification results, generate a brief "
                         "clinical note including lesion characterisation, ABCDE criteria "
                         "considerations, and recommended next steps:"
                     ),
                     "template": "dermatology_report",
                 }},
            ],
            "edges": [
                {"source": "img_in",   "target": "preprocess"},
                {"source": "preprocess","target": "lesion"},
                {"source": "preprocess","target": "xai"},
                {"source": "lesion",   "target": "derm_note"},
                {"source": "xai",      "target": "derm_note"},
            ],
        },
        "nodes": [
            {"node_id": "img_in",   "type": "dicom_op",    "label": "Dermoscopy Image",          "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "preprocess","type": "python",     "label": "Image Preprocessing",        "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "lesion",   "type": "pytorch_model","label": "Lesion Classifier",         "position_x": 490, "position_y": 130, "config": {}},
            {"node_id": "xai",      "type": "captum",      "label": "GradCAM",                    "position_x": 490, "position_y": 290, "config": {}},
            {"node_id": "derm_note","type": "llm",         "label": "Dermatology Note",           "position_x": 710, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "img_in",   "target": "preprocess"},
            {"source": "preprocess","target": "lesion"},
            {"source": "preprocess","target": "xai"},
            {"source": "lesion",   "target": "derm_note"},
            {"source": "xai",      "target": "derm_note"},
        ],
    },

    # ── 7. Sequential LLM Clinical Reasoning Chain (NEW) ─────────────────────
    {
        "name": "Sequential LLM Clinical Reasoning Chain",
        "slug": "sequential-llm-clinical-reasoning-chain",
        "description": (
            "A three-stage sequential reasoning chain powered by Claude: "
            "(1) symptom extraction → (2) differential diagnosis → (3) management plan. "
            "Demonstrates multi-turn LLM chaining where each node builds on the previous output."
        ),
        "category": "cross_specialty",
        "tags": ["LLM", "reasoning", "differential-diagnosis", "Claude", "chain"],
        "labels": ["Published", "Open Source"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "patient_in",   "type": "hl7_fhir", "label": "Patient Data (FHIR)",
                 "config": {"resources": ["Patient", "Condition", "Observation"]}},
                {"id": "llm_symptoms", "type": "llm",      "label": "Step 1 — Symptom Extraction (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a clinical AI assistant performing structured symptom extraction "
                         "from patient data. Output a clear, itemised list of symptoms and relevant history."
                     ),
                     "prompt": (
                         "Extract and categorise all key symptoms, their onset, severity, and "
                         "relevant past medical history from the following patient data:"
                     ),
                     "template": "symptom_extraction",
                 }},
                {"id": "llm_differential", "type": "llm", "label": "Step 2 — Differential Diagnosis (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a senior physician AI assistant generating a ranked differential "
                         "diagnosis list. Be evidence-based and concise."
                     ),
                     "prompt": (
                         "Based on the extracted symptoms and history from the previous step, "
                         "generate a ranked differential diagnosis list (top 4–5) with brief "
                         "supporting evidence for each:"
                     ),
                     "template": "differential_diagnosis",
                 }},
                {"id": "llm_management", "type": "llm",  "label": "Step 3 — Management Plan (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a clinical AI assistant generating evidence-based management "
                         "recommendations. Be practical and prioritise immediate actions."
                     ),
                     "prompt": (
                         "Based on the differential diagnosis from the previous step, generate "
                         "a structured management plan including immediate actions, investigations, "
                         "and escalation criteria:"
                     ),
                     "template": "management_plan",
                 }},
            ],
            "edges": [
                {"source": "patient_in",      "target": "llm_symptoms"},
                {"source": "llm_symptoms",    "target": "llm_differential"},
                {"source": "llm_differential","target": "llm_management"},
            ],
        },
        "nodes": [
            {"node_id": "patient_in",      "type": "hl7_fhir","label": "Patient Data",           "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "llm_symptoms",    "type": "llm",     "label": "Symptom Extraction",     "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "llm_differential","type": "llm",     "label": "Differential Diagnosis", "position_x": 490, "position_y": 200, "config": {}},
            {"node_id": "llm_management",  "type": "llm",     "label": "Management Plan",        "position_x": 710, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "patient_in",      "target": "llm_symptoms"},
            {"source": "llm_symptoms",    "target": "llm_differential"},
            {"source": "llm_differential","target": "llm_management"},
        ],
    },

    # ── 8. Parallel Multi-Modal Diagnostic Synthesis (NEW) ───────────────────
    {
        "name": "Parallel Multi-Modal Diagnostic Synthesis",
        "slug": "parallel-multi-modal-diagnostic-synthesis",
        "description": (
            "Demonstrates parallel execution: ECG classification (PyTorch) and vital signs "
            "risk scoring (scikit-learn) run simultaneously, then Claude synthesises both "
            "results into a unified clinical assessment."
        ),
        "category": "cardiology",
        "tags": ["cardiology", "parallel", "multi-modal", "ECG", "vitals", "Claude"],
        "labels": ["Published", "Peer-Reviewed"],
        "definition": {
            "version": "1.0",
            "nodes": [
                # Parallel branch A: ECG
                {"id": "ecg_in",      "type": "dicom_op",    "label": "ECG Data Input",
                 "config": {"operation": "read", "modality": "ECG"}},
                {"id": "ecg_model",   "type": "pytorch_model","label": "ECG Classifier (parallel)",
                 "config": {
                     "model": "ecg-transformer-v1",
                     "task": "classification",
                     "class_names": [
                         "Normal Sinus Rhythm", "Atrial Fibrillation", "ST Depression",
                         "ST Elevation (STEMI)", "LBBB", "RBBB",
                     ],
                 }},
                # Parallel branch B: Vitals
                {"id": "vitals_in",   "type": "hl7_fhir",    "label": "Vital Signs (FHIR)",
                 "config": {"resources": ["Observation"], "codes": ["heart-rate", "bp", "spo2"]}},
                {"id": "vitals_risk", "type": "sklearn_model","label": "Vitals Risk Scorer (parallel)",
                 "config": {
                     "model_type": "gradient_boosting",
                     "task": "classification",
                     "class_names": ["Low Risk", "Moderate Risk", "High Risk", "Critical"],
                     "features": ["heart_rate", "spo2", "bp_systolic", "resp_rate", "temp"],
                 }},
                # Synthesis
                {"id": "synthesis",   "type": "llm",          "label": "Multi-Modal Synthesis (Claude)",
                 "config": {
                     "model": "claude-3-5-haiku-20241022",
                     "system_prompt": (
                         "You are a senior cardiology AI assistant synthesising multi-modal "
                         "diagnostic data from parallel analysis streams."
                     ),
                     "prompt": (
                         "Synthesise the concurrent ECG classification and vital signs risk "
                         "assessment into a unified clinical picture. Highlight concordant "
                         "findings, flag discordances, and recommend immediate clinical actions:"
                     ),
                     "template": "parallel_synthesis",
                 }},
            ],
            "edges": [
                {"source": "ecg_in",     "target": "ecg_model"},
                {"source": "vitals_in",  "target": "vitals_risk"},
                # Both parallel branches feed synthesis
                {"source": "ecg_model",  "target": "synthesis"},
                {"source": "vitals_risk","target": "synthesis"},
            ],
        },
        "nodes": [
            {"node_id": "ecg_in",     "type": "dicom_op",    "label": "ECG Data Input",       "position_x": 50,  "position_y": 100, "config": {}},
            {"node_id": "ecg_model",  "type": "pytorch_model","label": "ECG Classifier",      "position_x": 270, "position_y": 100, "config": {}},
            {"node_id": "vitals_in",  "type": "hl7_fhir",    "label": "Vital Signs",          "position_x": 50,  "position_y": 320, "config": {}},
            {"node_id": "vitals_risk","type": "sklearn_model","label": "Vitals Risk Scorer",  "position_x": 270, "position_y": 320, "config": {}},
            {"node_id": "synthesis",  "type": "llm",         "label": "Claude Synthesis",     "position_x": 490, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "ecg_in",    "target": "ecg_model"},
            {"source": "vitals_in", "target": "vitals_risk"},
            {"source": "ecg_model", "target": "synthesis"},
            {"source": "vitals_risk","target": "synthesis"},
        ],
    },

    # ── 9. Chest X-Ray Multi-Label DX — DenseNet-121 (NEW v0.8.0) ────────────
    {
        "name": "Chest X-Ray Multi-Label DX",
        "slug": "chest-xray-multi-label-dx",
        "description": (
            "DenseNet-121 15-class multi-label chest X-ray diagnosis with GradCAM spatial "
            "attribution and LLM-generated structured radiology report (ACR guidelines). "
            "Demonstrates deep learning image analysis with randomly-initialised weights."
        ),
        "category": "radiology",
        "tags": ["radiology", "chest-xray", "densenet", "multi-label", "deep-learning", "GradCAM"],
        "labels": ["Published", "Open Source"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "dicom_in",   "type": "dicom_op",    "label": "DICOM CXR Input",
                 "config": {"operation": "read", "modality": "CR", "format": "DICOM"}},
                {"id": "preprocess", "type": "python",       "label": "Normalise & Resize (224×224)",
                 "config": {"script": "preprocess_cxr.py", "resize": [224, 224], "normalize": True}},
                {"id": "densenet",   "type": "pytorch_model","label": "DenseNet-121 Multi-Label",
                 "config": {
                     "model": "densenet121-chexnet",
                     "task": "multi-label-classification",
                     "class_names": [
                         "No Finding", "Atelectasis", "Cardiomegaly", "Effusion", "Infiltrate",
                         "Mass", "Nodule", "Pneumonia", "Pneumothorax", "Consolidation",
                         "Oedema", "Emphysema", "Fibrosis", "Pleural Thickening", "Hernia",
                     ],
                     "generate_heatmap": True,
                     "threshold": 0.12,
                 }},
                {"id": "gradcam",    "type": "captum",       "label": "GradCAM Spatial Attribution",
                 "config": {"method": "GradCAM"}},
                {"id": "priority",   "type": "rule_engine",  "label": "Urgency Flag",
                 "config": {
                     "rules": [
                         {"condition": "confidence > 0.85", "action": "flag_urgent"},
                         {"condition": "confidence > 0.5",  "action": "flag_review"},
                     ]
                 }},
                {"id": "report_llm", "type": "llm",          "label": "Structured Radiology Report (LLM)",
                 "config": {
                     "system_prompt": (
                         "You are a board-certified radiologist AI assistant. Generate structured, "
                         "ACR-compliant radiology reports based on DenseNet-121 chest X-ray analysis."
                     ),
                     "prompt": (
                         "Based on these DenseNet-121 multi-label chest X-ray predictions and "
                         "GradCAM attribution data, generate a structured radiology report "
                         "covering findings, impression, and recommendations:"
                     ),
                     "template": "radiology_report",
                 }},
            ],
            "edges": [
                {"source": "dicom_in",  "target": "preprocess"},
                {"source": "preprocess","target": "densenet"},
                {"source": "preprocess","target": "gradcam"},
                {"source": "densenet",  "target": "priority"},
                {"source": "densenet",  "target": "report_llm"},
                {"source": "gradcam",   "target": "report_llm"},
                {"source": "priority",  "target": "report_llm"},
            ],
        },
        "nodes": [
            {"node_id": "dicom_in",  "type": "dicom_op",    "label": "DICOM CXR Input",         "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "preprocess","type": "python",      "label": "Normalise & Resize",       "position_x": 250, "position_y": 200, "config": {}},
            {"node_id": "densenet",  "type": "pytorch_model","label": "DenseNet-121",            "position_x": 450, "position_y": 100, "config": {}},
            {"node_id": "gradcam",   "type": "captum",      "label": "GradCAM",                  "position_x": 450, "position_y": 300, "config": {}},
            {"node_id": "priority",  "type": "rule_engine", "label": "Urgency Flag",             "position_x": 650, "position_y": 100, "config": {}},
            {"node_id": "report_llm","type": "llm",         "label": "Radiology Report",         "position_x": 650, "position_y": 300, "config": {}},
        ],
        "edges": [
            {"source": "dicom_in",  "target": "preprocess"},
            {"source": "preprocess","target": "densenet"},
            {"source": "preprocess","target": "gradcam"},
            {"source": "densenet",  "target": "priority"},
            {"source": "densenet",  "target": "report_llm"},
            {"source": "gradcam",   "target": "report_llm"},
            {"source": "priority",  "target": "report_llm"},
        ],
    },

    # ── 10. WSI Pathology Slide Analyser — ResNet-50 (NEW v0.8.0) ─────────────
    {
        "name": "WSI Pathology Slide Analyser",
        "slug": "wsi-pathology-slide-analyser",
        "description": (
            "Whole slide image (WSI) tumour classifier using ResNet-50 patch-level analysis "
            "(256×256 tiles), CLAM-style attention maps, and CAP-compliant pathology report "
            "generated via LLM. Supports adenocarcinoma, SCC, DCIS, ILC, and more."
        ),
        "category": "pathology",
        "tags": ["pathology", "WSI", "resnet", "tumour", "CLAM", "deep-learning", "CAP"],
        "labels": ["Published", "Peer-Reviewed"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "wsi_in",     "type": "dicom_op",    "label": "WSI Input (DICOM/SVS)",
                 "config": {"operation": "read", "modality": "SM", "format": "SVS"}},
                {"id": "tiling",     "type": "python",       "label": "Patch Tiling (256×256)",
                 "config": {"script": "tile_wsi.py", "patch_size": 256, "overlap": 32, "magnification": "20x"}},
                {"id": "resnet",     "type": "pytorch_model","label": "ResNet-50 Patch Classifier",
                 "config": {
                     "model": "resnet50-pathology",
                     "task": "classification",
                     "class_names": ["Tumour", "Stroma", "Necrosis", "Inflammatory", "Normal"],
                     "patch_mode": True,
                 }},
                {"id": "aggregation","type": "python",       "label": "Slide Aggregation (MIL)",
                 "config": {"script": "mil_aggregation.py", "pooling": "attention"}},
                {"id": "clam_attn",  "type": "captum",       "label": "CLAM Attention Map",
                 "config": {"method": "GradCAM"}},
                {"id": "grade_rules","type": "rule_engine",  "label": "WHO Grade Rules",
                 "config": {
                     "rules": [
                         {"condition": "confidence > 0.8", "action": "high_confidence_diagnosis"},
                         {"condition": "confidence > 0.5", "action": "review_required"},
                     ]
                 }},
                {"id": "path_report","type": "llm",          "label": "CAP Pathology Report (LLM)",
                 "config": {
                     "system_prompt": (
                         "You are a consultant pathologist AI assistant. Generate CAP-compliant "
                         "pathology reports based on AI-assisted whole slide image analysis. "
                         "Use precise histopathological terminology."
                     ),
                     "prompt": (
                         "Based on these ResNet-50 WSI patch classification results and CLAM "
                         "attention map data, generate a structured CAP-compliant pathology report "
                         "including diagnosis, microscopic description, and staging elements:"
                     ),
                     "template": "pathology_report",
                 }},
            ],
            "edges": [
                {"source": "wsi_in",     "target": "tiling"},
                {"source": "tiling",     "target": "resnet"},
                {"source": "resnet",     "target": "aggregation"},
                {"source": "resnet",     "target": "clam_attn"},
                {"source": "aggregation","target": "grade_rules"},
                {"source": "aggregation","target": "path_report"},
                {"source": "clam_attn", "target": "path_report"},
                {"source": "grade_rules","target": "path_report"},
            ],
        },
        "nodes": [
            {"node_id": "wsi_in",     "type": "dicom_op",    "label": "WSI Input",              "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "tiling",     "type": "python",      "label": "Patch Tiling",            "position_x": 230, "position_y": 200, "config": {}},
            {"node_id": "resnet",     "type": "pytorch_model","label": "ResNet-50 Patches",      "position_x": 410, "position_y": 130, "config": {}},
            {"node_id": "aggregation","type": "python",      "label": "MIL Aggregation",         "position_x": 590, "position_y": 130, "config": {}},
            {"node_id": "clam_attn",  "type": "captum",      "label": "CLAM Attention",          "position_x": 410, "position_y": 310, "config": {}},
            {"node_id": "grade_rules","type": "rule_engine", "label": "WHO Grade Rules",         "position_x": 590, "position_y": 310, "config": {}},
            {"node_id": "path_report","type": "llm",         "label": "CAP Report",              "position_x": 770, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "wsi_in",     "target": "tiling"},
            {"source": "tiling",     "target": "resnet"},
            {"source": "resnet",     "target": "aggregation"},
            {"source": "resnet",     "target": "clam_attn"},
            {"source": "aggregation","target": "grade_rules"},
            {"source": "aggregation","target": "path_report"},
            {"source": "clam_attn", "target": "path_report"},
            {"source": "grade_rules","target": "path_report"},
        ],
    },

    # ── 11. 4-Step Clinical Reasoning Chain (NEW v0.8.0) ─────────────────────
    {
        "name": "4-Step Clinical Reasoning Chain",
        "slug": "4-step-clinical-reasoning-chain",
        "description": (
            "Sequential LLM reasoning chain: (1) Symptom Extraction → (2) Ranked Differential "
            "Diagnosis → (3) Targeted Investigations → (4) Full Management Plan. "
            "Each step enriches the context for the next. Fully LiteLLM-powered (provider-agnostic)."
        ),
        "category": "cross_specialty",
        "tags": ["LLM", "clinical-reasoning", "sequential-chain", "differential", "litellm"],
        "labels": ["Published", "Open Source"],
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "patient_in",   "type": "hl7_fhir",  "label": "Patient Data (FHIR)",
                 "config": {"resources": ["Patient", "Condition", "Observation", "MedicationStatement"]}},
                {"id": "llm_extract",  "type": "llm",       "label": "Step 1 — Symptom Extraction",
                 "config": {
                     "system_prompt": "You are a clinical data extraction AI. Extract structured symptoms from patient data.",
                     "prompt": "Extract all presenting symptoms, their severity, duration, and relevant history. Output structured JSON.",
                     "template": "symptom_extraction",
                 }},
                {"id": "llm_diff",     "type": "llm",       "label": "Step 2 — Differential Diagnosis",
                 "config": {
                     "system_prompt": "You are a senior physician AI generating evidence-based differential diagnoses.",
                     "prompt": "Based on the extracted symptoms from Step 1, generate a ranked differential diagnosis list (top 5) with ICD-10 codes and supporting evidence.",
                     "template": "differential_diagnosis",
                 }},
                {"id": "llm_invest",   "type": "llm",       "label": "Step 3 — Investigations",
                 "config": {
                     "system_prompt": "You are a clinician recommending targeted investigations.",
                     "prompt": "Based on the differential diagnoses from Step 2, recommend urgent and routine investigations, imaging, and specialist referrals.",
                     "template": "investigations",
                 }},
                {"id": "llm_mgmt",     "type": "llm",       "label": "Step 4 — Management Plan",
                 "config": {
                     "system_prompt": "You are a senior clinician producing a comprehensive, actionable management plan.",
                     "prompt": "Synthesise the full clinical picture (symptoms, differentials, investigations) into a structured management plan with immediate actions, medications, nursing care, and escalation criteria.",
                     "template": "management_plan",
                 }},
            ],
            "edges": [
                {"source": "patient_in", "target": "llm_extract"},
                {"source": "llm_extract","target": "llm_diff"},
                {"source": "llm_diff",   "target": "llm_invest"},
                {"source": "llm_invest", "target": "llm_mgmt"},
            ],
        },
        "nodes": [
            {"node_id": "patient_in", "type": "hl7_fhir","label": "Patient Data",           "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "llm_extract","type": "llm",     "label": "Symptom Extraction",     "position_x": 250, "position_y": 200, "config": {}},
            {"node_id": "llm_diff",   "type": "llm",     "label": "Differential Diagnosis", "position_x": 450, "position_y": 200, "config": {}},
            {"node_id": "llm_invest", "type": "llm",     "label": "Investigations",         "position_x": 650, "position_y": 200, "config": {}},
            {"node_id": "llm_mgmt",   "type": "llm",     "label": "Management Plan",        "position_x": 850, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "patient_in", "target": "llm_extract"},
            {"source": "llm_extract","target": "llm_diff"},
            {"source": "llm_diff",   "target": "llm_invest"},
            {"source": "llm_invest", "target": "llm_mgmt"},
        ],
    },

    # ── 12. 3-Branch Parallel Sepsis Early Warning (NEW v0.8.0) ──────────────
    {
        "name": "Sepsis Early Warning — 3-Branch Parallel",
        "slug": "sepsis-early-warning-3-branch-parallel",
        "description": (
            "Three parallel branches — (A) qSOFA rule engine, (B) Sklearn sepsis risk model, "
            "(C) LLM clinical context analyser — converge into a unified LLM synthesis node. "
            "Demonstrates parallel DAG execution with multi-modal data fusion."
        ),
        "category": "emergency_medicine",
        "tags": ["sepsis", "qSOFA", "parallel", "early-warning", "emergency", "LLM", "sklearn"],
        "labels": ["Published", "Peer-Reviewed"],
        "definition": {
            "version": "1.0",
            "nodes": [
                # FHIR data source (shared)
                {"id": "fhir_in",       "type": "hl7_fhir",    "label": "Patient FHIR Data",
                 "config": {"resources": ["Observation", "Condition", "Encounter"]}},
                # Branch A: qSOFA rule engine
                {"id": "qsofa_rules",   "type": "rule_engine",  "label": "qSOFA Rule Engine (Branch A)",
                 "config": {
                     "rules": [
                         {"condition": "resp_rate >= 22", "action": "qsofa_rr_positive"},
                         {"condition": "bp_systolic <= 100", "action": "qsofa_bp_positive"},
                         {"condition": "gcs < 15", "action": "qsofa_gcs_positive"},
                     ]
                 }},
                # Branch B: Sklearn sepsis risk model
                {"id": "sepsis_model",  "type": "sklearn_model","label": "Sepsis Risk Model (Branch B)",
                 "config": {
                     "model_type": "gradient_boosting",
                     "task": "classification",
                     "class_names": ["Low Risk", "Moderate Risk", "Sepsis Likely", "Septic Shock"],
                     "features": ["heart_rate", "spo2", "bp_systolic", "resp_rate", "temp",
                                  "wbc", "lactate", "creatinine"],
                 }},
                # Branch C: LLM clinical context
                {"id": "llm_context",   "type": "llm",          "label": "Clinical Context LLM (Branch C)",
                 "config": {
                     "system_prompt": "You are an emergency medicine AI assessing sepsis risk from clinical notes.",
                     "prompt": "Identify sepsis red flags, source of infection, and organ dysfunction indicators from the patient data:",
                     "template": "sepsis_context",
                 }},
                # Convergence: LLM synthesis
                {"id": "llm_synthesis", "type": "llm",          "label": "Sepsis Synthesis (All Branches)",
                 "config": {
                     "system_prompt": (
                         "You are a senior emergency physician synthesising parallel sepsis screening "
                         "results. Provide a clear, actionable sepsis bundle recommendation."
                     ),
                     "prompt": (
                         "Synthesise the qSOFA rule engine results, ML sepsis risk score, and "
                         "clinical context analysis. Determine overall sepsis risk, recommend "
                         "Hour-1 Sepsis Bundle actions, and define escalation triggers:"
                     ),
                     "template": "sepsis_synthesis",
                 }},
            ],
            "edges": [
                # All branches share FHIR data
                {"source": "fhir_in",      "target": "qsofa_rules"},
                {"source": "fhir_in",      "target": "sepsis_model"},
                {"source": "fhir_in",      "target": "llm_context"},
                # All converge at synthesis
                {"source": "qsofa_rules",  "target": "llm_synthesis"},
                {"source": "sepsis_model", "target": "llm_synthesis"},
                {"source": "llm_context",  "target": "llm_synthesis"},
            ],
        },
        "nodes": [
            {"node_id": "fhir_in",      "type": "hl7_fhir",    "label": "FHIR Data",              "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "qsofa_rules",  "type": "rule_engine", "label": "qSOFA Rules (A)",        "position_x": 270, "position_y": 80,  "config": {}},
            {"node_id": "sepsis_model", "type": "sklearn_model","label": "Sepsis Model (B)",       "position_x": 270, "position_y": 200, "config": {}},
            {"node_id": "llm_context",  "type": "llm",         "label": "Clinical Context (C)",   "position_x": 270, "position_y": 320, "config": {}},
            {"node_id": "llm_synthesis","type": "llm",         "label": "Synthesis LLM",          "position_x": 490, "position_y": 200, "config": {}},
        ],
        "edges": [
            {"source": "fhir_in",      "target": "qsofa_rules"},
            {"source": "fhir_in",      "target": "sepsis_model"},
            {"source": "fhir_in",      "target": "llm_context"},
            {"source": "qsofa_rules",  "target": "llm_synthesis"},
            {"source": "sepsis_model", "target": "llm_synthesis"},
            {"source": "llm_context",  "target": "llm_synthesis"},
        ],
    },
]




async def seed():
    await init_db()

    async with async_session() as session:
        # ── Truncate all tables in dependency order to allow re-seeding ──────
        from sqlalchemy import text
        for tbl in [
            "stars", "reviews", "marketplace_listings", "executions",
            "workflow_edges", "workflow_nodes", "workflows",
            "departments", "users", "institutions",
        ]:
            await session.execute(text(f"DELETE FROM {tbl}"))
        await session.flush()
        print("Cleared existing data.")

        # Create institution
        institution = Institution(
            name="City General Hospital",
            slug="city-general-hospital",
            type="hospital",
            description="A leading research and clinical hospital",
            contact_email="admin@citygeneral.org",
        )
        session.add(institution)
        await session.flush()

        dept_radiology = Department(
            institution_id=institution.id, name="Radiology Department", specialty="radiology"
        )
        dept_ophth = Department(
            institution_id=institution.id, name="Ophthalmology Department", specialty="ophthalmology"
        )
        session.add_all([dept_radiology, dept_ophth])

        # Create demo users
        users_data = [
            {"email": "sarah@hospital.org", "name": "Dr. Sarah Chen", "role": "clinician", "specialty": "radiology",
             "bio": "Senior Radiologist with 15 years of experience. Passionate about AI-assisted diagnostics."},
            {"email": "james@hospital.org", "name": "James Williams", "role": "nurse", "specialty": "nursing",
             "bio": "ER Nurse Lead. Advocate for workflow optimization and patient safety."},
            {"email": "patel@hospital.org", "name": "Dr. Ravi Patel", "role": "clinician", "specialty": "ophthalmology",
             "bio": "Ophthalmologist specializing in diabetic retinopathy screening."},
            {"email": "alex@dev.io", "name": "Alex Rodriguez", "role": "developer", "specialty": "research",
             "bio": "AI/ML Engineer building healthcare pipelines. Open-source contributor.", "dev_badge": True},
            {"email": "demo@aria.health", "name": "Demo User", "role": "clinician", "specialty": "radiology",
             "bio": "Demo account for ARIA platform."},
        ]

        created_users = []
        for u in users_data:
            user = User(
                email=u["email"],
                password_hash=hash_password("password123"),
                full_name=u["name"],
                role=u["role"],
                specialty=u.get("specialty"),
                bio=u.get("bio"),
                institution_id=institution.id,
                developer_badge=u.get("dev_badge", False),
            )
            session.add(user)
            created_users.append(user)

        await session.flush()

        # Create workflows
        author_map = {
            "radiology":         created_users[0],
            "ophthalmology":     created_users[2],
            "cross_specialty":   created_users[3],
            "nursing":           created_users[1],
            "cardiology":        created_users[0],
            "dermatology":       created_users[3],
            "pathology":         created_users[2],
            "emergency_medicine":created_users[1],
        }

        for wf_data in DEMO_WORKFLOWS:
            author = author_map.get(wf_data["category"], created_users[3])
            workflow = Workflow(
                author_id=author.id,
                name=wf_data["name"],
                slug=wf_data["slug"],
                description=wf_data["description"],
                category=wf_data["category"],
                tags=wf_data["tags"],
                labels=wf_data["labels"],
                definition=wf_data.get("definition"),
                status=WorkflowStatus.PUBLISHED,
                visibility=WorkflowVisibility.PUBLIC,
                version="1.0.0",
                license="CC-BY-4.0",
                star_count=__import__("random").randint(10, 200),
                fork_count=__import__("random").randint(2, 50),
                execution_count=__import__("random").randint(50, 500),
            )
            session.add(workflow)
            await session.flush()

            # Add nodes
            for node_data in wf_data["nodes"]:
                node = WorkflowNode(
                    workflow_id=workflow.id,
                    node_id=node_data["node_id"],
                    type=node_data["type"],
                    label=node_data["label"],
                    config=node_data.get("config"),
                    position_x=node_data["position_x"],
                    position_y=node_data["position_y"],
                )
                session.add(node)

            # Add edges
            for edge_data in wf_data["edges"]:
                edge = WorkflowEdge(
                    workflow_id=workflow.id,
                    source_node_id=edge_data["source"],
                    target_node_id=edge_data["target"],
                )
                session.add(edge)

            # Create marketplace listing
            listing = MarketplaceListing(
                workflow_id=workflow.id,
                price=0.0,
                pricing_model=PricingModel.FREE,
                category=wf_data["category"],
                downloads=__import__("random").randint(100, 1000),
                rating_avg=round(__import__("random").uniform(3.5, 5.0), 1),
                rating_count=__import__("random").randint(5, 50),
            )
            session.add(listing)

        await session.commit()
        print("Database seeded successfully!")


if __name__ == "__main__":
    asyncio.run(seed())
