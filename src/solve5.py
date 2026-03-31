#!/usr/bin/env python3
"""
GC3HAYE Final Solver

Key discovery: There are 20 yellow slots but only 19 remaining performers.
One yellow slot is EMPTY, representing a digit 0 in the coordinates.

The 15 numbered performers give non-zero digits.
The 4 non-numbered yellow performers give digit 0.
Plus 1 extra empty yellow slot also gives digit 0.
Total: 15 non-zero + 5 zeros = 20 yellow digits.

Combined with digit format for Ohio:
N 40 XX.XXX W 08X XX.XXX

Yellow section 1: 10 slots (rows 6-15)
Yellow section 2: 10 slots (rows 23-32)

The 20 yellow digits form the coordinate numbers!
"""

def topo(letter):
    letter = letter.upper()
    if letter == 'B': return 2
    elif letter in 'ADOPQR': return 1
    elif letter.isalpha(): return 0
    return None

def make_key(name):
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    return [topo(c) for c in n if c.isalpha()]

# All 39 performers with their digits
all_performers = [
    ('ALLMAN BROTHERS, THE', 0), ('BEACH BOYS, THE', 0),
    ('BEATLES, THE', 0), ('BLONDIE', 0), ('CARS, THE', 8),
    ('CLAPTON, ERIC', 0), ('DAVIS, MILES', 0), ('DONOVAN', 6),
    ('DOORS, THE', 7), ('DYLAN, BOB', 4), ('HEART', 0),
    ('HENDRIX, JIMI', 1), ('HOUSTON, THELMA', 3), ('IRON BUTTERFLY', 0),
    ('JAMES, ETTA', 0), ('JOHN, ELTON', 2), ('JOPLIN, JANIS', 0),
    ('JOPLIN, SCOTT', 0), ('LED ZEPPLIN', 6), ('LYNYRD SKYNYRD', 4),
    ('MITCHELL, JONI', 0), ('MOODY BLUES, THE', 8), ('MORRISON, VAN', 0),
    ('PINK FLOYD', 0), ('RAITT, BONNIE', 0), ('ROLLING STONES, THE', 0),
    ('SANTANA', 0), ('SCRUGGS, EARL', 0), ('SIMON, PAUL', 0),
    ('SPIRIT', 0), ('STEELY DAN', 0), ('STEPPENWOLF', 0),
    ('SWEETWATER', 0), ('TANGERINE DREAM', 0), ('VENTURES, THE', 2),
    ('WHO, THE', 5), ('WONDER, STEVIE', 8), ('YOUNGBLOODS, THE', 3),
    ('ZAPPA, FRANK', 0), ('ZOMBIES, THE', 1),
]

# White entries (given their positions in sneaky order)
white_group1 = ['SIMON, PAUL', 'MITCHELL, JONI', 'SWEETWATER', 'SCRUGGS, EARL', 'CLAPTON, ERIC']
white_group2 = ['JOPLIN, SCOTT', 'JOPLIN, JANIS', 'MORRISON, VAN', 'SPIRIT', 'JAMES, ETTA', 'SANTANA', 'IRON BUTTERFLY']
white_group3 = ['DAVIS, MILES', 'PINK FLOYD', 'ALLMAN BROTHERS, THE', 'ROLLING STONES, THE', 'RAITT, BONNIE', 'BLONDIE', 'BEACH BOYS, THE', 'BEATLES, THE']
all_white = set(white_group1 + white_group2 + white_group3)

# Yellow entries (the remaining 19 performers)
yellow_entries = [(name, num) for name, num in all_performers if name not in all_white]
print(f"Yellow entries: {len(yellow_entries)}")

# Sort yellow entries by topological key
yellow_sorted = sorted(yellow_entries, key=lambda x: make_key(x[0]))

print("\nYellow entries in topological order:")
for i, (name, num) in enumerate(yellow_sorted):
    key = make_key(name)
    print(f"  {i+1:2d}. {name:30s}  digit={num}  key={key}")

# Now I need to split these 19 into yellow section 1 (10 slots) and
# yellow section 2 (10 slots). Since there are 20 slots and 19 performers,
# one slot will be empty (digit 0).

# From hint 3: ZOMBIES -> section 1, CARS -> section 2
# Where is the split?
# The topological sort gives us the GLOBAL order of yellow entries.
# But we need to know which ones go in section 1 vs section 2.
# The split is determined by where each yellow entry falls relative
# to the white entries in the FULL sort.

# Let me sort ALL 39 performers and identify sections:
sorted_all = sorted(all_performers, key=lambda x: make_key(x[0]))

print("\n\nAll 39 in topological order with sections:")
print("=" * 70)

# Assign sections based on where entries fall relative to white groups
# White group 1 entries define the start of the table
# After white group 1, yellow section 1 begins
# Before white group 2, yellow section 1 ends
# etc.

# First, find the last white_group1 entry and first white_group2 entry in sorted order
wg1_positions = []
wg2_positions = []
wg3_positions = []
for i, (name, _) in enumerate(sorted_all):
    if name in white_group1: wg1_positions.append(i)
    elif name in white_group2: wg2_positions.append(i)
    elif name in white_group3: wg3_positions.append(i)

last_wg1 = max(wg1_positions) if wg1_positions else -1
first_wg2 = min(wg2_positions) if wg2_positions else 999
last_wg2 = max(wg2_positions) if wg2_positions else -1
first_wg3 = min(wg3_positions) if wg3_positions else 999

print(f"WG1 last position: {last_wg1} ({sorted_all[last_wg1][0]})")
print(f"WG2 first position: {first_wg2} ({sorted_all[first_wg2][0]})")
print(f"WG2 last position: {last_wg2} ({sorted_all[last_wg2][0]})")
print(f"WG3 first position: {first_wg3} ({sorted_all[first_wg3][0]})")

# Yellow section 1: entries between last_wg1 and first_wg2 (exclusive)
# Yellow section 2: entries between last_wg2 and first_wg3 (exclusive)
# But some yellow entries might fall before wg1 or after wg3!

sec1_yellows = []
sec2_yellows = []
before_yellows = []
after_yellows = []

for i, (name, num) in enumerate(sorted_all):
    if name in all_white:
        continue
    if i <= last_wg1:
        before_yellows.append((name, num, i))
    elif i < first_wg2:
        sec1_yellows.append((name, num, i))
    elif i <= last_wg2:
        # Between wg2 entries - these would be interleaved with wg2
        sec1_yellows.append((name, num, i))  # or sec2?
    elif i < first_wg3:
        sec2_yellows.append((name, num, i))
    else:
        after_yellows.append((name, num, i))

print(f"\nBefore WG1: {len(before_yellows)}")
for name, num, pos in before_yellows:
    print(f"  pos {pos}: {name} (d={num})")

print(f"\nBetween WG1 and WG2 (section 1): {len(sec1_yellows)}")
for name, num, pos in sec1_yellows:
    print(f"  pos {pos}: {name} (d={num})")

print(f"\nBetween WG2 and WG3 (section 2): {len(sec2_yellows)}")
for name, num, pos in sec2_yellows:
    print(f"  pos {pos}: {name} (d={num})")

print(f"\nAfter WG3: {len(after_yellows)}")
for name, num, pos in after_yellows:
    print(f"  pos {pos}: {name} (d={num})")

# The problem: my sort interleaves white and yellow entries.
# The page's layout forces them into discrete blocks.
#
# Actually, I think the RIGHT approach is:
# 1) Sort all 39 topologically
# 2) Extract the 20 white entries - they form the "skeleton"
# 3) The 19 yellow entries fill in around them
# 4) But there are 20 yellow SLOTS and only 19 yellow entries
#
# The empty slot contributes a "0" digit. But WHERE is it?
#
# In the full sorted list, the 19 yellow entries occupy positions
# relative to the white entries. The page layout has:
# [5 whites][10 yellows][7 whites][10 yellows][8 whites]
#
# But topologically, the whites aren't neatly at start/middle/end.
# Some yellow entries sort BEFORE all WG1 whites, some sort BETWEEN
# WG1 and WG2 whites, etc.
#
# The key constraint is: the page's layout MUST be the correct sneaky order.
# White entries are correctly placed. Yellow slots are where non-white
# entries go, in topological order WITHIN each section.
#
# So the 20 yellow-section digits come from:
# Section 1 (10 slots): The yellow entries that sort between CLAPTON and JOPLIN_SCOTT
# Section 2 (10 slots): The yellow entries that sort between IRON_BUTTERFLY and DAVIS
#
# But I need to also account for yellow entries that sort BEFORE WG1 or AFTER WG3
# or WITHIN WG2.

# Actually, I think the correct model is simpler:
# In the COMPLETE topological sort, all 39 entries have specific positions.
# The white entries are already shown in their positions.
# The yellow SLOTS are the remaining positions, in order.
# The 19 yellow performers fill 19 of these 20 slots.
# The 20th slot is empty (digit 0).

# But... which 10 positions belong to section 1 and which 10 to section 2?
# That depends on where the white entries fall.

# Let me just enumerate all 39 sorted entries and mark which section they'd be in:
print("\n\n=== FULL 39-ENTRY SNEAKY ORDER ===")
# Positions are 1-39 (or 1-40 with the empty slot)
# The page has 40 data rows total (5+10+7+10+8)

# The table has 40 rows. Each row is either white (given) or yellow (to fill).
# In the complete sort, yellows might not be contiguous.
# But the page FORCES them into two contiguous blocks.

# I think the answer is: the page's row order IS the topological sort order,
# with white entries placed where they belong and yellow entries in order.
# Since there are 40 rows but 39 performers, one row is truly empty.

# Let me just read off the digits from all 40 rows:
# Row 1: SIMON (0)
# Row 2: MITCHELL (0)
# Row 3: SWEETWATER (0)
# Row 4: SCRUGGS (0)
# Row 5: CLAPTON (0)
# Rows 6-15: 10 yellow digits (from the first 10 yellow entries in sort order + possibly 1 empty)
# Row 16: JOPLIN SCOTT (0)
# Row 17: JOPLIN JANIS (0)
# Row 18: MORRISON (0)
# Row 19: SPIRIT (0)
# Row 20: JAMES (0)
# Row 21: SANTANA (0)
# Row 22: IRON BUTTERFLY (0)
# Rows 23-32: 10 yellow digits
# Row 33: DAVIS (0)
# Row 34: PINK FLOYD (0)
# Row 35: ALLMAN (0)
# Row 36: ROLLING STONES (0)
# Row 37: RAITT (0)
# Row 38: BLONDIE (0)
# Row 39: BEACH BOYS (0)
# Row 40: BEATLES (0)

# So ALL 40 digits in order: 00000 [10 yellow] 0000000 [10 yellow] 00000000
# With many zeros from white entries, this would give:
# 00000??????????000000000000000????????00000000

# That's 40 digits - way too many for coordinates.
# Unless only the YELLOW digits matter. 20 yellow digits (19 entries + 1 empty = 20)

# For N DD MM.MMM W DDD MM.MMM = 2+2+3+3+2+3 = 15 digits
# But we have 20 yellow digits.

# For N DD MM.MMMM W DDD MM.MMMM = 2+2+4+3+2+4 = 17 digits. Still not 20.

# Hmm, maybe 20 = N DD DD.DDDD W DDD DD.DDDD? That doesn't make sense.

# OR: the digits are split as:
# Section 1 (10 digits) = latitude digits: N 40 XX.XXXX? But that's only 6+4 format
# Section 2 (10 digits) = longitude digits: W 083 XX.XXXX? Also doesn't fit.

# WAIT. Maybe the format uses ALL digits of the coordinate:
# N 40 XX.XXX = N, 4, 0, X, X, ., X, X, X = 8 significant digits (including 40)
# W 083 XX.XXX = W, 0, 8, 3, X, X, ., X, X, X = 9 significant digits (including 083)
# Total: 8 + 9 = 17 digits. But including N/W and ° markers...
# no, just counting numeric digits.

# Actually in standard format: N DD MM.MMM W DDD MM.MMM
# For N 40 XX.XXX: digits are 4,0,X,X,X,X,X = 7 numeric digits
# For W 083 XX.XXX: digits are 0,8,3,X,X,X,X,X = 8 numeric digits
# Total = 15 numeric digits

# But wait: in the table, the WHITE entries all have digit 0.
# What if those 0s are PART of the coordinate?
# The coordinate has some 0s in it (like N 40 -> the "0" is important!)

# Aha! What if ALL 40 digits (including white entries' 0s) form the coords?
# No, that's 40 digits.

# Let me try: what if only YELLOW section digits form the coords?
# 10 from section 1 + 10 from section 2 = 20 digits
# For N DD MM.MMM W DDD MM.MMM = 15 digits
# Extra 5 digits... unless it's a different format with more precision?
# N DD MM.MMMM W DDD MM.MMMM = 17
# N DD MM.MMMMM W DDD MM.MMMMM = 19
# N DD MM.MMMMMM W DDD MM.MMMMMM = 21
# None of these equal 20.

# What if it's N DDMM.MMMM W DDDMM.MMMM = 8 + 9 = 17? Still not 20.
# N DDMM.MMMMM W DDDMM.MMMMM = 9+10 = 19? Close!
# Or with an extra digit: NDDMM.MMMMM WDDDMM.MMMM = 9+9 = 18

# HOLD ON. Let me reconsider. Maybe the yellow section digits are:
# Sec1 (10 digits) -> N 40 XX.XXXX (10 = 2+2+1+4 or 2+2+4+... hmm)
# Wait, N 40 is given by the first two digits being 4 and 0.
# If section 1 = "40XXXXXXXX" that's the latitude:
# N 40 XX.XXXXX (extra precision) -> 2+2+5 = 9, not 10
# Or the "0" isn't part of 40 but part of minutes.

# Let me just figure out what 19 yellow performers in sorted order give,
# with one empty slot, and try ALL possible positions for the empty slot.

print("\n\n=== TRYING ALL POSITIONS FOR EMPTY SLOT ===")
yellow_digits = [num for _, num in yellow_sorted]
print(f"19 yellow digits: {''.join(map(str, yellow_digits))}")

# The empty slot (digit 0) can go in 20 possible positions (before any of
# the 19 entries, or after the last one). That gives 20 possible 20-digit strings.
# Then we parse as coordinates and check validity.

for empty_pos in range(20):
    digits_20 = yellow_digits[:empty_pos] + [0] + yellow_digits[empty_pos:]
    dstr = ''.join(map(str, digits_20))

    # Yellow section 1 = first 10 digits, section 2 = last 10
    sec1 = dstr[:10]
    sec2 = dstr[10:]

    # Try format: sec1 = N DD MM.MMMM (keep section as-is for now)
    # For Ohio: N 40 XX.XXX W 082 XX.XXX or W 083 XX.XXX
    # sec1 should start with 40, sec2 should start with 082 or 083

    # Check if this gives valid Ohio coords
    # Try: sec1 = "40XXXXXXXX" as N 40 XX.XXXXX (but 10 digits = N 40 + 8 digits?)
    # Standard: N DD MM.MMM = 7 digits
    # Maybe: sec1 (10) = DD MM.MMM + 3 extra?  That doesn't make sense.

    # What if BOTH sections together form one coordinate string?
    # 20 digits = latitude (10) + longitude (10)?
    # N 40 XX.XXXXX (10 digits: 4,0,X,X,X,X,X,X,X,X)
    # W 082 XX.XXXXX (10 digits: 0,8,2,X,X,X,X,X,X,X)
    # This means coordinates with 5 decimal places of minutes!

    lat = f"N {sec1[0:2]} {sec1[2:4]}.{sec1[4:]}"
    lon = f"W {sec2[0:3]} {sec2[3:5]}.{sec2[5:]}"

    lat_deg = int(sec1[0:2])
    lat_min = float(f"{sec1[2:4]}.{sec1[4:]}")
    lon_deg = int(sec2[0:3])
    lon_min = float(f"{sec2[3:5]}.{sec2[5:]}")

    valid = (39 <= lat_deg <= 41) and (0 <= lat_min < 60) and \
            (80 <= lon_deg <= 84) and (0 <= lon_min < 60)

    if valid:
        print(f"  Empty at pos {empty_pos:2d}: {lat}  {lon}  *** VALID ***")
    # Also try 7+8 standard format
    # Just first 15 or 16 digits:

# Also try: 20 digits as N DD MM.MMM W DDD MM.MMM (15 digits) + 5 extra?
# No, that doesn't work.

# Try: coordinates don't include degree numbers (those are given)
# Like: N 40 AB.CDE W 082 FG.HIJ = 10 digits from yellow sections
# Section 1 (10 yellows) = AB CDE FG HIJ? That's 10 digits!
# Wait: N 40 AB.CDE = 5 unknowns, W 082 FG.HIJ = 5 unknowns = 10 total!

# So maybe sec1 = 5 lat digits, sec2 = 5 lon digits?
# But we have 10 yellows per section...

# OR: the 20 yellow digits are interleaved differently.
# What if ONLY the NON-ZERO digits matter? We have 15 non-zero + 5 zeros among yellows.
# 15 digits = N DD MM.MMM W DDD MM.MMM

# So the 5 zero-digit yellow performers and the 1 empty slot all contribute 0s,
# and those 0s are MIXED INTO the coordinate at specific positions.

# Let me look at the 20-digit string with empty at various positions
# and extract just the non-zero digits to see if the ORDER matches.

# Actually, all non-zero digits always appear in the same relative order
# regardless of where the empty slot goes. The empty slot only shifts
# zero positions. Let me reconsider.

# The 19 yellow entries sorted:
print("\n\n19 Yellow entries in order:")
for i, (name, num) in enumerate(yellow_sorted):
    print(f"  {i+1:2d}. {name:30s} d={num}")

# The non-zero sequence is always: 2,4,1,5,6,2,3,3,8,1,8,8,4,6,7
# = "241562338188467"
# Which I've been analyzing. This doesn't give valid Ohio coords.

# Let me try the 20-digit approach for ALL empty positions:
print("\n\nAll 20 possibilities (10+10 split, checking Ohio validity):")
for empty_pos in range(20):
    digits_20 = yellow_digits[:empty_pos] + [0] + yellow_digits[empty_pos:]
    dstr = ''.join(map(str, digits_20))
    s1 = dstr[:10]
    s2 = dstr[10:]

    # Various format attempts:
    # Format A: N DD MM.MMMMM W DDD MM.MMMMM
    lat_a = f"N {s1[0:2]} {s1[2:4]}.{s1[4:10]}"
    lon_a = f"W {s2[0:3]} {s2[3:5]}.{s2[5:10]}"

    try:
        lat_deg = int(s1[0:2])
        lat_min = float(f"{s1[2:4]}.{s1[4:10]}")
        lon_deg = int(s2[0:3])
        lon_min = float(f"{s2[3:5]}.{s2[5:10]}")

        if 39 <= lat_deg <= 41 and 0 <= lat_min < 60 and \
           80 <= lon_deg <= 84 and 0 <= lon_min < 60:
            print(f"  pos={empty_pos:2d}: {lat_a}  {lon_a}  *** VALID (format A) ***")
    except:
        pass

    # Format B: Just try all digits as one string N DDDDDDDDD W DDDDDDDDDDD
    # Skip, doesn't make sense

    # Format C: Section 1 gives partial lat, section 2 gives partial lon
    # N 40 s1[0:2].s1[2:5]  W 082 s2[0:2].s2[2:5]  (using only 5 per section)
    # Then we'd use 10 of 20 digits. But which 10?

# Hmm, none valid. Let me try a completely fresh approach.
# What if N/W and degrees are given somewhere (e.g., posted coordinates
# partially visible or implied from GeoCheck link)?
# The GeoCheck link: gid=611455602bf57af-991f-4cd7-bcf3-8662fd5eaac5
# This doesn't encode coordinates.

# Final attempt: what if the coordinate format is different from what I assume?
# Like N DD.DDDDD W DDD.DDDDD (decimal degrees)?
# N DD.DDDDDDDDD W DDD.DDDDDDDDD? 20 digits = 2+8+3+7 = 20

# Format D: Decimal degrees
# Section 1 = N DD.DDDDDDDD (10 digits: 2 for degrees, 8 decimal)
# Section 2 = W DDD.DDDDDDD (10 digits: 3 for degrees, 7 decimal)
for empty_pos in range(20):
    digits_20 = yellow_digits[:empty_pos] + [0] + yellow_digits[empty_pos:]
    dstr = ''.join(map(str, digits_20))
    s1 = dstr[:10]
    s2 = dstr[10:]

    lat_dd = float(f"{s1[0:2]}.{s1[2:10]}")
    lon_dd = float(f"{s2[0:3]}.{s2[3:10]}")

    if 39.5 <= lat_dd <= 41.0 and 80.0 <= lon_dd <= 84.0:
        lat_str = f"N {lat_dd:.8f}"
        lon_str = f"W {lon_dd:.7f}"
        print(f"  pos={empty_pos:2d}: {lat_str}  {lon_str}  *** VALID (decimal degrees) ***")

print("\n\nAll yellow digit sequences for reference:")
for empty_pos in range(20):
    digits_20 = yellow_digits[:empty_pos] + [0] + yellow_digits[empty_pos:]
    dstr = ''.join(map(str, digits_20))
    print(f"  pos={empty_pos:2d}: {dstr[:10]} | {dstr[10:]}")
