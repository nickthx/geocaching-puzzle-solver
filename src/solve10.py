#!/usr/bin/env python3
"""
GC3HAYE - Fresh approach.

Let me revisit the hints:
1. Names simplified in 2 ways (besides last-name-first):
   a) removing articles? b) removing first names?
2. BAD COMPANY last, LISTENING first, URIAH HEEP between SANTANA and IRON BUTTERFLY
3. ZOMBIES in sec 1, CARS in sec 2
4. Field of mathematics, no arithmetic
5. Start with first letter, then second letter, etc.
6. Some letters equivalent
7. FINAL - Fence
8. NOT ornate (simple font)

"The sort depends only on the performer's name, last-name-first."
"I wrote a two line Unix shell script"

TWO-LINE UNIX SCRIPT. What could it be?
Line 1: Transform the name
Line 2: sort

Simplest:
  sed/tr 'ABC..XYZ' '010...' | sort
or:
  rev | sort    (reverse the string then sort)

Wait... what about:
  tr 'A-Z' 'equivalent_chars' | sort

What if the equivalence is based on the TOPOLOGY of the letter as a graph,
and the mapping replaces each letter with a CANONICAL representative of its
topological class?

0-hole letters -> mapped to '0' (or some char)
1-hole letters -> mapped to '1'
2-hole letters -> mapped to '2'

Then sort the resulting strings.

tr 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' '10000001000000100110000000' | sort

Wait, tr uses 1-to-1 character mapping. B->1 maps B to the character '1',
A->1 also maps to '1'. But we need B->2, A->1.

The tr command: tr 'set1' 'set2' replaces each char in set1 with
the corresponding char in set2.

tr 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' '1200000010000001001100000002'
No wait, that's 26 input chars and 27 output chars. Lengths must match.

A->1, B->2, C->0, D->1, E->0, F->0, G->0, H->0, I->0, J->0, K->0,
L->0, M->0, N->0, O->1, P->1, Q->1, R->1, S->0, T->0, U->0, V->0,
W->0, X->0, Y->0, Z->0

So: tr 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' '12010000000000011100000000'
Then sort the result.

Under this mapping (my standard topology with O=1):
SIMON,PAUL -> SIMONPAUL -> tr -> 0000100100 (using full name SIMONPAUL)
Wait: S->0, I->0, M->0, O->1, N->0, P->1, A->1, U->0, L->0
= "000101100"

Hmm, but the script sorts the TRANSFORMED strings, so:
SIMONPAUL transforms to 000101100
MITCHELLJONI transforms to M->0,I->0,T->0,C->0,H->0,E->0,L->0,L->0,J->0,O->1,N->0,I->0
= "000000000100"

Lexicographic sort: "000000000100" < "000101100"
because at pos 3: '0' < '1'. MITCHELL before SIMON.
Page says SIMON first. Contradicts! (Same as before.)

BUT WHAT IF THE MAPPING IS DIFFERENT?
What if C has a different topology? Or what if the simplification
of names is different?

Hint 1 says "simplified in two ways." What if simplification #2 is
REMOVING DUPLICATE CONSECUTIVE LETTERS?

MITCHELL -> MITCHEL (remove duplicate L)
STEPPENWOLF -> STEPENWOLF (remove duplicate P)
Actually, standard dedup: MITCHELL -> MICHEL (M,I,T,C,H,E,L - remove duplicate L)
Hmm, this changes the comparison.

SIMON: S,I,M,O,N (no dups)
MITCHELL: M,I,T,C,H,E,L (after removing dup L)
Or maybe: no duplicate removal, but removing SILENT letters?

Actually, let me try: what if simplification #2 is that FIRST NAMES
ARE DROPPED entirely?

Sort key for SIMON, PAUL = just SIMON
Sort key for MITCHELL, JONI = just MITCHELL
Sort key for SWEETWATER = SWEETWATER (band, no first name)

SIMON -> S(0),I(0),M(0),O(1),N(0) = [0,0,0,1,0]
MITCHELL -> M(0),I(0),T(0),C(0),H(0),E(0),L(0),L(0) = [0,0,0,0,0,0,0,0]

At pos 3: O(1) > C(0). MITCHELL < SIMON. Still wrong.

What if the shell script uses SORT -R (reverse)?
tr ... | sort -r
Descending order: higher values first.
[0,0,0,1,0] > [0,0,0,0,0,0,0,0] at pos 3. SIMON > MITCHELL in descending.
So SIMON comes first in reverse sort!

But then BAD COMPANY [2,1,1,...] would be at the TOP (first in reverse).
Hint says BAD is LAST. Contradiction.

Unless "last" means last in REVERSE sort = first in forward sort = BAD has
the SMALLEST key. BAD = [2,1,1,...] starting with 2 is the LARGEST.
In reverse sort, largest comes first. BAD = first. Hint says LAST.
Still contradicts.

OK what if the script does something to the name before tr?
Like: rev (reverse the string)?
SIMON -> NOMIS, then tr: N(0),O(1),M(0),I(0),S(0) = [0,1,0,0,0]
MITCHELL -> LLEHCTIM, then tr: L(0),L(0),E(0),H(0),C(0),T(0),I(0),M(0) = [0,0,0,0,0,0,0,0]
Sort: [0,0,0,0,0,0,0,0] < [0,1,0,0,0]. MITCHELL before SIMON. Still wrong!

What about: sort -r (reverse) after rev + tr?
[0,1,0,0,0] (SIMON reversed) > [0,0,0,0,0,0,0,0] (MITCHELL reversed)
Reverse sort: SIMON first ✓!
BAD COMPANY reversed: YNAPMOCBAD -> Y(0),N(0),A(1),P(1),M(0),O(1),C(0),B(2),A(1),D(1)
= [0,0,1,1,0,1,0,2,1,1]
In reverse sort, starts with 0 = relatively low. Would NOT be last.
Hmm.

LISTENING reversed: GNINETSILG -> G(0),N(0),I(0),N(0),E(0),T(0),S(0),I(0),L(0),G(0) = all 0
All zeros. In reverse sort, all-zeros is LAST (smallest = last in descending).
Hint says LISTENING is FIRST. In reverse sort, all-zeros would be LAST.
Contradiction!

OK rev+tr+sort-r doesn't work.

Let me try: what if the two-line script is:
awk '{print length, $0}' | sort -n
(Sort by string length)

No, that gives ties for same-length names and doesn't match.

What about: cut (extract some portion) | sort?
Like: cut first letter | sort
But that's not enough info.

Let me go back to the constraint analysis.
We KNOW:
1) SIMON < MITCHELL (page order)
2) O has 1 hole (from URIAH < IRON at position O vs I)
3) All of LISTENING's letters = class 0 (smallest)
4) B = class 2 (largest, or at least in the same highest class)

For SIMON < MITCHELL with O=1:
SIMON = [0,0,0,1,0,...], MITCHELL = [0,0,0,0,0,0,0,0,...]
At pos 3: 1 > 0. MITCHELL < SIMON.
For SIMON to come first, the COMPARISON must not reach pos 3.
That means one of S, I, or M must differ from M, I, T.

Pos 0: S vs M. If class(S) < class(M): SIMON < MITCHELL ✓!
Could S be class 0 and M be class 1?

M has 0 enclosed regions in topology. But what if the classification
isn't purely about enclosed regions?

Hint 8: "NOT ornate." In simple/stick form:
M is drawn with diagonal lines meeting at peaks.
S is a curve (or two opposite arcs in simple form).

What if the classification is based on whether the letter has DIAGONAL lines?
- Letters with only horizontal/vertical lines: E, F, H, I, L, T
- Letters with diagonals: A, K, M, N, V, W, X, Y, Z
- Letters with curves: B, C, D, G, J, O, P, Q, R, S, U

Under this (straight-only < diagonal < curved):
S = curved = highest class = 2
M = diagonal = middle class = 1
At pos 0: S(2) > M(1). MITCHELL < SIMON. Wrong direction!

Under (curved < diagonal < straight):
S = 0, M = 1. S < M. SIMON < MITCHELL ✓!
BAD: B = curved = 0. B(0) first? But BAD should be last!

This doesn't work either.

Let me try ONE MORE THING. What about BRAILLE?
Each Braille letter has a pattern of 1-6 dots.
The NUMBER of raised dots:
A=1, B=2, C=2, D=3, E=2, F=3, G=4, H=3, I=2, J=3, K=2, L=3,
M=3, N=4, O=3, P=4, Q=5, R=4, S=3, T=4, U=3, V=4, W=4, X=4, Y=5, Z=4

Under this:
S=3 dots, M=3 dots -> equal! Good.
I=2, I=2 -> equal.
M=3, T=4 -> M < T. At pos 2, SIMON M(3) < MITCHELL T(4).
SIMON < MITCHELL ✓!

But this is arithmetic (counting dots), and hint 4 says "no arithmetic."
Also Braille isn't really "a field of mathematics."

Hmm, but hint 4 says the THEORETICAL BASIS involves math.
The PRACTICAL sort might not require math.
"However, you don't need math to solve..."

So the BASIS is mathematical but you solve it empirically.
Maybe the field IS topology, but the practical approach is just
memorizing which class each letter belongs to.

Going back to: what SPECIFIC letter classifications make ALL constraints work?

Let me write code to check systematically.
"""

from itertools import product

# Fixed: B must be in the highest class.
# Class 0 < Class 1 < Class 2.
# L,I,S,T,E,N,G must be class 0 (from LISTENING).
# B must be class 2 (from BAD COMPANY last).

# The unknown letters and their possible classes (0, 1, or 2):
unknowns = 'ACDFHJKMOOPQRUVWXYZ'
# Remove duplicates:
unknowns = sorted(set(unknowns))  # A,C,D,F,H,J,K,M,O,P,Q,R,U,V,W,X,Y,Z

# Known:
known = {'L': 0, 'I': 0, 'S': 0, 'T': 0, 'E': 0, 'N': 0, 'G': 0, 'B': 2}

# The constraints we need to satisfy:
# From page white-entry order (using last-name-only for people, band-name-sans-THE for bands):

def sort_name(name):
    n = name.strip()
    if n.endswith(', THE'): n = n[:-5]
    if ',' in n:
        # Person: use last name only? Or full name?
        # Let's try LAST NAME ONLY first
        n = n.split(',')[0].strip()
    n = n.replace(' ', '')
    return n

constraints = [
    ('SIMON, PAUL', 'MITCHELL, JONI'),    # SIMON < MITCHELL
    ('MITCHELL, JONI', 'SWEETWATER'),       # MITCHELL < SWEETWATER
    ('SWEETWATER', 'SCRUGGS, EARL'),        # SWEETWATER < SCRUGGS
    ('SCRUGGS, EARL', 'CLAPTON, ERIC'),     # SCRUGGS < CLAPTON
    ('JOPLIN, SCOTT', 'JOPLIN, JANIS'),    # JOPLIN_S < JOPLIN_J
    ('JOPLIN, JANIS', 'MORRISON, VAN'),     # JOPLIN_J < MORRISON
    ('MORRISON, VAN', 'SPIRIT'),            # MORRISON < SPIRIT
    ('SPIRIT', 'JAMES, ETTA'),              # SPIRIT < JAMES
    ('JAMES, ETTA', 'SANTANA'),             # JAMES < SANTANA
    ('SANTANA', 'IRON BUTTERFLY'),          # SANTANA < IRON
    ('DAVIS, MILES', 'PINK FLOYD'),         # DAVIS < PINK FLOYD
    ('PINK FLOYD', 'ALLMAN BROTHERS, THE'), # PINK FLOYD < ALLMAN
    ('ALLMAN BROTHERS, THE', 'ROLLING STONES, THE'),
    ('ROLLING STONES, THE', 'RAITT, BONNIE'),
    ('RAITT, BONNIE', 'BLONDIE'),
    ('BLONDIE', 'BEACH BOYS, THE'),
    ('BEACH BOYS, THE', 'BEATLES, THE'),
]

# Additional constraints from hints:
hint_constraints = [
    ('SANTANA', 'URIAH HEEP'),              # SANTANA < URIAH HEEP
    ('URIAH HEEP', 'IRON BUTTERFLY'),       # URIAH HEEP < IRON
]

# Also: IRON BUTTERFLY < DAVIS (section boundary):
# The last entry in group 2 is IRON BUTTERFLY, first in group 3 is DAVIS.
# All yellow section 2 entries are between them.
# So IRON BUTTERFLY < [all sec 2 yellows] < DAVIS.
# This means IRON BUTTERFLY < DAVIS in the sort.
constraints.append(('IRON BUTTERFLY', 'DAVIS, MILES'))

# And CLAPTON < JOPLIN_SCOTT (with yellow section 1 between them):
constraints.append(('CLAPTON, ERIC', 'JOPLIN, SCOTT'))

# For the JOPLIN,SCOTT < JOPLIN,JANIS constraint:
# If last-name-only: both are "JOPLIN" = same key. Can't distinguish!
# So we MUST use full names (last + first) for sorting.
# Let me switch to full name (remove comma, keep last+first as one string).

def sort_name_full(name):
    n = name.strip()
    if n.endswith(', THE'): n = n[:-5]
    n = n.replace(',', '').replace(' ', '')
    return n

def make_key(name, class_map):
    sn = sort_name_full(name)
    return [class_map.get(c, 0) for c in sn]

def check_constraint(n1, n2, class_map):
    k1 = make_key(n1, class_map)
    k2 = make_key(n2, class_map)
    return k1 < k2

# Start with my standard topology: 0-hole=0, 1-hole=1, 2-hole=2
# and vary only the disputed letters.
# Standard: O=1, A=1, D=1, P=1, Q=1, R=1, C=0, B=2

# The problem is at SIMON < MITCHELL: [0,0,0,1,0...] vs [0,0,0,0,0,0,0,0...]
# We need to either make S < M, or I < I (impossible), or M < T, or O < C.

# Since all of S,M,I,T,C are 0-hole (class 0) in standard topology,
# the first difference is at O(1) vs C(0), which gives MITCHELL < SIMON.

# To fix: either S or M needs to change class, or C needs to be >= 1.
# S can't change (LISTENING constraint: S must be 0).
# T can't change (LISTENING: T must be 0).
# M changing to 1 would fix it: S(0) < M(1), SIMON < MITCHELL ✓!
# But does M=1 make topological sense? M has 0 enclosed regions!

# Let me check if M=1 satisfies ALL other constraints too.
# MORRISON: M(1),O(1),R(1),R(1),I(0),S(0),O(1),N(0),V(0),A(1),N(0)
# Changed: M at position 0 = 1 instead of 0.

# Hmm, let me just try M=1 and see what happens.
test_map = {}
for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    if c == 'B': test_map[c] = 2
    elif c in 'ADOPQR': test_map[c] = 1
    elif c == 'M': test_map[c] = 1  # CHANGED
    elif c.isalpha(): test_map[c] = 0

print("Testing with M=1 (alongside A,D,O,P,Q,R=1):")
all_ok = True
for n1, n2 in constraints + hint_constraints:
    ok = check_constraint(n1, n2, test_map)
    if not ok:
        k1 = make_key(n1, test_map)
        k2 = make_key(n2, test_map)
        print(f"  FAIL: {n1} < {n2}: {k1} vs {k2}")
        all_ok = False

if all_ok:
    print("  ALL CONSTRAINTS SATISFIED!")
else:
    print("  Some constraints failed.")

# Let me try a broader search: try changing each non-fixed letter's class
# one at a time and check if all constraints pass.
print("\n\nSearching for single-letter changes that fix all constraints...")
base_map = {}
for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    if c == 'B': base_map[c] = 2
    elif c in 'ADOPQR': base_map[c] = 1
    else: base_map[c] = 0

# Fixed letters (can't change): L,I,S,T,E,N,G = 0, B = 2
fixed = set('LISTENGB')
changeable = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in fixed]

for letter in changeable:
    for new_class in [0, 1, 2]:
        if new_class == base_map[letter]:
            continue  # Skip no-change
        test = dict(base_map)
        test[letter] = new_class
        if all(check_constraint(n1, n2, test) for n1, n2 in constraints + hint_constraints):
            print(f"  {letter} = {new_class} (was {base_map[letter]}): ALL PASS!")

# Try two-letter changes
print("\nSearching for two-letter changes...")
for i, l1 in enumerate(changeable):
    for l2 in changeable[i+1:]:
        for c1 in [0, 1, 2]:
            for c2 in [0, 1, 2]:
                if c1 == base_map[l1] and c2 == base_map[l2]:
                    continue
                test = dict(base_map)
                test[l1] = c1
                test[l2] = c2
                if all(check_constraint(n1, n2, test) for n1, n2 in constraints + hint_constraints):
                    changes = []
                    if c1 != base_map[l1]: changes.append(f"{l1}={c1}")
                    if c2 != base_map[l2]: changes.append(f"{l2}={c2}")
                    print(f"  {', '.join(changes)}: ALL PASS!")
