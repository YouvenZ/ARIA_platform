"""Seed script to populate the database with demo data.

v1.1.0: 100+ workflows — ≥10 per category across all specialties.
  Added categories: neurology, pediatrics, pharmacy, research, cross_specialty
  Added multi-modal file upload support (PDF/image/CSV)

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


def _llm_wf(slug, name, category, tags, description, system_prompt, prompt, labels=None):
    """Helper to build a compact 2-node LLM workflow definition."""
    labels = labels or ["Published"]
    return {
        "name": name,
        "slug": slug,
        "description": description,
        "category": category,
        "tags": tags,
        "labels": labels,
        "definition": {
            "version": "1.0",
            "nodes": [
                {"id": "input",  "type": "python", "label": "Clinical Input",
                 "config": {"script": "parse_clinical_input.py"}},
                {"id": "analyze","type": "llm",    "label": name,
                 "config": {"system_prompt": system_prompt, "prompt": prompt, "template": slug.replace("-", "_")}},
            ],
            "edges": [{"source": "input", "target": "analyze"}],
        },
        "nodes": [
            {"node_id": "input",  "type": "python", "label": "Clinical Input",  "position_x": 50,  "position_y": 200, "config": {}},
            {"node_id": "analyze","type": "llm",    "label": name,               "position_x": 300, "position_y": 200, "config": {}},
        ],
        "edges": [{"source": "input", "target": "analyze"}],
    }


# v1.1.0 additional workflows — ≥10 per specialty category
V11_WORKFLOWS = [

    # ── CARDIOLOGY (8 more → total 10) ─────────────────────────────────────
    _llm_wf("chadsvasc-calculator", "CHA₂DS₂-VASc Stroke Risk Calculator", "cardiology",
            ["cardiology", "atrial-fibrillation", "stroke", "anticoagulation"],
            "Extracts CHA₂DS₂-VASc score from clinical notes, calculates annual stroke risk, "
            "and generates anticoagulation recommendation per ESC 2023 guidelines.",
            "You are a cardiologist specialising in atrial fibrillation and stroke prevention.",
            "Calculate CHA₂DS₂-VASc score from the following clinical data and recommend anticoagulation therapy:",
            ["Published", "Peer-Reviewed"]),

    _llm_wf("has-bled-calculator", "HAS-BLED Bleeding Risk Calculator", "cardiology",
            ["cardiology", "bleeding-risk", "atrial-fibrillation", "anticoagulation"],
            "Calculates HAS-BLED bleeding risk score for patients on anticoagulation. "
            "Supports shared decision-making with net clinical benefit analysis.",
            "You are a haematologist and cardiologist specialised in anticoagulation management.",
            "Calculate HAS-BLED bleeding risk and provide net clinical benefit vs stroke risk balance:"),

    _llm_wf("stemi-protocol-activator", "STEMI Protocol Activator", "cardiology",
            ["cardiology", "STEMI", "ACS", "reperfusion", "emergency"],
            "Identifies STEMI from ECG findings and clinical context. Triggers door-to-balloon "
            "time pathway and generates cath lab activation checklist.",
            "You are an interventional cardiologist managing STEMI activation.",
            "Identify STEMI criteria and generate reperfusion pathway with door-to-balloon checklist:",
            ["Published", "Peer-Reviewed"]),

    _llm_wf("echo-report-generator", "Echocardiography Report Generator", "cardiology",
            ["cardiology", "echocardiography", "echo", "ASE", "report"],
            "Generates structured ASE-compliant echocardiography reports from measurements "
            "and findings. Includes LV function, valvular disease, and pericardium assessment.",
            "You are a cardiologist specialised in echocardiography interpretation.",
            "Generate a structured ASE-compliant echocardiography report from these findings:"),

    _llm_wf("hypertension-manager", "Hypertension Management (ACC/AHA 2017)", "cardiology",
            ["cardiology", "hypertension", "blood-pressure", "ACC-AHA"],
            "Stages hypertension per 2017 ACC/AHA guidelines and generates stepwise "
            "pharmacological therapy recommendations with lifestyle modification advice.",
            "You are a cardiologist applying ACC/AHA 2017 hypertension guidelines.",
            "Stage hypertension and generate management plan per ACC/AHA 2017 guidelines:"),

    _llm_wf("lipid-cv-risk-tool", "Lipid & Cardiovascular Risk Tool", "cardiology",
            ["cardiology", "lipids", "statin", "Framingham", "ACC-AHA"],
            "Calculates 10-year ASCVD risk (Pooled Cohort Equations) and recommends statin "
            "intensity per ACC/AHA 2019 guidelines with LDL target identification.",
            "You are a preventive cardiologist.",
            "Calculate ASCVD risk and recommend statin therapy per ACC/AHA 2019 guidelines:"),

    _llm_wf("heart-failure-staging", "Heart Failure Staging & Management", "cardiology",
            ["cardiology", "heart-failure", "NYHA", "GDMT"],
            "Stages heart failure using NYHA functional class and ACC-AHA staging A-D. "
            "Generates guideline-directed medical therapy (GDMT) protocol.",
            "You are a heart failure specialist.",
            "Stage heart failure and generate GDMT protocol per current ACC/AHA guidelines:"),

    _llm_wf("cardiac-arrest-debrief", "Post-Cardiac Arrest Care Plan", "cardiology",
            ["cardiology", "cardiac-arrest", "ROSC", "post-cardiac-arrest", "ACLS"],
            "Guides post-ROSC care including targeted temperature management, coronary angiography "
            "decision, prognostication, and neurological monitoring.",
            "You are a critical care cardiologist managing post-cardiac arrest syndrome.",
            "Generate post-ROSC evidence-based care plan after cardiac arrest:"),

    # ── NEUROLOGY (10 new) ──────────────────────────────────────────────────
    _llm_wf("nihss-calculator", "NIH Stroke Scale (NIHSS) Calculator", "neurology",
            ["neurology", "stroke", "NIHSS", "thrombolysis"],
            "Extracts and calculates NIHSS score from clinical documentation. Determines "
            "tPA/thrombectomy eligibility and stroke severity classification.",
            "You are a vascular neurologist.",
            "Calculate NIHSS score and stroke treatment eligibility from clinical findings:",
            ["Published", "Peer-Reviewed"]),

    _llm_wf("epilepsy-classifier", "Epilepsy & Seizure Classifier", "neurology",
            ["neurology", "epilepsy", "seizure", "ILAE", "EEG"],
            "Classifies seizure type and epilepsy syndrome using ILAE 2017 classification. "
            "Generates first-line AED recommendations by syndrome.",
            "You are a consultant neurologist specialised in epilepsy.",
            "Classify seizure type and epilepsy syndrome, then recommend AED therapy:"),

    _llm_wf("headache-dx-tool", "Headache Diagnosis Tool (ICHD-3)", "neurology",
            ["neurology", "headache", "migraine", "ICHD-3", "thunderclap"],
            "Applies ICHD-3 criteria to classify headache type. Uses SNOOP4 red flag screening "
            "to identify secondary dangerous causes requiring urgent investigation.",
            "You are a neurologist specialised in headache disorders.",
            "Classify headache using ICHD-3 and screen for dangerous secondary causes (SNOOP4):"),

    _llm_wf("ms-mri-reader", "Multiple Sclerosis MRI Reader", "neurology",
            ["neurology", "multiple-sclerosis", "MRI", "McDonald-criteria", "DMT"],
            "Applies McDonald Criteria 2017 to MRI and clinical findings. Classifies MS type "
            "and generates disease-modifying therapy (DMT) selection framework.",
            "You are a neurologist specialised in demyelinating disorders.",
            "Apply McDonald Criteria 2017 and recommend DMT based on MS classification:"),

    _llm_wf("parkinson-assessment", "Parkinson's Disease Assessment", "neurology",
            ["neurology", "Parkinson", "tremor", "dopamine", "MDS-UPDRS"],
            "Applies UK PD Brain Bank criteria for diagnosis. Stages disease with Hoehn & Yahr. "
            "Generates dopaminergic therapy initiation and titration guidance.",
            "You are a movement disorder neurologist.",
            "Assess Parkinson's disease diagnosis and generate management plan:"),

    _llm_wf("dementia-screen", "Dementia Screening & Staging", "neurology",
            ["neurology", "dementia", "Alzheimer", "MMSE", "MoCA", "CDR"],
            "Applies DSM-5 criteria for neurocognitive disorder. Analyses cognitive screening scores "
            "(MMSE/MoCA) and generates investigation and management pathway.",
            "You are a geriatric neurologist specialised in dementia.",
            "Screen for dementia and generate investigation and management pathway:"),

    _llm_wf("peripheral-nerve-study", "Peripheral Nerve Study Interpretation", "neurology",
            ["neurology", "NCS", "EMG", "peripheral-neuropathy", "nerve"],
            "Interprets nerve conduction study (NCS) and EMG findings. Classifies neuropathy "
            "pattern (axonal/demyelinating/mixed) and generates differential diagnosis.",
            "You are a clinical neurophysiologist.",
            "Interpret NCS/EMG findings and classify peripheral nerve disorder:"),

    _llm_wf("spinal-cord-syndrome", "Spinal Cord Syndrome Classifier", "neurology",
            ["neurology", "spinal-cord", "ASIA", "myelopathy"],
            "Classifies spinal cord injury level and syndrome using ASIA impairment scale. "
            "Identifies incomplete vs complete injury and generates acute management.",
            "You are a spinal cord injury specialist.",
            "Classify spinal cord syndrome and generate ASIA-graded management plan:"),

    _llm_wf("intracranial-pressure-monitor", "ICP Monitoring & Management", "neurology",
            ["neurology", "ICP", "intracranial-hypertension", "neurocritical"],
            "Applies BTF guidelines for raised ICP management. Generates tiered therapy "
            "protocol: positioning, osmotherapy, hyperventilation, decompressive craniectomy.",
            "You are a neurocritical care specialist.",
            "Manage raised ICP using BTF tiered therapy protocol based on clinical data:"),

    _llm_wf("neuro-status-exam", "Neurological Status Examination Report", "neurology",
            ["neurology", "examination", "cranial-nerves", "neurological-exam"],
            "Generates a structured neurological examination report from clinical findings. "
            "Covers consciousness, cranial nerves, motor, sensory, cerebellar, and gait.",
            "You are a neurologist documenting a structured neurological examination.",
            "Generate a structured neurological examination report from these clinical findings:"),

    _llm_wf("tia-risk-assessment", "TIA Risk Assessment (ABCD²)", "neurology",
            ["neurology", "TIA", "ABCD2", "stroke-prevention"],
            "Calculates ABCD² score for TIA recurrence risk. Generates urgent investigation "
            "checklist and secondary prevention plan per NICE NG128.",
            "You are a stroke neurologist.",
            "Calculate ABCD² score and generate TIA investigation and prevention plan:"),

    # ── RADIOLOGY (8 more → total 10) ──────────────────────────────────────
    _llm_wf("ct-head-reader", "CT Head Interpretation Tool", "radiology",
            ["radiology", "CT", "head", "neuroradiology", "haemorrhage"],
            "Structures CT head reporting: identifies haematoma, midline shift, herniation, "
            "infarction, and hydrocephalus. Applies ASPECTS scoring for ischaemic stroke.",
            "You are a consultant neuroradiologist.",
            "Interpret CT head findings and generate structured radiology report with ASPECTS if applicable:",
            ["Published"]),

    _llm_wf("mri-brain-reader", "MRI Brain Interpretation Tool", "radiology",
            ["radiology", "MRI", "brain", "neuroradiology", "FLAIR"],
            "Structures MRI brain reporting across sequences (T1, T2, FLAIR, DWI, T1+Gd). "
            "Identifies lesion characteristics, suggests differential diagnosis.",
            "You are a consultant neuroradiologist interpreting brain MRI.",
            "Interpret MRI brain findings across sequences and generate structured report:"),

    _llm_wf("bone-fracture-classifier", "Bone Fracture Classification", "radiology",
            ["radiology", "fracture", "orthopaedics", "X-ray", "trauma"],
            "Classifies fracture pattern, displacement, and severity. Applies relevant "
            "anatomical classification systems (AO, Neer, Garden, Weber, Ottawa rules).",
            "You are a musculoskeletal radiologist.",
            "Classify fracture pattern and generate management recommendation:"),

    _llm_wf("pe-ctpa-reader", "CTPA Pulmonary Embolism Reader", "radiology",
            ["radiology", "pulmonary-embolism", "CTPA", "Wells", "DVT"],
            "Interprets CTPA findings for PE: clot burden (Qanadli score), right heart strain, "
            "generates risk stratification and anticoagulation recommendation.",
            "You are a chest radiologist interpreting CTPA for pulmonary embolism.",
            "Interpret CTPA findings and generate PE diagnosis with Qanadli score and risk stratification:"),

    _llm_wf("liver-lesion-characterizer", "Liver Lesion Characterisation (LI-RADS)", "radiology",
            ["radiology", "liver", "LI-RADS", "HCC", "MRI"],
            "Applies LI-RADS v2018 criteria to characterise liver lesions on CT/MRI. "
            "Generates category (LR-1 to LR-M) and surveillance/biopsy recommendation.",
            "You are a hepatic radiologist applying LI-RADS criteria.",
            "Apply LI-RADS criteria and categorise liver lesion with management recommendation:"),

    _llm_wf("mammography-screener", "Mammography Screening Report (BI-RADS)", "radiology",
            ["radiology", "mammography", "breast", "BI-RADS", "screening"],
            "Applies ACR BI-RADS 5th edition criteria to mammography and ultrasound breast "
            "findings. Calculates category (0-6) and generates recall recommendation.",
            "You are a breast radiologist applying ACR BI-RADS criteria.",
            "Apply BI-RADS criteria and generate mammography report with recall recommendation:"),

    _llm_wf("spine-mri-reader", "Spine MRI Interpretation Tool", "radiology",
            ["radiology", "spine", "MRI", "disc", "myelopathy"],
            "Structures spine MRI reporting: disc herniation grading, foraminal stenosis, "
            "cord signal changes, and surgical decompression candidacy.",
            "You are a musculoskeletal and neuroradiologist interpreting spine MRI.",
            "Interpret spine MRI and generate structured report with surgical candidacy assessment:"),

    _llm_wf("thyroid-us-tirads", "Thyroid Ultrasound (TI-RADS)", "radiology",
            ["radiology", "thyroid", "ultrasound", "TI-RADS", "nodule"],
            "Applies ACR TI-RADS 2017 criteria to thyroid nodule ultrasound findings. "
            "Assigns point score, TI-RADS level, and FNA biopsy threshold.",
            "You are a radiologist applying ACR TI-RADS criteria for thyroid nodule assessment.",
            "Apply ACR TI-RADS criteria and generate thyroid nodule management recommendation:"),

    # ── PATHOLOGY (9 more → total 10) ──────────────────────────────────────
    _llm_wf("cbc-interpreter", "Complete Blood Count (CBC) Interpreter", "pathology",
            ["pathology", "haematology", "CBC", "FBC", "anaemia"],
            "Interprets full blood count results: classifies anaemia by morphology, identifies "
            "cytopaenias, flags haematological malignancy patterns.",
            "You are a haematologist interpreting CBC/FBC results.",
            "Interpret CBC results and classify cytopaenias with differential diagnosis:",
            ["Published"]),

    _llm_wf("coagulation-panel", "Coagulation Panel Interpretation", "pathology",
            ["pathology", "coagulation", "PT", "APTT", "INR", "DIC"],
            "Interprets PT, APTT, INR, fibrinogen, D-dimer, and mixing studies. "
            "Classifies coagulopathy pattern and identifies DIC criteria.",
            "You are a haematologist specialised in coagulation disorders.",
            "Interpret coagulation panel and classify coagulopathy pattern:"),

    _llm_wf("metabolic-panel-reader", "Metabolic Panel Interpretation", "pathology",
            ["pathology", "biochemistry", "u&e", "LFT", "metabolic-panel"],
            "Interprets electrolytes, renal function (eGFR), liver function tests, and "
            "glucose. Flags critical values and generates clinical interpretation.",
            "You are a clinical biochemist and internist.",
            "Interpret metabolic panel results and identify abnormalities with clinical correlation:"),

    _llm_wf("urinalysis-interpreter", "Urinalysis & Urine Culture Report", "pathology",
            ["pathology", "urinalysis", "UTI", "renal", "dipstick"],
            "Interprets dipstick urinalysis, microscopy, and culture/sensitivity results. "
            "Classifies UTI vs contamination vs renal pathology.",
            "You are a clinical microbiologist and nephrologist.",
            "Interpret urinalysis and urine culture results with UTI management recommendation:"),

    _llm_wf("thyroid-panel-interpreter", "Thyroid Function Tests Interpreter", "pathology",
            ["pathology", "thyroid", "TSH", "T4", "hyperthyroidism", "hypothyroidism"],
            "Interprets TSH, free T4, free T3, and thyroid antibodies. Classifies thyroid "
            "dysfunction type and generates initial management pathway.",
            "You are an endocrinologist and clinical biochemist.",
            "Interpret thyroid function tests and classify thyroid disorder with management:"),

    _llm_wf("cardiac-biomarkers", "Cardiac Biomarkers Interpretation", "pathology",
            ["pathology", "cardiology", "troponin", "BNP", "ACS", "heart-failure"],
            "Interprets high-sensitivity troponin rise/fall pattern, BNP/NT-proBNP, CK-MB "
            "for ACS diagnosis vs myocarditis vs heart failure.",
            "You are a cardiologist interpreting cardiac biomarker results.",
            "Interpret cardiac biomarkers and generate ACS diagnosis and management pathway:"),

    _llm_wf("tumor-markers-panel", "Tumour Markers Interpretation", "pathology",
            ["pathology", "oncology", "tumour-markers", "PSA", "CA125", "CEA"],
            "Interprets tumour markers (PSA, CA-125, CEA, AFP, CA 19-9, LDH) in clinical "
            "context. Differentiates screening from monitoring and identifies false positives.",
            "You are an oncologist interpreting tumour marker results.",
            "Interpret tumour markers in clinical context with diagnostic and monitoring guidance:"),

    _llm_wf("microbiology-report", "Microbiology Culture Report Interpreter", "pathology",
            ["pathology", "microbiology", "culture", "sensitivity", "antibiotic"],
            "Interprets blood, wound, sputum, and CSF culture results. Identifies organisms, "
            "resistance patterns (ESBL, MRSA, CPE) and generates targeted antibiotic therapy.",
            "You are a clinical microbiologist.",
            "Interpret microbiology culture and sensitivity report and recommend targeted therapy:"),

    _llm_wf("blood-gas-analyser", "Arterial Blood Gas Analyser", "pathology",
            ["pathology", "blood-gas", "ABG", "respiratory", "acid-base"],
            "Performs full ABG interpretation: oxygenation (A-a gradient), acid-base balance, "
            "compensation, and oximetry gap. Generates step-by-step systematic analysis.",
            "You are a respiratory physician and intensivist interpreting ABG results.",
            "Perform systematic ABG interpretation and generate clinical management:"),

    # ── NURSING (9 more → total 10) ────────────────────────────────────────
    _llm_wf("braden-scale-assessor", "Braden Scale Pressure Injury Risk", "nursing",
            ["nursing", "pressure-injury", "Braden-scale", "skin", "wound-prevention"],
            "Calculates Braden Scale score from 6 subscales (sensory perception, moisture, "
            "activity, mobility, nutrition, friction/shear). Generates prevention protocol.",
            "You are a tissue viability nurse applying Braden Scale.",
            "Calculate Braden Scale score and generate pressure injury prevention protocol:",
            ["Published"]),

    _llm_wf("morse-fall-scale", "Morse Fall Scale Assessment", "nursing",
            ["nursing", "falls", "Morse-scale", "fall-prevention", "safety"],
            "Calculates Morse Fall Scale score and generates individualised fall prevention "
            "plan including environmental, medication review, and patient education elements.",
            "You are a nursing safety specialist applying Morse Fall Scale.",
            "Calculate Morse Fall Scale score and generate fall prevention care plan:"),

    _llm_wf("pain-assessment-tool", "Comprehensive Pain Assessment Tool", "nursing",
            ["nursing", "pain", "NRS", "pain-management", "analgesic-ladder"],
            "Performs comprehensive pain assessment using NRS, PQRST characteristics, "
            "and pain-specific scales. Generates WHO analgesic ladder management plan.",
            "You are a pain management nurse specialist.",
            "Perform comprehensive pain assessment and generate WHO analgesic ladder plan:"),

    _llm_wf("fluid-balance-calculator", "Fluid Balance & Hydration Assessment", "nursing",
            ["nursing", "fluid-balance", "hydration", "IV-fluids", "catheter"],
            "Calculates daily fluid balance (intake vs output). Identifies positive/negative "
            "balance trends and generates IV fluid management recommendations.",
            "You are a critical care nurse managing fluid balance.",
            "Calculate fluid balance and generate fluid management recommendations:"),

    _llm_wf("wound-assessment-tool", "Wound Assessment & Dressing Plan", "nursing",
            ["nursing", "wound", "tissue-viability", "dressing", "healing"],
            "Assesses wound using TIME framework (Tissue, Infection, Moisture, Edge). "
            "Generates wound care plan with appropriate dressing product selection.",
            "You are a tissue viability nurse performing wound assessment.",
            "Assess wound using TIME framework and generate wound care and dressing plan:"),

    _llm_wf("care-plan-generator", "Nursing Care Plan Generator", "nursing",
            ["nursing", "care-plan", "nursing-process", "NANDA", "NIC"],
            "Generates individualised nursing care plan using NANDA nursing diagnoses, "
            "NIC interventions, and NOC outcomes framework.",
            "You are a registered nurse developing an individualised patient care plan.",
            "Generate a structured nursing care plan with NANDA diagnoses and NIC interventions:"),

    _llm_wf("sepsis-six-bundle", "Sepsis Six Bundle Checklist", "nursing",
            ["nursing", "sepsis", "sepsis-six", "bundle", "THINK-SEPSIS"],
            "Generates Sepsis Six bundle checklist with nursing actions and timing targets. "
            "Includes blood cultures, IV antibiotics, O2, fluids, lactate, and urine output.",
            "You are an emergency or critical care nurse managing a sepsis alert.",
            "Generate Sepsis Six bundle actions with nursing checklist and time targets:"),

    _llm_wf("sbar-handover-tool", "SBAR Clinical Handover Tool", "nursing",
            ["nursing", "handover", "SBAR", "communication", "patient-safety"],
            "Structures clinical handover using SBAR (Situation, Background, Assessment, "
            "Recommendation) format. Ensures complete and safe information transfer.",
            "You are a nurse structuring a clinical handover using SBAR format.",
            "Generate structured SBAR handover communication from clinical information provided:"),

    _llm_wf("nutritional-assessment", "Nutritional Assessment (MUST Score)", "nursing",
            ["nursing", "nutrition", "MUST", "malnutrition", "dietitian"],
            "Calculates MUST (Malnutrition Universal Screening Tool) score. Generates "
            "nutritional care plan and dietitian referral threshold.",
            "You are a nutrition nurse applying MUST screening tool.",
            "Calculate MUST score and generate nutritional care plan:"),

    # ── EMERGENCY MEDICINE (9 more → total 10) ─────────────────────────────
    _llm_wf("trauma-primary-survey", "ATLS Trauma Primary Survey", "emergency",
            ["emergency", "trauma", "ATLS", "ABCDE", "primary-survey"],
            "Guides systematic ATLS primary survey (cABCDE) with findings and interventions. "
            "Identifies life-threatening injuries and generates immediate management actions.",
            "You are an ATLS-trained emergency physician performing a trauma primary survey.",
            "Perform systematic ATLS primary survey and generate immediate management actions:",
            ["Published", "Peer-Reviewed"]),

    _llm_wf("anaphylaxis-protocol", "Anaphylaxis Recognition & Management", "emergency",
            ["emergency", "anaphylaxis", "adrenaline", "allergy"],
            "Identifies anaphylaxis criteria (NIAID/FAAN). Generates adrenaline dosing, "
            "fluid resuscitation, and biphasic reaction monitoring protocol.",
            "You are an emergency physician managing anaphylaxis.",
            "Identify anaphylaxis and generate adrenaline dosing and management protocol:"),

    _llm_wf("aki-staging-tool", "Acute Kidney Injury Staging (KDIGO)", "emergency",
            ["emergency", "AKI", "KDIGO", "renal", "nephrology"],
            "Stages AKI using KDIGO criteria (creatinine rise + urine output). Identifies "
            "pre-renal/intrinsic/post-renal causes and generates management pathway.",
            "You are a nephrologist and emergency physician assessing AKI.",
            "Stage AKI using KDIGO criteria and generate investigation and management pathway:"),

    _llm_wf("poisoning-triage-tool", "Poisoning & Overdose Triage", "emergency",
            ["emergency", "poisoning", "overdose", "toxicology", "TOXBASE"],
            "Triages poisoning/overdose by toxidrome identification. Generates TOXBASE-aligned "
            "decontamination, antidote, and supportive care recommendations.",
            "You are an emergency physician and toxicologist managing poisoning.",
            "Identify toxidrome and generate poisoning management with antidote recommendations:"),

    _llm_wf("chest-pain-risk-stratifier", "Chest Pain Risk Stratification (HEART/TIMI)", "emergency",
            ["emergency", "cardiology", "chest-pain", "ACS", "HEART-score", "TIMI"],
            "Calculates HEART and TIMI scores for chest pain risk stratification. Generates "
            "admit/discharge/accelerated protocol pathway decision.",
            "You are an emergency physician stratifying chest pain for ACS.",
            "Calculate HEART/TIMI score and generate ACS chest pain management pathway:"),

    _llm_wf("dyspnoea-differential", "Acute Dyspnoea Differential Diagnosis", "emergency",
            ["emergency", "dyspnoea", "shortness-of-breath", "differential-diagnosis"],
            "Generates systematic differential for acute dyspnoea using PASTE mnemonic. "
            "Applies BTS/NICE criteria for asthma, PE, AHF, COPD, and pneumonia.",
            "You are an emergency physician assessing acute dyspnoea.",
            "Generate differential diagnosis for acute dyspnoea and recommend management:"),

    _llm_wf("altered-conscious-assessment", "Altered Consciousness Assessment", "emergency",
            ["emergency", "consciousness", "GCS", "coma", "delirium"],
            "Assesses altered consciousness using GCS, AVPU, and AEIOU-TIPS causes. "
            "Generates urgent investigation and stabilisation pathways.",
            "You are an emergency physician assessing reduced consciousness.",
            "Assess altered consciousness systematically and generate urgent management:"),

    _llm_wf("major-haemorrhage-protocol", "Major Haemorrhage Protocol", "emergency",
            ["emergency", "haemorrhage", "transfusion", "MTP", "damage-control"],
            "Activates major haemorrhage protocol with 1:1:1 resuscitation ratios. "
            "Guides tranexamic acid, FFP/platelets and damage control surgery thresholds.",
            "You are an emergency physician and trauma surgeon managing major haemorrhage.",
            "Generate major haemorrhage protocol with transfusion and thresholds:"),

    _llm_wf("paediatric-emergency-triage", "Paediatric Emergency Triage & PEWS", "emergency",
            ["emergency", "paediatrics", "PEWS", "triage", "children"],
            "Applies PEWS to deteriorating paediatric patients. Generates age-appropriate "
            "emergency response pathway with paediatric drug doses.",
            "You are a paediatric emergency physician.",
            "Apply PEWS and generate paediatric emergency management pathway:"),

    # ── PHARMACY (8 more → total 10) ────────────────────────────────────────
    _llm_wf("renal-dose-adjustment", "Renal Dose Adjustment Calculator", "pharmacy",
            ["pharmacy", "renal", "eGFR", "dose-adjustment", "CKD"],
            "Adjusts medication doses for renal impairment using eGFR/CrCl. Applies "
            "BNF/Renal Drug Database criteria for dose reduction or avoidance.",
            "You are a clinical pharmacist specialised in renal dose adjustment.",
            "Calculate eGFR and recommend dose adjustments for renally cleared medications:",
            ["Published"]),

    _llm_wf("hepatic-dose-adjustment", "Hepatic Dose Adjustment (Child-Pugh)", "pharmacy",
            ["pharmacy", "liver", "Child-Pugh", "hepatic-impairment", "dose"],
            "Calculates Child-Pugh score for hepatic function. Adjusts drug doses for "
            "hepatic metabolism based on hepatic impairment classification.",
            "You are a clinical pharmacist adjusting doses for hepatic impairment.",
            "Calculate Child-Pugh score and recommend hepatic dose adjustments:"),

    _llm_wf("anticoagulation-manager", "Anticoagulation Management Tool", "pharmacy",
            ["pharmacy", "anticoagulation", "warfarin", "DOAC", "INR"],
            "Manages anticoagulation therapy: warfarin INR dose adjustment (Fennerty nomogram), "
            "DOAC selection by indication, reversal agents, and bridging protocol.",
            "You are an anticoagulation specialist and clinical pharmacist.",
            "Generate anticoagulation management plan with dose adjustment and monitoring:"),

    _llm_wf("chemotherapy-dose-calc", "Chemotherapy Dose Calculator", "pharmacy",
            ["pharmacy", "oncology", "chemotherapy", "BSA", "AUC"],
            "Calculates chemotherapy doses by BSA (Mosteller/DuBois) and AUC (Calvert formula). "
            "Identifies dose-modifying toxicity and performance status eligibility.",
            "You are an oncology pharmacist calculating chemotherapy doses.",
            "Calculate chemotherapy doses and generate toxicity management guidance:"),

    _llm_wf("pain-ladder-prescriber", "WHO Analgesic Ladder Prescriber", "pharmacy",
            ["pharmacy", "pain", "opioid", "analgesic-ladder", "WHO"],
            "Applies WHO 3-step analgesic ladder for cancer and chronic pain. Generates "
            "opioid conversion, breakthrough dose, and side effect management protocol.",
            "You are a palliative care pharmacist applying the WHO analgesic ladder.",
            "Generate WHO analgesic ladder pain management plan with opioid dosing:"),

    _llm_wf("antibiotic-stewardship", "Antibiotic Stewardship System", "pharmacy",
            ["pharmacy", "antibiotics", "stewardship", "antimicrobial", "PK-PD"],
            "Reviews empirical antibiotic choice against local resistance patterns. Applies "
            "ESKAPE pathogen criteria, de-escalation triggers and IV-to-oral switching.",
            "You are an antimicrobial stewardship pharmacist.",
            "Review antibiotic prescriptions and generate stewardship recommendations:"),

    _llm_wf("tpn-calculator", "Total Parenteral Nutrition (TPN) Calculator", "pharmacy",
            ["pharmacy", "TPN", "parenteral-nutrition", "electrolytes", "ICU"],
            "Calculates TPN requirements by weight and metabolic state. Generates macronutrient "
            "and electrolyte composition with monitoring schedule.",
            "You are a clinical nutrition pharmacist calculating TPN requirements.",
            "Calculate TPN macronutrient and electrolyte requirements with monitoring plan:"),

    _llm_wf("narrow-therapeutic-index", "Narrow Therapeutic Index Drug Monitor", "pharmacy",
            ["pharmacy", "NTI", "therapeutic-drug-monitoring", "TDM", "vancomycin"],
            "Monitors narrow therapeutic index drugs (vancomycin, gentamicin, digoxin, phenytoin, "
            "lithium). Calculates dose adjustment from drug levels using PK principles.",
            "You are a clinical pharmacist performing therapeutic drug monitoring.",
            "Interpret drug levels and calculate dose adjustment using PK principles:"),

    # ── PEDIATRICS (9 more → total 10) ─────────────────────────────────────
    _llm_wf("apgar-scorer", "APGAR Score & Newborn Resuscitation", "pediatrics",
            ["pediatrics", "neonatal", "APGAR", "NRP", "newborn"],
            "Calculates APGAR scores at 1, 5, and 10 minutes. Guides NRP neonatal resuscitation "
            "steps and escalation to therapeutic hypothermia for HIE.",
            "You are a neonatologist performing newborn assessment and resuscitation.",
            "Calculate APGAR scores and generate NRP resuscitation pathway:",
            ["Published"]),

    _llm_wf("pews-calculator", "Pediatric Early Warning Score (PEWS)", "pediatrics",
            ["pediatrics", "PEWS", "early-warning", "deterioration"],
            "Calculates PEWS from age-specific vital signs and behaviour. Triggers escalation "
            "pathway with DRSABC assessment for deteriorating paediatric patients.",
            "You are a paediatric emergency physician applying PEWS.",
            "Calculate PEWS and generate escalation pathway:"),

    _llm_wf("broselow-dosing", "Broselow Emergency Drug Dosing", "pediatrics",
            ["pediatrics", "Broselow", "emergency-dosing", "resuscitation"],
            "Provides weight-based emergency drug dosing using Broselow categories. Generates "
            "complete resuscitation drug sheet for paediatric emergencies.",
            "You are a paediatric emergency physician calculating weight-based drug doses.",
            "Generate complete paediatric emergency drug dose sheet based on weight or age:"),

    _llm_wf("immunization-tracker", "Immunisation Schedule Tracker", "pediatrics",
            ["pediatrics", "immunisation", "vaccination", "WHO", "schedule"],
            "Checks child's vaccination status against WHO/national schedule. Identifies "
            "missed doses, catch-up requirements, and contraindications.",
            "You are a paediatric immunisation specialist.",
            "Review vaccination history against schedule and generate catch-up plan:"),

    _llm_wf("neonatal-jaundice-tool", "Neonatal Jaundice Management", "pediatrics",
            ["pediatrics", "neonatal", "jaundice", "bilirubin", "phototherapy"],
            "Uses Bhutani nomogram/NICE NG98 thresholds for phototherapy and exchange "
            "transfusion decisions based on bilirubin, gestational age, and risk factors.",
            "You are a neonatologist managing neonatal jaundice.",
            "Determine phototherapy/exchange transfusion threshold using Bhutani/NICE criteria:"),

    _llm_wf("developmental-milestones", "Developmental Milestones Assessment", "pediatrics",
            ["pediatrics", "development", "milestones", "gross-motor", "language"],
            "Assesses developmental milestones across 4 domains (gross motor, fine motor, "
            "language, social). Flags delays and generates referral pathways.",
            "You are a developmental paediatrician.",
            "Assess developmental milestones and identify delays with referral pathway:"),

    _llm_wf("paediatric-sepsis", "Paediatric Sepsis & SIRS Recognition", "pediatrics",
            ["pediatrics", "sepsis", "SIRS", "IPSCC", "paediatric"],
            "Applies IPSCC criteria for paediatric sepsis with age-specific vital sign thresholds. "
            "Generates fluid resuscitation and antibiotic protocol for paediatric sepsis.",
            "You are a paediatric intensivist.",
            "Assess paediatric sepsis criteria and generate resuscitation and antibiotic plan:"),

    _llm_wf("fever-triage-child", "Paediatric Fever Triage (NICE)", "pediatrics",
            ["pediatrics", "fever", "NICE", "traffic-light", "infection"],
            "Applies NICE NG143 traffic light system for febrile child. "
            "Identifies high-risk features, investigation thresholds, and safety netting.",
            "You are a paediatric emergency physician applying NICE fever guidelines.",
            "Apply NICE traffic light system and generate fever management pathway:"),

    _llm_wf("paediatric-nutrition", "Paediatric Malnutrition Assessment (MUAC)", "pediatrics",
            ["pediatrics", "nutrition", "MUAC", "malnutrition", "WHO-IMAM"],
            "Grades paediatric malnutrition using MUAC, WHZ, and IMAM protocol. "
            "Generates therapeutic feeding protocol (RUTF/F-75/F-100).",
            "You are a paediatric nutritionist and global health specialist.",
            "Grade malnutrition and generate WHO IMAM therapeutic feeding protocol:"),

    # ── OPHTHALMOLOGY (9 more → total 10) ──────────────────────────────────
    _llm_wf("visual-acuity-screen", "Visual Acuity Screening & Referral", "ophthalmology",
            ["ophthalmology", "visual-acuity", "Snellen", "LogMAR", "referral"],
            "Interprets Snellen/LogMAR VA, pinhole test, and refraction. Generates "
            "referral criteria based on WHO visual impairment classification.",
            "You are a consultant ophthalmologist interpreting visual acuity.",
            "Interpret visual acuity and generate referral recommendation:",
            ["Published"]),

    _llm_wf("glaucoma-risk-tool", "Glaucoma Risk Assessment (NICE NG81)", "ophthalmology",
            ["ophthalmology", "glaucoma", "IOP", "cup-disc", "NICE-NG81"],
            "Stratifies glaucoma risk using IOP, CDR, CCT, and visual fields. "
            "Recommends treatment initiation per NICE NG81 and EGS guidelines.",
            "You are a glaucoma specialist.",
            "Assess glaucoma risk and generate treatment recommendation per NICE NG81:"),

    _llm_wf("macular-degeneration-tool", "AMD Classification & Anti-VEGF Eligibility", "ophthalmology",
            ["ophthalmology", "AMD", "macular-degeneration", "anti-VEGF", "AREDS"],
            "Classifies AMD (dry/wet/geographic atrophy) using AREDS staging. "
            "Determines anti-VEGF eligibility per NICE TA155/TA294 and AREDS2 supplements.",
            "You are a vitreoretinal surgeon managing age-related macular degeneration.",
            "Classify AMD and determine anti-VEGF eligibility with supplement recommendations:"),

    _llm_wf("red-eye-triage", "Red Eye Emergency Triage", "ophthalmology",
            ["ophthalmology", "red-eye", "emergency", "uveitis", "angle-closure"],
            "Differentiates emergency (acute angle closure, chemical injury) from urgent (uveitis, "
            "corneal ulcer) and routine (conjunctivitis) red eye presentations.",
            "You are a consultant ophthalmologist triaging red eye presentations.",
            "Triage red eye and classify urgency with immediate management:"),

    _llm_wf("cataract-surgical-candidate", "Cataract Grading & Surgical Candidacy", "ophthalmology",
            ["ophthalmology", "cataract", "surgery", "LOCS-III", "IOL"],
            "Grades cataract severity using LOCS III. Assesses functional impact, surgical "
            "candidacy, IOL selection, and consent checklist.",
            "You are a cataract surgeon assessing surgical candidacy.",
            "Grade cataract and assess surgical candidacy with IOL selection guidance:"),

    _llm_wf("strabismus-amblyopia", "Strabismus & Amblyopia Assessment", "ophthalmology",
            ["ophthalmology", "strabismus", "amblyopia", "patching", "squint"],
            "Assesses ocular alignment, deviation type and angle, and amblyopia. "
            "Generates patching protocol and surgical referral plan.",
            "You are a paediatric ophthalmologist assessing strabismus.",
            "Assess strabismus and amblyopia with treatment and surgical plan:"),

    _llm_wf("preschool-vision-screen", "Pre-School Vision Screening (3-5 Years)", "ophthalmology",
            ["ophthalmology", "paediatrics", "vision-screening", "amblyopia-risk"],
            "Structured pre-school vision screening using Kay pictures and cover test. "
            "Identifies amblyopia risk factors and referral criteria.",
            "You are a paediatric orthoptist performing pre-school vision screening.",
            "Interpret vision screening results and generate referral recommendation:"),

    _llm_wf("corneal-ulcer-protocol", "Corneal Ulcer Management Protocol", "ophthalmology",
            ["ophthalmology", "corneal-ulcer", "keratitis", "bacterial", "fungal", "acanthamoeba"],
            "Differentiates bacterial, fungal, acanthamoeba, and herpetic corneal ulcers. "
            "Generates scrape protocol and empirical antibiotic/antifungal therapy.",
            "You are a corneal specialist managing corneal ulcer.",
            "Diagnose corneal ulcer type and generate treatment protocol with scrape plan:"),

    _llm_wf("dry-eye-management", "Dry Eye Disease Management (TFOS-DEWS)", "ophthalmology",
            ["ophthalmology", "dry-eye", "TFOS-DEWS", "ocular-surface", "tears"],
            "Classifies dry eye disease severity using TFOS-DEWS II framework. "
            "Generates stepwise management from artificial tears to anti-inflammatory therapy.",
            "You are an anterior segment ophthalmologist managing dry eye disease.",
            "Classify dry eye severity and generate stepwise management plan:"),

    # ── RESEARCH (10 new) ───────────────────────────────────────────────────
    _llm_wf("rct-critical-appraisal", "RCT Critical Appraisal (CONSORT/RoB2)", "research",
            ["research", "EBM", "RCT", "CONSORT", "Cochrane-RoB2"],
            "Critically appraises randomised controlled trials using CONSORT 2010 and Cochrane "
            "Risk of Bias 2.0 tool. Generates evidence quality summary.",
            "You are a clinical epidemiologist performing RCT critical appraisal.",
            "Critically appraise this RCT using CONSORT checklist and Cochrane RoB2:",
            ["Published"]),

    _llm_wf("systematic-review-protocol", "Systematic Review Protocol (PRISMA 2020)", "research",
            ["research", "systematic-review", "PRISMA", "meta-analysis", "PROSPERO"],
            "Generates a PRISMA 2020-compliant systematic review protocol including PICO "
            "formulation, search strategy, PROSPERO registration, and risk of bias plan.",
            "You are a systematic review methodologist.",
            "Generate a PRISMA 2020-compliant systematic review protocol:"),

    _llm_wf("meta-analysis-interpreter", "Meta-Analysis Interpretation Tool", "research",
            ["research", "meta-analysis", "forest-plot", "heterogeneity", "funnel-plot"],
            "Interprets meta-analysis results: forest plot, I² heterogeneity, funnel plot "
            "publication bias, and Egger's test. Generates GRADE evidence quality rating.",
            "You are a biostatistician and systematic review expert.",
            "Interpret meta-analysis results and generate GRADE evidence summary:"),

    _llm_wf("diagnostic-test-accuracy", "Diagnostic Test Accuracy Evaluation (QUADAS-2)", "research",
            ["research", "diagnostics", "sensitivity", "specificity", "ROC-AUC", "QUADAS2"],
            "Calculates sensitivity, specificity, LR+/LR-, PPV/NPV, and ROC AUC. "
            "Applies QUADAS-2 appraisal and Fagan nomogram analysis.",
            "You are a clinical measurement expert evaluating diagnostic test accuracy.",
            "Calculate diagnostic accuracy metrics and apply QUADAS-2 appraisal:"),

    _llm_wf("clinical-audit-analysis", "Clinical Audit Analysis & QI Report", "research",
            ["research", "audit", "quality-improvement", "PDSA", "NICE"],
            "Analyses clinical audit data against NICE/local standards. Generates gap analysis, "
            "root cause analysis, and QI PDSA cycle recommendations.",
            "You are a clinical governance officer and quality improvement specialist.",
            "Analyse audit data against standards and generate PDSA improvement plan:"),

    _llm_wf("cohort-study-appraisal", "Cohort Study Appraisal (STROBE/NOS)", "research",
            ["research", "cohort-study", "STROBE", "Newcastle-Ottawa", "confounding"],
            "Appraises cohort and case-control studies using STROBE checklist and "
            "Newcastle-Ottawa Scale. Identifies bias, confounding, and evidence quality.",
            "You are a clinical epidemiologist appraising observational research.",
            "Appraise cohort/case-control study using STROBE and Newcastle-Ottawa Scale:"),

    _llm_wf("drug-trial-design", "Clinical Trial Design Framework (ICH-GCP)", "research",
            ["research", "clinical-trial", "RCT-design", "sample-size", "GCP"],
            "Guides Phase I-III clinical trial design including sample size calculation, "
            "randomisation, blinding, endpoints, and GCP compliance framework.",
            "You are a clinical trial design expert and regulatory affairs specialist.",
            "Design a clinical drug trial framework with sample size and GCP compliance:"),

    _llm_wf("survey-methodology-tool", "Survey Methodology & Results Analysis", "research",
            ["research", "survey", "Likert-scale", "Cronbach-alpha", "CHERRIES"],
            "Evaluates survey design validity and reliability. Analyses Likert scale results "
            "with Cronbach's alpha and identifies non-response bias.",
            "You are a survey methodology expert.",
            "Analyse survey design and results with reliability and validity assessment:"),

    _llm_wf("hta-framework-tool", "Health Technology Assessment (GRADE/HTA)", "research",
            ["research", "HTA", "GRADE", "QALY", "cost-effectiveness", "NICE"],
            "Generates structured HTA framework with GRADE evidence quality, ICER calculation, "
            "budget impact analysis, and NICE decision framework recommendation.",
            "You are a health economist and HTA analyst.",
            "Conduct health technology assessment with GRADE and cost-effectiveness analysis:"),

    _llm_wf("research-ethics-checker", "Research Ethics & GCP Compliance Check", "research",
            ["research", "ethics", "Helsinki", "GCP", "consent", "GDPR"],
            "Screens clinical research protocols against Helsinki Declaration principles and "
            "ICH-GCP. Generates ethics application checklist and GDPR compliance review.",
            "You are a research ethics and regulatory affairs expert.",
            "Screen research protocol for ethical compliance and generate application checklist:"),
]

DEMO_WORKFLOWS = DEMO_WORKFLOWS + V11_WORKFLOWS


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
            "emergency":         created_users[1],
            "neurology":         created_users[0],
            "pediatrics":        created_users[2],
            "pharmacy":          created_users[3],
            "research":          created_users[3],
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
