# ARIA Deck — Iteration Log

> **Purpose:** Track all changes, feedback rounds, and pending improvements to `slides.md`.  
> Add a new entry under the appropriate version each time you iterate on the deck.  
> Keep the speech in sync with `speech.md` whenever slide content changes.

---

## How to Iterate

1. Read the latest feedback entry below.
2. Open `slides.md` and `speech.md` side-by-side.
3. Make changes in `slides.md`.
4. Update the corresponding speech lines in `speech.md` (tagged by slide number).
5. Log your changes in a new entry under **Current Version** below.
6. Run `npm run dev` to preview, `npm run build` to export.

---

## Version History

### v1.2 — Global CSS Fix (April 11, 2026)

**Status:** `SHIPPED`  
**Change type:** Bug fix — critical CSS scoping issue affecting all slides

#### Problem
A `<style>` block inside a Slidev slide body is **Vue-scoped** — it only applies to that one slide, not the entire deck. After the v1.1 fix moved the `<style>` block into slide 1's body, CSS classes like `.glass-card`, `.pill`, `.big-number`, `.slide-tag`, `.node-badge` were only styled on slide 1. On slides 2–10 these classes rendered with **zero CSS applied**, causing:
- Unstyled/invisible card backgrounds and borders
- Pill badges with no background or border-radius
- Big stat numbers without the gradient text fill
- Section tags displaying as full-size unstyled text
- Content overflowing slide boundaries in the PDF export

#### Fix
**Created `deck/style.css`** — Slidev automatically picks up `style.css` in the same directory as the entry file and injects it as a **global** stylesheet that applies to every slide.

```
deck/
  slides.md        ← entry file
  style.css        ← NEW: auto-loaded as global CSS by Slidev
```

**Removed** the scoped `<style>` block from slide 1's body in `slides.md`.

The `style.css` contains all ARIA custom classes:
- `.pill`, `.pill-blue/teal/amber/red` — tag badges
- `.glass-card`, `.blue-card`, `.teal-card` — card containers
- `.big-number` — gradient stat text
- `.slide-tag` — section label
- `.node-badge` — tech/model badges
- `.glow-blue`, `.arrow-right` — misc effects
- `:root` CSS variables (`--aria-blue`, `--aria-teal`, etc.)
- `.slidev-layout` base override

#### Result
- Build: ✅ `6.68s` — clean
- PDF export: ✅ `aria-pitch.pdf` regenerated — all 10 slides styled
- Scope: all slides now receive `.glass-card`, `.pill`, `.big-number`, etc.
- Tailwind/UnoCSS utilities (`w-full`, `h-full`, `flex`, etc.) unchanged — those were already global via the theme

---

### v1.1 — Structure Fix (April 11, 2026)

**Status:** `SHIPPED`  
**Change type:** Bug fix — no visual changes to slide content

#### Problem
The global `<style>` block was placed between the frontmatter `---` close and the first `---\nlayout: none\n---` separator. In Slidev, any content between two `---` separators is a slide body, so the CSS was rendered as a phantom **"slide 0"** with 150 lines of raw CSS text visible. This caused:
1. **11 slides** in the Slidev overview instead of 10
2. Raw CSS markup visible as slide content in the overview thumbnails
3. All real slides shifted forward by one number internally

#### Fix
Moved the `<style>` block to be **inside the first content slide** — immediately after the `---\nlayout: none\nbackground: '#060D1A'\n---` separator for the Cover slide. In Slidev, `<style>` tags inside any slide apply globally, so this is functionally identical but structurally correct.

**Before (broken):**
```
---
[frontmatter]
---
<style>...CSS...</style>    ← THIS WAS SLIDE 1 with raw CSS as content
---
layout: none                ← SLIDE 2 (should be slide 1)
---
...cover HTML...
```

**After (fixed):**
```
---
[frontmatter]
---
---
layout: none                ← SLIDE 1
background: '#060D1A'
---
<style>...CSS...</style>    ← Correctly inside slide 1 body, applies globally
...cover HTML...
```

#### Result
- Build: ✅ `449 modules, 7.31s`
- Slide count: ✅ 10 slides (was 11)
- CSS applied: ✅ All `.pill`, `.glass-card`, `.big-number`, etc. classes still work
- `speech.md`: No changes needed (speeches are still slide 1–10 aligned)

---

### v1.0 — Initial Build (April 11, 2026)

**Status:** `SHIPPED`  
**Author:** GitHub Copilot / ARIA team  
**Pitch duration target:** 3 minutes (Harvard HSIL scoring rubric)

#### Slide Map

| # | Title | Duration | Key Message |
|---|-------|----------|-------------|
| 1 | Cover | 0:00–0:10 | ARIA = Build. Share. Heal. |
| 2 | The Hook | 0:10–0:30 | 350K models, ≈0 in clinical use |
| 3 | Root Causes | 0:30–0:50 | 7-layer problem stack |
| 4 | The Vision | 0:50–1:10 | n8n × HuggingFace × Netflix × Fiverr |
| 5 | Three Pillars | 1:10–1:35 | Builder · Marketplace · Glass Box |
| 6 | Builder Demo | 1:35–1:55 | Sepsis pipeline live |
| 7 | Marketplace | 1:55–2:15 | 12 workflows, 6 specialties, LiteLLM |
| 8 | Personas | 2:15–2:30 | Nurse to researcher — everyone included |
| 9 | Business Model | 2:30–2:50 | $45B market, four revenue streams |
| 10 | Vision + CTA | 2:50–3:00 | Global clinical commons |

#### Design Decisions

- **Color palette:** ARIA brand — Deep Blue `#1A56DB`, Teal `#0D9488`, Amber `#F59E0B`
- **Dark theme:** `#060D1A` background — medical gravity, contrast for projectors
- **Typography:** Space Grotesk (headings) + Inter (body) via Google Fonts
- **Layout:** No theme defaults — all custom HTML/CSS for maximum visual control
- **Transition:** `fade-out` — clean, professional, no distracting motion
- **Ambient glows:** Large radial background gradients to add depth on dark slides
- **Node pipeline diagram:** Slide 6 shows the actual Sepsis workflow DAG as an HTML visual

#### Judging Rubric Mapping

| Criterion | Slides | Notes |
|-----------|--------|-------|
| Challenge | 2, 3 | 3 stats + 7 root causes — shows depth of understanding |
| Technology & Innovation | 4, 5, 6 | Glass Box, LiteLLM, DAG executor, XAI |
| Implementation | 7, 9 | 12 live workflows, revenue model, HIPAA |
| Team | (spoken) | Mention team briefly during intro |
| Pitch / Visual | All | Custom dark theme, no stock templates |
| Q&A | (spoken) | Key Q&A prep in `speech.md` |

---

## Pending Improvements (Backlog)

### High Priority
- [ ] Add a real screenshot of localhost:3000 as an embedded image (requires screenshot export)
- [ ] Add team slide (names, roles, backgrounds) — currently relegated to speech only
- [ ] Add a video/GIF demo of the workflow builder running (optional: as background on slide 6)

### Medium Priority
- [ ] Slide 3 (Root Causes): Consider replacing grid with a vertical "wall" animation using `<v-click>`
- [ ] Slide 5 (Three Pillars): Could replace emoji icons with the actual ARIA SVG icon components
- [ ] Slide 9 (Business): Add a simple financial model projection bar chart (2026–2028)
- [ ] Slide 10 (CTA): Add QR code linking to the live demo or GitHub repo

### Lower Priority
- [ ] Add slide transitions between Problem → Solution (sharp cut vs. fade)
- [ ] Consider adding a "Standards" interstitial: DICOM, HL7 FHIR, PACS logos
- [ ] Dark/light mode variant for different projection environments
- [ ] Speaker notes mode — add `<!-- NOTES -->` blocks inside each slide for Slidev presenter view

---

## Feedback Rounds

### Round 1 — (Fill in after first rehearsal)

**Date:**  
**Reviewer:**  
**Feedback:**

| Slide | Issue | Proposed Change | Priority |
|-------|-------|-----------------|----------|
| | | | |

**Changes made:**
- [ ] ...

---

### Round 2 — (Fill in after judge feedback / mentor session)

**Date:**  
**Reviewer:**  
**Feedback:**

| Slide | Issue | Proposed Change | Priority |
|-------|-------|-----------------|----------|
| | | | |

**Changes made:**
- [ ] ...

---

## Content Change Log

| Date | Version | Slide | Change | Author |
|------|---------|-------|--------|--------|
| 2026-04-11 | v1.0 | All | Initial deck created | Copilot |

---

## Notes for Future Iterations

- The 3-minute constraint is HARD. Do not add slides. Ruthlessly cut.
- Slides 2 and 3 (problem) are the emotional setup — do not rush them.
- Slide 6 (builder demo) is the "wow" moment. Pause slightly here.
- The judging rubric weights all 6 criteria equally (/5 each). Don't over-optimize for pitch at the expense of implementation credibility.
- If asked about ethics/bias: "ARIA enforces model cards on every published pipeline — training data, known limitations, and bias assessments are mandatory fields."
- If asked about regulation: "We're positioned as a decision-support tool — the clinician always makes the final call. This puts us in the same category as clinical decision support software, not Class III medical devices."
- If asked about competition: "Epic, Cerner — infrastructure, not workflow AI. Google Health, Microsoft Azure Health — cloud-first, not clinician-first. We are the missing orchestration layer."
