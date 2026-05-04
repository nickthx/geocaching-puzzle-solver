---
phase: 4
slug: page-and-image-analysis
status: draft
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-01
---

# Phase 4 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | `tests/pytest.ini` |
| **Quick run command** | `pytest tests/test_html_extractor.py tests/test_image_analyzer.py -v` |
| **Full suite command** | `pytest tests/ -v` |
| **Estimated runtime** | ~3 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/test_html_extractor.py tests/test_image_analyzer.py -v`
- **After every plan wave:** Run `pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 3 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | Status |
|---------|------|------|-------------|-----------|-------------------|--------|
| 04-01-T1 | 04-01 | 1 | PIPE-01, PIPE-02, PIPE-04, PIPE-05 | TDD (unit + CLI integration) | `python -m pytest tests/test_html_extractor.py -x -v` | ⬜ pending |
| 04-02-T1 | 04-02 | 2 | PIPE-03, PIPE-07 | TDD (unit + CLI integration) | `python -m pytest tests/test_html_extractor.py -x -v` | ⬜ pending |
| 04-03-T1 | 04-03 | 1 | IMAG-01, IMAG-02, IMAG-08 | TDD (unit + CLI integration) | `python -m pytest tests/test_image_analyzer.py -x -v` | ⬜ pending |
| 04-03-T2 | 04-03 | 1 | IMAG-03, IMAG-04, IMAG-05, IMAG-06, IMAG-07 | TDD (unit + CLI integration) | `python -m pytest tests/test_image_analyzer.py -x -v` | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

All plans in this phase use inline TDD (`tdd="true"` on every task), which means tests are written as the first step within each task before implementation. This satisfies Wave 0 requirements without a separate test-scaffolding task:

- [x] `tests/test_html_extractor.py` — created by 04-01-T1 (TDD: tests written first, then implementation)
- [x] `tests/test_image_analyzer.py` — created by 04-03-T1 (TDD: tests written first, then implementation)
- [x] Test fixtures — created programmatically within test files (synthetic HTML constants, Pillow-generated images via `Image.new()`)

No separate Wave 0 task is needed because TDD tasks produce tests before production code within the same execution step.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Browser automation fallback | PIPE-03 | Requires live browser interaction | 1. Attempt to fetch authenticated page without browser. 2. Verify script prompts for file/paste input. 3. Verify extraction works from saved HTML file. |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references (TDD approach: tests inline with tasks)
- [x] No watch-mode flags
- [x] Feedback latency < 3s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** ready
