#!/usr/bin/env python3
"""
Solver for GC3HAYE - Sneaky Sort
Topological sort of band/artist names by letter hole count.
"""

def topo(letter):
    """Number of enclosed regions (holes) in a simple sans-serif capital letter."""
    letter = letter.upper()
    if letter == 'B':
        return 2
    elif letter in 'ADOPQR':
        return 1
    elif letter.isalpha():
        return 0
    return None

def make_key(name):
    """Generate topological sort key from performer name."""
    n = name.strip()
    # Remove ", THE" suffix (hint 1: simplified)
    if n.endswith(', THE'):
        n = n[:-5]
    # Remove commas and spaces to get pure letter sequence
    letters = [c for c in n if c.isalpha()]
    return [topo(c) for c in letters]

# The 15 numbered performers (non-zero digits) and their assigned digits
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

print("NUMBERED PERFORMERS IN SNEAKY (TOPOLOGICAL) ORDER:")
print("=" * 65)
for i, (name, num) in enumerate(sorted_numbered, 1):
    key = make_key(name)
    print(f"  {i:2d}. {name:30s}  digit={num}  key={key}")

digits = [num for _, num in sorted_numbered]
digit_str = ''.join(map(str, digits))
print(f"\nAll digits in order: {digit_str}")
print(f"Number of digits: {len(digits)}")

# 15 digits should form coordinates: N DD MM.MMM W DDD MM.MMM
# Typical format for US geocaching: N 4X XX.XXX W 0XX XX.XXX
# That would be: 2 + 2 + 3 = 7 digits for lat, 3 + 2 + 3 = 8 for lon = 15 total
if len(digits) == 15:
    lat_deg = digit_str[0:2]
    lat_min = digit_str[2:4]
    lat_dec = digit_str[4:7]
    lon_deg = digit_str[7:10]
    lon_min = digit_str[10:12]
    lon_dec = digit_str[12:15]
    print(f"\nCoordinates: N {lat_deg} {lat_min}.{lat_dec}  W {lon_deg} {lon_min}.{lon_dec}")
    print(f"             N {lat_deg}° {lat_min}.{lat_dec}'  W {lon_deg}° {lon_min}.{lon_dec}'")

# Also verify the full sort order including non-numbered performers
all_performers = [
    ('ALLMAN BROTHERS, THE', 0),
    ('BEACH BOYS, THE', 0),
    ('BEATLES, THE', 0),
    ('BLONDIE', 0),
    ('CARS, THE', 8),
    ('CLAPTON, ERIC', 0),
    ('DAVIS, MILES', 0),
    ('DONOVAN', 6),
    ('DOORS, THE', 7),
    ('DYLAN, BOB', 4),
    ('HEART', 0),
    ('HENDRIX, JIMI', 1),
    ('HOUSTON, THELMA', 3),
    ('IRON BUTTERFLY', 0),
    ('JAMES, ETTA', 0),
    ('JOHN, ELTON', 2),
    ('JOPLIN, JANIS', 0),
    ('JOPLIN, SCOTT', 0),
    ('LED ZEPPLIN', 6),
    ('LYNYRD SKYNYRD', 4),
    ('MITCHELL, JONI', 0),
    ('MOODY BLUES, THE', 8),
    ('MORRISON, VAN', 0),
    ('PINK FLOYD', 0),
    ('RAITT, BONNIE', 0),
    ('ROLLING STONES, THE', 0),
    ('SANTANA', 0),
    ('SCRUGGS, EARL', 0),
    ('SIMON, PAUL', 0),
    ('SPIRIT', 0),
    ('STEELY DAN', 0),
    ('STEPPENWOLF', 0),
    ('SWEETWATER', 0),
    ('TANGERINE DREAM', 0),
    ('VENTURES, THE', 2),
    ('WHO, THE', 5),
    ('WONDER, STEVIE', 8),
    ('YOUNGBLOODS, THE', 3),
    ('ZAPPA, FRANK', 0),
    ('ZOMBIES, THE', 1),
]

sorted_all = sorted(all_performers, key=lambda x: make_key(x[0]))

print("\n\nFULL SNEAKY ORDER (all 39 performers):")
print("=" * 70)
# Track which section we're in
section = 1
prev_num = None
for i, (name, num) in enumerate(sorted_all, 1):
    marker = f"[digit={num}]" if num > 0 else ""
    key = make_key(name)
    print(f"  {i:2d}. {name:30s}  {marker:12s} key={key}")

# Let's verify hint 2: URIAH HEEP between SANTANA and IRON BUTTERFLY
uriah_key = make_key("URIAH HEEP")
santana_key = make_key("SANTANA")
iron_key = make_key("IRON BUTTERFLY")
print(f"\nHint 2 verification:")
print(f"  SANTANA:        {santana_key}")
print(f"  URIAH HEEP:     {uriah_key}")
print(f"  IRON BUTTERFLY: {iron_key}")
print(f"  SANTANA < URIAH HEEP: {santana_key < uriah_key}")
print(f"  URIAH HEEP < IRON:    {uriah_key < iron_key}")

# Verify hint 2: BAD COMPANY after everything, LISTENING before everything
bad_key = make_key("BAD COMPANY")
listen_key = make_key("LISTENING")
print(f"\n  BAD COMPANY:  {bad_key}  (should be last)")
print(f"  LISTENING:    {listen_key}  (should be first)")

# Check if all known white-background entries are in the page's stated order
print("\n\nVerifying known order from page:")
known_from_page = [
    'SIMON, PAUL', 'MITCHELL, JONI', 'SWEETWATER', 'SCRUGGS, EARL', 'CLAPTON, ERIC',
    'JOPLIN, SCOTT', 'JOPLIN, JANIS', 'MORRISON, VAN', 'SPIRIT', 'JAMES, ETTA',
    'SANTANA', 'IRON BUTTERFLY',
    'DAVIS, MILES', 'PINK FLOYD', 'ALLMAN BROTHERS, THE', 'ROLLING STONES, THE',
    'RAITT, BONNIE', 'BLONDIE', 'BEACH BOYS, THE', 'BEATLES, THE'
]
sorted_names = [name for name, _ in sorted_all]
for name in known_from_page:
    pos = sorted_names.index(name) + 1
    print(f"  {name:30s} -> position {pos}")
