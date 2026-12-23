---
name: ui-medic-known-limitations
description: What UI Medic cannot do today, and why. Keeps claims honest.
---

# UI Medic — Known limitations

Grouped by capability area. Each item states the limit and the trigger that would lift it.

## Observation and evidence

- **No live production telemetry by default.** URL-only scans observe current UI and synthetic interactions; they cannot state real-user counts, click patterns or session volume. Trigger to lift: authorised PostHog, Sentry, OpenTelemetry or server-log connector (stage 08).
- **Field performance is CrUX-only until OpenTelemetry is wired.** CrUX gives aggregated field performance for eligible origins; it is not per-session.
- **No video session replay.** `ui-session-analyser` and `ui-session-intelligence` read event streams, not replay frames. Trigger to lift: PostHog session replay export.

## Scanner coverage

- **No built-in URL scanner.** `ui-visual-audit`, `ui-responsive-audit`, `ui-accessibility-audit`, `ui-network-inspector`, `ui-performance-audit` describe the check but rely on an external driver (Playwright, Lighthouse, axe-core). Trigger to lift: stage 06 URL scanner implementation.
- **Authentication-gated routes require a synthetic account.** Not configured by default.

## Fix generation

- **`ui-autofix` defaults to `RECOMMEND`, never `REPAIR`.** Write access, target branch and acceptance tests must be supplied explicitly.
- **No deploy or merge.** Both require approval even after approval to write code.

## Schemas and data shape

- **`telemetry-event.schema.json` currently rejects vendor properties** (`additionalProperties: false`). PostHog and Sentry carry extra fields. To be revisited in stage 08 with a nested `vendor_properties` object rather than loosening the top level.
- **`quality-report.schema.json` dimensions are numeric or null.** No unit is enforced; weights must be disclosed per report.

## Workflow integration

- **No CI gate implementation yet.** `ui-regression-test` and `ui-quality-benchmark` describe the gate contract; the GitHub Action or pre-commit hook is not shipped.
- **No connectors to Jira, Linear, or Slack.** Findings are emitted as JSON only.

## Accuracy and benchmarks

- **No published benchmark suite.** `tests/benchmark-plan.md` is a plan; the fixture apps and expected findings are not yet shipped. Trigger to lift: stage 10.

## Subskill descriptions

- **24 of 25 subskills share a boilerplate body** at the time of writing (see `WORKLOG.md` F-001). Trigger to lift: batches 2–3 rewrite of `When to invoke`, `Inputs` and `Workflow` per skill.
