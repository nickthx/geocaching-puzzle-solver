#!/usr/bin/env python3
"""GC3HAYE - corrected solver with 40 performers and 20 yellow slots."""

def topo(c):
    c = c.upper()
    if c == 'B': return 2
    elif c in 'ADOPQR': return 1
    elif c.isalpha(): return 0
    return None

def make_key(name):
    n = name.strip()
    if n.endswith(', THE'): n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    return [topo(c) for c in n if c.isalpha()]

white = {'SIMON, PAUL', 'MITCHELL, JONI', 'SWEETWATER', 'SCRUGGS, EARL', 'CLAPTON, ERIC',
         'JOPLIN, SCOTT', 'JOPLIN, JANIS', 'MORRISON, VAN', 'SPIRIT', 'JAMES, ETTA',
         'SANTANA', 'IRON BUTTERFLY',
         'DAVIS, MILES', 'PINK FLOYD', 'ALLMAN BROTHERS, THE', 'ROLLING STONES, THE',
         'RAITT, BONNIE', 'BLONDIE', 'BEACH BOYS, THE', 'BEATLES, THE'}

performers = {
    'ALLMAN BROTHERS, THE': 0, 'BEACH BOYS, THE': 0, 'BEATLES, THE': 0,
    'BLONDIE': 0, 'CARS, THE': 8, 'CLAPTON, ERIC': 0, 'DAVIS, MILES': 0,
    'DONOVAN': 6, 'DOORS, THE': 7, 'DYLAN, BOB': 4, 'HEART': 0,
    'HENDRIX, JIMI': 1, 'HOUSTON, THELMA': 3, 'IRON BUTTERFLY': 0,
    'JAMES, ETTA': 0, 'JOHN, ELTON': 2, 'JOPLIN, JANIS': 0,
    'JOPLIN, SCOTT': 0, 'LED ZEPPLIN': 6, 'LYNYRD SKYNYRD': 4,
    'MITCHELL, JONI': 0, 'MOODY BLUES, THE': 8, 'MORRISON, VAN': 0,
    'PINK FLOYD': 0, 'RAITT, BONNIE': 0, 'ROLLING STONES, THE': 0,
    'SANTANA': 0, 'SCRUGGS, EARL': 0, 'SIMON, PAUL': 0, 'SPIRIT': 0,
    'STEELY DAN': 0, 'STEPPENWOLF': 0, 'SWEETWATER': 0,
    'TANGERINE DREAM': 0, 'VENTURES, THE': 2, 'WHO, THE': 5,
    'WONDER, STEVIE': 8, 'YOUNGBLOODS, THE': 3, 'ZAPPA, FRANK': 0,
    'ZOMBIES, THE': 1,
}

yellow = [(k,v) for k,v in performers.items() if k not in white]
yellow_sorted = sorted(yellow, key=lambda x: make_key(x[0]))
digits = [v for _, v in yellow_sorted]
dstr = ''.join(map(str, digits))

print("20 yellow entries in topological order:")
for i, (name, num) in enumerate(yellow_sorted):
    print(f"  {i+1:2d}. {name:30s} d={num}  key={make_key(name)}")
print(f"\n20 digits: {dstr}")
print(f"Section 1: {dstr[:10]}")
print(f"Section 2: {dstr[10:]}")

# The format must accommodate 20 digits in an Ohio coordinate.
# Let me think about what coordinates look like for this area.
#
# TimeSeeker's caches are near Columbus, OH area.
# Typical coords: N 40 0X.XXX W 082 5X.XXX (or similar)
# Or: N 40 0X.XXX W 083 0X.XXX
#
# Standard format: N DD MM.MMM W DDD MM.MMM = 15 numeric digits
# With higher precision: N DD MM.MMMM W DDD MM.MMMM = 17 digits
# Extended: N DD MM.MMMMM W DDD MM.MMMMM = 19 digits
#
# Hmm, 19 is close to 20 but not exact.
# Unless one section has 4 decimal places and the other has 5?
# N DD MM.MMMM W DDD MM.MMMMM = 2+2+4 + 3+2+5 = 18. No.
# N DD MM.MMMMM W DDD MM.MMMMM = 2+2+5 + 3+2+5 = 19. No.
# N DD MM.MMMMMM W DDD MM.MMMMM = 2+2+6 + 3+2+5 = 20! Yes!
# But 6 decimal places on latitude and 5 on longitude? Unusual.

# OR: 10 digits per section, each section is a complete half:
# Lat: DD MM.MMMMMM = 2+2+6 = 10 digits
# Lon: DDD MM.MMMMM = 3+2+5 = 10 digits
# This works! Total = 20!

# BUT with standard geocaching (3 decimal places on minutes):
# Maybe the extra digits are intentional for this puzzle format.
# Geocaching.com only uses 3 decimal places typically.

# Let me try: only first 3 decimal places matter
# Lat: N {s1[0:2]} {s1[2:4]}.{s1[4:7]}  (ignore s1[7:10])
# Lon: W {s2[0:3]} {s2[3:5]}.{s2[5:8]}  (ignore s2[8:10])
s1 = dstr[:10]
s2 = dstr[10:]

lat = f"N {s1[0:2]} {s1[2:4]}.{s1[4:7]}"
lon = f"W {s2[0:3]} {s2[3:5]}.{s2[5:8]}"
print(f"\nN {s1[0:2]} {s1[2:4]}.{s1[4:7]}  W {s2[0:3]} {s2[3:5]}.{s2[5:8]}")
print(f"Full precision: N {s1[0:2]} {s1[2:4]}.{s1[4:]}  W {s2[0:3]} {s2[3:5]}.{s2[5:]}")

# s1 = "0241056023" -> N 02 41.056 -> latitude 2 degrees? NO. Way too south.
# Problem: first digit is 0 (STEELY DAN, digit=0).
# For N 40, we'd need 4 as the first yellow digit.

# WAIT. Maybe the non-zero digits form the answer, not ALL 20.
# There are exactly 15 non-zero performers in yellow slots.
# And 15 = standard geocaching coordinate digits!
# The 5 zero-digit yellows (STEELY DAN, STEPPENWOLF, HEART, TANGERINE DREAM, ZAPPA)
# might just be fillers that don't contribute to coordinates.

nonzero_yellow = [(name, num) for name, num in yellow_sorted if num > 0]
nz_digits = ''.join(str(v) for _, v in nonzero_yellow)
print(f"\n15 non-zero yellow digits: {nz_digits}")

# Split: N DD MM.MMM (7) W DDD MM.MMM (8)
if len(nz_digits) == 15:
    lat = f"N {nz_digits[0:2]} {nz_digits[2:4]}.{nz_digits[4:7]}"
    lon = f"W {nz_digits[7:10]} {nz_digits[10:12]}.{nz_digits[12:15]}"
    print(f"Attempt: {lat}  {lon}")

    lat_deg = int(nz_digits[0:2])
    lat_min = float(f"{nz_digits[2:4]}.{nz_digits[4:7]}")
    lon_deg = int(nz_digits[7:10])
    lon_min = float(f"{nz_digits[10:12]}.{nz_digits[12:15]}")

    print(f"Lat: {lat_deg} deg, {lat_min} min")
    print(f"Lon: {lon_deg} deg, {lon_min} min")

    valid = 39 <= lat_deg <= 41 and 0 <= lat_min < 60 and \
            80 <= lon_deg <= 84 and 0 <= lon_min < 60
    print(f"Valid for Ohio: {valid}")

# That gives "241562338188467" -> N 24 15.623 W 381 88.467 -> INVALID
# Same as before.

# The problem must be in my sort order. Let me try to work BACKWARDS.
# If the coordinates should be N 40 XX.XXX W 082 XX.XXX (or 083):
# The 15 non-zero digits must include 4,0 for N 40 -> but we have no 0!
# All 15 non-zero digits are: 1,1,2,2,3,3,4,4,5,6,6,7,8,8,8
# There's no 0 in the non-zero set!

# So the coordinate MUST include some zero-digit performers.
# The zeros are important! They're the "0" in "40" and "08X".

# So ALL 20 digits are needed, and the coordinate format uses 20 digits.
# OR: the answer uses a subset of all 40 digits (including white 0s).

# Actually, if the answer needs N 40 XX.XXX W 082 XX.XXX:
# 4,0,X,X,X,X,X,0,8,2,X,X,X,X,X = 15 digits where known = 4,0,0,8,2 and rest = unknowns
# But ALL performers have digits. The white performers give 0.
# So '0' in coordinates comes from white performers being in those positions.

# The FULL 40-digit string (all performers in topological order):
all_sorted = sorted(performers.items(), key=lambda x: make_key(x[0]))
all_digits = ''.join(str(v) for _, v in all_sorted)
print(f"\nAll 40 digits: {all_digits}")

# Find contiguous non-zero sections:
sections = []
current = ""
for d in all_digits:
    current += d
sections_by_10 = [all_digits[i:i+10] for i in range(0, 40, 10)]
print("Grouped by 10:")
for i, s in enumerate(sections_by_10):
    print(f"  Group {i+1}: {s}")

# Now try to parse as coordinates from ALL 40 digits
# N 40 XX.XXX W 083 XX.XXX  total = 15 significant digits
# The 40 digits include those 15 significant + 25 extra zeros

# The coordinate must be embedded in the 40-digit string.
# Let me find where "40" appears followed by reasonable minute digits,
# and where "082" or "083" appears.

print("\nSearching for coordinate patterns in 40-digit string:")
print(f"Full: {all_digits}")

# Positions of each digit:
for i, d in enumerate(all_digits):
    if d != '0':
        print(f"  Position {i+1}: {d}")
