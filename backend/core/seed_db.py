"""Seed script to populate the database with demo data."""
import asyncio
import uuid
from datetime import datetime
from app.database import async_session, init_db
from app.models import (
    User, Institution, Department, Workflow, WorkflowNode, WorkflowEdge,
    MarketplaceListing, Review, WorkflowStatus, WorkflowVisibility,
    UserRole, PricingModel
)
from app.auth import hash_password


DEMO_WORKFLOWS = [
    {
        "name": "Chest X-Ray AI Pre-Screening",
        "slug": "chest-xray-ai-pre-screening",
        "description": "Automated pre-screening of chest X-rays for pneumonia, nodules, and cardiomegaly. Uses CheXNet for classification, GradCAM for explainability, and LLM for report generation.",
        "category": "radiology",
        "tags": ["radiology", "chest-xray", "screening", "pneumonia", "AI"],
        "labels": ["Peer-Reviewed", "Published"],
        "nodes": [
            {"node_id": "input_1", "type": "dicom_op", "label": "DICOM Input", "position_x": 50, "position_y": 200,
             "config": {"operation": "read", "source": "pacs"}},
            {"node_id": "preprocess_1", "type": "python", "label": "Preprocess Image", "position_x": 300, "position_y": 200,
             "config": {"script": "normalize_cxr.py", "description": "DICOM to normalized tensor"}},
            {"node_id": "inference_1", "type": "pytorch_model", "label": "CheXNet Inference", "position_x": 550, "position_y": 150,
             "config": {"model": "chexnet-v2", "task": "multi-label-classification"}},
            {"node_id": "xai_1", "type": "captum", "label": "GradCAM Explanation", "position_x": 550, "position_y": 300,
             "config": {"method": "GradCAM"}},
            {"node_id": "report_1", "type": "llm", "label": "Generate Report", "position_x": 800, "position_y": 200,
             "config": {"model": "medical-llama-3", "template": "radiology_report"}},
            {"node_id": "priority_1", "type": "rule_engine", "label": "Priority Flag", "position_x": 800, "position_y": 350,
             "config": {"rules": [
                 {"condition": "pneumothorax > 0.8", "action": "flag_urgent"},
                 {"condition": "nodule > 0.7", "action": "flag_review"}
             ]}},
        ],
        "edges": [
            {"source": "input_1", "target": "preprocess_1"},
            {"source": "preprocess_1", "target": "inference_1"},
            {"source": "preprocess_1", "target": "xai_1"},
            {"source": "inference_1", "target": "report_1"},
            {"source": "inference_1", "target": "priority_1"},
            {"source": "xai_1", "target": "report_1"},
        ],
    },
    {
        "name": "Diabetic Retinopathy Grader",
        "slug": "diabetic-retinopathy-grader",
        "description": "Grades diabetic retinopathy severity from retinal fundus images using AI classification with GradCAM explainability and automated clinical note generation.",
        "category": "ophthalmology",
        "tags": ["ophthalmology", "diabetic-retinopathy", "fundus", "screening"],
        "labels": ["Published", "Approved by: Ophthalmology Dept"],
        "nodes": [
            {"node_id": "input_1", "type": "dicom_op", "label": "Fundus Image Input", "position_x": 50, "position_y": 200,
             "config": {"operation": "read", "formats": ["dicom", "jpeg", "png"]}},
            {"node_id": "preprocess_1", "type": "python", "label": "Image Preprocessing", "position_x": 300, "position_y": 200,
             "config": {"script": "preprocess_fundus.py"}},
            {"node_id": "inference_1", "type": "pytorch_model", "label": "DR Grading Model", "position_x": 550, "position_y": 150,
             "config": {"model": "retfound-dr-grading", "task": "classification", "classes": ["No DR", "Mild", "Moderate", "Severe", "Proliferative"]}},
            {"node_id": "xai_1", "type": "captum", "label": "GradCAM Heatmap", "position_x": 550, "position_y": 300,
             "config": {"method": "GradCAM"}},
            {"node_id": "report_1", "type": "llm", "label": "Clinical Note", "position_x": 800, "position_y": 200,
             "config": {"model": "medical-llama-3", "template": "ophthalmology_note"}},
        ],
        "edges": [
            {"source": "input_1", "target": "preprocess_1"},
            {"source": "preprocess_1", "target": "inference_1"},
            {"source": "preprocess_1", "target": "xai_1"},
            {"source": "inference_1", "target": "report_1"},
            {"source": "xai_1", "target": "report_1"},
        ],
    },
    {
        "name": "Clinical Document Summarizer",
        "slug": "clinical-document-summarizer",
        "description": "Summarizes long clinical notes, discharge summaries, or referral letters into concise briefs using medical LLM. Supports FHIR DocumentReference input.",
        "category": "cross_specialty",
        "tags": ["NLP", "summarization", "clinical-notes", "LLM"],
        "labels": ["Published", "Open Source"],
        "nodes": [
            {"node_id": "input_1", "type": "hl7_fhir", "label": "FHIR Document Input", "position_x": 50, "position_y": 200,
             "config": {"resource": "DocumentReference", "operation": "read"}},
            {"node_id": "extract_1", "type": "python", "label": "Text Extraction", "position_x": 300, "position_y": 200,
             "config": {"script": "extract_clinical_text.py"}},
            {"node_id": "summarize_1", "type": "llm", "label": "LLM Summarization", "position_x": 550, "position_y": 200,
             "config": {"model": "biomistral-7b", "task": "summarization", "max_tokens": 500}},
            {"node_id": "output_1", "type": "notification", "label": "Send Summary", "position_x": 800, "position_y": 200,
             "config": {"channels": ["in_app", "email"]}},
        ],
        "edges": [
            {"source": "input_1", "target": "extract_1"},
            {"source": "extract_1", "target": "summarize_1"},
            {"source": "summarize_1", "target": "output_1"},
        ],
    },
    {
        "name": "Triage Severity Scorer",
        "slug": "triage-severity-scorer",
        "description": "Calculates Emergency Severity Index (ESI) level from patient presentation data including vital signs, chief complaint, and symptoms.",
        "category": "nursing",
        "tags": ["nursing", "triage", "emergency", "ESI", "scoring"],
        "labels": ["Published"],
        "nodes": [
            {"node_id": "input_1", "type": "hl7_fhir", "label": "Patient Data Input", "position_x": 50, "position_y": 200,
             "config": {"resources": ["Observation", "Condition"]}},
            {"node_id": "extract_1", "type": "python", "label": "Feature Extraction", "position_x": 300, "position_y": 200,
             "config": {"script": "extract_triage_features.py"}},
            {"node_id": "model_1", "type": "sklearn_model", "label": "ESI Classifier", "position_x": 550, "position_y": 200,
             "config": {"model": "esi-classifier-v1", "task": "classification"}},
            {"node_id": "rules_1", "type": "rule_engine", "label": "Action Rules", "position_x": 800, "position_y": 200,
             "config": {"rules": [
                 {"condition": "esi_level <= 2", "action": "flag_immediate"},
                 {"condition": "esi_level == 3", "action": "flag_urgent"},
             ]}},
        ],
        "edges": [
            {"source": "input_1", "target": "extract_1"},
            {"source": "extract_1", "target": "model_1"},
            {"source": "model_1", "target": "rules_1"},
        ],
    },
    {
        "name": "ECG Anomaly Detector",
        "slug": "ecg-anomaly-detector",
        "description": "Classifies 12-lead ECG for arrhythmias, ST-segment changes, and conduction abnormalities with explainable AI.",
        "category": "cardiology",
        "tags": ["cardiology", "ECG", "arrhythmia", "anomaly-detection"],
        "labels": ["Published", "Peer-Reviewed"],
        "nodes": [
            {"node_id": "input_1", "type": "dicom_op", "label": "ECG Data Input", "position_x": 50, "position_y": 200,
             "config": {"operation": "read", "modality": "ECG"}},
            {"node_id": "preprocess_1", "type": "python", "label": "Signal Processing", "position_x": 300, "position_y": 200,
             "config": {"script": "process_ecg.py"}},
            {"node_id": "inference_1", "type": "pytorch_model", "label": "ECG Classifier", "position_x": 550, "position_y": 200,
             "config": {"model": "ecg-transformer-v1", "task": "multi-label-classification"}},
            {"node_id": "xai_1", "type": "captum", "label": "SHAP Attribution", "position_x": 550, "position_y": 350,
             "config": {"method": "IntegratedGradients"}},
            {"node_id": "report_1", "type": "llm", "label": "ECG Report", "position_x": 800, "position_y": 200,
             "config": {"model": "medical-llama-3", "template": "ecg_report"}},
        ],
        "edges": [
            {"source": "input_1", "target": "preprocess_1"},
            {"source": "preprocess_1", "target": "inference_1"},
            {"source": "preprocess_1", "target": "xai_1"},
            {"source": "inference_1", "target": "report_1"},
            {"source": "xai_1", "target": "report_1"},
        ],
    },
    {
        "name": "Skin Lesion Classifier",
        "slug": "skin-lesion-classifier",
        "description": "Classifies dermoscopic images for melanoma, BCC, SCC, and benign lesions using EfficientNet with GradCAM visualization.",
        "category": "dermatology",
        "tags": ["dermatology", "skin-lesion", "melanoma", "classification"],
        "labels": ["Published"],
        "nodes": [
            {"node_id": "input_1", "type": "dicom_op", "label": "Dermoscopy Image", "position_x": 50, "position_y": 200,
             "config": {"operation": "read", "formats": ["dicom", "jpeg"]}},
            {"node_id": "preprocess_1", "type": "python", "label": "Image Preprocess", "position_x": 300, "position_y": 200,
             "config": {"script": "preprocess_derm.py"}},
            {"node_id": "inference_1", "type": "pytorch_model", "label": "Lesion Classifier", "position_x": 550, "position_y": 200,
             "config": {"model": "efficientnet-isic", "task": "multi-class-classification"}},
            {"node_id": "xai_1", "type": "captum", "label": "GradCAM", "position_x": 550, "position_y": 350,
             "config": {"method": "GradCAM"}},
        ],
        "edges": [
            {"source": "input_1", "target": "preprocess_1"},
            {"source": "preprocess_1", "target": "inference_1"},
            {"source": "preprocess_1", "target": "xai_1"},
        ],
    },
]


async def seed():
    await init_db()

    async with async_session() as session:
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
            "radiology": created_users[0],
            "ophthalmology": created_users[2],
            "cross_specialty": created_users[3],
            "nursing": created_users[1],
            "cardiology": created_users[0],
            "dermatology": created_users[3],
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
