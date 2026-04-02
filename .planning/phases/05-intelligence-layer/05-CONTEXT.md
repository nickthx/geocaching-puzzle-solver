# Phase 5: Intelligence Layer - Context

**Gathered:** 2026-04-01
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the intelligence layer that ties all decoder scripts together — automatic multi-decoder orchestration, candidate key extraction and testing, multi-layer recursive decoding (max 5 layers), and hypothesis ranking by coordinate plausibility. This layer makes the skill truly autonomous: given unknown ciphertext and page metadata, the system tries all applicable decoders and returns a ranked list of candidate solutions.

</domain>

<decisions>
## Implementation Decisions

### Orchestration Architecture
- **D-01:** Single orchestrator script `puzzle_solver.py` that invokes each decoder as a subprocess and collects results
- **D-02:** Claude's discretion on: decoder registry pattern vs pipeline controller structure

### Result Ranking Strategy
- **D-03:** Composite weighted score: coordinate match (50%), English chi-squared (30%), key confidence (20%)
- **D-04:** Boost score if coordinates are within 2-mile radius of posted coordinates (proximity validation bonus)
- **D-05:** Failed decoder attempts appear in results with score=0, a failure reason string, and an attempted_input field showing what was passed to the decoder
- **D-06:** Format: `{cipher: 'playfair', score: 0, error: 'invalid key length: 3', attempted_input: 'GCX'}`
- **D-07:** This makes the solve report a complete audit trail — user can see exactly what was tried, what failed, and why, without repeating dead ends

### Key Extraction and Testing
- **D-08:** html_extractor.py already extracts cipher keywords via CIPHER_KEYWORDS mapping
- **D-09:** Filter candidate keys by heuristics: length <15 chars, skip common words like 'the', 'and', 'of'
- **D-10:** Claude's discretion on: exact filtering logic, common word list

### Multi-layer Detection
- **D-11:** Trial decode at each layer, max 5 layers per INTL-03
- **D-12:** Stop recursing on a branch immediately when coordinate_extractor finds valid candidates — don't keep decoding past a coordinate hit
- **D-13:** Only recurse with decoders whose score exceeded 15 points on the current layer (prune zero-confidence branches early) to prevent combinatorial explosion
- **D-14:** Track the full decode_path array: `[{decoder: 'base64', input_preview: '...', output_preview: '...'}, ...]` so the complete transformation chain is visible in the solve report
- **D-15:** Never recurse the same decoder twice consecutively — Base64→Base64 is almost never a valid geocaching puzzle mechanic

### Hypothesis Output Format
- **D-16:** Hybrid JSON + human summary structure
- **D-17:** Each hypothesis object: `{rank, score, confidence_level, decode_path: [{decoder, input_preview, output_preview, score_contribution}], coordinates_found: [{format_ddm, format_dd, format_dms, proximity_status, composite_score}], error: null|string, human_readable_summary: string}`
- **D-18:** The human_readable_summary must follow this template: `[DECODER1] → [DECODER2] → [COORDINATE IN DDM] ([CONFIDENCE])` or `[DECODER1] → [DECODER2] → no coordinates found ([CONFIDENCE])` for partial solves
- **D-19:** The summary is always the first field printed when outputting results to terminal — JSON detail follows after a separator line
- **D-20:** Rank 1 hypothesis summary is what gets surfaced in the DOCS-06 standardized solve report

### Confidence Level Calculation
- **D-21:** Factor in decode path length — the "simpler is more likely" assumption is a strong prior in geocaching puzzle design
- **D-22:** Rationale: A 5-layer decode chain that produces valid coordinates is far more likely coordinate noise than the intended solution. A 1-2 layer path is almost certainly correct.
- **D-23:** Confidence matrix: HIGH requires score >70 AND decode path length ≤2. MEDIUM is score 40-70 at any path length, OR score >70 with path length 3-4. LOW is score <40 at any path length, OR any result with path length 5 (maximum depth reached).
- **D-24:** Special flag: `max_depth_reached: true` when path length hits 5, always displayed as LOW confidence regardless of score
- **D-25:** Rationale for D-24: A 5-layer decode that finds coordinates is more likely coordinate noise than a valid puzzle solution — always tell the user this explicitly

### Claude's Discretion
- Exact composite score weighting formula details (baseline: coordinate 50%, chi-squared 30%, key confidence 20%)
- Scoring threshold tuning (15 points for recursion, 40/70 for confidence tiers)
- Input preview truncation length in decode_path
- Terminal output formatting (separator style, color coding)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements
- `.planning/REQUIREMENTS.md` — INTL-01 through INTL-04 define the four intelligence layer requirements

### Prior Phase Patterns
- `.planning/phases/01-coordinate-engine/01-CONTEXT.md` — Established JSON output pattern, CLI interface, coordinate validation
- `.planning/phases/03-encodings-and-remaining-ciphers/03-CONTEXT.md` — Subcommand pattern, embedded constants, chi-squared scoring
- `skills/geocaching-puzzle-solver/scripts/cipher_solver.py` — Reference implementation: calculate_chi_squared() function, ENGLISH_FREQ constant
- `skills/geocaching-puzzle-solver/scripts/html_extractor.py` — CIPHER_KEYWORDS mapping for key extraction
- `skills/geocaching-puzzle-solver/scripts/coordinate_extractor.py` — Coordinate parsing, validation, proximity checks

### Technology Stack
- `CLAUDE.md` §Technology Stack — stdlib + requests + Pillow. Relevant modules: `subprocess` for invoking decoder scripts, `json` for output, `argparse` for CLI

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **calculate_chi_squared()** in cipher_solver.py — English-likeness scoring, returns float (lower = more English)
- **CIPHER_KEYWORDS** in html_extractor.py — Maps 16 cipher types to keyword lists for detection
- **coordinate_extractor.py** — Full coordinate parsing, validation, proximity checking via Haversine
- **All 5 decoder scripts** — cipher_solver.py, number_converter.py, html_extractor.py, image_analyzer.py, coordinate_extractor.py — established subprocess invocation pattern

### Established Patterns
- **JSON to stdout** — All scripts return dict and print via `json.dumps(output, indent=2, ensure_ascii=False)`
- **CLI via argparse** — All scripts use argparse with subcommands or flags
- **Error handling** — Scripts return error dicts, not exceptions: `{"error": "message"}`

### Integration Points
- **puzzle_solver.py placement** — New file in `skills/geocaching-puzzle-solver/scripts/` as the orchestrator
- **Subprocess invocation** — Use `subprocess.run()` with JSON parsing for inter-script communication
- **Test suite** — New `tests/test_puzzle_solver.py` for orchestration logic

</code_context>

<specifics>
## Specific Ideas

### Confidence Calculation Rationale
The geocaching-specific insight that simpler decode paths are more likely to be correct (vs coordinate noise) is critical. Cache setters want solvable puzzles — a 1-2 layer decode is almost certainly right, a 5-layer chain is almost certainly a false positive.

### Solve Report Audit Trail
The complete failure tracking (score=0, error message, attempted_input) is not just debugging — it's user-facing documentation. When Claude Code hands off to the user, the solve report must show "I tried Playfair with keys A, AB, ABC — all failed because X" so the user doesn't repeat dead ends manually.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 05-intelligence-layer*
*Context gathered: 2026-04-01*
