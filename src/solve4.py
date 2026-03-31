#!/usr/bin/env python3
"""
GC3HAYE solver - Final coordinate extraction.
TimeSeeker is in Central Ohio. Coords should be ~N 40 XX.XXX W 082 XX.XXX

15 digits = N DD MM.MMM W DDD MM.MMM = 2+2+3 + 3+2+3 = 15

But "241562338188467" gives N 24 15.623 W 381 88.467 which is invalid.
The digit "40" doesn't appear at the start.

Maybe my topological sort order is slightly wrong for 1-2 performers.
Let me investigate which letter might have different topology.
"""

def topo_standard(letter):
    """Standard: 0=CEFGHIJKLMNSTUVWXYZ, 1=ADOPQR, 2=B"""
    letter = letter.upper()
    if letter == 'B': return 2
    elif letter in 'ADOPQR': return 1
    elif letter.isalpha(): return 0
    return None

def make_key(name, topo_fn):
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    return [topo_fn(c) for c in n if c.isalpha()]

numbered = [
    ('CARS, THE', 8),
    ('DONOVAN', 6),
    ('DOORS, THE', 7),
    ('DYLAN, BOB', 4),
    ('HENDRIX, JIMI', 1),
    ('HOUSTON, THELMA', 3),
    ('JOHN, ELTON', 2),
    ('LED ZEPPLIN', 6),
    ('LYNYRD SKYNYRD', 4),
    ('MOODY BLUES, THE', 8),
    ('VENTURES, THE', 2),
    ('WHO, THE', 5),
    ('WONDER, STEVIE', 8),
    ('YOUNGBLOODS, THE', 3),
    ('ZOMBIES, THE', 1),
]

# Try all possible single-letter topology changes
standard_1hole = set('ADOPQR')
standard_0hole = set('CEFGHIJKLMNSTUVWXYZ')

print("Standard digits: ", end="")
std_sorted = sorted(numbered, key=lambda x: make_key(x[0], topo_standard))
std_digits = ''.join(str(n) for _, n in std_sorted)
print(std_digits)

# For N 40 XX.XXX W 08X XX.XXX, we need the digit string to start with "40"
# Current: "241562338188467"
# Positions of '4' in our digit string: indices 1, 12  (LYNYRD=4, DYLAN=4)
# For '40' we need one of these '4' performers to be followed by a '0' performer
# But there are no '0' digit performers in the numbered list!
# Unless... some digit values in the table are different than what I scraped.

# Wait - the table shows many performers with "0". But those 0s are ACTUAL
# digits for the coordinate! What if the coordinate includes those zeros?
# "Fill in the remaining performers (highlighted in yellow) with their
# associated numbers" - the yellow ones ARE the numbered ones.
# But the non-yellow (white) ones ALL have 0. So in the sneaky order,
# it would be like: 0, 0, 0, 0, 0, [yellows], 0, 0, 0, 0, 0, 0, 0, [yellows], 0, 0, 0, 0, 0, 0, 0, 0

# No wait, the yellows are MIXED IN. The full 39-digit sequence would be:
# positions where white entries are = 0, positions where yellow entries are = their digit

# But that gives us 39 digits which is way too many unless we ONLY use
# the yellow positions' digits. Which is what I've been doing.

# Hmm, let me try a completely different approach. What if the coordinate
# format is different? Some geocaches use:
# N DD MM.MMM W DDD MM.MMM (standard) = 2+2+3+3+2+3 = 15 digits
# But what if it's:
# N DD MM.MMMM W DDD MM.MMMM = 2+2+4+3+2+4 = 17 digits (nope, only 15)
# N DD MM.MMM W DD MM.MMM = 2+2+3+2+2+3 = 14 digits (nope)

# For N 40: we need digit 4 first, then digit 0.
# But our numbered performers only produce non-zero digits (1-8).
# So N 40 is impossible if we only use numbered-performer digits.

# UNLESS the format puts a digit 4 and digit 0 next to each other.
# But 0 doesn't appear in our digit set.

# What if the coordinates are assembled differently?
# Maybe N/W and degrees are given, and we only need to fill in
# partial coordinates?
# Like: N 40 AB.CDE W 082 FG.HIJ where A-J are the puzzle digits?
# That's only 10 digits needed. But we have 15.
# Or: N 40 AB.CDE W 08F GH.IJK = 11 digits. Still not 15.

# Let me re-read the puzzle: "Fill in the remaining performers (highlighted
# in yellow) with their associated numbers and you will have the location"
# This implies the yellow performers' numbers, when placed in the sneaky
# order, directly give the coordinates.

# 15 digits for format N DD MM.MMM W DDD MM.MMM.
# If Ohio: N 40 XX.XXX W 082 XX.XXX -> first two digits must be 40.
# Or N 39 XX.XXX W 082-084 XX.XXX

# Our string: 241562338188467
# What if it's actually: N 41 56.233 W 081 88.467?
# 41 is plausible for Ohio! But 88 minutes > 59.
#
# N 41 56.233 W 081 84.67? Only 14 digits.
# N 41 56.233 W 818 84.67? W > 180.

# Try: N 41 56.238 W 188 46.7? Nope.

# What about: ignore leading digit? Or the cache page provides
# the N/W/degree parts and we just fill in minutes?
# N 40 24.156 W 082 33.818? Checking: 24 minutes OK, 33 minutes OK!
# That uses digits: 24156 + 33818 = 10 digits. We have 15.

# Hmm, 5 extra digits. Unless coordinate format is:
# N 40 AB.CDE W 082 FG.HIJ = 10 digits needed
# But puzzle has 15 digits. Unless the coordinates ARE the 15 digits.

# Wait wait wait. Let me re-examine. The scrape might not have captured
# all the information. The cache page might show posted coordinates that
# tell us the format. Without login, we can't see them.

# Let me try yet another idea: what if the sort treats spaces as significant?
# "SIMON, PAUL" -> the comma-space is part of the name string.
# In topology, space = nothing = no letter = skip.
# But comma? What if comma = separator between keys?
# "SIMON" is primary key, "PAUL" is secondary?

# Let me try sorting by LAST NAME ONLY (for comma-separated names)
# and FULL NAME for bands:
def make_key_lastname(name):
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    if ',' in n:
        n = n.split(',')[0].strip()  # Just last name
    n = n.replace(' ', '')
    return [topo_standard(c) for c in n if c.isalpha()]

sorted_ln = sorted(numbered, key=lambda x: make_key_lastname(x[0]))
digits_ln = ''.join(str(n) for _, n in sorted_ln)
print(f"Last-name-only key: {digits_ln}")
for name, num in sorted_ln:
    print(f"  {name:30s}  digit={num}  key={make_key_lastname(name)}")

# Compare: what changed?
print(f"\nStandard:  {std_digits}")
print(f"LastName:  {digits_ln}")

# How about: last name first, then first name, as SEPARATE sort levels?
# Sort by (topo_key(lastname), topo_key(firstname))
def make_key_split(name):
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    if ',' in n:
        parts = n.split(',')
        last = parts[0].strip().replace(' ', '')
        first = parts[1].strip().replace(' ', '') if len(parts) > 1 else ''
    else:
        last = n.replace(' ', '')
        first = ''
    last_key = [topo_standard(c) for c in last if c.isalpha()]
    first_key = [topo_standard(c) for c in first if c.isalpha()]
    return (last_key, first_key)

sorted_split = sorted(numbered, key=lambda x: make_key_split(x[0]))
digits_split = ''.join(str(n) for _, n in sorted_split)
print(f"Split key: {digits_split}")
for name, num in sorted_split:
    print(f"  {name:30s}  digit={num}  key={make_key_split(name)}")

# Try: What if the listed coordinates for GC3HAYE are something like
# N 40 07.000 W 083 07.000 (common fake coords in central Ohio)?
# Then real coords within 2 miles.
# N 40 0A.BCD W 083 0E.FGH needs only 6 digits? No, that's 6 unknowns
# but there are 15 digits from the puzzle.

# The coordinates ARE the 15 digits: N DD MM.MMM W DDD MM.MMM
# For Ohio, the only way this works is if the digit string starts with 40.
# Our current string starts with 24.

# So either my sort is wrong OR the coordinate format is different.
# Let me try: what if some 0-digit performers are actually contributing
# meaningful 0 digits to the coordinates?

# Looking at the sneaky table structure:
# Section 1 (before first yellow): 5 white entries (all digit 0) -> "00000"
# Yellow section 1: ~10 entries, mix of 0 and non-zero
# Section 2 (between yellows): 7 white entries (all digit 0) -> "0000000"
# Yellow section 2: ~10 entries
# Section 3 (after second yellow): 8 white entries (all digit 0) -> "00000000"

# Total 39 digits. If we include the zeros:
# 00000 [sec1 yellows] 0000000 [sec2 yellows] 00000000
# That's... a lot of zeros. Not valid coords.

# WAIT. What if the numbers in the alphabetical table aren't digits
# but rather VALUES that need to be LOOKED UP?
# "CARS, THE" has 8, meaning position 8 of something?
# No, the puzzle says "associated numbers" that give "the location".

# Let me try yet another topology variant:
# What if 4 has a hole? In some handwritten forms, 4 is open (no loop).
# But in many fonts, 4 has a closed triangular region.
# Similarly, what about 0-9 digits? No, we're sorting LETTERS not digits.

# One more try: what if the non-ornate font means some letters DON'T
# have the holes I think? Specifically:
# - A might NOT have a hole (if drawn as /\ without crossbar)
# - D might NOT have a hole (if drawn as | without curve... no, D always has a curve)
# - P might NOT have a hole (if drawn as angular without closing)
# - R might NOT have a hole (if drawn as angular without closing)
# - Q might NOT have a hole (unusual)

# Let me try A = 0 holes (inverted V with no crossbar):
def topo_noA(letter):
    letter = letter.upper()
    if letter == 'B': return 2
    elif letter in 'DOPQR': return 1  # removed A
    elif letter.isalpha(): return 0
    return None

sorted_noA = sorted(numbered, key=lambda x: make_key(x[0], topo_noA))
digits_noA = ''.join(str(n) for _, n in sorted_noA)
print(f"\nA=0 holes: {digits_noA}")

# And R = 0 (angular R without loop):
def topo_noR(letter):
    letter = letter.upper()
    if letter == 'B': return 2
    elif letter in 'ADOPQ': return 1  # removed R
    elif letter.isalpha(): return 0
    return None

sorted_noR = sorted(numbered, key=lambda x: make_key(x[0], topo_noR))
digits_noR = ''.join(str(n) for _, n in sorted_noR)
print(f"R=0 holes: {digits_noR}")

# Both A=0 and R=0:
def topo_noAR(letter):
    letter = letter.upper()
    if letter == 'B': return 2
    elif letter in 'DOPQ': return 1  # removed A and R
    elif letter.isalpha(): return 0
    return None

sorted_noAR = sorted(numbered, key=lambda x: make_key(x[0], topo_noAR))
digits_noAR = ''.join(str(n) for _, n in sorted_noAR)
print(f"A=0,R=0:   {digits_noAR}")

# A=0 and R=0 and P=0:
def topo_noARP(letter):
    letter = letter.upper()
    if letter == 'B': return 2
    elif letter in 'DOQ': return 1  # only D, O, Q have holes
    elif letter.isalpha(): return 0
    return None

sorted_noARP = sorted(numbered, key=lambda x: make_key(x[0], topo_noARP))
digits_noARP = ''.join(str(n) for _, n in sorted_noARP)
print(f"Only DOQ=1: {digits_noARP}")

# Check all these for valid coordinates near Ohio (N 39-41, W 081-084):
print("\n\nChecking for Ohio-valid coordinates (N 39-41, W 081-084):")
for label, dstr in [
    ("Standard", std_digits),
    ("A=0", digits_noA),
    ("R=0", digits_noR),
    ("A=0,R=0", digits_noAR),
    ("DOQ only", digits_noARP),
    ("LastName", digits_ln),
    ("Split", digits_split),
]:
    if len(dstr) < 15:
        continue
    lat_deg = int(dstr[0:2])
    lon_deg = int(dstr[7:10])
    lat_min = int(dstr[2:4])
    lon_min = int(dstr[10:12])
    valid_lat = 39 <= lat_deg <= 41 and 0 <= lat_min <= 59
    valid_lon = 80 <= lon_deg <= 84 and 0 <= lon_min <= 59
    coord = f"N {dstr[0:2]} {dstr[2:4]}.{dstr[4:7]}  W {dstr[7:10]} {dstr[10:12]}.{dstr[12:15]}"
    valid = "VALID" if (valid_lat and valid_lon) else "INVALID"
    print(f"  {label:12s}: {dstr}  -> {coord}  [{valid}]")
