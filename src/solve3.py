#!/usr/bin/env python3
"""
GC3HAYE - Final solver.

Key insight: The page shows the sneaky order as:
  [5 white] [~10 yellow] [7 white] [~10 yellow] [8 white]

The WHITE entries are already correctly placed. The YELLOW entries need
to be sorted topologically and placed in the gaps.

The critical question is: what's the digit sequence from the 15 numbered
yellow entries in topological order?

Topological classification (number of enclosed regions in simple sans-serif font):
  0 holes: C, E, F, G, H, I, J, K, L, M, N, S, T, U, V, W, X, Y, Z
  1 hole: A, D, O, P, Q, R
  2 holes: B
"""

def topo(letter):
    letter = letter.upper()
    if letter == 'B':
        return 2
    elif letter in 'ADOPQR':
        return 1
    elif letter.isalpha():
        return 0
    return None

def make_key(name):
    """Sort key: strip ', THE', remove spaces/commas, map to hole counts."""
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    return [topo(c) for c in n if c.isalpha()]

# The 15 numbered performers and their digits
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

# Sort by topological key
sorted_numbered = sorted(numbered, key=lambda x: make_key(x[0]))

print("15 numbered performers in topological order:")
print("=" * 60)
for i, (name, num) in enumerate(sorted_numbered, 1):
    key = make_key(name)
    print(f"  {i:2d}. {name:30s} digit={num}")

digits = [num for _, num in sorted_numbered]
digit_str = ''.join(map(str, digits))
print(f"\nDigit string: {digit_str}")

# The cache was placed 04/17/2012. Owner: TimeSeeker.
# Need to figure out the posted coordinates to know the area.
# The GC code is GC3HAYE. Cache is in... let me check if the coordinates
# make sense for any reasonable US location.

# Try different coordinate formats:
print("\n\nCoordinate possibilities:")
d = digit_str  # "241562338188467"

# Format: N DD MM.MMM W DDD MM.MMM (standard geocaching)
# For East Coast US: N ~39-42, W ~071-085
# For the numbers to work: first 2 digits of lat = 24, 41, etc.

# Try: swap sections? What if lat digits and lon digits are interleaved?

# The most likely parsing given 15 digits and US East Coast:
# N 4X XX.XXX W 0XX XX.XXX
# Need 1+1+2+3 = 7 for lat (if N 4), 1+2+2+3 = 8 for lon (if W 07X)
# That's 7+8 = 15!

# But d[0] = 2, which gives N 2X - too far south for continental US.
# Unless the area is around 24°N (South Florida/Keys)?

# Or N 41: then we need to get "41" as first two digits.
# d = "241562338188467"
# What if the first digit '2' is for something else?

# Actually, maybe it IS Florida. N 24° is the Florida Keys.
# N 24 15.623 W ... but we need W to start with 0XX or 1XX
# "38188467" -> W 081 88.467? No, 88 minutes > 59.

# Hmm. Let me think about the hint 3 split differently.
# ZOMBIES in section 1 (first yellow block), CARS in section 2.
# Yellow section 1 is between white-group-1 and white-group-2.
# Yellow section 2 is between white-group-2 and white-group-3.

# In the full sort: positions 1-13 contain W1 and the entries before W2.
# W2 starts at position 14 (JAMES, ETTA).
# So yellow section 1 = positions 3-13 minus W1 entries.
# W1 entries are at positions 1,2,6,10,13.
# Yellow entries in section 1 (positions 3,4,5,7,8,9,11,12) = 8 entries:
# STEELY DAN(0), VENTURES(2), LYNYRD(4), HENDRIX(1), STEPPENWOLF(0), WHO(5), LED ZEPPLIN(6), HEART(0)

# Yellow section 2: between W2 (ends at pos 27, MORRISON VAN) and W3 (starts at pos 30, PINK FLOYD)
# But W2 entries aren't all contiguous in my sort either.
# W2 entries at: 14(JAMES), 19(SANTANA), 20(SPIRIT), 24(JOPLIN S), 25(JOPLIN J), 26(IRON B), 27(MORRISON)
# So section 2 yellow = positions 15-29 minus W2 entries = positions 15,16,17,18,21,22,23,28,29
# That's: JOHN(2), HOUSTON(3), TANGERINE(0), YOUNGBLOODS(3), WONDER(8), ZOMBIES(1), CARS(8), MOODY(8), ZAPPA(0)

# WAIT! ZOMBIES at position 22 would be in section 2 (between W2 entries),
# not section 1! But hint 3 says ZOMBIES is in section 1!

# This means my topology is mapping something incorrectly OR the white
# entries aren't where I think they are in my sort.

# Let me reconsider: maybe some white entries that I have in W2 actually
# belong in a different section. What if JAMES, ETTA is actually in W1
# (the first white section)?

# Actually, let me re-read the page more carefully. The second table shows:
# SIMON, PAUL | 0
# MITCHELL, JONI | 0
# SWEETWATER | 0
# SCRUGGS, EARL | 0
# CLAPTON, ERIC | 0
# [blanks]
# JOPLIN, SCOTT | 0
# JOPLIN, JANIS | 0
# MORRISON, VAN | 0
# SPIRIT | 0
# JAMES, ETTA | 0
# SANTANA | 0
# IRON BUTTERFLY | 0
# [blanks]
# DAVIS, MILES | 0
# PINK FLOYD | 0
# ALLMAN BROTHERS, THE | 0
# ROLLING STONES, THE | 0
# RAITT, BONNIE | 0
# BLONDIE | 0
# BEACH BOYS, THE | 0
# BEATLES, THE | 0

# So the full topological sort must have this exact sequence of white entries.
# My sort has JAMES at pos 14 before JOHN at pos 15, which means JAMES
# comes between CLAPTON (W1, pos 13) and JOPLIN SCOTT (W2, pos 24).
# That puts JAMES in the first yellow section... but the page has JAMES
# in W2 (the middle white block after the first yellow section).

# This confirms there IS a problem with my sort. JAMES should sort AFTER
# the first yellow section but my sort puts it between W1 and W2.

# OR... my topology is fine but the page's "white groups" are just
# reference markers and JAMES truly sorts into that position topologically
# (it just happens to be a 0-digit entry that the setter put in W2 for
# presentation purposes).

# The key realization: The page's presentation groups (W1, yellow1, W2,
# yellow2, W3) may NOT correspond to contiguous blocks in the topological
# sort. The setter may have arranged them this way for readability,
# showing SOME of the correctly-placed entries but grouping them.

# What matters for the answer is ONLY the order of the 15 numbered entries.
# Those digits, in topological sort order, give the coordinates.

# Let me just try different coordinate parsings of "241562338188467":
print("Trying all reasonable parsings:")
print(f"  Raw: {d}")
print(f"  N 24 15.623  W 081 88.467  <- minutes > 59, INVALID")
print(f"  N 24 15.623  W 381 88.467  <- W > 180, INVALID")

# What if I misidentified which digits go to which performers?
# Let me double-check the performer-digit assignments from the first table.
print("\n\nPerformer-digit assignments from puzzle:")
assignments = {
    'ALLMAN BROTHERS, THE': 0, 'BEACH BOYS, THE': 0, 'BEATLES, THE': 0,
    'BLONDIE': 0, 'CARS, THE': 8, 'CLAPTON, ERIC': 0, 'DAVIS, MILES': 0,
    'DONOVAN': 6, 'DOORS, THE': 7, 'DYLAN, BOB': 4, 'HEART': 0,
    'HENDRIX, JIMI': 1, 'HOUSTON, THELMA': 3, 'IRON BUTTERFLY': 0,
    'JAMES, ETTA': 0, 'JOHN, ELTON': 2, 'JOPLIN, JANIS': 0,
    'JOPLIN, SCOTT': 0, 'LED ZEPPLIN': 6, 'LYNYRD SKYNYRD': 4,
    'MITCHELL, JONI': 0, 'MOODY BLUES, THE': 8, 'MORRISON, VAN': 0,
    'PINK FLOYD': 0, 'RAITT, BONNIE': 0, 'ROLLING STONES, THE': 0,
    'SANTANA': 0, 'SCRUGGS, EARL': 0, 'SIMON, PAUL': 0,
    'SPIRIT': 0, 'STEELY DAN': 0, 'STEPPENWOLF': 0,
    'SWEETWATER': 0, 'TANGERINE DREAM': 0, 'VENTURES, THE': 2,
    'WHO, THE': 5, 'WONDER, STEVIE': 8, 'YOUNGBLOODS, THE': 3,
    'ZAPPA, FRANK': 0, 'ZOMBIES, THE': 1,
}

# Hmm wait, I just realized: ALL entries in the alphabetical table
# have numbers shown. Many are 0. But what if "0" literally means
# the digit 0, and ALL 39 performers contribute a digit?
# That would give 39 digits total, not 15.
#
# Re-reading: "Fill in the remaining performers (highlighted in yellow)
# with their associated numbers and you will have the location"
#
# The YELLOW performers need to be filled in with their numbers.
# The non-yellow (white) performers are already shown with 0.
# So ALL 39 performers contribute a digit, and most are 0.
# The coordinates are formed by the 39 digits in sneaky sort order!

# Let me try that!
all_performers = list(assignments.items())
sorted_all = sorted(all_performers, key=lambda x: make_key(x[0]))

all_digits = [num for _, num in sorted_all]
all_digit_str = ''.join(map(str, all_digits))
print(f"\nAll 39 digits in sneaky order: {all_digit_str}")
print(f"Length: {len(all_digit_str)}")

# Hmm, that's mostly zeros: 000240100560002300030081000000004006700000
# Way too many zeros.

# OK so it's definitely just the 15 non-zero digits. Let me try
# rearranging. What if my sort order for a few entries is wrong due
# to incorrect topology of one letter?

# Let me try: what if R has 0 holes (not 1)?
# In a very simple stick font, R could be drawn as just angles: |/\
# with no enclosed region.
def make_key_noR(name):
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    result = []
    for c in n:
        if not c.isalpha():
            continue
        c = c.upper()
        if c == 'B':
            result.append(2)
        elif c in 'ADOPQ':  # R removed from 1-hole group
            result.append(1)
        else:
            result.append(0)
    return result

sorted_noR = sorted(numbered, key=lambda x: make_key_noR(x[0]))
digits_noR = ''.join(str(num) for _, num in sorted_noR)
print(f"\nWith R=0 holes: {digits_noR}")

# What if Q has 0 holes? (Q as just a circle with a tail crossing it)
def make_key_noQ(name):
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    result = []
    for c in n:
        if not c.isalpha():
            continue
        c = c.upper()
        if c == 'B':
            result.append(2)
        elif c in 'ADOPR':  # Q removed
            result.append(1)
        else:
            result.append(0)
    return result

sorted_noQ = sorted(numbered, key=lambda x: make_key_noQ(x[0]))
digits_noQ = ''.join(str(num) for _, num in sorted_noQ)
print(f"With Q=0 holes: {digits_noQ}")

# What about 4 as a digit... maybe the '4' next to 'THE' means
# something different in the scrape?

# Let me try: what if we DON'T strip "THE"?
def make_key_keepTHE(name):
    n = name.strip()
    n = n.replace(',', '').replace(' ', '')
    return [topo(c) for c in n if c.isalpha()]

sorted_keepTHE = sorted(numbered, key=lambda x: make_key_keepTHE(x[0]))
digits_keepTHE = ''.join(str(num) for _, num in sorted_keepTHE)
print(f"Keeping THE: {digits_keepTHE}")

# Let me try: what about parsing N 40 15.623 W 081 88.467?
# N 40 would need "40" as first two digits. We have "24".
# Unless the digit ordering is different...

# What if the sort order is REVERSED? (descending)
sorted_rev = sorted(numbered, key=lambda x: make_key(x[0]), reverse=True)
digits_rev = ''.join(str(num) for _, num in sorted_rev)
print(f"Reversed: {digits_rev}")

# N 76 48.818 W 033 25.142? Hmm, 76 north is arctic. And W 033 is Atlantic ocean.

# What if only 14 digits are used (skip one)?
# Or what if some digits are 2-digit numbers?

# The cache page says D4, T1.5. Let me look for caches by TimeSeeker
# to get an idea of the area.
print("\n\nLet me check if any parsing gives valid coords near a US city:")
# Common areas for geocaches:
# Northeast US: N 40-42, W 073-076
# Mid-Atlantic: N 38-40, W 076-078
# Southeast: N 33-35, W 084-087
# Florida Keys: N 24-25, W 080-082

# "241562338188467" - if N 24: Florida Keys area
# N 24 15.623 ... need W 080-082 area
# Remaining: 38188467
# W 081 88.467 - minutes 88 > 59, INVALID
#
# But what if there are fewer lat digits?
# N 24 15.6 W 23 38.188 - W 23 doesn't exist
#
# Or maybe the number of digits isn't 15. Let me recount the numbered entries.
print("\nRecounting from original table:")
count = 0
for name in sorted(assignments.keys()):
    val = assignments[name]
    if val > 0:
        count += 1
        print(f"  {name}: {val}")
print(f"Total non-zero entries: {count}")
