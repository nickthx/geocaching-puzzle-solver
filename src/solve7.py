#!/usr/bin/env python3
"""GC3HAYE - try to find coordinates in the 40-digit string."""

# Full 40 digits from topological sort of all performers:
# 0002401050600023030081800008000400067000
#
# TimeSeeker is in central Ohio. Expected: N 40 0X.XXX W 082 XX.XXX or W 083 XX.XXX
#
# Positions of non-zero digits:
# 4:2, 5:4, 7:1, 9:5, 11:6, 15:2, 16:3, 18:3, 21:8, 22:1, 23:8, 28:8, 32:4, 36:6, 37:7

d = "0002401050600023030081800008000400067000"

# The puzzle says "you will have the location of the cache"
# Maybe just the non-zero digits in order: 2, 4, 1, 5, 6, 2, 3, 3, 8, 1, 8, 8, 4, 6, 7
# = "241562338188467"

# But I also know the yellow sections are rows 6-15 and 23-32 of the table.
# In the full 40-entry sort, yellow entries are scattered.
# But in the TABLE layout, they're in two blocks.

# Wait. The TABLE layout IS the answer. The puzzle says to fill in
# the yellow cells. The digits in the yellow cells, read in table order,
# give the coordinates.

# Table layout:
# Rows 1-5: white (SIMON, MITCHELL, SWEETWATER, SCRUGGS, CLAPTON) = digits 0,0,0,0,0
# Rows 6-15: yellow section 1 = 10 digits
# Rows 16-22: white (JOPLIN S, JOPLIN J, MORRISON, SPIRIT, JAMES, SANTANA, IRON B) = 0,0,0,0,0,0,0
# Rows 23-32: yellow section 2 = 10 digits
# Rows 33-40: white (DAVIS, PINK FLOYD, ALLMAN, ROLLING, RAITT, BLONDIE, BEACH, BEATLES) = 0,0,0,0,0,0,0,0

# The ANSWER is the 20 yellow digits.
# Yellow section 1 = first 10 yellow entries in sort order
# Yellow section 2 = next 10 yellow entries in sort order
# Total = 20 digits

# My yellow digit string: "02410560230381880467"
# Section 1: "0241056023"
# Section 2: "0381880467"

# For Ohio: N 40 XX.XXX W 082 XX.XXX
# What if we rearrange? Section 1 starts with 0, not 4.
# Could the white entries' "0" digits actually contribute?

# Actually, I just realized something. Let me re-read the puzzle more carefully:
# "Fill in the remaining performers (highlighted in yellow) with their
# ASSOCIATED NUMBERS and you will have the location of the cache."
#
# Associated numbers = the digit assigned to each performer.
# You fill them into the yellow cells of the sneaky order table.
# Reading the # column of the sneaky order table gives the coordinates.
#
# But the white rows all have 0 in the # column.
# So the full # column reads: 0,0,0,0,0,[10 yellow digits],0,0,0,0,0,0,0,[10 yellow digits],0,0,0,0,0,0,0,0
# That's 40 digits but all the white ones are 0.
#
# If we only read the yellow digits: 20 digits.
# These 20 digits must encode coordinates somehow.

# OK let me try EVERY possible parsing of 20 digits as coordinates:
yellow_digits = "02410560230381880467"

# Try different splits between lat and lon (7-13 to 13-7):
print("Trying all lat/lon splits of 20 digits:")
print(f"Digits: {yellow_digits}")
print()

for lat_len in range(6, 14):
    lon_len = 20 - lat_len
    lat_str = yellow_digits[:lat_len]
    lon_str = yellow_digits[lat_len:]

    # Try parsing latitude
    for lat_deg_len in [1, 2]:
        lat_deg = int(lat_str[:lat_deg_len])
        lat_rest = lat_str[lat_deg_len:]
        if len(lat_rest) < 2:
            continue
        lat_min_int = int(lat_rest[:2])
        lat_min_dec = lat_rest[2:]
        if lat_min_int >= 60:
            continue
        lat_min = float(f"{lat_rest[:2]}.{lat_rest[2:]}")

        # Try parsing longitude
        for lon_deg_len in [2, 3]:
            if lon_deg_len > len(lon_str):
                continue
            lon_deg = int(lon_str[:lon_deg_len])
            lon_rest = lon_str[lon_deg_len:]
            if len(lon_rest) < 2:
                continue
            lon_min_int = int(lon_rest[:2])
            if lon_min_int >= 60:
                continue
            lon_min = float(f"{lon_rest[:2]}.{lon_rest[2:]}")

            # Check Ohio validity
            if 39 <= lat_deg <= 41 and 80 <= lon_deg <= 84:
                lat_fmt = f"N {lat_deg} {lat_rest[:2]}.{lat_rest[2:]}"
                lon_fmt = f"W {lon_deg} {lon_rest[:2]}.{lon_rest[2:]}"
                print(f"  VALID: {lat_fmt}  {lon_fmt}  (lat_len={lat_len}, lon_len={lon_len})")

# Also try with latitude and longitude sections being 10 each but
# different parsing:
print("\n\nTrying 10+10 split with various formats:")
s1 = yellow_digits[:10]
s2 = yellow_digits[10:]

# What if section 1 doesn't start from the beginning?
# What if there's a different arrangement?

# Try: read section 1 digits then section 2 digits as one continuous string
# and try all coordinate parsings
combined = s1 + s2
# Same as yellow_digits, already tried above

# What about: the digits from JUST the numbered performers?
# (ignoring zero-digit yellow performers)
print("\n\nJust numbered performers (15 digits): 241562338188467")
nd = "241562338188467"

for lat_len in range(6, 10):
    lon_len = 15 - lat_len
    lat_str = nd[:lat_len]
    lon_str = nd[lat_len:]

    for lat_deg_len in [2]:
        lat_deg = int(lat_str[:lat_deg_len])
        lat_rest = lat_str[lat_deg_len:]
        if len(lat_rest) < 2: continue
        lat_min_int = int(lat_rest[:2])
        if lat_min_int >= 60: continue

        for lon_deg_len in [2, 3]:
            if lon_deg_len > len(lon_str): continue
            lon_deg = int(lon_str[:lon_deg_len])
            lon_rest = lon_str[lon_deg_len:]
            if len(lon_rest) < 2: continue
            lon_min_int = int(lon_rest[:2])
            if lon_min_int >= 60: continue

            if 39 <= lat_deg <= 41 and 80 <= lon_deg <= 84:
                lat_fmt = f"N {lat_deg} {lat_rest[:2]}.{lat_rest[2:]}"
                lon_fmt = f"W {lon_deg} {lon_rest[:2]}.{lon_rest[2:]}"
                print(f"  VALID: {lat_fmt}  {lon_fmt}")

# Hmm, none of these work because the digit sequence doesn't have "40" followed
# by valid minutes, then "08X" followed by valid minutes.
#
# The sequence starts with 2,4,1,5 which never gives lat=40 or 41.
#
# CONCLUSION: My topological sort order must be wrong for some letters.
# Let me think about what letter topology would give "40" at the start.
# For "40" we need performers sorted so that the first numbered one gives 4
# and the second gives 0.
#
# LYNYRD SKYNYRD = 4 and STEELY DAN = 0.
# For LYNYRD to come before the others, its key must be smaller.
# Current: LYNYRD = [0,0,0,0,1,1,0,0,0,0,0,1,1]
# The 5th position is 1 (from D in SKYNYRD: S=0,K=0,Y=0,N=0,R=1,D=1)
# Wait, LYNYRD: L=0,Y=0,N=0,Y=0,R=1,D=1,S=0,K=0,Y=0,N=0,Y=0,R=1,D=1
# Hmm, that's [0,0,0,0,1,1,0,0,0,0,0,1,1]
# Pos 5 = R = 1 hole. For LYNYRD to sort first among numbered performers,
# all other numbered performers must have a 1 at some earlier position.
# VENTURES = [0,0,0,0,0,1,0,0] - at pos 5, V=0,E=0,N=0,T=0,U=0,R=1
# Pos 1-4 for VENTURES: all 0.
# Pos 1-4 for LYNYRD: all 0.
# Pos 5: VENTURES has 0 (U), LYNYRD has 1 (R). So VENTURES < LYNYRD. Correct.
#
# For LYNYRD to come first we'd need VENTURES to NOT come first.
# But VENTURES has key [0,0,0,0,0,1,0,0] which is smaller than LYNYRD's
# [0,0,0,0,1,1,...] at position 5. So VENTURES always comes before LYNYRD.
# VENTURES digit = 2.
#
# So the first non-zero digit is always 2 (VENTURES), not 4.
# Unless my letter topology for V, E, N, T, U, R is wrong.
# V = 0 holes (two lines meeting at bottom). Correct.
# E = 0 holes (horizontal lines + vertical). Correct.
# N = 0 holes. Correct.
# T = 0 holes. Correct.
# U = 0 holes (horseshoe). Correct.
# R = 1 hole? This is the questionable one.
#
# If R = 0 holes: VENTURES key becomes [0,0,0,0,0,0,0,0] = all zeros!
# That would make VENTURES sort very early (like LISTENING from hint 2).
# VENTURES digit = 2, so first digit would still be 2.
#
# For first digit to be 4 (LYNYRD SKYNYRD), we need ALL of these to
# sort AFTER LYNYRD: VENTURES, HENDRIX, WHO, LED ZEPPLIN, etc.
# That's not going to happen with any reasonable letter topology.

# Let me reconsider the problem entirely. Maybe I have the wrong
# understanding of what "associated numbers" means.
#
# What if the #column doesn't map to coordinate digits directly?
# What if the # means something else, like position in alphabet,
# index, or something that needs further transformation?
#
# Or what if the coordinates use ALL 40 digits and we extract
# specific positions based on some pattern?

# Let me re-read one more time: "Fill in the remaining performers
# (highlighted in yellow) with their associated numbers and you will
# have the location of the cache."
#
# "Fill in... with their associated numbers" = write each performer's
# number in the yellow cells of the sneaky table.
# "you will have the location" = the filled-in numbers give the coordinates.
#
# The KEY question: do the yellow numbers directly spell out coordinates,
# or do they need to be combined with the white 0s?
#
# I think only the YELLOW cells' digits matter (20 digits), and the
# white cells' 0s are just placeholders showing "no digit here."
#
# But 20 digits don't parse as standard Ohio coordinates...
#
# UNLESS the puzzle's coordinates are NOT in Ohio! Maybe it's somewhere
# else entirely. Let me try broader coordinate ranges.

print("\n\nBroadening search - trying all US coordinates:")
for lat_len in range(6, 14):
    lon_len = 20 - lat_len
    lat_str = yellow_digits[:lat_len]
    lon_str = yellow_digits[lat_len:]

    for lat_deg_len in [1, 2]:
        lat_deg = int(lat_str[:lat_deg_len])
        lat_rest = lat_str[lat_deg_len:]
        if len(lat_rest) < 2: continue
        lat_min_int = int(lat_rest[:2])
        if lat_min_int >= 60: continue
        lat_min = float(f"{lat_rest[:2]}.{lat_rest[2:]}" if lat_rest[2:] else f"{lat_rest[:2]}")

        for lon_deg_len in [2, 3]:
            if lon_deg_len > len(lon_str): continue
            lon_deg = int(lon_str[:lon_deg_len])
            lon_rest = lon_str[lon_deg_len:]
            if len(lon_rest) < 2: continue
            lon_min_int = int(lon_rest[:2])
            if lon_min_int >= 60: continue

            # US coordinates: N 24-49, W 065-125
            if 24 <= lat_deg <= 49 and 65 <= lon_deg <= 125:
                lat_fmt = f"N {lat_deg} {lat_rest[:2]}.{lat_rest[2:]}"
                lon_fmt = f"W {lon_deg} {lon_rest[:2]}.{lon_rest[2:]}"
                print(f"  {lat_fmt}  {lon_fmt}")
