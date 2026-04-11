# ARIA — Pitch Speech (Word-for-Word)

> **Event:** Harvard HSIL Hackathon 2026  
> **Format:** 3-minute pitch + Q&A  
> **Pace:** ~160 words per minute → total ~480 words across 3 minutes  
> **Practice tip:** Record yourself. If you're under 2:50 or over 3:10, adjust pace — not content.

---

## Delivery Guide

- `[PAUSE]` — deliberate 1-2 second pause for impact. Do NOT rush past these.
- `[SLIDE →]` — advance to next slide precisely here.
- `*italics*` — lower your voice slightly, more intimate tone.
- **`bold`** — stress this word clearly.
- `(stage direction)` — physical/visual cue, not spoken.

---

## THE SPEECH

---

### SLIDE 1 — Cover (0:00 – 0:10) — 10 seconds

*(stand still, make eye contact, wait one beat before speaking)*

"Imagine the world's most advanced AI researchers —
living in every clinician's pocket.
*That's ARIA.*"

`[SLIDE →]`

---

### SLIDE 2 — The Hook (0:10 – 0:30) — 20 seconds

"Right now, there are **over 350,000 biomedical AI models** on Hugging Face.

`[PAUSE]`

**Zero** of them are integrated into your hospital's clinical workflow.

*Not because the AI isn't good enough.*

Because **there is no bridge** between the research lab and the bedside.

That bridge is what we built."

`[SLIDE →]`

---

### SLIDE 3 — Root Causes (0:30 – 0:50) — 20 seconds

"The problem has **seven layers** — and every healthcare system in the world is trapped under all of them.

Clinicians don't know what AI tools exist.
*Even if they did*, deploying them requires a PhD in DevOps.
*Even if they could deploy them*, those tools don't talk to DICOM, FHIR, or PACS — the standards hospitals actually run on.

And the researchers who build these tools?
They have **no marketplace** to bring them to clinical use.

Seven broken layers. One missing platform."

`[SLIDE →]`

---

### SLIDE 4 — The Vision (0:50 – 1:10) — 20 seconds

"We took the four best platforms in the world.

**n8n** — for visual workflow automation.
**Hugging Face** — for model sharing and community.
**Netflix** — for frictionless content discovery.
**Fiverr** — for talent on demand.

`[PAUSE]`

And we **rebuilt them, exclusively for healthcare.**

ARIA is a single unified platform where **any clinician** — with zero code — can build, discover, share, and run AI-powered clinical pipelines.

*No PhD. No DevOps. No black box.*"

`[SLIDE →]`

---

### SLIDE 5 — Three Pillars (1:10 – 1:35) — 25 seconds

"ARIA rests on **three pillars.**

First — the **Workflow Builder**: a visual drag-and-drop editor where you connect PyTorch models, LLMs, rule engines, and FHIR resources into clinical pipelines — *visually*, like connecting Lego blocks.

Second — the **Clinical Marketplace**: where a hospital in Lyon can share a life-saving triage workflow with a clinic in rural Nebraska — with one click, for free, or for a fee.

Third — the **Glass Box**: every pipeline is fully transparent. You see the code, the reference papers, the model card, and the XAI explainability maps.

*No black-box medicine. Ever.* The clinician always makes the final call."

`[SLIDE →]`

---

### SLIDE 6 — Builder Demo (1:35 – 1:55) — 20 seconds

*(gesture toward slide)*

"This is our **Sepsis Early Warning** pipeline — running live, right now, on this laptop.

A patient's data flows in via HL7 FHIR.
*In parallel* — a qSOFA rule engine fires, a scikit-learn risk model scores, and an LLM generates clinical context.
They converge into a final **synthesis report**, powered by Anthropic's Claude.

**Three seconds. End to end.**

And you can see. Every node. Every decision. Every output.

*That is the Glass Box in action.*"

`[SLIDE →]`

---

### SLIDE 7 — Marketplace & Live Workflows (1:55 – 2:15) — 20 seconds

"We shipped **twelve clinical workflows** covering radiology, pathology, ophthalmology, emergency medicine, nursing, and general practice — all running today.

Every LLM node is **provider-agnostic** via LiteLLM — swap between Anthropic, OpenAI, Ollama, or Groq with a single environment variable.

On-premise. Cloud. Air-gapped hospital networks. ARIA runs **anywhere.**"

`[SLIDE →]`

---

### SLIDE 8 — Personas (2:15 – 2:30) — 15 seconds

"ARIA is for **everyone** in the care continuum.

Dr. Sarah — the radiologist — pre-screens **200 scans a day** with AI-drafted reports, cutting her documentation time in half.

James — the ER nurse — gets automated qSOFA scoring and shift handover notes.

Alex — the AI researcher — **publishes a trained model** to the marketplace and earns commissions every time a hospital runs it.

*From the floor nurse to the PhD — everyone has a seat at the table.*"

`[SLIDE →]`

---

### SLIDE 9 — Business Model (2:30 – 2:50) — 20 seconds

"We operate a **marketplace-first business model.**

SaaS subscriptions for hospitals. Per-execution credits for heavy users. A 20% commission on paid workflow sales. And institutional licenses for enterprise on-premise deployments.

The AI developer gets paid.
*The hospital saves millions in clinical inefficiency.*
The patient gets better, faster care.

We're entering a **$45 billion market** — and we're the only platform that brings together the workflow engine, the marketplace, and the standards layer under one roof."

`[SLIDE →]`

---

### SLIDE 10 — Vision & CTA (2:50 – 3:00) — 10 seconds

"Our vision is **the Global Clinical Commons** —

A world where a breakthrough workflow built anywhere tonight can be saving lives everywhere tomorrow.

`[PAUSE]`

ARIA is live. You can log in at localhost:3000, right now, and run a sepsis pipeline yourself.

**Build. Share. Heal.**

*Thank you.*"

*(step back, nod to judges — invite questions)*

---

---

## TOTAL WORD COUNT: ~485 words | ~3 minutes at 160 wpm

---

## Q&A Preparation

### Q: "How is this different from Epic or Microsoft Azure Health AI?"

> "Epic and Cerner are infrastructure — they store and display data. Azure Health AI is raw cloud compute. **Neither provides a clinician-facing workflow builder with a built-in marketplace.** We are the missing orchestration layer between the raw AI capability and the clinical workflow — and we're the only one with a developer economy built in."

---

### Q: "What about FDA/CE regulatory approval?"

> "ARIA is positioned as **clinical decision support software** — the clinician always makes the final call, it's explicitly in our architecture as the 'human-in-the-loop' principle. This places us in the same regulatory category as clinical calculators, not Class III medical devices. For workflows that do cross into medical device territory, we have a certification pathway on our roadmap — and our Glass Box transparency layer makes audit trails dramatically simpler."

---

### Q: "How do you handle patient data privacy?"

> "ARIA is **HIPAA and GDPR-compliant by design.** All patient data processing happens inside the hospital's own infrastructure on the on-premise deployment. We never store patient data on our servers. On-premise deployment means patient data never leaves the hospital network. We also support full audit logging of every access and every execution."

---

### Q: "What's the evidence that clinicians will actually use this?"

> "The number one complaint from clinicians in every survey is administrative burden and documentation time. Our design is **zero-friction by intention** — the nurse triage workflow literally runs in 3 seconds. We built every workflow to match the real clinical personas, co-designed with the clinical workflows described in HSIL's challenge brief. And our session today with 12 live working workflows is itself our MVP evidence."

---

### Q: "Who's on your team?"

> *(tailor to your actual team)*  
> "Our team brings together clinical knowledge, AI/ML engineering, and product design — which is exactly the skill mix this problem requires. We've built a fully working platform in 48 hours, which gives you a sense of our execution speed."

---

### Q: "What happens if the AI is wrong?"

> "That's exactly why we built the Glass Box and the Human-in-the-Loop principle. **ARIA never decides — it assists.** Every output is a recommendation, transparently sourced. The clinician reviews, overrides, or escalates. And our model cards for every AI node disclose training data, known failure modes, and demographic limitations — because informed clinicians make better decisions than blind ones."

---

## Timing Checkpoints (Practice these)

| Mark | You should be saying... |
|------|------------------------|
| **0:10** | "...that bridge is what we built." |
| **0:30** | "...Seven broken layers. One missing platform." |
| **0:50** | "...exclusively for healthcare." |
| **1:10** | "...The clinician always makes the final call." |
| **1:35** | "...That is the Glass Box in action." |
| **1:55** | "...ARIA runs anywhere." |
| **2:15** | "...everyone has a seat at the table." |
| **2:30** | "...$45 billion market." |
| **2:50** | "...Build. Share. Heal. Thank you." |
