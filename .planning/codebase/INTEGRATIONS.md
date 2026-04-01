# External Integrations

**Analysis Date:** 2026-04-01

## APIs & External Services

**Geocaching.com:**
- Service: Cache page HTML content and images
  - SDK/Client: None - uses `requests` HTTP library or browser automation via Claude in Chrome
  - Auth: User must be logged into geocaching.com in browser (no credentials stored)
  - Usage: Fetch cache description, hints, images, metadata, posted coordinates
  - Input modes:
    - Primary: Browser automation (Claude in Chrome reads authenticated page)
    - Fallback: User pastes HTML or provides local file path
  - Files referencing: `CLAUDE.md` (PIPE-06 requirement), `.planning/REQUIREMENTS.md` (PIPE-01, PIPE-04)

**GeoCheck / Certitude:**
- Service: Coordinate validation checkers embedded in cache pages
  - SDK/Client: `requests.get(geocheck_url)` with solved coordinates in query params
  - Auth: None - public validation endpoints
  - Usage: Verify final coordinates produce expected checksum/hash response
  - Purpose: Confirm solution is correct before attempting physical cache visit
  - Files referencing: `CLAUDE.md` (hashlib for MD5/SHA verification), `.planning/REQUIREMENTS.md` (CORD-V2-02 for v2)
  - Implementation: Phase 5 (Intelligence Layer) or v2

## Data Storage

**Databases:**
- None - Scripts are stateless CLI tools

**File Storage:**
- Local filesystem only
  - Input: HTML files, downloaded images, pasted puzzle content
  - Output: JSON to stdout, optionally saved session reports
  - Temporary: Downloaded images stored in memory via `io.BytesIO` (Pillow support)

**Caching:**
- None - No persistent cache between invocations
- Each solve session is independent

## Authentication & Identity

**Auth Provider:**
- Custom (browser-based)
  - Implementation: User logs into geocaching.com in their browser
  - Claude in Chrome reads authenticated page content
  - No credentials stored or handled by scripts
  - Fallback: User provides HTML content directly (bypasses auth requirement)

## Monitoring & Observability

**Error Tracking:**
- None - Scripts print errors to stderr with JSON format

**Logs:**
- None - Scripts output structured JSON results only
- No persistent logging infrastructure

## CI/CD & Deployment

**Hosting:**
- Local execution only
  - Scripts run on user's development machine
  - Invoked directly by Claude Code via bash commands

**CI Pipeline:**
- None - No automated testing or deployment infrastructure detected
- Test files present in `tests/` but no CI configuration found

## Environment Configuration

**Required env vars:**
- None - All configuration via CLI arguments

**Secrets location:**
- None - No secrets required
- User authentication handled by browser session cookies (not accessed by scripts)

## Webhooks & Callbacks

**Incoming:**
- None - Scripts are CLI tools, not web services

**Outgoing:**
- None - No webhook integrations

## External Web Tools (Reference Only)

**Used when scripts reach limitations:**

**dCode.fr:**
- Purpose: Fallback for rare ciphers not in top-11 coverage
- Access: User opens in browser manually
- Usage: Pigpen variants, Templar ciphers, 200+ rare cipher types
- Integration: None - referenced in documentation as manual fallback

**geocachingtoolbox.com:**
- Purpose: QR code/barcode scanning fallback (not supported by scripts)
- Access: User opens in browser manually
- Usage: Upload image for automated QR/barcode decode
- Integration: None - scripts flag QR codes for manual handling

**Audacity (desktop app):**
- Purpose: Audio puzzle analysis (out of scope for v1)
- Access: External desktop application
- Usage: Spectrogram analysis, SSTV decoding, DTMF tone detection
- Integration: None - audio puzzles flagged for manual handling in v1

## Data Flow

**Typical Solve Session:**

1. **Input Acquisition:**
   - Browser automation: Claude in Chrome reads geocaching.com page (logged in)
   - OR User pastes HTML content
   - OR User provides local HTML file path

2. **Content Extraction:**
   - (Phase 4) `html_extractor.py` parses HTML → JSON with title, description, hint, images, metadata
   - ROT13 hint auto-decrypted
   - Hidden content detected (HTML comments, zero-width chars, white-on-white text)

3. **Image Download:**
   - `requests.get(image_url)` → `io.BytesIO` → Pillow `Image.open()`
   - No disk writes for images (in-memory processing)

4. **Analysis Pipeline:**
   - (Phase 4) `image_analyzer.py` extracts EXIF, GPS coords, pixel colors, LSB data
   - (Phase 2-3) `cipher_solver.py` tries all cipher types on extracted text
   - (Phase 3) `number_converter.py` decodes numeric encodings
   - (Phase 1) `coordinate_extractor.py` parses results for coordinate patterns

5. **Validation:**
   - Haversine distance check: candidate coords within 2 miles of posted coords
   - (Optional) GeoCheck validation via HTTP GET
   - (Optional) Digit-sum checksum verification

6. **Output:**
   - JSON printed to stdout with:
     - Solved coordinates in DD, DDM, DMS, decimal formats
     - Puzzle type identification
     - Solving method used
     - Confidence rating
     - Google Maps link
     - Field notes

## Network Dependencies

**Required for operation:**
- None if using paste/file input mode
- HTTPS access to geocaching.com if using browser automation mode
- HTTPS access to image URLs embedded in cache pages
- HTTPS access to GeoCheck/Certitude validation endpoints (optional)

**Offline capability:**
- Fully offline for cipher/encoding solving (Phases 1-3 scripts)
- Requires network for HTML/image fetching (Phase 4)
- Can work offline if user provides pre-downloaded HTML and images

## Security Considerations

**Credentials:**
- No geocaching.com credentials stored
- Browser session cookies not accessed by scripts
- User authentication remains in browser only

**Data Privacy:**
- No telemetry or usage tracking
- All data processing is local
- No external API calls except explicit user-initiated fetches

**Input Validation:**
- CLI argument parsing via `argparse` (sanitized)
- Formula evaluation via safe AST walker (no arbitrary code execution)
- File paths validated before reading
- HTML parsing via stdlib `html.parser` (safe)

---

*Integration audit: 2026-04-01*
