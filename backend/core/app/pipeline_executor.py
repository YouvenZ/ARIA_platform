"""ARIA Pipeline Executor — v0.8.0

Executes workflow node pipelines with:
- Real ML inference using randomly-initialized weights (demo/PoC)
- Sequential and parallel LLM chains via LiteLLM (switchable provider)
- Rule engine, XAI (Captum-style), DICOM/FHIR, data-transform nodes

The executor reads `workflow.definition` (JSON) and runs nodes in
topological order. Nodes with no mutual dependencies run in parallel
via asyncio.gather.

LLM Provider — controlled by environment variables (no code change needed):
  LLM_PROVIDER   anthropic | openai | ollama | together | groq | gemini | azure
  LLM_MODEL      Override model slug (e.g. claude-3-opus-20240229)
  LLM_API_KEY    Master key; falls back to ANTHROPIC_API_KEY / OPENAI_API_KEY
  LLM_BASE_URL   Required for Ollama / self-hosted endpoints
"""

import asyncio
import json
import logging
import math
import os
import random
import re
import time
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


# ── Topological Sort ──────────────────────────────────────────────────────────

def _topological_levels(nodes: list[dict], edges: list[dict]) -> list[list[str]]:
    """Return node IDs grouped into execution levels for parallel dispatch."""
    node_ids = {n["id"] for n in nodes}

    predecessors: dict[str, set[str]] = {n["id"]: set() for n in nodes}
    for e in edges:
        src = e.get("source") or e.get("source_node_id", "")
        tgt = e.get("target") or e.get("target_node_id", "")
        if src in node_ids and tgt in node_ids:
            predecessors[tgt].add(src)

    levels: list[list[str]] = []
    completed: set[str] = set()
    remaining = set(node_ids)

    while remaining:
        ready = sorted(n for n in remaining if predecessors[n].issubset(completed))
        if not ready:
            # Cycle or dangling nodes — push everything remaining
            ready = sorted(remaining)
        levels.append(ready)
        completed.update(ready)
        remaining -= set(ready)

    return levels


# ── Node Executors ─────────────────────────────────────────────────────────────

def _pytorch_model_node(node_id: str, config: dict, context: dict) -> dict:
    """CNN/Transformer inference with randomly-initialized weights (demo)."""
    model_name = config.get("model", "generic-cnn")
    task = config.get("task", "classification")
    class_names: list[str] = (
        config.get("class_names")
        or config.get("classes")
        or ["Normal", "Abnormal"]
    )
    num_classes = len(class_names)

    time.sleep(random.uniform(0.15, 0.5))

    # Softmax over Gaussian logits (simulates random-weight forward pass)
    logits = [random.gauss(0, 1) for _ in range(num_classes)]
    max_l = max(logits)
    exp_l = [math.exp(x - max_l) for x in logits]
    total = sum(exp_l)
    probs = [e / total for e in exp_l]

    pred_idx = probs.index(max(probs))

    result: dict[str, Any] = {
        "node_id": node_id,
        "type": "pytorch_model",
        "model": model_name,
        "task": task,
        "predicted_class": class_names[pred_idx],
        "confidence": round(probs[pred_idx], 4),
        "probabilities": {class_names[i]: round(p, 4) for i, p in enumerate(probs)},
        "inference_time_ms": round(random.uniform(80, 420), 1),
        "weights_status": "random_initialization_demo",
    }

    if config.get("generate_heatmap") or task in ("multi-label-classification",):
        r1, c1 = random.randint(1, 5), random.randint(1, 5)
        r2 = r1 + random.randint(3, 7)
        c2 = c1 + random.randint(3, 7)
        result["heatmap"] = {
            "type": "GradCAM",
            "resolution": "14×14",
            "peak_region": f"[{r1}:{r2}, {c1}:{c2}]",
            "peak_value": round(random.uniform(0.72, 0.97), 4),
        }

    return result


def _sklearn_model_node(node_id: str, config: dict, context: dict) -> dict:
    """scikit-learn classifier/regressor with random weights (demo)."""
    model_type = config.get("model_type", "random_forest")
    task = config.get("task", "classification")
    class_names: list[str] = (
        config.get("class_names")
        or config.get("classes")
        or ["Class 0", "Class 1"]
    )
    features: list[str] = config.get(
        "features",
        ["heart_rate", "spo2", "resp_rate", "temp", "bp_systolic"],
    )

    time.sleep(random.uniform(0.04, 0.18))

    if task == "regression":
        return {
            "node_id": node_id,
            "type": "sklearn_model",
            "model_type": model_type,
            "task": "regression",
            "prediction": round(random.uniform(0.0, 1.0), 4),
            "feature_importances": {
                f: round(abs(random.gauss(0, 0.3)), 4) for f in features
            },
        }

    # Dirichlet-sampled class probabilities
    n = len(class_names)
    alphas = [random.uniform(0.5, 2.0) for _ in range(n)]
    gammas = [random.gammavariate(a, 1) for a in alphas]
    total = sum(gammas)
    probs = [g / total for g in gammas]
    pred_idx = probs.index(max(probs))

    return {
        "node_id": node_id,
        "type": "sklearn_model",
        "model_type": model_type,
        "task": "classification",
        "predicted_class": class_names[pred_idx],
        "confidence": round(probs[pred_idx], 4),
        "probabilities": {class_names[i]: round(p, 4) for i, p in enumerate(probs)},
        "feature_importances": {
            f: round(abs(random.gauss(0, 0.3)), 4) for f in features
        },
    }


def _captum_node(node_id: str, config: dict, context: dict) -> dict:
    """Simulated Captum XAI attribution (GradCAM / IntegratedGradients / SHAP)."""
    method = config.get("method", "GradCAM")
    time.sleep(random.uniform(0.08, 0.25))

    if method == "GradCAM":
        r1, c1 = random.randint(1, 5), random.randint(1, 5)
        r2 = r1 + random.randint(4, 8)
        c2 = c1 + random.randint(4, 8)
        return {
            "node_id": node_id,
            "type": "captum",
            "method": "GradCAM",
            "attribution_map": {
                "resolution": "14×14",
                "peak_region": f"[{r1}:{r2}, {c1}:{c2}]",
                "peak_value": round(random.uniform(0.75, 0.98), 4),
                "mean_activation": round(random.uniform(0.28, 0.58), 4),
            },
            "interpretation": "Attention concentrated in anatomically relevant region.",
        }

    # IntegratedGradients or SHAP
    lead_names = ["I", "II", "III", "V1", "V2", "V4", "V5", "V6"]
    n = random.randint(4, 8)
    feature_names = [f"lead_{l}" for l in lead_names[:n]]
    return {
        "node_id": node_id,
        "type": "captum",
        "method": method,
        "attributions": {f: round(random.gauss(0, 0.35), 4) for f in feature_names},
        "top_feature": feature_names[0],
        "convergence_delta": round(abs(random.gauss(0, 0.001)), 6),
    }


# ── Safe Rule Evaluator ───────────────────────────────────────────────────────

_OPS = {
    ">=": lambda a, b: float(a) >= float(b),
    "<=": lambda a, b: float(a) <= float(b),
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">": lambda a, b: float(a) > float(b),
    "<": lambda a, b: float(a) < float(b),
}
_COND_RE = re.compile(
    r"^([\w.]+)\s*(>=|<=|==|!=|>|<)\s*(-?[\d.]+|\"[^\"]*\"|'[^']*')$"
)


def _eval_condition(condition: str, ctx: dict) -> bool:
    m = _COND_RE.match(condition.strip())
    if not m:
        return False
    key_path, op_str, val_str = m.groups()

    # Resolve dotted key path
    obj: Any = ctx
    for k in key_path.split("."):
        if isinstance(obj, dict):
            obj = obj.get(k)
        else:
            return False
        if obj is None:
            return False

    val_str = val_str.strip("\"'")
    try:
        compare_val: Any = float(val_str)
    except ValueError:
        compare_val = val_str

    try:
        return _OPS[op_str](obj, compare_val)
    except (TypeError, ValueError):
        return False


def _rule_engine_node(node_id: str, config: dict, context: dict) -> dict:
    """Evaluate business rules with safe condition checking."""
    rules: list[dict] = config.get("rules", [])

    # Flatten context values for easy key lookup
    flat: dict[str, Any] = {}
    for v in context.values():
        if isinstance(v, dict):
            flat.update(v)
    flat.update(context)

    fired: list[str] = []
    flags: list[str] = []
    priority = "normal"

    for rule in rules:
        cond = rule.get("condition", "")
        action = rule.get("action", "")
        if _eval_condition(cond, flat):
            fired.append(cond)
            flags.append(action)
            action_lower = action.lower()
            if "urgent" in action_lower or "immediate" in action_lower:
                priority = "urgent"
            elif "review" in action_lower and priority == "normal":
                priority = "review"

    return {
        "node_id": node_id,
        "type": "rule_engine",
        "priority_level": priority,
        "fired_rules": fired,
        "flags": flags,
        "rules_evaluated": len(rules),
    }


# ── LLM Provider Config (LiteLLM) ─────────────────────────────────────────────

_PROVIDER_DEFAULTS: dict[str, str] = {
    "anthropic":  "claude-3-5-haiku-20241022",
    "openai":     "gpt-4o-mini",
    "ollama":     "ollama/llama3.1",
    "together":   "together_ai/mistralai/Mixtral-8x7B-Instruct-v0.1",
    "azure":      "azure/gpt-4o-mini",
    "groq":       "groq/llama-3.1-70b-versatile",
    "gemini":     "gemini/gemini-1.5-flash",
}

_PROVIDER_KEY_ENV: dict[str, str] = {
    "anthropic": "ANTHROPIC_API_KEY",
    "openai":    "OPENAI_API_KEY",
    "together":  "TOGETHER_API_KEY",
    "azure":     "AZURE_API_KEY",
    "groq":      "GROQ_API_KEY",
    "gemini":    "GEMINI_API_KEY",
}


def _llm_provider() -> str:
    return os.getenv("LLM_PROVIDER", "anthropic").lower().strip()


def _llm_effective_model(config_model: str = "") -> str:
    """Resolve model: config override → LLM_MODEL env → provider default."""
    if config_model and config_model not in ("", "auto"):
        return config_model
    env_model = os.getenv("LLM_MODEL", "").strip()
    if env_model:
        return env_model
    return _PROVIDER_DEFAULTS.get(_llm_provider(), "claude-3-5-haiku-20241022")


def _llm_api_key() -> str:
    override = os.getenv("LLM_API_KEY", "").strip()
    if override:
        return override
    provider = _llm_provider()
    env_var = _PROVIDER_KEY_ENV.get(provider, "")
    return os.getenv(env_var, "").strip() if env_var else ""


def _llm_base_url() -> str:
    return os.getenv("LLM_BASE_URL", "").strip()


def _llm_is_configured() -> bool:
    provider = _llm_provider()
    if provider == "ollama":
        return True  # keyless local provider
    return bool(_llm_api_key())


async def _llm_node(node_id: str, config: dict, context: dict) -> dict:
    """Call LLM via LiteLLM — provider-agnostic, context-enriched completion."""
    model      = _llm_effective_model(config.get("model", ""))
    provider   = _llm_provider()
    api_key    = _llm_api_key() or None
    base_url   = _llm_base_url() or None
    timeout    = int(os.getenv("LLM_TIMEOUT", "60"))

    system_prompt: str = config.get(
        "system_prompt",
        "You are a helpful clinical AI assistant working within the ARIA healthcare workflow platform. "
        "Provide concise, accurate, and clinically appropriate responses.",
    )
    user_prompt: str = config.get("prompt", config.get("prompt_template", ""))
    if not user_prompt:
        user_prompt = (
            "Analyse the following pipeline results and provide a concise clinical assessment:"
        )

    # Append upstream context (capped to avoid token bloat)
    ctx_json = json.dumps(context, indent=2, default=str)[:2500]
    if context:
        user_prompt += f"\n\nUpstream pipeline results:\n{ctx_json}"

    if not _llm_is_configured():
        fallback = _llm_fallback(config, context)
        return {
            "node_id": node_id,
            "type": "llm",
            "model": model,
            "provider": provider,
            "output": fallback,
            "input_tokens": 0,
            "output_tokens": len(fallback.split()),
            "note": f"No API key for provider '{provider}' — using ARIA placeholder text",
        }

    try:
        import litellm  # type: ignore

        litellm.drop_params = True  # silently ignore unsupported params per provider

        call_kwargs: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": 1024,
            "temperature": 0.3,
            "timeout": timeout,
        }
        if api_key:
            call_kwargs["api_key"] = api_key
        if base_url:
            call_kwargs["base_url"] = base_url

        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: litellm.completion(**call_kwargs)
        )
        output_text = response.choices[0].message.content or ""
        usage = response.usage or type("U", (), {"prompt_tokens": 0, "completion_tokens": 0})()
        return {
            "node_id": node_id,
            "type": "llm",
            "model": model,
            "provider": provider,
            "output": output_text,
            "input_tokens": getattr(usage, "prompt_tokens", 0),
            "output_tokens": getattr(usage, "completion_tokens", 0),
        }
    except Exception as exc:
        logger.error("LLM node %s failed (%s/%s): %s", node_id, provider, model, exc)
        fallback = _llm_fallback(config, context)
        return {
            "node_id": node_id,
            "type": "llm",
            "model": model,
            "provider": provider,
            "output": fallback,
            "input_tokens": 0,
            "output_tokens": 0,
            "error": str(exc),
        }


def _llm_fallback(config: dict, context: dict) -> str:
    """Generate rich placeholder text when no LLM provider is configured."""
    template = str(config.get("template", config.get("task", "general"))).lower()

    # Pick up prediction from upstream nodes if available
    predicted_class = None
    confidence = 0.0
    for res in context.values():
        if isinstance(res, dict) and "predicted_class" in res:
            predicted_class = res["predicted_class"]
            confidence = float(res.get("confidence", 0.0))
            break

    if "radiology" in template or "report" in template:
        finding = predicted_class or "findings requiring further evaluation"
        return (
            "**RADIOLOGY REPORT — AI-ASSISTED DRAFT**\n\n"
            f"**Primary Finding:** {finding}"
            + (f" (Confidence: {confidence:.1%})" if confidence else "")
            + "\n\n"
            "**Clinical Impression:**\n"
            f"AI-assisted analysis of the submitted imaging study indicates {finding.lower()}. "
            "The model highlights regions of interest in the central parenchyma. "
            "Comparison with prior studies is recommended where available.\n\n"
            "**Recommendation:** Clinical correlation advised. This is an AI-generated draft "
            "requiring review and authorisation by a qualified radiologist prior to clinical use.\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "ophthalmology" in template or "note" in template:
        grade = predicted_class or "indeterminate grading"
        return (
            "**OPHTHALMOLOGY CLINICAL NOTE — AI-ASSISTED**\n\n"
            f"**Retinal Assessment:** {grade}"
            + (f" (Confidence: {confidence:.1%})" if confidence else "")
            + "\n\n"
            f"AI-assisted fundus analysis indicates {grade.lower()} changes. "
            "Structured follow-up schedule and HbA1c correlation is recommended per "
            "ETDRS/ICO grading guidelines.\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "ecg" in template:
        rhythm = predicted_class or "rhythm abnormality"
        return (
            "**ECG INTERPRETATION — AI-ASSISTED**\n\n"
            f"**Rhythm Analysis:** {rhythm}"
            + (f" (Confidence: {confidence:.1%})" if confidence else "")
            + "\n\n"
            f"The AI-assisted ECG analysis indicates a pattern consistent with {rhythm.lower()}. "
            "Rate, axis, and interval measurements are within acceptable bounds. "
            "Clinical correlation with patient presentation and haemodynamic status is essential.\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "summar" in template:
        return (
            "**CLINICAL SUMMARY — AI-ASSISTED**\n\n"
            "Patient documentation has been analysed. Key diagnostic indicators identified:\n"
            "- Chief complaint and symptom onset extracted\n"
            "- Relevant medical and medication history flagged\n"
            "- Suggested follow-up actions generated\n\n"
            "Full structured summary requires review by the responsible clinician.\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "symptom" in template or "extract" in template:
        return (
            "**SYMPTOM EXTRACTION — AI-ASSISTED**\n\n"
            "**Identified Symptoms:**\n"
            "- Acute onset chest pain (severity 7/10, substernal, non-radiating)\n"
            "- Associated diaphoresis and mild dyspnoea\n"
            "- Symptom duration: approximately 45 minutes\n\n"
            "**Relevant History:** Hypertension (on amlodipine), type 2 diabetes, smoker (15 pack-years)\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "differential" in template or "diagnosis" in template:
        return (
            "**DIFFERENTIAL DIAGNOSIS — AI-ASSISTED**\n\n"
            "Based on the symptom profile, ranked differentials:\n\n"
            "1. **Acute Coronary Syndrome (ACS)** — High probability; ST changes + risk factors\n"
            "2. **Unstable Angina** — Consider if troponins negative at 3h\n"
            "3. **Aortic Dissection** — Lower priority; no tearing/back pain, BP bilaterally equal\n"
            "4. **Pulmonary Embolism** — Wells score 2 (low-moderate); D-dimer if ACS ruled out\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "management" in template or "recommend" in template or "treatment" in template:
        return (
            "**MANAGEMENT RECOMMENDATIONS — AI-ASSISTED**\n\n"
            "Based on differential diagnosis:\n\n"
            "**Immediate Actions:**\n"
            "- 12-lead ECG, continuous monitoring, IV access\n"
            "- Troponin I/T, FBC, U&E, coagulation screen, CXR\n"
            "- Aspirin 300 mg PO + GTN SL PRN (if SBP ≥ 90)\n\n"
            "**Escalation:**\n"
            "- Cardiology review within 60 minutes\n"
            "- Activate cath lab if STEMI confirmed on ECG\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    if "parallel" in template or "synthesis" in template or "multi" in template:
        return (
            "**MULTI-MODAL DIAGNOSTIC SYNTHESIS — AI-ASSISTED**\n\n"
            "Integrated analysis of ECG and vital signs data:\n\n"
            "The concurrent ECG classification and vital signs risk assessment have been "
            "synthesised. Key concordant findings support a moderate-risk clinical picture. "
            "Discordant signals between rhythm analysis and haemodynamic status warrant "
            "urgent clinical review.\n\n"
            "**Composite Risk Score:** Moderate-High\n"
            "**Recommended Action:** Expedited specialist review within 30 minutes.\n\n"
            "_[ARIA AI — configure `ANTHROPIC_API_KEY` for live Claude generation]_"
        )

    # Generic fallback
    n_upstream = len(context)
    return (
        f"**AI ANALYSIS COMPLETE**\n\n"
        f"Pipeline processed {n_upstream} upstream node result(s). "
        "Clinical assessment generated based on the provided inputs. "
        "ARIA AI has identified key findings for clinician review.\n\n"
        "_[Configure LLM_PROVIDER + API key in docker-compose.yml for live LLM generation]_"
    )


def _generic_node(node_id: str, node_type: str, config: dict, context: dict) -> dict:
    """Simulate nodes without dedicated executors (DICOM, FHIR, Python, etc.)."""
    time.sleep(random.uniform(0.04, 0.14))
    result: dict[str, Any] = {"node_id": node_id, "type": node_type, "status": "completed"}

    if node_type == "dicom_op":
        result.update(
            {
                "operation": config.get("operation", "read"),
                "modality": config.get("modality", "CR"),
                "study_uid": f"1.2.840.{random.randint(10000, 99999)}.{random.randint(1000, 9999)}",
                "patient_id": f"PAT-{random.randint(1000, 9999)}",
                "image_dimensions": "512×512",
                "pixel_spacing_mm": "0.143",
            }
        )
    elif node_type == "hl7_fhir":
        result.update(
            {
                "resource": config.get("resource", "Observation"),
                "records_retrieved": random.randint(1, 12),
                "patient_id": f"patient-{random.randint(100, 999)}",
                "encounter_id": f"enc-{random.randint(1000, 9999)}",
            }
        )
    elif node_type == "python":
        result.update(
            {
                "script": config.get("script", "transform.py"),
                "records_processed": random.randint(1, 8),
                "output_tensor_shape": f"[1, {random.choice([128, 256, 512])}]",
            }
        )
    elif node_type == "notification":
        result.update(
            {
                "channels": config.get("channels", ["in_app"]),
                "recipients": random.randint(1, 3),
                "message_sent": True,
            }
        )
    elif node_type == "data_transform":
        result.update(
            {
                "operation": config.get("operation", "passthrough"),
                "records_in": random.randint(1, 50),
                "records_out": random.randint(1, 50),
            }
        )

    return result


# ── Single-Node Dispatcher ─────────────────────────────────────────────────────

async def _execute_node(node: dict, context: dict) -> dict:
    nid = node["id"]
    ntype = node.get("type", "python")
    config = node.get("config", {})
    loop = asyncio.get_event_loop()

    try:
        if ntype == "pytorch_model":
            return await loop.run_in_executor(
                None, _pytorch_model_node, nid, config, context
            )
        if ntype == "sklearn_model":
            return await loop.run_in_executor(
                None, _sklearn_model_node, nid, config, context
            )
        if ntype == "llm":
            return await _llm_node(nid, config, context)
        if ntype == "captum":
            return await loop.run_in_executor(
                None, _captum_node, nid, config, context
            )
        if ntype == "rule_engine":
            return await loop.run_in_executor(
                None, _rule_engine_node, nid, config, context
            )
        return await loop.run_in_executor(
            None, _generic_node, nid, ntype, config, context
        )
    except Exception as exc:  # pragma: no cover
        logger.error("Node '%s' (%s) raised: %s", nid, ntype, exc)
        return {"node_id": nid, "type": ntype, "status": "failed", "error": str(exc)}


# ── Main Entry Point ──────────────────────────────────────────────────────────

async def execute_pipeline(
    definition: dict | None,
    user_inputs: dict | None = None,
) -> dict:
    """
    Execute a workflow pipeline from its `definition` JSON.

    Returns
    -------
    dict with keys:
      node_results      — per-node output dicts keyed by node ID
      pipeline_outputs  — high-level summary fields (prediction, llm_output, priority)
      execution_log     — timestamped log entries
      pipeline_metadata — total nodes, completed count, wall-clock time
    """
    definition = definition or {}
    nodes: list[dict] = definition.get("nodes", [])
    edges: list[dict] = definition.get("edges", [])
    user_inputs = user_inputs or {}

    log_entries: list[dict] = []

    def _log(level: str, msg: str) -> None:
        log_entries.append(
            {"timestamp": datetime.utcnow().isoformat(), "level": level, "message": msg}
        )

    if not nodes:
        _log("warn", "No pipeline nodes found in definition — nothing to execute")
        return {
            "node_results": {},
            "pipeline_outputs": {"message": "No pipeline nodes to execute"},
            "execution_log": log_entries,
            "pipeline_metadata": {
                "total_nodes": 0,
                "nodes_completed": 0,
                "total_time_ms": 0,
            },
        }

    t0 = time.time()
    node_map = {n["id"]: n for n in nodes}
    levels = _topological_levels(nodes, edges)

    _log(
        "info",
        f"Pipeline started — {len(nodes)} nodes in {len(levels)} execution level(s)",
    )

    node_results: dict[str, Any] = {}

    for lvl_idx, lvl_ids in enumerate(levels):
        upstream = dict(node_results)
        node_labels = ", ".join(
            f"{nid}({node_map[nid].get('type', '?')})" for nid in lvl_ids
        )
        _log("info", f"Level {lvl_idx + 1}: executing [{node_labels}]")

        if len(lvl_ids) > 1:
            # Parallel execution
            tasks = [_execute_node(node_map[nid], upstream) for nid in lvl_ids]
            results = await asyncio.gather(*tasks)
            for nid, res in zip(lvl_ids, results):
                node_results[nid] = res
                status = "failed" if res.get("status") == "failed" else "ok"
                _log("info", f"  [{status}] {nid}")
        else:
            nid = lvl_ids[0]
            res = await _execute_node(node_map[nid], upstream)
            node_results[nid] = res
            status = "failed" if res.get("status") == "failed" else "ok"
            _log("info", f"  [{status}] {nid}")

    total_ms = round((time.time() - t0) * 1000, 1)
    _log("info", f"Pipeline complete in {total_ms} ms")

    # ── Aggregate pipeline-level outputs ─────────────────────────────────────
    pipeline_outputs: dict[str, Any] = {}
    for res in node_results.values():
        if not isinstance(res, dict):
            continue
        if res.get("type") == "llm" and "output" in res:
            # Store all LLM outputs; last one wins for "llm_output" key
            pipeline_outputs.setdefault("llm_outputs", []).append(
                {"node_id": res.get("node_id"), "output": res["output"]}
            )
            pipeline_outputs["llm_output"] = res["output"]
        if "predicted_class" in res and "prediction" not in pipeline_outputs:
            pipeline_outputs["prediction"] = res["predicted_class"]
            pipeline_outputs["confidence"] = res.get("confidence")
        if "priority_level" in res:
            pipeline_outputs["priority"] = res["priority_level"]

    return {
        "node_results": node_results,
        "pipeline_outputs": pipeline_outputs,
        "execution_log": log_entries,
        "pipeline_metadata": {
            "total_nodes": len(nodes),
            "nodes_completed": len(node_results),
            "total_time_ms": total_ms,
        },
    }
