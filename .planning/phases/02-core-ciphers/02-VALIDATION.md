---
phase: 2
slug: core-ciphers
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-31
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.0.2 |
| **Config file** | none — uses pytest defaults from Phase 1 |
| **Quick run command** | `python -m pytest tests/test_cipher_solver.py -x -v --tb=short` |
| **Full suite command** | `python -m pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/test_cipher_solver.py -x -v --tb=short`
- **After every plan wave:** Run `python -m pytest tests/test_cipher_solver.py -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 1 | CIPH-01 | unit | `pytest tests/test_cipher_solver.py::TestCaesar -x` | ❌ W0 | ⬜ pending |
| 02-01-02 | 01 | 1 | CIPH-02 | unit | `pytest tests/test_cipher_solver.py::TestA1Z26 -x` | ❌ W0 | ⬜ pending |
| 02-01-03 | 01 | 1 | CIPH-03 | unit | `pytest tests/test_cipher_solver.py::TestAtbash -x` | ❌ W0 | ⬜ pending |
| 02-02-01 | 02 | 1 | CIPH-04 | unit | `pytest tests/test_cipher_solver.py::TestVigenere -x` | ❌ W0 | ⬜ pending |
| 02-02-02 | 02 | 1 | CIPH-05 | unit | `pytest tests/test_cipher_solver.py::TestMorse -x` | ❌ W0 | ⬜ pending |
| 02-03-01 | 03 | 1 | CIPH-06 | unit | `pytest tests/test_cipher_solver.py::TestFrequency -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_cipher_solver.py` — stubs for CIPH-01 through CIPH-06
- [ ] `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` — CLI tool skeleton with imports

*Existing pytest infrastructure from Phase 1 covers framework installation.*

---

## Manual-Only Verifications

*All phase behaviors have automated verification.*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
