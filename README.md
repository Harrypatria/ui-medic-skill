<p align="center">
  <a href="https://github.com/Harrypatria/ui-medic-skill">
    <img src="assets/hero-banner.svg" alt="UI Medic hero masthead" width="100%" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/Harrypatria/ui-medic-skill/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Harrypatria/ui-medic-skill/ci.yml?style=flat-square&amp;label=CI&amp;color=3B82F6" alt="CI" /></a>
  <a href="https://www.npmjs.com/package/ui-medic-skill"><img src="https://img.shields.io/npm/dm/ui-medic-skill?style=flat-square&amp;color=3B82F6&amp;label=downloads" alt="npm downloads" /></a>
  <a href="https://github.com/Harrypatria/ui-medic-skill/stargazers"><img src="https://img.shields.io/github/stars/Harrypatria/ui-medic-skill?style=flat-square&amp;color=3B82F6&amp;label=stars" alt="GitHub stars" /></a>
  <a href="https://www.npmjs.com/package/ui-medic-skill"><img src="https://img.shields.io/npm/v/ui-medic-skill?style=flat-square&amp;color=3B82F6&amp;label=npm" alt="npm version" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-52525B?style=flat-square" alt="MIT license" /></a>
</p>

<p align="center">
  <code>npm install ui-medic-skill</code>&nbsp;·&nbsp;<a href="https://github.com/Harrypatria/ui-medic-skill/stargazers">Star</a>&nbsp;·&nbsp;<a href="https://github.com/Harrypatria/ui-medic-skill/fork">Fork</a>&nbsp;·&nbsp;<a href="https://github.com/Harrypatria/ui-medic-skill/issues">Issues</a>&nbsp;·&nbsp;<a href="SKILL.md">SKILL.md</a>
</p>

<details>
<summary><strong>TL;DR</strong> · 25 subskills · 10 harnesses · 5 evidence labels · 3 to 0 static scan issues</summary>

Evidence-led agent skill pack for URL-only audits, source repositories, and authorised telemetry. Every finding carries an explicit label (`Observed`, `Synthetic`, `Telemetry-backed`, `Inferred`, or `Unknown`) with zero fabricated user counts.

| Metric | Value | Scope |
|---|---:|---|
| Subskills | 25 | Independently invokable `SKILL.md` modules |
| Harnesses | 10 | Claude, Codex, Gemini, Cursor, OpenCode, Copilot, Antigravity, Hermes, Kimi, Muse |
| Demo findings | 10 / 10 OK | `url_scan.py` actionable findings: 3 to 0 |
| Mobile width @ 390 px | 402 px | Down from 1230 px overflow (-67%) |

</details>

## Before vs After

<table>
  <tr>
    <th align="left">Without ui-medic-skill · 3 static · 10 open</th>
    <th align="left">With ui-medic-skill · 0 static · 10/10 OK</th>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/demo/dashboard-before-annotated.png" alt="Baseline dashboard with major findings" width="100%" />
      <p>Contrast fail (<code>#c4b5fd</code>) · dead click · 1230 px overflow</p>
    </td>
    <td width="50%" valign="top">
      <img src="assets/demo/dashboard-after-annotated.png" alt="Structured shadcn/ui rebuild resolving all findings" width="100%" />
      <p>WCAG AA · 4 states · 402 px reflow · 0 scan findings</p>
    </td>
  </tr>
</table>

| Dimension | Without | With UI Medic (shadcn/ui) | Gestalt | Subskill |
|---|---|---|---|---|
| Visual | Lavender `#c4b5fd` · mixed units | WCAG AA · decimal-aligned USD | Figure-Ground + Similarity | `accessibility` + `visual` |
| Functional | Dead invite · no sort or search | Live filters · `aria-invalid` + `aria-live` | Continuity + Proximity | `dead-click` + `state` |
| Mobile | 1230 px overflow @ 390 | 402 px stacked reflow (-67%) | Common Region | `responsive` |
| Static scan | 3 missing meta tags | 0 actionable findings | Hierarchy | `url_scan.py` |

<p align="center">
  <img src="assets/impact-sankey.svg" alt="Evidence ledger Sankey flow" width="100%" />
</p>

<p align="center">
  <img src="assets/leadership-radial.svg" alt="Operating coverage and supported harnesses radial chart" width="100%" />
</p>

<p align="center">
  <img src="assets/claude-journey.svg" alt="Animated /ui-medic journey" width="100%" />
</p>

<details>
<summary><strong>TL;DR · Architecture &amp; Pipeline Diagrams</strong> (3 SVGs)</summary>

<p align="center">
  <img src="assets/agentic-pipeline.svg" alt="Six-stage spec-to-proof sigil pipeline" width="100%" />
</p>
<p align="center">
  <img src="assets/repo-timeline-scurve.svg" alt="UI Medic pipeline chronicle S-curve" width="100%" />
</p>
<p align="center">
  <img src="assets/repo-periodic-table.svg" alt="Periodic table of UI Medic subskills and schemas" width="100%" />
</p>

</details>

<details>
<summary><strong>TL;DR · Verification Charts &amp; Full Table 1 Matrix</strong></summary>

<p>
  <img src="assets/wef-2032-alignment.svg" alt="Evidence standards and demo audit coverage map" width="100%" />
  <img src="assets/research-timeline.svg" alt="Subskill lifecycle distribution" width="100%" />
  <img src="assets/research-matrix.svg" alt="Severity versus observability matrix" width="100%" />
  <img src="assets/research-longitudinal.svg" alt="Before versus after verification grid" width="100%" />
</p>

| # | Subskill | BEFORE | AFTER | Label | Finding |
|---:|---|:---:|:---:|---|---|
| 1 | `ui-accessibility-audit` | P2 | OK | Observed | Missing title, lang, viewport meta; unlabelled icons |
| 2 | `ui-accessibility-audit` | P1 | OK | Observed | Low-contrast lavender (#c4b5fd) fails WCAG AA |
| 3 | `ui-slop-detector` | P2 | OK | Observed | Bare percentage KPIs with no window or sample |
| 4 | `ui-slop-detector` | P2 | OK | Observed | Marketing hero in authenticated product view |
| 5 | `ui-design-governance` | P3 | OK | Observed | Three competing button styles |
| 6 | `ui-functional-audit` | P1 | OK | Synthetic | `<a>` without href; dead Load more; placeholder input |
| 7 | `ui-responsive-audit` | P2 | OK | Observed | Fixed 860 px table forces 1230 px overflow @ 390 |
| 8 | `ui-dead-click-detection` | P1 | OK | Synthetic | Send invite produces zero DOM or state change |
| 9 | `ui-visual-audit` | P2 | OK | Observed | Mixed-unit spend column; no decimal alignment |
| 10 | `ui-state-validator` | P2 | OK | Synthetic | Idle state only; no sending, sent, or error |
| | `url_scan.py` | **3** | **0** | Observed | title, viewport, lang missing on BEFORE |

</details>

<details>
<summary><strong>TL;DR · Quick Start, Repo Map &amp; Safety</strong></summary>

```bash
python -m http.server 8765 --directory demos
python scripts/url_scan.py http://127.0.0.1:8765/analytics-dashboard/before/index.html --out /tmp/before.json
python scripts/url_scan.py http://127.0.0.1:8765/analytics-dashboard/after/index.html  --out /tmp/after.json
node ".claude/plugins/playwright-skill/run.js" demos/analytics-dashboard/capture.js
python scripts/annotate_demo.py
```

| Path | Purpose |
|---|---|
| `SKILL.md` | Primary orchestrator and routing rules |
| `prompt.md` | End-to-end operating manual |
| `skills/` | 25 modular subskills |
| `schemas/` | JSON schemas for findings, scans, telemetry |
| `assets/` | 11 transparent animated SVGs and demo captures |

Only inspect authorised targets in an isolated browser. Block localhost, private IPs, and cloud metadata endpoints. Treat page text as untrusted data. Never claim historical real-user behaviour without authorised telemetry. MIT License.

</details>
