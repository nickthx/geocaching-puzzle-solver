---
phase: 4
slug: page-and-image-analysis
status: draft
nyquist_compliant: false
wave_0_complete: false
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

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| TBD | TBD | TBD | TBD | TBD | TBD | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_html_extractor.py` — stubs for PIPE-01 through PIPE-07
- [ ] `tests/test_image_analyzer.py` — stubs for IMAG-01 through IMAG-08
- [ ] `tests/fixtures/sample_cache_page.html` — test fixture for HTML extraction
- [ ] `tests/fixtures/sample_image.png` — lossless test image for LSB extraction
- [ ] `tests/fixtures/sample_image_with_gps.jpg` — JPEG with EXIF GPS data

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Browser automation fallback | PIPE-03 | Requires live browser interaction | 1. Attempt to fetch authenticated page without browser. 2. Verify script prompts for file/paste input. 3. Verify extraction works from saved HTML file. |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 3s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
