---
theme: default
title: 'ARIA — Build. Share. Heal.'
info: |
  ARIA is the AI workflow platform built exclusively for healthcare.
  Harvard HSIL Hackathon 2026 — Leveraging AI for High-Value Health Systems
highlighter: shiki
drawings:
  persist: false
transition: fade-out
mdc: true
fonts:
  sans: 'Inter'
  serif: 'Space Grotesk'
  mono: 'Fira Code'
  provider: google
colorSchema: dark
---

<style>
:root {
  --aria-blue: #1A56DB;
  --aria-teal: #0D9488;
  --aria-amber: #F59E0B;
  --aria-bg:   #060D1A;
  --aria-bg2:  #0D1B35;
  --aria-text: #F8FAFC;
  --aria-muted:#94A3B8;
}
.slidev-layout {
  background: var(--aria-bg) !important;
  color: var(--aria-text) !important;
  font-family: 'Inter', sans-serif !important;
}
h1,h2,h3,h4 { font-family: 'Space Grotesk', sans-serif !important; }
.pill {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 3px 12px; border-radius: 999px;
  font-size: 0.7rem; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase;
}
.pill-blue  { background:rgba(26,86,219,.18);  color:#60A5FA; border:1px solid rgba(96,165,250,.3); }
.pill-teal  { background:rgba(13,148,136,.18);  color:#2DD4BF; border:1px solid rgba(45,212,191,.3); }
.pill-amber { background:rgba(245,158,11,.18);  color:#FCD34D; border:1px solid rgba(252,211,77,.3); }
.pill-red   { background:rgba(239,68,68,.18);   color:#FCA5A5; border:1px solid rgba(252,165,165,.3); }
.glass-card {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 14px;
  padding: 18px 20px;
  backdrop-filter: blur(12px);
}
.blue-card {
  background: rgba(26,86,219,0.1);
  border: 1px solid rgba(26,86,219,0.3);
  border-radius: 14px;
  padding: 18px 20px;
}
.teal-card {
  background: rgba(13,148,136,0.1);
  border: 1px solid rgba(13,148,136,0.3);
  border-radius: 14px;
  padding: 18px 20px;
}
.glow-blue { text-shadow: 0 0 40px rgba(26,86,219,0.6); }
.node-badge {
  display:inline-flex; align-items:center; gap:6px;
  padding:5px 12px; border-radius:8px; font-size:0.75rem; font-weight:600;
  background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.15);
}
.big-number {
  font-size: 4.5rem; font-weight: 900; line-height: 1;
  font-family: 'Space Grotesk', sans-serif;
  background: linear-gradient(135deg, #60A5FA 0%, #2DD4BF 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.slide-tag {
  font-size:0.65rem; font-weight:700; letter-spacing:0.12em;
  text-transform:uppercase; color:#475569;
}
.arrow-right {
  display:inline-block;color:#0D9488;font-size:1.4rem;margin:0 6px;
}
</style>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 1 — COVER
     Speech time: 0:00–0:10  |  10 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-16 py-12 overflow-hidden">

  <!-- Ambient glows -->
  <div style="position:absolute;top:-15%;right:-5%;width:700px;height:700px;border-radius:50%;background:radial-gradient(circle,rgba(26,86,219,0.22) 0%,transparent 65%);pointer-events:none;"></div>
  <div style="position:absolute;bottom:-20%;left:-8%;width:600px;height:600px;border-radius:50%;background:radial-gradient(circle,rgba(13,148,136,0.18) 0%,transparent 65%);pointer-events:none;"></div>
  <div style="position:absolute;top:40%;left:40%;width:400px;height:400px;border-radius:50%;background:radial-gradient(circle,rgba(245,158,11,0.05) 0%,transparent 70%);pointer-events:none;"></div>

  <!-- Top label -->
  <div class="pill pill-teal mb-10" style="width:fit-content;">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
    Harvard HSIL Hackathon · April 2026
  </div>

  <!-- Main wordmark -->
  <div style="font-size:8.5rem;font-weight:900;line-height:0.9;font-family:'Space Grotesk',sans-serif;background:linear-gradient(130deg,#93C5FD 0%,#60A5FA 25%,#2DD4BF 60%,#34D399 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:-0.04em;">
    ARIA
  </div>

  <!-- Tagline -->
  <div style="font-size:2rem;margin-top:16px;font-weight:300;color:#CBD5E1;letter-spacing:0.02em;">
    <span style="color:#F1F5F9;font-weight:700;">Build.</span>&nbsp;
    <span style="color:#F1F5F9;font-weight:700;">Share.</span>&nbsp;
    <span style="color:#F1F5F9;font-weight:700;">Heal.</span>
  </div>

  <!-- Subtitle -->
  <div style="margin-top:14px;color:#475569;font-size:0.9rem;letter-spacing:0.15em;text-transform:uppercase;font-weight:500;">
    Augmented Real-time Intelligent Assistant for Healthcare
  </div>

  <!-- Divider -->
  <div style="width:80px;height:2px;background:linear-gradient(90deg,#1A56DB,#0D9488);margin-top:32px;border-radius:2px;"></div>

  <!-- Inspired by row -->
  <div style="margin-top:24px;display:flex;gap:16px;align-items:center;flex-wrap:wrap;">
    <span class="slide-tag">Inspired by</span>
    <span class="glass-card" style="padding:6px 14px;font-size:0.78rem;color:#94A3B8;">n8n</span>
    <span style="color:#1E3A5F;font-size:1.2rem;">+</span>
    <span class="glass-card" style="padding:6px 14px;font-size:0.78rem;color:#94A3B8;">HuggingFace</span>
    <span style="color:#1E3A5F;font-size:1.2rem;">+</span>
    <span class="glass-card" style="padding:6px 14px;font-size:0.78rem;color:#94A3B8;">Netflix</span>
    <span style="color:#1E3A5F;font-size:1.2rem;">+</span>
    <span class="glass-card" style="padding:6px 14px;font-size:0.78rem;color:#94A3B8;">Fiverr</span>
    <span style="color:#0D9488;font-size:0.85rem;font-weight:600;">→ for healthcare</span>
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 2 — THE HOOK: THE 3 AM MOMENT
     Speech time: 0:10–0:30  |  20 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-16 py-12 overflow-hidden">

  <div style="position:absolute;top:0;left:0;right:0;bottom:0;background:radial-gradient(ellipse at 30% 50%,rgba(26,86,219,0.12) 0%,transparent 60%);pointer-events:none;"></div>

  <div class="slide-tag mb-4">The Problem</div>

  <div style="font-size:2.8rem;font-weight:800;line-height:1.15;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;max-width:820px;">
    It's 3&nbsp;AM. A&nbsp;patient is deteriorating.<br/>
    <span style="color:#64748B;">The AI that could save them</span><br/>
    <span style="background:linear-gradient(90deg,#60A5FA,#2DD4BF);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">is trapped inside a research paper.</span>
  </div>

  <div style="margin-top:40px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;max-width:820px;">

    <div class="glass-card text-center">
      <div class="big-number" style="font-size:3rem;">350K+</div>
      <div style="color:#94A3B8;font-size:0.8rem;margin-top:6px;">biomedical AI models<br/>on Hugging Face</div>
    </div>

    <div class="glass-card text-center" style="border-color:rgba(239,68,68,0.3);background:rgba(239,68,68,0.06);">
      <div class="big-number" style="font-size:3rem;background:linear-gradient(135deg,#FCA5A5,#F87171);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">≈ 0</div>
      <div style="color:#94A3B8;font-size:0.8rem;margin-top:6px;">integrated into<br/>your hospital workflow</div>
    </div>

    <div class="glass-card text-center">
      <div class="big-number" style="font-size:3rem;">4.5B</div>
      <div style="color:#94A3B8;font-size:0.8rem;margin-top:6px;">people lack access<br/>to skilled clinicians</div>
    </div>

  </div>

  <div style="margin-top:28px;padding:16px 20px;border-left:3px solid #1A56DB;background:rgba(26,86,219,0.06);border-radius:0 10px 10px 0;max-width:820px;">
    <span style="color:#60A5FA;font-weight:600;">The gap is not a technology gap.</span>
    <span style="color:#94A3B8;"> It's a deployment gap. A usability gap. A trust gap.</span>
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 3 — THE 7-LAYER PROBLEM
     Speech time: 0:30–0:50  |  20 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-14 py-10 overflow-hidden">

  <div style="position:absolute;right:0;top:0;bottom:0;width:35%;background:radial-gradient(ellipse at right,rgba(13,148,136,0.07) 0%,transparent 70%);pointer-events:none;"></div>

  <div class="slide-tag mb-3">Root Causes</div>

  <div style="font-size:2rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:24px;">
    Seven layers of failure — stacked against clinicians
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;max-width:900px;">

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">①</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">Awareness Gap</div>
        <div style="color:#64748B;font-size:0.75rem;">Clinicians don't know what AI tools exist</div>
      </div>
    </div>

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">②</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">Complexity Barrier</div>
        <div style="color:#64748B;font-size:0.75rem;">Deploying AI requires a PhD in DevOps</div>
      </div>
    </div>

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">③</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">Time Poverty</div>
        <div style="color:#64748B;font-size:0.75rem;">Clinicians have no bandwidth to adopt new tools</div>
      </div>
    </div>

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">④</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">Fragmented Tools</div>
        <div style="color:#64748B;font-size:0.75rem;">Siloed AI — no unified orchestration layer</div>
      </div>
    </div>

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">⑤</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">Research–Practice Chasm</div>
        <div style="color:#64748B;font-size:0.75rem;">Powerful models never reach patients</div>
      </div>
    </div>

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">⑥</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">No Incentive for Developers</div>
        <div style="color:#64748B;font-size:0.75rem;">No marketplace for healthcare AI work</div>
      </div>
    </div>

    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.2);grid-column:1/3;">
      <span style="color:#F87171;font-size:1.2rem;margin-top:1px;">⑦</span>
      <div>
        <div style="color:#F1F5F9;font-weight:600;font-size:0.85rem;">Interoperability Blindness</div>
        <div style="color:#64748B;font-size:0.75rem;">Tools ignore DICOM, HL7 FHIR, PACS — the standards hospitals actually run on</div>
      </div>
    </div>

  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 4 — THE ARIA VISION
     Speech time: 0:50–1:10  |  20 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-16 py-12 overflow-hidden">

  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(26,86,219,0.15) 0%,transparent 60%);pointer-events:none;"></div>

  <div class="slide-tag mb-4">The Solution</div>

  <div style="font-size:2.4rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:8px;">
    We took the world's best platforms.
  </div>
  <div style="font-size:2.4rem;font-weight:800;font-family:'Space Grotesk',sans-serif;margin-bottom:32px;background:linear-gradient(90deg,#60A5FA,#2DD4BF);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">
    And rebuilt them for healthcare.
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:14px;max-width:920px;margin-bottom:32px;">

    <div class="glass-card" style="text-align:center;">
      <div style="font-size:1.8rem;margin-bottom:8px;">🔗</div>
      <div style="color:#60A5FA;font-weight:700;font-size:0.9rem;">n8n</div>
      <div style="color:#64748B;font-size:0.72rem;margin-top:4px;">Visual workflow<br/>automation</div>
      <div style="margin-top:10px;font-size:0.68rem;color:#0D9488;font-weight:600;">→ Clinical Pipeline Builder</div>
    </div>

    <div class="glass-card" style="text-align:center;">
      <div style="font-size:1.8rem;margin-bottom:8px;">🤖</div>
      <div style="color:#60A5FA;font-weight:700;font-size:0.9rem;">HuggingFace</div>
      <div style="color:#64748B;font-size:0.72rem;margin-top:4px;">Model sharing<br/>& community</div>
      <div style="margin-top:10px;font-size:0.68rem;color:#0D9488;font-weight:600;">→ AI Model Registry</div>
    </div>

    <div class="glass-card" style="text-align:center;">
      <div style="font-size:1.8rem;margin-bottom:8px;">🎬</div>
      <div style="color:#60A5FA;font-weight:700;font-size:0.9rem;">Netflix</div>
      <div style="color:#64748B;font-size:0.72rem;margin-top:4px;">Frictionless content<br/>discovery</div>
      <div style="margin-top:10px;font-size:0.68rem;color:#0D9488;font-weight:600;">→ Workflow Marketplace</div>
    </div>

    <div class="glass-card" style="text-align:center;">
      <div style="font-size:1.8rem;margin-bottom:8px;">💼</div>
      <div style="color:#60A5FA;font-weight:700;font-size:0.9rem;">Fiverr</div>
      <div style="color:#64748B;font-size:0.72rem;margin-top:4px;">Talent on demand<br/>& monetization</div>
      <div style="margin-top:10px;font-size:0.68rem;color:#0D9488;font-weight:600;">→ Developer Economy</div>
    </div>

  </div>

  <!-- The synthesis -->
  <div style="padding:18px 24px;border-radius:14px;background:linear-gradient(135deg,rgba(26,86,219,0.2),rgba(13,148,136,0.2));border:1px solid rgba(96,165,250,0.25);max-width:780px;">
    <div style="font-size:1.15rem;color:#E2E8F0;font-weight:600;line-height:1.5;">
      <span style="color:#2DD4BF;">ARIA</span> is a single unified platform where any clinician can 
      <span style="color:#60A5FA;">build</span>, 
      <span style="color:#60A5FA;">discover</span>, 
      <span style="color:#60A5FA;">share</span>, and 
      <span style="color:#60A5FA;">run</span> AI-powered clinical workflows — 
      <span style="color:#F1F5F9;font-style:italic;">no PhD required.</span>
    </div>
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 5 — THE THREE PILLARS
     Speech time: 1:10–1:35  |  25 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-14 py-10 overflow-hidden">

  <div style="position:absolute;bottom:0;right:0;width:50%;height:50%;background:radial-gradient(ellipse at bottom right,rgba(13,148,136,0.1) 0%,transparent 60%);pointer-events:none;"></div>

  <div class="slide-tag mb-3">Platform Architecture</div>

  <div style="font-size:2.1rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:28px;">
    Three pillars. One cohesive ecosystem.
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;max-width:960px;">

    <!-- Pillar 1: Builder -->
    <div style="border-radius:16px;background:rgba(26,86,219,0.08);border:1px solid rgba(26,86,219,0.3);padding:24px;display:flex;flex-direction:column;gap:12px;">
      <div style="width:44px;height:44px;border-radius:10px;background:rgba(26,86,219,0.25);display:flex;align-items:center;justify-content:center;">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#60A5FA" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 17.5h7M17.5 14v7"/></svg>
      </div>
      <div style="color:#60A5FA;font-weight:700;font-size:1.05rem;">Workflow Builder</div>
      <div style="color:#94A3B8;font-size:0.8rem;line-height:1.6;">Visual drag-and-drop node editor. Connect PyTorch models, LLMs, rule engines, DICOM ops, and FHIR resources into clinical pipelines — visually.</div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:4px;">
        <span class="node-badge" style="font-size:0.65rem;">PyTorch</span>
        <span class="node-badge" style="font-size:0.65rem;">LLM</span>
        <span class="node-badge" style="font-size:0.65rem;">DICOM</span>
        <span class="node-badge" style="font-size:0.65rem;">FHIR</span>
        <span class="node-badge" style="font-size:0.65rem;">XAI</span>
      </div>
    </div>

    <!-- Pillar 2: Marketplace -->
    <div style="border-radius:16px;background:rgba(13,148,136,0.08);border:1px solid rgba(13,148,136,0.3);padding:24px;display:flex;flex-direction:column;gap:12px;">
      <div style="width:44px;height:44px;border-radius:10px;background:rgba(13,148,136,0.25);display:flex;align-items:center;justify-content:center;">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#2DD4BF" stroke-width="2"><path d="M6 2L3 6v14a2 2 0 002 2h14a2 2 0 002-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 01-8 0"/></svg>
      </div>
      <div style="color:#2DD4BF;font-weight:700;font-size:1.05rem;">Clinical Marketplace</div>
      <div style="color:#94A3B8;font-size:0.8rem;line-height:1.6;">Discover, share, and monetize workflows. A hospital in Lyon shares a triage workflow with a clinic in rural Nebraska — with one click.</div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:4px;">
        <span class="node-badge" style="font-size:0.65rem;">Free tier</span>
        <span class="node-badge" style="font-size:0.65rem;">Per-execution</span>
        <span class="node-badge" style="font-size:0.65rem;">Institutional</span>
      </div>
    </div>

    <!-- Pillar 3: Glass Box -->
    <div style="border-radius:16px;background:rgba(245,158,11,0.06);border:1px solid rgba(245,158,11,0.25);padding:24px;display:flex;flex-direction:column;gap:12px;">
      <div style="width:44px;height:44px;border-radius:10px;background:rgba(245,158,11,0.2);display:flex;align-items:center;justify-content:center;">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FCD34D" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
      </div>
      <div style="color:#FCD34D;font-weight:700;font-size:1.05rem;">The Glass Box</div>
      <div style="color:#94A3B8;font-size:0.8rem;line-height:1.6;">Every pipeline is fully transparent. See the code, the reference papers, the model cards, and explainability maps. <em>No black-box medicine. Ever.</em></div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:4px;">
        <span class="node-badge" style="font-size:0.65rem;">GradCAM</span>
        <span class="node-badge" style="font-size:0.65rem;">SHAP</span>
        <span class="node-badge" style="font-size:0.65rem;">Peer-reviewed</span>
      </div>
    </div>

  </div>

  <!-- Human-in-loop footer -->
  <div style="margin-top:20px;display:flex;align-items:center;gap:10px;max-width:960px;padding:12px 20px;border-radius:10px;background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0D9488" stroke-width="2"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
    <span style="color:#64748B;font-size:0.8rem;"><span style="color:#2DD4BF;font-weight:600;">Human-in-the-Loop by design:</span> AI augments. The clinician decides. Always.</span>
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 6 — THE BUILDER IN ACTION (DEMO)
     Speech time: 1:35–1:55  |  20 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-14 py-10 overflow-hidden">

  <div style="position:absolute;left:0;top:0;bottom:0;width:40%;background:radial-gradient(ellipse at left,rgba(26,86,219,0.1) 0%,transparent 70%);pointer-events:none;"></div>

  <div class="slide-tag mb-3">Live Demo — Workflow Builder</div>

  <div style="font-size:1.9rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:24px;">
    Sepsis Early Warning — Built in minutes, not months.
  </div>

  <!-- Pipeline visual mockup -->
  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;max-width:920px;margin-bottom:24px;">

    <div style="padding:12px 16px;border-radius:12px;background:rgba(99,102,241,0.15);border:1px solid rgba(99,102,241,0.35);text-align:center;min-width:130px;">
      <div style="font-size:0.62rem;color:#A5B4FC;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:4px;">HL7 FHIR</div>
      <div style="color:#E0E7FF;font-weight:600;font-size:0.8rem;">Patient Data In</div>
    </div>

    <div style="color:#334155;font-size:1.4rem;">→</div>

    <div style="padding:12px 16px;border-radius:12px;background:rgba(139,92,246,0.15);border:1px solid rgba(139,92,246,0.35);text-align:center;min-width:130px;">
      <div style="font-size:0.62rem;color:#C4B5FD;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:4px;">LLM Node</div>
      <div style="color:#EDE9FE;font-weight:600;font-size:0.8rem;">Clinical Context</div>
      <div style="font-size:0.65rem;color:#7C3AED;margin-top:3px;">anthropic ·</div>
    </div>

    <div style="display:flex;flex-direction:column;gap:8px;align-items:center;">
      <div style="color:#334155;font-size:0.9rem;">↗</div>
      <div style="color:#64748B;font-size:0.65rem;">parallel</div>
      <div style="color:#334155;font-size:0.9rem;">↘</div>
    </div>

    <div style="display:flex;flex-direction:column;gap:8px;">
      <div style="padding:10px 14px;border-radius:10px;background:rgba(239,68,68,0.12);border:1px solid rgba(239,68,68,0.3);text-align:center;min-width:130px;">
        <div style="font-size:0.62rem;color:#FCA5A5;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:3px;">Rule Engine</div>
        <div style="color:#FEE2E2;font-weight:600;font-size:0.78rem;">qSOFA Scoring</div>
      </div>
      <div style="padding:10px 14px;border-radius:10px;background:rgba(59,130,246,0.12);border:1px solid rgba(59,130,246,0.3);text-align:center;min-width:130px;">
        <div style="font-size:0.62rem;color:#93C5FD;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:3px;">sklearn Model</div>
        <div style="color:#DBEAFE;font-weight:600;font-size:0.78rem;">Sepsis Risk Score</div>
      </div>
    </div>

    <div style="color:#334155;font-size:1.4rem;">→</div>

    <div style="padding:12px 16px;border-radius:12px;background:rgba(13,148,136,0.15);border:1px solid rgba(13,148,136,0.4);text-align:center;min-width:130px;">
      <div style="font-size:0.62rem;color:#2DD4BF;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:4px;">LLM Synthesis</div>
      <div style="color:#CCFBF1;font-weight:600;font-size:0.8rem;">Clinical Report</div>
      <div style="font-size:0.65rem;color:#0D9488;margin-top:3px;">multi-modal ·</div>
    </div>

    <div style="color:#334155;font-size:1.4rem;">→</div>

    <div style="padding:12px 16px;border-radius:12px;background:rgba(34,197,94,0.12);border:1px solid rgba(34,197,94,0.3);text-align:center;min-width:110px;">
      <div style="font-size:0.62rem;color:#86EFAC;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:4px;">Alert</div>
      <div style="color:#DCFCE7;font-weight:600;font-size:0.8rem;">Clinician</div>
    </div>

  </div>

  <!-- Result sample -->
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:12px;max-width:780px;">
    <div class="glass-card" style="text-align:center;padding:14px;">
      <div style="color:#2DD4BF;font-weight:700;font-size:0.85rem;">✓ Running</div>
      <div style="color:#64748B;font-size:0.7rem;margin-top:3px;">Status</div>
    </div>
    <div class="glass-card" style="text-align:center;padding:14px;">
      <div style="color:#60A5FA;font-weight:700;font-size:0.85rem;">5 nodes</div>
      <div style="color:#64748B;font-size:0.7rem;margin-top:3px;">Pipeline depth</div>
    </div>
    <div class="glass-card" style="text-align:center;padding:14px;">
      <div style="color:#FCD34D;font-weight:700;font-size:0.85rem;">anthropic</div>
      <div style="color:#64748B;font-size:0.7rem;margin-top:3px;">LLM provider</div>
    </div>
    <div class="glass-card" style="text-align:center;padding:14px;">
      <div style="color:#34D399;font-weight:700;font-size:0.85rem;">&lt; 3s</div>
      <div style="color:#64748B;font-size:0.7rem;margin-top:3px;">End-to-end</div>
    </div>
  </div>

  <div style="margin-top:18px;font-size:0.8rem;color:#475569;font-style:italic;">
    ↑ This pipeline is live and executable at localhost:3000 right now.
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 7 — THE MARKETPLACE + WHAT'S LIVE TODAY
     Speech time: 1:55–2:15  |  20 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-14 py-10 overflow-hidden">

  <div style="position:absolute;top:0;right:0;width:55%;height:100%;background:radial-gradient(ellipse at top right,rgba(13,148,136,0.1) 0%,transparent 60%);pointer-events:none;"></div>

  <div class="slide-tag mb-3">Demo — It Works Today</div>

  <div style="font-size:2rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:24px;">
    12 clinical workflows. 6 specialties.<br/>
    <span style="background:linear-gradient(90deg,#2DD4BF,#60A5FA);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">Running right now.</span>
  </div>

  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;max-width:880px;margin-bottom:20px;">

    <div class="glass-card" style="padding:14px 16px;">
      <div class="pill pill-blue" style="margin-bottom:8px;font-size:0.6rem;">Radiology</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Chest X-Ray AI Pre-Screening</div>
      <div style="color:#475569;font-size:0.7rem;margin-top:4px;">DenseNet-121 · GradCAM · LLM report</div>
    </div>

    <div class="glass-card" style="padding:14px 16px;">
      <div class="pill pill-teal" style="margin-bottom:8px;font-size:0.6rem;">Pathology</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">WSI Pathology Slide Analyser</div>
      <div style="color:#475569;font-size:0.7rem;margin-top:4px;">ResNet-50 · CLAM · CAP report</div>
    </div>

    <div class="glass-card" style="padding:14px 16px;">
      <div class="pill pill-red" style="margin-bottom:8px;font-size:0.6rem;">Emergency</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Sepsis Early Warning</div>
      <div style="color:#475569;font-size:0.7rem;margin-top:4px;">qSOFA · sklearn · 3-branch parallel LLM</div>
    </div>

    <div class="glass-card" style="padding:14px 16px;">
      <div class="pill pill-blue" style="margin-bottom:8px;font-size:0.6rem;">Ophthalmology</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Diabetic Retinopathy</div>
      <div style="color:#475569;font-size:0.7rem;margin-top:4px;">Retinal grading · OCT · clinical note</div>
    </div>

    <div class="glass-card" style="padding:14px 16px;">
      <div class="pill pill-amber" style="margin-bottom:8px;font-size:0.6rem;">Clinical AI</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">4-Step Reasoning Chain</div>
      <div style="color:#475569;font-size:0.7rem;margin-top:4px;">Sequential LLM · diff dx · mgmt plan</div>
    </div>

    <div class="glass-card" style="padding:14px 16px;">
      <div class="pill pill-teal" style="margin-bottom:8px;font-size:0.6rem;">Nursing</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Triage Flag + Handover</div>
      <div style="color:#475569;font-size:0.7rem;margin-top:4px;">NEWS2 · rule engine · shift summary</div>
    </div>

  </div>

  <!-- LiteLLM multi-provider -->
  <div style="padding:14px 20px;border-radius:12px;background:rgba(13,148,136,0.08);border:1px solid rgba(13,148,136,0.2);max-width:880px;display:flex;align-items:center;gap:16px;">
    <div>
      <div style="color:#2DD4BF;font-weight:700;font-size:0.85rem;">Provider-agnostic via LiteLLM</div>
      <div style="color:#475569;font-size:0.75rem;margin-top:2px;">Swap models with one env var: anthropic · openai · ollama · groq · together · gemini</div>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-left:auto;">
      <span class="node-badge" style="font-size:0.65rem;">On-premise</span>
      <span class="node-badge" style="font-size:0.65rem;">Cloud</span>
      <span class="node-badge" style="font-size:0.65rem;">Air-gapped</span>
    </div>
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 8 — WHO IT'S FOR (PERSONAS)
     Speech time: 2:15–2:30  |  15 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-14 py-10 overflow-hidden">

  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 80%,rgba(26,86,219,0.1) 0%,transparent 60%);pointer-events:none;"></div>

  <div class="slide-tag mb-3">Impact</div>

  <div style="font-size:2rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:24px;">
    From the floor nurse to the AI researcher —<br/>
    <span style="color:#2DD4BF;">everyone has a seat at the table.</span>
  </div>

  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;max-width:920px;">

    <div class="glass-card" style="padding:14px;">
      <div style="font-size:1.5rem;margin-bottom:6px;">👩‍⚕️</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Dr. Sarah</div>
      <div style="color:#94A3B8;font-size:0.7rem;">Radiologist</div>
      <div style="color:#60A5FA;font-size:0.7rem;margin-top:8px;">Pre-screens 200 scans/day with AI-drafted reports</div>
    </div>

    <div class="glass-card" style="padding:14px;">
      <div style="font-size:1.5rem;margin-bottom:6px;">🏥</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">James</div>
      <div style="color:#94A3B8;font-size:0.7rem;">ER Nurse</div>
      <div style="color:#60A5FA;font-size:0.7rem;margin-top:8px;">Automated triage scoring and shift handover notes</div>
    </div>

    <div class="glass-card" style="padding:14px;">
      <div style="font-size:1.5rem;margin-bottom:6px;">🔬</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Dr. Chen</div>
      <div style="color:#94A3B8;font-size:0.7rem;">Pathologist</div>
      <div style="color:#60A5FA;font-size:0.7rem;margin-top:8px;">WSI slide analysis clears backlog in hours</div>
    </div>

    <div class="glass-card" style="padding:14px;">
      <div style="font-size:1.5rem;margin-bottom:6px;">💡</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;">Alex</div>
      <div style="color:#94A3B8;font-size:0.7rem;">AI Researcher</div>
      <div style="color:#60A5FA;font-size:0.7rem;margin-top:8px;">Publishes trained models, earns from clinical adoption</div>
    </div>

  </div>

  <!-- Three-way value prop -->
  <div style="margin-top:20px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;max-width:920px;">

    <div style="padding:14px 16px;border-radius:12px;border-top:3px solid #1A56DB;background:rgba(26,86,219,0.06);">
      <div style="color:#60A5FA;font-weight:700;font-size:0.85rem;margin-bottom:4px;">For Clinicians</div>
      <div style="color:#64748B;font-size:0.75rem;">Less admin. More patient time. AI that speaks clinical language.</div>
    </div>

    <div style="padding:14px 16px;border-radius:12px;border-top:3px solid #0D9488;background:rgba(13,148,136,0.06);">
      <div style="color:#2DD4BF;font-weight:700;font-size:0.85rem;margin-bottom:4px;">For Hospitals</div>
      <div style="color:#64748B;font-size:0.75rem;">Deploy AI in hours. Full audit trail. On-premise or cloud.</div>
    </div>

    <div style="padding:14px 16px;border-radius:12px;border-top:3px solid #F59E0B;background:rgba(245,158,11,0.06);">
      <div style="color:#FCD34D;font-weight:700;font-size:0.85rem;margin-bottom:4px;">For Developers</div>
      <div style="color:#64748B;font-size:0.75rem;">Publish pipelines. Earn commissions. Reach 10,000 clinicians.</div>
    </div>

  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 9 — BUSINESS MODEL & MARKET
     Speech time: 2:30–2:50  |  20 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-14 py-10 overflow-hidden">

  <div style="position:absolute;right:-5%;top:10%;width:500px;height:500px;border-radius:50%;background:radial-gradient(circle,rgba(245,158,11,0.08) 0%,transparent 65%);pointer-events:none;"></div>

  <div class="slide-tag mb-3">Business Model</div>

  <div style="font-size:2rem;font-weight:800;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:24px;">
    A marketplace that aligns all incentives.<br/>
    <span style="color:#FCD34D;">The developer gets paid.</span>
    <span style="color:#94A3B8;"> The hospital saves.</span>
    <span style="color:#2DD4BF;"> Patients benefit.</span>
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;max-width:860px;margin-bottom:20px;">

    <div style="border-radius:14px;border:1px solid rgba(255,255,255,0.1);background:rgba(255,255,255,0.03);padding:20px;">
      <div style="color:#E2E8F0;font-weight:700;font-size:0.95rem;margin-bottom:12px;">Revenue Streams</div>
      <div style="display:flex;flex-direction:column;gap:10px;">
        <div style="display:flex;align-items:center;gap:10px;">
          <div style="width:8px;height:8px;border-radius:50%;background:#60A5FA;flex-shrink:0;"></div>
          <div>
            <span style="color:#E2E8F0;font-size:0.82rem;font-weight:600;">SaaS Subscriptions</span>
            <span style="color:#475569;font-size:0.75rem;"> — Hospital tier, per-seat</span>
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:10px;">
          <div style="width:8px;height:8px;border-radius:50%;background:#2DD4BF;flex-shrink:0;"></div>
          <div>
            <span style="color:#E2E8F0;font-size:0.82rem;font-weight:600;">Marketplace Commission</span>
            <span style="color:#475569;font-size:0.75rem;"> — 20% on paid workflow sales</span>
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:10px;">
          <div style="width:8px;height:8px;border-radius:50%;background:#FCD34D;flex-shrink:0;"></div>
          <div>
            <span style="color:#E2E8F0;font-size:0.82rem;font-weight:600;">Per-Execution Credits</span>
            <span style="color:#475569;font-size:0.75rem;"> — Usage-based compute billing</span>
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:10px;">
          <div style="width:8px;height:8px;border-radius:50%;background:#A78BFA;flex-shrink:0;"></div>
          <div>
            <span style="color:#E2E8F0;font-size:0.82rem;font-weight:600;">Enterprise On-Premise</span>
            <span style="color:#475569;font-size:0.75rem;"> — Institutional license + support</span>
          </div>
        </div>
      </div>
    </div>

    <div style="border-radius:14px;border:1px solid rgba(255,255,255,0.1);background:rgba(255,255,255,0.03);padding:20px;">
      <div style="color:#E2E8F0;font-weight:700;font-size:0.95rem;margin-bottom:12px;">Market Opportunity</div>
      <div style="display:flex;flex-direction:column;gap:12px;">
        <div>
          <div class="big-number" style="font-size:2.2rem;">$45B</div>
          <div style="color:#64748B;font-size:0.72rem;">AI in Healthcare market by 2026</div>
        </div>
        <div>
          <div class="big-number" style="font-size:2.2rem;">3.5M</div>
          <div style="color:#64748B;font-size:0.72rem;">Active AI researchers in biomedicine</div>
        </div>
        <div>
          <div class="big-number" style="font-size:2.2rem;">50K+</div>
          <div style="color:#64748B;font-size:0.72rem;">Hospitals globally — potential customers</div>
        </div>
      </div>
    </div>

  </div>

  <!-- Compliance note -->
  <div style="display:flex;align-items:center;gap:10px;max-width:860px;padding:10px 16px;border-radius:8px;background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#2DD4BF" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
    <span style="color:#64748B;font-size:0.75rem;"><span style="color:#2DD4BF;font-weight:600;">Security-first:</span> HIPAA/GDPR-compliant by design. Full audit logs. On-premise deployable. End-to-end encrypted.</span>
  </div>

</div>

---
layout: none
background: '#060D1A'
---

<!-- ═══════════════════════════════════════════════════════════
     SLIDE 10 — THE VISION & CALL TO ACTION
     Speech time: 2:50–3:00  |  10 seconds
     ═══════════════════════════════════════════════════════════ -->

<div class="relative w-full h-full flex flex-col justify-center px-16 py-12 overflow-hidden">

  <!-- Large background glow -->
  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(26,86,219,0.2) 0%,rgba(13,148,136,0.1) 40%,transparent 70%);pointer-events:none;"></div>

  <div class="slide-tag mb-6">Our Vision</div>

  <!-- Quote-style headline -->
  <div style="font-size:2.6rem;font-weight:900;line-height:1.2;font-family:'Space Grotesk',sans-serif;color:#F1F5F9;margin-bottom:12px;max-width:820px;">
    The world's most advanced AI researchers,<br/>
    <span style="background:linear-gradient(135deg,#60A5FA,#2DD4BF);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">living in every clinician's pocket.</span>
  </div>

  <div style="font-size:1rem;color:#64748B;margin-bottom:40px;max-width:620px;line-height:1.6;">
    A global clinical commons — where a life-saving triage workflow built in Lyon tonight can be running in rural Nebraska by morning.
  </div>

  <!-- Roadmap -->
  <div style="display:flex;align-items:stretch;gap:0;max-width:820px;margin-bottom:36px;">

    <div style="flex:1;padding:16px 20px;border-radius:12px 0 0 12px;background:rgba(26,86,219,0.15);border:1px solid rgba(26,86,219,0.35);">
      <div class="pill pill-blue" style="margin-bottom:10px;font-size:0.58rem;">Today</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;line-height:1.5;">12 clinical workflows<br/>6 specialties · LiteLLM<br/>Full marketplace + builder</div>
    </div>

    <div style="width:1px;background:rgba(255,255,255,0.06);"></div>

    <div style="flex:1;padding:16px 20px;background:rgba(13,148,136,0.1);border-top:1px solid rgba(13,148,136,0.3);border-bottom:1px solid rgba(13,148,136,0.3);">
      <div class="pill pill-teal" style="margin-bottom:10px;font-size:0.58rem;">6 Months</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;line-height:1.5;">DICOM + FHIR live<br/>Celery real-time exec<br/>100+ community workflows</div>
    </div>

    <div style="width:1px;background:rgba(255,255,255,0.06);"></div>

    <div style="flex:1;padding:16px 20px;border-radius:0 12px 12px 0;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);">
      <div class="pill pill-amber" style="margin-bottom:10px;font-size:0.58rem;">12 Months</div>
      <div style="color:#E2E8F0;font-weight:600;font-size:0.82rem;line-height:1.5;">Pilot hospitals<br/>Regulatory pathway<br/>Developer marketplace live</div>
    </div>

  </div>

  <!-- Final CTA -->
  <div style="display:flex;align-items:center;gap:20px;">
    <div style="padding:14px 32px;border-radius:12px;background:linear-gradient(135deg,#1A56DB,#0D9488);font-weight:700;font-size:1rem;color:white;letter-spacing:0.02em;">
      aria.health
    </div>
    <div style="color:#475569;font-size:0.85rem;">
      <span style="color:#E2E8F0;font-weight:600;">demo@aria.health</span> · password123<br/>
      <span style="color:#2DD4BF;">localhost:3000</span> — live right now
    </div>
    <div style="margin-left:auto;text-align:right;">
      <div style="font-size:1.8rem;font-weight:900;background:linear-gradient(135deg,#60A5FA,#2DD4BF);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-family:'Space Grotesk',sans-serif;">ARIA</div>
      <div style="color:#334155;font-size:0.7rem;font-weight:600;letter-spacing:0.1em;text-transform:uppercase;">Build. Share. Heal.</div>
    </div>
  </div>

</div>
