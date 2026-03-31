#!/usr/bin/env python3
"""GC3HAYE solver - analyze section boundaries."""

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
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    return [topo(c) for c in n if c.isalpha()]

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

white_group1 = {'SIMON, PAUL', 'MITCHELL, JONI', 'SWEETWATER', 'SCRUGGS, EARL', 'CLAPTON, ERIC'}
white_group2 = {'JOPLIN, SCOTT', 'JOPLIN, JANIS', 'MORRISON, VAN', 'SPIRIT', 'JAMES, ETTA', 'SANTANA', 'IRON BUTTERFLY'}
white_group3 = {'DAVIS, MILES', 'PINK FLOYD', 'ALLMAN BROTHERS, THE', 'ROLLING STONES, THE', 'RAITT, BONNIE', 'BLONDIE', 'BEACH BOYS, THE', 'BEATLES, THE'}

sorted_all = sorted(all_performers, key=lambda x: make_key(x[0]))

print("Full sorted list with section markers:")
print("=" * 70)
for i, (name, num) in enumerate(sorted_all, 1):
    if name in white_group1:
        group = "W1"
    elif name in white_group2:
        group = "W2"
    elif name in white_group3:
        group = "W3"
    else:
        group = f"Y(d={num})"
    print(f"  {i:2d}. {name:30s} {group:10s} key={make_key(name)}")

# Now extract just the yellow entries with their digits
print("\n\nYellow entries in topological order:")
yellow_numbered = []
for name, num in sorted_all:
    if name not in white_group1 and name not in white_group2 and name not in white_group3:
        marker = f"digit={num}" if num > 0 else "d=0"
        print(f"  {name:30s}  {marker}")
        if num > 0:
            yellow_numbered.append((name, num))

digits = [num for _, num in yellow_numbered]
digit_str = ''.join(map(str, digits))
print(f"\nDigit sequence from numbered yellows: {digit_str}")
print(f"Count: {len(digits)}")

# Try various coordinate parsings
print("\n\nPossible coordinate interpretations:")
d = digit_str
# Standard geocaching: N DD MM.MMM W DDD MM.MMM
if len(d) >= 15:
    print(f"  N {d[0:2]} {d[2:4]}.{d[4:7]}  W {d[7:10]} {d[10:12]}.{d[12:15]}")
    # Try shifting
    print(f"  N {d[0:2]} {d[2:4]}.{d[4:7]}  W 0{d[7:9]} {d[9:11]}.{d[11:14]}")
    # Another split
    print(f"  N {d[0:2]} {d[2:4]}.{d[4:7]}  W {d[7:10]} {d[10:12]}.{d[12:15]}")

# What if it needs rearranging? Section 1 = lat, Section 2 = lon?
# Find where ZOMBIES and CARS split
zombies_idx = None
cars_idx = None
for i, (name, num) in enumerate(yellow_numbered):
    if name == 'ZOMBIES, THE':
        zombies_idx = i
    if name == 'CARS, THE':
        cars_idx = i

print(f"\nZOMBIES at yellow index {zombies_idx}, CARS at yellow index {cars_idx}")
print("Hint 3: ZOMBIES in section 1, CARS in section 2")
print(f"Section 1 numbered digits (indices 0-{zombies_idx}): ", end="")
sec1 = [num for _, num in yellow_numbered[:zombies_idx+1]]
print(''.join(map(str, sec1)))
print(f"Section 2 numbered digits (indices {cars_idx}-end): ", end="")
sec2 = [num for _, num in yellow_numbered[cars_idx:]]
print(''.join(map(str, sec2)))

# Combine: sec1 might be latitude digits, sec2 might be longitude digits
all_d = sec1 + sec2
print(f"\nAll digits: {''.join(map(str, all_d))}")
