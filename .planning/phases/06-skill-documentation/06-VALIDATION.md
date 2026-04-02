---
phase: 6
slug: skill-documentation
status: draft
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-01
---

# Phase 6 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | File existence checks + content validation |
| **Config file** | none — documentation phase |
| **Quick run command** | `ls skills/geocaching-puzzle-solver/*.md` |
| **Full suite command** | `bash .planning/phases/06-skill-documentation/validate-docs.sh` |
| **Estimated runtime** | ~2 seconds |

---

## Sampling Rate

- **After every task commit:** Run `ls skills/geocaching-puzzle-solver/*.md`
- **After every plan wave:** Run full validation script
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 2 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| TBD | 01 | 1 | DOCS-01 | file check | `test -f skills/geocaching-puzzle-solver/SKILL.md` | ✅ | ⬜ pending |
| TBD | 01 | 1 | DOCS-02 | file check | `test -f skills/geocaching-puzzle-solver/puzzle-types.md` | ✅ | ⬜ pending |
| TBD | 01 | 1 | DOCS-03 | file check | `test -f skills/geocaching-puzzle-solver/tools.md` | ✅ | ⬜ pending |
| TBD | 02 | 2 | DOCS-04 | file check | `test -f skills/geocaching-puzzle-solver/session-template.md` | ✅ | ⬜ pending |
| TBD | 02 | 2 | DOCS-05 | file check | `test -f skills/geocaching-puzzle-solver/README.md` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] `skills/geocaching-puzzle-solver/` directory exists
- [x] Validation script not needed — file existence checks are inline in each task's `<automated>` block

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| SKILL.md workflow clarity | DOCS-01 | Human judgment needed | Read SKILL.md workflow steps — verify each step references specific tool invocations |
| puzzle-types.md completeness | DOCS-02 | Requires cross-reference | Check all 16 decoder types from cipher_solver.py/number_converter.py are documented |
| tools.md accuracy | DOCS-03 | CLI signature verification | Run each script with --help and verify output matches documented args |
| session-template.md usability | DOCS-04 | Workflow simulation | Copy template, fill with example puzzle, verify all sections work |
| README.md example prompts | DOCS-05 | Natural language | Read examples — verify they match actual skill invocation patterns |
| Browser-first workflow | PIPE-06 | Integration test | Verify SKILL.md documents both browser (save HTML → html_extractor.py --file) and paste/file fallback paths |

---

## Validation Sign-Off

- [ ] All tasks have file existence checks or manual verification instructions
- [ ] Sampling continuity: file checks run after every commit
- [ ] Wave 0 creates directory structure
- [ ] No watch-mode flags
- [ ] Feedback latency < 2s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
