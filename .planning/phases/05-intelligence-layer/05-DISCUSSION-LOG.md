# Phase 5: Intelligence Layer - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-01
**Phase:** 05-intelligence-layer
**Areas discussed:** Result ranking strategy, Multi-layer & hypothesis output

---

## Result Ranking Strategy

| Option | Description | Selected |
|--------|-------------|----------|
| Coordinate pattern match (Recommended) | Rank highest if coordinate_extractor.py finds valid coords. Fast, direct, aligns with goal of 'find coordinates'. Downside: misses puzzles where coords are formula templates. | |
| English-likeness (chi-squared) | Rank by how English-like the decoded text is. Works for text-based puzzles. Downside: doesn't help with numeric/formula puzzles. | |
| Composite weighted score | Combine: coordinate match (50%), English chi-squared (30%), key confidence (20%). Most comprehensive but more complex to tune. | ✓ |

**User's choice:** Composite weighted score

### Proximity Weighting

| Option | Description | Selected |
|--------|-------------|----------|
| Boost if within 2-mile radius (Recommended) | Add bonus points if candidate coords are within the legal 2-mile range. Helps filter out random coordinate noise from decoded garbage. | ✓ |
| Ignore proximity in ranking | Rank by pattern match + English only. Proximity is validation, not ranking. Simpler logic. | |
| Penalize if outside 2-mile radius | Subtract points if coords fail proximity check. Stronger filtering but may reject valid puzzles with intentionally misleading posted coords. | |

**User's choice:** Boost if within 2-mile radius (Recommended)

### Failure Handling

| Option | Description | Selected |
|--------|-------------|----------|
| Score as 0 and include in output (Recommended) | Failed decoders get score=0 but appear in results with error message. User can see what was tried and why it failed. | |
| Exclude failures from output | Only show successful decodes. Cleaner output but less transparency about what was attempted. | |
| Negative scores for failures | Assign -1 or similar to failures so they sort to bottom. Same transparency as option 1, explicit about failure state. | |

**User's choice:** Failed decoder attempts appear in results with score=0, a failure reason string, and an attempted_input field showing what was passed to the decoder. Format: {cipher: 'playfair', score: 0, error: 'invalid key length: 3', attempted_input: 'GCX'}. This makes the solve report a complete audit trail — when Claude Code hands off to the user, the user can see exactly what was tried, what failed, and why, without repeating dead ends.

**Notes:** User emphasized the importance of complete failure tracking for audit trail purposes. The solve report must show all attempted decoders and keys so the user doesn't manually retry dead ends.

---

## Multi-layer & Hypothesis Output

### Multi-layer Detection

| Option | Description | Selected |
|--------|-------------|----------|
| Trial decode at each layer (Recommended) | After each decode, check if output contains coordinates. If not, try decoding the output again with all decoders. Max 5 layers (INTL-03). Simple logic, catches all cases. | ✓ |
| Pattern-based detection | Look for specific patterns (Base64 = padding, A1Z26 numbers only, etc.) to decide whether to decode further. Faster but may miss atypical encodings. | |
| Confidence threshold | Only recursively decode if chi-squared score < threshold, indicating garbled text. Stops when text looks English. May stop early if puzzle has readable intermediate layers. | |

**User's choice:** Trial decode at each layer, max 5 layers per INTL-03. Stop recursing on a branch immediately when coordinate_extractor finds valid candidates — don't keep decoding past a coordinate hit. To prevent combinatorial explosion, only recurse with decoders whose score exceeded 15 points on the current layer (prune zero-confidence branches early). Track the full decode_path array: [{decoder: 'base64', input_preview: '...', output_preview: '...'}, ...] so the complete transformation chain is visible in the solve report. Never recurse the same decoder twice consecutively — Base64→Base64 is almost never a valid geocaching puzzle mechanic.

**Notes:** User provided detailed pruning strategy to prevent combinatorial explosion while maintaining transparency. Emphasized the need for full decode_path tracking for audit trail.

### Hypothesis Output Structure

| Option | Description | Selected |
|--------|-------------|----------|
| Detailed JSON with decode paths (Recommended) | Each hypothesis includes: {score, decode_path: [{decoder, input_preview, output_preview}], coordinates_found: [...], confidence_level, summary}. Full transparency for debugging. | |
| Summary table format | Simplified: {rank, puzzle_type, coordinates, confidence, method}. Human-readable but loses decode step details. | |
| Hybrid: JSON + human summary | Full JSON structure but add a human_readable_summary field for quick scanning: 'ROT13 → Base64 → N 40° 12.345 W 083° 45.678 (high confidence)'. | ✓ |

**User's choice:** Option 3 (Hybrid). Each hypothesis object: {rank, score, confidence_level, decode_path: [{decoder, input_preview, output_preview, score_contribution}], coordinates_found: [{format_ddm, format_dd, format_dms, proximity_status, composite_score}], error: null|string, human_readable_summary: string}. The human_readable_summary must follow this template: '[DECODER1] → [DECODER2] → [COORDINATE IN DDM] ([CONFIDENCE])' or '[DECODER1] → [DECODER2] → no coordinates found ([CONFIDENCE])' for partial solves. The summary is always the first field printed when outputting results to terminal — JSON detail follows after a separator line. Rank 1 hypothesis summary is what gets surfaced in the DOCS-06 standardized solve report.

**Notes:** User specified exact JSON schema and template format for human_readable_summary. Emphasized that rank 1 summary feeds into the standardized solve report from DOCS-06.

### Confidence Level Calculation

| Option | Description | Selected |
|--------|-------------|----------|
| Tiered by composite score (Recommended) | high (>70 pts), medium (40-70), low (<40). Simple thresholds based on the composite ranking score. | |
| Factor in decode path length | Penalize deeper decode paths: high confidence only if score >70 AND path length <=2. Assumes simpler is more likely. | ✓ |
| Based on coordinate validation only | high if coords found + pass proximity, medium if coords found but fail proximity, low if no coords. Ignores English-likeness and key confidence. | |

**User's choice:** Option 2 (Factor in decode path length). The "simpler is more likely" assumption is a strong prior in geocaching puzzle design. Cache setters want puzzles that are solvable — a 5-layer decode chain that happens to produce valid coordinates is far more likely to be a coincidence (coordinate noise) than the intended solution. A 1-2 layer path that produces coordinates is almost certainly correct.

Concrete confidence matrix:
- HIGH requires score >70 AND decode path length ≤2
- MEDIUM is score 40-70 at any path length, OR score >70 with path length 3-4
- LOW is score <40 at any path length, OR any result with path length 5 (maximum depth reached — likely noise)
- Special flag: max_depth_reached: true when path length hits 5, always displayed as LOW confidence regardless of score

**Notes:** User provided geocaching-specific rationale: simpler decode paths are more likely to be correct solutions vs coordinate noise. Specified exact confidence matrix with path length penalty. Emphasized that 5-layer decodes should always be flagged as LOW confidence with max_depth_reached warning.

---

## Claude's Discretion

Areas where user said "you decide" or deferred to Claude:
- Orchestration architecture details (registry vs pipeline controller)
- Exact composite score weighting formula (baseline: 50%/30%/20%)
- Scoring threshold tuning (15 points for recursion, 40/70 for confidence)
- Key filtering logic and common word list
- Input preview truncation length in decode_path
- Terminal output formatting (separator style, color coding)

## Deferred Ideas

None — discussion stayed within Phase 5 scope.
