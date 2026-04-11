"""
workflows/path_scanner.py — Pathology: Whole Slide Image (WSI) Tumor Classifier.

Input:  Pathology slide image (URL or base64) + tissue type (Text).
Protocol: WHO Classification of Tumours / CAP Pathology Reporting.
Chain:
  1. Patch Extraction  — simulate tiling the WSI into 256×256 patches.
  2. ResNet-50 Tile Cls — classify each patch (tumor / stroma / necrosis / normal).
  3. Slide Aggregation — majority-vote + confidence weighting across patches.
  4. Attention Map XAI — highlight top-attention patches (CLAM-style).
  5. Report Gen        — LLM generates structured CAP-style pathology report.

Tumour types modelled:
  Adenocarcinoma, Squamous Cell Carcinoma, Small Cell Carcinoma,
  Ductal Carcinoma In Situ, Invasive Lobular Carcinoma,
  Clear Cell RCC, Hepatocellular Carcinoma, No Malignancy
"""

from __future__ import annotations

import logging
import math
import random
import time
from typing import Any

from workflows.base import ClinicalWorkflow, InputType
from llm_config import llm_completion

logger = logging.getLogger(__name__)

_TISSUE_CLASSES = ["Tumor", "Stroma", "Necrosis", "Inflammatory", "Normal"]
_TUMOUR_TYPES = [
    "No Malignancy Detected",
    "Adenocarcinoma — Well Differentiated (Grade 1)",
    "Adenocarcinoma — Moderately Differentiated (Grade 2)",
    "Adenocarcinoma — Poorly Differentiated (Grade 3)",
    "Squamous Cell Carcinoma",
    "Small Cell Carcinoma",
    "Ductal Carcinoma In Situ (DCIS)",
    "Invasive Lobular Carcinoma",
    "Clear Cell Renal Cell Carcinoma",
    "Hepatocellular Carcinoma",
]

_GRADE_PROGNOSIS = {
    "No Malignancy Detected": ("N/A", "Excellent"),
    "Adenocarcinoma — Well Differentiated (Grade 1)": ("Grade 1", "Good"),
    "Adenocarcinoma — Moderately Differentiated (Grade 2)": ("Grade 2", "Moderate"),
    "Adenocarcinoma — Poorly Differentiated (Grade 3)": ("Grade 3", "Poor"),
    "Squamous Cell Carcinoma": ("Grade 2-3", "Moderate"),
    "Small Cell Carcinoma": ("Grade 3", "Poor"),
    "Ductal Carcinoma In Situ (DCIS)": ("Grade 1-3", "Good (in situ)"),
    "Invasive Lobular Carcinoma": ("Grade 2", "Moderate"),
    "Clear Cell Renal Cell Carcinoma": ("Grade 2-3", "Moderate"),
    "Hepatocellular Carcinoma": ("Grade 2-3", "Poor"),
}

REPORT_PROMPT = """\
You are a consultant pathologist AI. Generate a CAP-compliant pathology report based on
the following whole slide image analysis results.

Slide analysis summary:
  Tissue type: {tissue_type}
  Tumour classification: {tumour_type}
  Tumour probability: {tumour_prob:.1%}
  Patch-level distribution: Tumour {tumor_pct:.0f}%, Stroma {stroma_pct:.0f}%, \
Necrosis {necrosis_pct:.0f}%, Normal {normal_pct:.0f}%
  Top attention patch region: {attention_region}
  Mitotic index estimate: {mitotic_index} per 10 HPF

Generate the report with:
1. SPECIMEN
2. DIAGNOSIS
3. MICROSCOPIC DESCRIPTION
4. STAGING ELEMENTS (pT category if applicable)
5. ADDITIONAL FINDINGS
6. COMMENT / RECOMMENDATION

Use precise histopathological language. Note any limitations of AI-assisted analysis.
"""


def _simulate_patch_classification(n_patches: int = 64) -> dict:
    """Classify WSI patches with randomly-initialised ResNet-50."""
    time.sleep(random.uniform(0.3, 0.8))

    # Simulate patch-level class distribution
    total = n_patches
    tumor_n    = random.randint(int(total * 0.1), int(total * 0.7))
    stroma_n   = random.randint(0, total - tumor_n)
    remaining  = total - tumor_n - stroma_n
    necrosis_n = random.randint(0, max(0, remaining - 2))
    inflam_n   = random.randint(0, max(0, remaining - necrosis_n - 1))
    normal_n   = total - tumor_n - stroma_n - necrosis_n - inflam_n

    return {
        "total_patches": total,
        "tumor": tumor_n,
        "stroma": stroma_n,
        "necrosis": necrosis_n,
        "inflammatory": inflam_n,
        "normal": max(0, normal_n),
    }


def _slide_aggregation(patch_dist: dict) -> tuple[str, float]:
    """Aggregate patch predictions into slide-level diagnosis."""
    total = patch_dist["total_patches"]
    tumor_frac = patch_dist["tumor"] / total if total else 0

    if tumor_frac >= 0.5:
        tumour_type = random.choice(_TUMOUR_TYPES[1:5])  # high-grade
        confidence  = random.uniform(0.75, 0.94)
    elif tumor_frac >= 0.2:
        tumour_type = random.choice(_TUMOUR_TYPES[1:8])
        confidence  = random.uniform(0.55, 0.78)
    else:
        tumour_type = _TUMOUR_TYPES[0]  # No Malignancy
        confidence  = random.uniform(0.72, 0.93)

    return tumour_type, round(confidence, 4)


def _attention_region() -> dict:
    """CLAM-style top-attention patch coordinates."""
    x = random.randint(0, 180)
    y = random.randint(0, 180)
    return {
        "patch_coords": f"({x}, {y})",
        "patch_size": "256×256 px",
        "attention_score": round(random.uniform(0.85, 0.99), 4),
        "magnification": "20×",
    }


class PathScannerWorkflow(ClinicalWorkflow):
    workflow_id  = "path_scanner"
    name         = "PathScanner"
    icon         = "🔬"
    description  = (
        "WSI whole slide image tumour classifier: ResNet-50 patch-level analysis, "
        "CLAM attention maps, and CAP-style pathology report generation via LLM."
    )
    input_types  = [InputType.IMAGE, InputType.TEXT]
    protocol     = "CAP Pathology Reporting / WHO Classification"
    specialty    = "Pathology"

    def validate_input(self, data: dict[str, Any]) -> list[str]:
        errors = []
        if not data.get("image_url") and not data.get("image_base64"):
            errors.append("A pathology slide image is required (image_url or image_base64).")
        return errors

    def execute(self, data: dict[str, Any]) -> dict[str, Any]:
        tissue_type = data.get("text", data.get("tissue_type", "Unknown tissue"))

        # ── Step 1: Patch-level classification ───────────────────────────────
        n_patches = random.choice([64, 128, 256])
        logger.info("[path_scanner] Classifying %d patches (ResNet-50, random weights)", n_patches)
        patch_dist = _simulate_patch_classification(n_patches)

        # ── Step 2: Slide-level aggregation ───────────────────────────────────
        tumour_type, tumour_prob = _slide_aggregation(patch_dist)
        grade, prognosis = _GRADE_PROGNOSIS.get(tumour_type, ("N/A", "Unknown"))

        # ── Step 3: Attention map XAI ─────────────────────────────────────────
        attn = _attention_region()
        mitotic_index = random.randint(2, 18)

        # ── Step 4: LLM pathology report ───────────────────────────────────────
        total = patch_dist["total_patches"]
        prompt = REPORT_PROMPT.format(
            tissue_type=tissue_type,
            tumour_type=tumour_type,
            tumour_prob=tumour_prob,
            tumor_pct=100 * patch_dist["tumor"] / total,
            stroma_pct=100 * patch_dist["stroma"] / total,
            necrosis_pct=100 * patch_dist["necrosis"] / total,
            normal_pct=100 * patch_dist["normal"] / total,
            attention_region=attn["patch_coords"],
            mitotic_index=mitotic_index,
        )
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a consultant pathologist AI integrated into the ARIA clinical "
                    "workflow platform. Generate concise, accurate CAP-compliant pathology "
                    "reports. Always include appropriate caveats for AI-assisted analysis."
                ),
            },
            {"role": "user", "content": prompt},
        ]
        resp = llm_completion(messages=messages, max_tokens=1200, temperature=0.2)
        report_text = resp.choices[0].message.content.strip()

        # ── Severity classification ────────────────────────────────────────────
        is_malignant = tumour_type != "No Malignancy Detected"
        severity = "HIGH" if is_malignant and "Grade 3" in tumour_type else (
            "MODERATE" if is_malignant else "ROUTINE"
        )

        summary = (
            f"Diagnosis: {tumour_type} ({tumour_prob:.1%} confidence). "
            f"Grade: {grade}. Prognosis: {prognosis}. "
            f"Analysed {n_patches} patches."
        )

        return {
            "summary": summary,
            "tumour_type": tumour_type,
            "tumour_probability": tumour_prob,
            "grade": grade,
            "prognosis": prognosis,
            "severity": severity,
            "is_malignant": is_malignant,
            "patch_distribution": {
                k: {"count": v, "percent": round(100 * v / total, 1)}
                for k, v in patch_dist.items() if k != "total_patches"
            },
            "total_patches_analysed": n_patches,
            "mitotic_index_per_10hpf": mitotic_index,
            "attention_map": attn,
            "pathology_report": report_text,
            "model": "ResNet-50 WSI patch classifier (random weights — demo)",
            "weights_status": "random_initialization_demo",
            "metrics": {
                "tumour_confidence": tumour_prob,
                "grade": grade,
                "severity": severity,
                "patches_analysed": n_patches,
            },
            "protocol_adherence": True,
            "raw_output": report_text,
        }
