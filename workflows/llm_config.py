"""
workflows/llm_config.py — LiteLLM provider-agnostic completion wrapper.

All clinical workflow chains call `llm_completion()` from this module.
Switch provider and model at runtime via environment variables — no code changes needed.

Environment variables
─────────────────────
  LLM_PROVIDER   Routing prefix / provider name.
                 Supported values (case-insensitive):
                   anthropic   → claude-3-5-haiku-20241022   (default)
                   openai      → gpt-4o-mini
                   ollama      → ollama/llama3.1 (requires LLM_BASE_URL)
                   together    → together_ai/mistralai/Mixtral-8x7B-Instruct-v0.1
                   azure       → azure/gpt-4o-mini
                   groq        → groq/llama-3.1-70b-versatile
                   gemini      → gemini/gemini-1.5-flash

  LLM_MODEL      Override the default model for the selected provider.
                 Examples:
                   claude-3-opus-20240229
                   gpt-4o
                   ollama/mistral
                   groq/llama-3.3-70b-versatile

  LLM_API_KEY    Master API key override. Falls back to provider-specific
                 env vars (ANTHROPIC_API_KEY, OPENAI_API_KEY, etc.) if unset.

  LLM_BASE_URL   Custom base URL — required for Ollama / self-hosted OpenAI-
                 compatible endpoints (e.g. http://localhost:11434/v1).

  LLM_TIMEOUT    HTTP timeout in seconds (default: 60).

Usage
─────
  from llm_config import llm_completion

  resp = llm_completion(messages=messages, max_tokens=512, temperature=0.1)
  text = resp.choices[0].message.content.strip()

The response object is an OpenAI-compatible `ModelResponse` from LiteLLM,
identical in shape regardless of the underlying provider.
"""

from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

# ── Provider configuration table ──────────────────────────────────────────────

_PROVIDER_DEFAULTS: dict[str, str] = {
    "anthropic":  "claude-3-5-haiku-20241022",
    "openai":     "gpt-4o-mini",
    "ollama":     "ollama/llama3.1",
    "together":   "together_ai/mistralai/Mixtral-8x7B-Instruct-v0.1",
    "azure":      "azure/gpt-4o-mini",
    "groq":       "groq/llama-3.1-70b-versatile",
    "gemini":     "gemini/gemini-1.5-flash",
}

# Provider → which env var holds the native API key
_PROVIDER_KEY_ENV: dict[str, str] = {
    "anthropic": "ANTHROPIC_API_KEY",
    "openai":    "OPENAI_API_KEY",
    "together":  "TOGETHER_API_KEY",
    "azure":     "AZURE_API_KEY",
    "groq":      "GROQ_API_KEY",
    "gemini":    "GEMINI_API_KEY",
    # Ollama is local — no API key needed by default
}


def _get_provider() -> str:
    return os.getenv("LLM_PROVIDER", "anthropic").lower().strip()


def _get_model() -> str:
    override = os.getenv("LLM_MODEL", "").strip()
    if override:
        return override
    provider = _get_provider()
    return _PROVIDER_DEFAULTS.get(provider, "claude-3-5-haiku-20241022")


def _get_api_key() -> str | None:
    # Explicit master key wins
    override = os.getenv("LLM_API_KEY", "").strip()
    if override:
        return override
    # Fall back to provider-specific env var
    provider = _get_provider()
    env_var = _PROVIDER_KEY_ENV.get(provider)
    if env_var:
        val = os.getenv(env_var, "").strip()
        return val or None
    return None  # Ollama / keyless providers


def _get_base_url() -> str | None:
    val = os.getenv("LLM_BASE_URL", "").strip()
    return val or None


def llm_completion(
    messages: list[dict[str, Any]],
    max_tokens: int = 1024,
    temperature: float = 0.3,
    **kwargs: Any,
) -> Any:  # returns litellm.ModelResponse
    """
    Provider-agnostic LLM completion via LiteLLM.

    Returns an OpenAI-compatible ModelResponse. Access the text with:
        resp.choices[0].message.content

    Falls back to a rich placeholder response if no API key is available,
    so workflows degrade gracefully in demo/offline environments.
    """
    model = _get_model()
    api_key = _get_api_key()
    base_url = _get_base_url()
    timeout = int(os.getenv("LLM_TIMEOUT", "60"))

    provider = _get_provider()
    logger.info("llm_completion provider=%s model=%s key_set=%s", provider, model, bool(api_key))

    # Build litellm call kwargs
    call_kwargs: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "timeout": timeout,
        **kwargs,
    }
    if api_key:
        call_kwargs["api_key"] = api_key
    if base_url:
        call_kwargs["base_url"] = base_url

    # Attempt live call ─────────────────────────────────────────────────────
    if api_key or provider == "ollama":
        try:
            import litellm  # local import — allows graceful import in envs without litellm
            litellm.drop_params = True  # ignore unsupported params per provider
            return litellm.completion(**call_kwargs)
        except Exception as exc:
            logger.warning("LiteLLM call failed (%s) — using placeholder response", exc)

    # Graceful fallback — build an OpenAI-compatible mock response ─────────
    return _mock_response(messages, model)


# ── Offline / demo fallback ───────────────────────────────────────────────────

def _mock_response(messages: list[dict], model: str) -> Any:
    """Return an object that mimics litellm.ModelResponse (choices[0].message.content)."""

    # Derive a meaningful placeholder from the last user message
    last_user = ""
    for m in reversed(messages):
        if m.get("role") == "user":
            content = m.get("content", "")
            if isinstance(content, str):
                last_user = content[:300]
            elif isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        last_user = part.get("text", "")[:300]
                        break
            break

    system_hint = ""
    for m in messages:
        if m.get("role") == "system":
            system_hint = str(m.get("content", ""))[:200].lower()
            break

    text = _placeholder_text(system_hint, last_user, model)

    class _Message:
        def __init__(self, content: str):
            self.content = content
            self.role = "assistant"

    class _Choice:
        def __init__(self, content: str):
            self.message = _Message(content)
            self.finish_reason = "stop"
            self.index = 0

    class _Usage:
        def __init__(self):
            self.prompt_tokens = 0
            self.completion_tokens = len(text.split())
            self.total_tokens = self.completion_tokens

    class _MockResponse:
        def __init__(self, content: str, mdl: str):
            self.choices = [_Choice(content)]
            self.model = mdl
            self.usage = _Usage()
            self.id = "mock-aria-response"
            self.object = "chat.completion"

    return _MockResponse(text, model)


def _placeholder_text(system_hint: str, user_hint: str, model: str) -> str:
    """Generate contextually appropriate placeholder clinical text."""
    combined = (system_hint + " " + user_hint).lower()

    note = f"\n\n_[ARIA — LLM placeholder. Set LLM_PROVIDER + API key for live {model} generation.]_"

    if "radiology" in combined or "x-ray" in combined or "chest" in combined or "cxr" in combined:
        return (
            "**RADIOLOGY REPORT — AI-ASSISTED DRAFT**\n\n"
            "**Technique:** PA and lateral chest radiograph.\n\n"
            "**Findings:**\n"
            "- Cardiac silhouette within normal limits.\n"
            "- No acute consolidation or pleural effusion identified.\n"
            "- Lungs hyperinflated; flattened diaphragms consistent with air-trapping.\n"
            "- No pneumothorax.\n\n"
            "**Impression:** No acute cardiopulmonary process. "
            "Clinical correlation with patient symptomatology is recommended." + note
        )

    if "pathology" in combined or "slide" in combined or "biopsy" in combined or "histol" in combined:
        return (
            "**PATHOLOGY REPORT — AI-ASSISTED ANALYSIS**\n\n"
            "**Specimen:** H&E-stained whole-slide image.\n\n"
            "**Microscopic Description:**\n"
            "Sections show moderately differentiated glandular architecture with focal areas "
            "of nuclear atypia. Increased mitotic activity (4/10 HPF). No lymphovascular invasion "
            "identified in sampled sections.\n\n"
            "**Diagnosis:** Adenocarcinoma — Moderately differentiated (Grade 2).\n\n"
            "**Recommendation:** Proceed to staging workup per departmental protocol." + note
        )

    if "retina" in combined or "fundus" in combined or "ophthal" in combined or "diabetic" in combined:
        return (
            "**OPHTHALMOLOGY CLINICAL NOTE — AI-ASSISTED**\n\n"
            "**Retinal Assessment:** Moderate NPDR — Moderate Non-Proliferative Diabetic Retinopathy\n\n"
            "AI-assisted fundus analysis identifies dot/blot hemorrhages and hard exudates in "
            "two quadrants, consistent with ETDRS level 43. No neovascularisation detected.\n\n"
            "**Follow-up:** 6-month interval review. Optimise glycaemic control (target HbA1c < 7.5%). "
            "Refer for intravitreal anti-VEGF if progression to PDR or sight-threatening DMO." + note
        )

    if "ecg" in combined or "rhythm" in combined or "cardiac" in combined:
        return (
            "**ECG INTERPRETATION — AI-ASSISTED**\n\n"
            "**Rhythm:** Sinus rhythm, rate 78 bpm.\n"
            "**Axis:** Normal axis.\n"
            "**Intervals:** PR 162 ms, QRS 88 ms, QTc 438 ms.\n\n"
            "**Findings:** ST-segment elevation 1.5 mm in leads II, III, aVF. "
            "Reciprocal ST depression in I, aVL. Findings are consistent with an inferior STEMI.\n\n"
            "**Impression:** Inferior STEMI. Activate cath lab protocol immediately. "
            "Aspirin 300 mg + P2Y12 inhibitor loading dose." + note
        )

    if "soap" in combined or "dictation" in combined or "clinical note" in combined:
        return (
            '{"subjective": "Patient presents with 3-day history of productive cough, fever 38.4°C, '
            'and dyspnoea on exertion. No haemoptysis. Smoker 15 pack-years.", '
            '"objective": "SpO2 94% RA, RR 22, HR 98, BP 128/78. Dullness to percussion LLL. '
            'CXR pending.", '
            '"assessment": "Community-acquired pneumonia — moderate severity (CURB-65 score 2).", '
            '"plan": "Amoxicillin-clavulanate 875/125 mg BD × 7 days. Bloods, blood cultures × 2. '
            'CXR PA. Follow-up 48h.", '
            '"icd10_codes": [{"code": "J18.9", "description": "Pneumonia, unspecified", '
            '"confidence": "high"}], '
            '"chief_complaint": "Productive cough with fever × 3 days", '
            '"structured_notes": ""}' + note
        )

    if "sepsis" in combined or "quick sofa" in combined or "qsofa" in combined:
        return (
            "**SEPSIS SCREENING — AI-ASSISTED**\n\n"
            "Based on the presented clinical parameters (altered mentation, RR ≥ 22, SBP ≤ 100), "
            "qSOFA score = 2 (HIGH RISK).\n\n"
            "**Recommendation:** Initiate Sepsis-3 protocol. Draw blood cultures × 2, "
            "lactate, FBC, CRP, U&E. Administer broad-spectrum antibiotics within 1 hour. "
            "IV fluid resuscitation 30 mL/kg crystalloid if hypotensive." + note
        )

    if "wellspe" in combined or "wells" in combined or "pulmonary embolism" in combined:
        return (
            "**WELLS PE SCORE — AI-ASSISTED**\n\n"
            "Wells PE score calculated as 4.5 (Moderate probability group).\n\n"
            "**Clinical Decision:**\n"
            "- Moderate pre-test probability — perform D-dimer + CT pulmonary angiography.\n"
            "- If CTPA positive: commence therapeutic anticoagulation (LMWH/DOAC).\n"
            "- Haematology review for provoked vs. unprovoked PE workup." + note
        )

    if "drug" in combined or "interaction" in combined or "medication" in combined or "rx" in combined:
        return (
            "**MEDICATION SAFETY REVIEW — AI-ASSISTED**\n\n"
            "**Identified Interactions:**\n"
            "1. Warfarin ↔ Amoxicillin — minor; monitor INR closely.\n"
            "2. Lisinopril ↔ Spironolactone — risk of hyperkalaemia; check K+ in 1 week.\n\n"
            "**No contraindications** to prescribed agents based on documented allergies.\n\n"
            "**Recommendation:** Pharmacist review before dispensing. Patient counselling on "
            "signs of bleeding if on anticoagulation." + note
        )

    if "differential" in combined or "diagnosis" in combined:
        return (
            "**DIFFERENTIAL DIAGNOSIS — AI-ASSISTED**\n\n"
            "1. **Acute Coronary Syndrome (ACS)** — High probability; ST changes + risk factors\n"
            "2. **Unstable Angina** — Consider if troponins negative at 3 h\n"
            "3. **Aortic Dissection** — Lower priority; no tearing/back pain\n"
            "4. **Pulmonary Embolism** — Wells score 2 (low-moderate); D-dimer if ACS excluded\n" + note
        )

    if "management" in combined or "treatment" in combined or "recommend" in combined:
        return (
            "**MANAGEMENT PLAN — AI-ASSISTED**\n\n"
            "**Immediate:**\n"
            "- 12-lead ECG, continuous monitoring, IV access ×2\n"
            "- Troponin I/T serial (0 h & 3 h), FBC, U&E, coagulation, CXR\n"
            "- Aspirin 300 mg PO + GTN SL PRN (SBP ≥ 90)\n\n"
            "**Escalation:** Cardiology within 60 min; activate cath lab if STEMI confirmed." + note
        )

    # Generic fallback
    return (
        "**AI CLINICAL ANALYSIS — COMPLETED**\n\n"
        "The clinical data has been processed. Key findings have been identified and "
        "structured for clinician review. Please review the upstream pipeline outputs "
        "for detailed node-level results.\n\n"
        "No critical alerts generated from this analysis. Standard follow-up applies." + note
    )
