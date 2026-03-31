#!/usr/bin/env python3
"""
GC3HAYE - Systematic search with spaces preserved.

Known from constraint propagation:
  M = 0, J = 0 (forced by pos-0 constraints)
  L = I = S = T = E = N = G = 0 (from LISTENING)
  B = 2 (from BAD COMPANY last)

Unknown: A, C, D, F, H, K, O, P, Q, R, U, V, W, X, Y, Z (16 letters)
Each can be 0, 1, or 2. 3^16 = 43 million - too many.

But many letters don't appear in any constraint pair. Let me find which
letters actually matter for the constraints.

Key failing constraints with O=0 and standard A,D,P,Q,R=1:
1. CLAPTON ERIC < JOPLIN SCOTT: pos 2: A(1) vs P(1) tie, pos 3: P(1) > L(0). FAIL.
   Need: at pos 2, A < P, OR A=P and pos 3 P < L (impossible since L=0).
   Actually: CLAPTONERIC = C,L,A,P,T,O,N,' ',E,R,I,C
             JOPLINSCOTT = J,O,P,L,I,N,' ',S,C,O,T,T
   With C=0,L=0,O=0: pos 0: C(0) vs J(0) tie. pos 1: L(0) vs O(0) tie.
   pos 2: A(?) vs P(?). Need A <= P. If A=P=1: tie. pos 3: P(1) vs L(0). P > L. FAIL.
   So need A < P. Standard has A=P=1. Need A < P, so either A=0 or P=2 (or both).

2. SPIRIT < JAMES ETTA: S,P,I,R,I,T vs J,A,M,E,S,' ',E,T,T,A
   pos 0: S(0) vs J(0) tie. pos 1: P(?) vs A(?). Need P <= A.
   Combined with #1: A < P AND P <= A is IMPOSSIBLE!

   Wait, that's a contradiction! From CLAPTON < JOPLIN: need A < P.
   From SPIRIT < JAMES: need P <= A.
   A < P AND P <= A is impossible!

   Unless one of these constraints resolves at an earlier position.

   CLAPTON ERIC: C(0),L(0),A(?),P(?),T(0),O(0),N(0),' ',E(0),R(?),I(0),C(0)
   JOPLIN SCOTT: J(0),O(0),P(?),L(0),I(0),N(0),' ',S(0),C(0),O(0),T(0),T(0)
   pos 0: C(0) vs J(0) tie (both 0)
   pos 1: L(0) vs O(0) tie (both 0)
   pos 2: A(?) vs P(?)
   If these are equal, pos 3: P(?) vs L(0).
   For CLAPTON < JOPLIN, need to resolve by pos 2 or pos 3.
   If A < P: done at pos 2 ✓
   If A = P: pos 3: P vs L(0). Need P < L = 0. Impossible.
   If A > P: CLAPTON > JOPLIN at pos 2. FAIL.
   So: A < P (strictly).

   SPIRIT: S(0),P(?),I(0),R(?),I(0),T(0)
   JAMES ETTA: J(0),A(?),M(0),E(0),S(0),' ',E(0),T(0),T(0),A(?)
   pos 0: S(0) vs J(0) tie.
   pos 1: P(?) vs A(?). Need P <= A.
   If P < A: SPIRIT < JAMES ✓ at pos 1.
   If P = A: pos 2: I(0) vs M(0) tie. pos 3: R(?) vs E(0).
     Need R <= E = 0. So R = 0.
   If P > A: FAIL at pos 1.

   So either P < A or (P = A and R = 0).
   But from #1: A < P (strictly). And from here: P < A or P = A.
   A < P AND (P < A or P = A) = contradiction!

   THEREFORE: these constraints CANNOT be simultaneously satisfied
   with C=0 and J=0 and O=0 (all at pos 0).

   Something else must give. Either:
   a) C != J or C != 0 -> changes the CLAPTON < JOPLIN start
   b) S != J -> changes the SPIRIT < JAMES start
   c) Our name transformation is STILL wrong

   From JAMES < SANTANA: pos 0 J(?) vs S(0). Need J <= 0. J = 0.
   From MITCHELL < SWEETWATER: pos 0 M(?) vs S(0). Need M <= 0. M = 0.

   What if C > 0? Then SCRUGGS EARL < CLAPTON ERIC:
   pos 0: S(0) < C(>0). ✓ at pos 0.
   And CLAPTON ERIC < JOPLIN SCOTT:
   pos 0: C(>0) vs J(0). C > J. FAIL!

   So C can't be > 0 either (because then CLAPTON > JOPLIN at pos 0).

   I keep hitting contradictions. The issue must be in the name transformation.

   Let me reconsider: what if for people with last,first format, we use
   ONLY THE LAST NAME (drop first name entirely)?

   SIMON, PAUL -> SIMON
   MITCHELL, JONI -> MITCHELL
   SCRUGGS, EARL -> SCRUGGS
   CLAPTON, ERIC -> CLAPTON
   JOPLIN, SCOTT -> JOPLIN
   JOPLIN, JANIS -> JOPLIN (same! can't distinguish!)
   JAMES, ETTA -> JAMES
   etc.

   But the puzzle says Scott comes first. With last-name-only they're identical.
   Maybe it's stable sort (preserves original order for ties)?
   In the alphabetical list, JOPLIN, JANIS comes before JOPLIN, SCOTT.
   But in the sneaky list, SCOTT comes first. So it's NOT stable sort
   preserving alphabetical order.

   Unless there's ANOTHER stable order... like the order on the album shelf
   before the re-sort? We don't know that original order.

   Hmm, but the puzzle says "Scott Joplin sorts near Janis Joplin
   (although interestingly Scott comes first)." This sounds like the sort
   MECHANISM places Scott first, not just an artifact of tie-breaking.

   What if the first name is included but with a SEPARATOR?
   In the puzzle, names are listed as "JOPLIN, SCOTT".
   The comma is part of the display. What if the sort key is:
   "JOPLIN SCOTT" (comma removed, space kept)?

   We've been trying this. The problem is the A < P and P <= A contradiction
   between CLAPTON < JOPLIN and SPIRIT < JAMES.

   WAIT. What if the simplification #2 removes the FIRST NAME (not just
   "THE"), AND the Scott/Janis ordering is just a coincidence of some
   other property (like album year, or position in the original shelf)?

   If first names are dropped:
   CLAPTON vs JOPLIN: C,L,A,P,T,O,N vs J,O,P,L,I,N
   SPIRIT vs JAMES: S,P,I,R,I,T vs J,A,M,E,S

   CLAPTON < JOPLIN: pos 0 C(0) vs J(0) tie (if both 0).
   pos 1: L(0) vs O(?). Need L <= O. So O >= 0.
   If O = 0: tie. pos 2: A(?) vs P(?). Same as before.

   SPIRIT < JAMES: pos 0 S(0) vs J(0) tie.
   pos 1: P(?) vs A(?). Same issue.

   Same contradiction.

   What if we DROP THE SPACE too? No, we're already checking both with
   and without spaces. Same letter comparisons.

   WHAT IF THE TWO SIMPLIFICATIONS ARE:
   1. Remove "THE"
   2. Remove ALL SPACES (including internal ones)?

   Then band names like IRON BUTTERFLY become IRONBUTTERFLY.
   And ALLMAN BROTHERS becomes ALLMANBROTHERS.
   Person names: CLAPTON, ERIC -> CLAPTONERIC (comma+space removed).

   We've been testing this. Same results without space benefit.

   LET ME TRY SOMETHING RADICAL: what if the sort is REVERSE?
   Not sort -r (descending), but the NAME is reversed before tr+sort.

   rev | tr '...' '...' | sort

   Wait, but the hint says TWO lines. Let me re-read:
   "I wrote a two line Unix shell script to do the sneaky sort."

   Two lines could be:
   Line 1: some preparation (echo names, cat file, etc.)
   Line 2: the transform + sort pipeline

   OR:
   Line 1: tr (or sed) transform
   Line 2: sort

   OR: one line could be the transform and sort, another line could be
   something else (like removing THE, or reformatting names).

   What if one line reverses the name and the other does tr+sort?
   Like: rev | tr 'A-Z' '012...' | sort

   Let me test: reverse the sort name, then apply topology, then sort.

   CLAPTON -> NOTPALC (reversed)
   JOPLIN -> NILPOJ (reversed)

   Apply standard topology (A,D,O,P,Q,R=1, B=2, rest=0):
   NOTPALC: N(0),O(1),T(0),P(1),A(1),L(0),C(0) = [0,1,0,1,1,0,0]
   NILPOJ: N(0),I(0),L(0),P(1),O(1),J(0) = [0,0,0,1,1,0]

   For CLAPTON < JOPLIN: [0,1,0,1,1,0,0] vs [0,0,0,1,1,0]
   pos 1: 1 vs 0. CLAPTON > JOPLIN. Would be wrong order IF we need CLAPTON < JOPLIN.

   What about reversed + descending sort?
   [0,1,0,1,1,0,0] > [0,0,0,1,1,0] -> CLAPTON first in descending.
   But descending messes up BAD COMPANY (should be last).

   Let me try: what if only the LAST NAME is reversed?
   No, that's getting too speculative.

   Let me go back to basics and try a broader search.
   Instead of constraining O,J,M,C based on position-0 analysis,
   let me just try ALL combinations for the CRITICAL letters that
   appear in the failing constraints.
"""

# The critical letters (appearing in first-diff positions of constraints):
# A, C, D, F, H, K, O, P, Q, R, U, V, W, X, Y, Z
# But many of these don't affect any constraint.
# Let me find which letters appear in CRITICAL positions.

all_constraints = [
    ('SIMON, PAUL', 'MITCHELL, JONI'),
    ('MITCHELL, JONI', 'SWEETWATER'),
    ('SWEETWATER', 'SCRUGGS, EARL'),
    ('SCRUGGS, EARL', 'CLAPTON, ERIC'),
    ('CLAPTON, ERIC', 'JOPLIN, SCOTT'),
    ('JOPLIN, SCOTT', 'JOPLIN, JANIS'),
    ('JOPLIN, JANIS', 'MORRISON, VAN'),
    ('MORRISON, VAN', 'SPIRIT'),
    ('SPIRIT', 'JAMES, ETTA'),
    ('JAMES, ETTA', 'SANTANA'),
    ('SANTANA', 'IRON BUTTERFLY'),
    ('IRON BUTTERFLY', 'DAVIS, MILES'),
    ('DAVIS, MILES', 'PINK FLOYD'),
    ('PINK FLOYD', 'ALLMAN BROTHERS, THE'),
    ('ALLMAN BROTHERS, THE', 'ROLLING STONES, THE'),
    ('ROLLING STONES, THE', 'RAITT, BONNIE'),
    ('RAITT, BONNIE', 'BLONDIE'),
    ('BLONDIE', 'BEACH BOYS, THE'),
    ('BEACH BOYS, THE', 'BEATLES, THE'),
    ('SANTANA', 'URIAH HEEP'),
    ('URIAH HEEP', 'IRON BUTTERFLY'),
]

def sort_name(name, keep_spaces=True):
    n = name.strip()
    if n.endswith(', THE'): n = n[:-5]
    n = n.replace(',', '')
    if not keep_spaces:
        n = n.replace(' ', '')
    return n.strip().upper()

def make_key(name, class_map, keep_spaces=True):
    sn = sort_name(name, keep_spaces)
    key = []
    for c in sn:
        if c == ' ':
            key.append(-1)
        elif c.isalpha():
            key.append(class_map.get(c, 0))
    return key

def check_all(class_map, keep_spaces=True):
    for n1, n2 in all_constraints:
        k1 = make_key(n1, class_map, keep_spaces)
        k2 = make_key(n2, class_map, keep_spaces)
        if k1 >= k2:
            return False
    return True

# Letters that are forced to 0 by LISTENING: L,I,S,T,E,N,G
# Letter forced to 2 by BAD COMPANY: B
# All other letters: 0,1,2 possible

# The 16 unknown letters: A,C,D,F,H,J,K,M,O,P,Q,R,U,V,W,X,Y,Z
# But from position-0 constraints (without spaces), M=0 and J=0.
# With spaces, let me RE-derive position-0 constraints:

# MITCHELL JONI < SWEETWATER: M vs S at pos 0. M <= S=0. M=0. Still holds.
# JAMES ETTA < SANTANA: J vs S at pos 0. J <= S=0. J=0. Still holds.
# (Space doesn't affect pos 0.)

# So M=0, J=0 are still forced.
# Known 0: B(2), C(?), D(?), E(0), F(?), G(0), H(?), I(0), J(0), K(?),
#           L(0), M(0), N(0), O(?), P(?), Q(?), R(?), S(0), T(0), U(?),
#           V(?), W(?), X(?), Y(?), Z(?)

# The critical unknown letters that appear in the constraints:
# A, C, D, H, K, O, P, R, U, V, W, Y, F, Q, X, Z
# F, K, Q, X, Z, Y rarely appear in critical positions.

# Let me check which letters actually need to vary.
# For efficiency, let me find the minimal set of "relevant" letters.

relevant = set()
for n1, n2 in all_constraints:
    s1 = sort_name(n1)
    s2 = sort_name(n2)
    for i in range(min(len(s1), len(s2))):
        c1, c2 = s1[i], s2[i]
        if c1 == ' ' or c2 == ' ':
            continue
        if c1 != c2:
            if c1 not in 'BLISTENG' and c1 not in 'MJ':
                relevant.add(c1)
            if c2 not in 'BLISTENG' and c2 not in 'MJ':
                relevant.add(c2)

print(f"Relevant unknown letters: {sorted(relevant)}")
print(f"Count: {len(relevant)}")
# Even with 12 letters, 3^12 = 531441. Feasible!

# Actually let me narrow further. Some letters only appear as the SAME letter
# in both names at a position (like A vs A), which is always a tie.
# I need letters where the two DIFFERENT letters at a position are both unknown.

# Let me extract all "different letter" pairs at constraint positions:
letter_pairs = set()
for n1, n2 in all_constraints:
    s1 = sort_name(n1)
    s2 = sort_name(n2)
    for i in range(min(len(s1), len(s2))):
        c1, c2 = s1[i], s2[i]
        if c1 != c2 and c1 != ' ' and c2 != ' ':
            letter_pairs.add((c1, c2))

known_classes = {'L': 0, 'I': 0, 'S': 0, 'T': 0, 'E': 0, 'N': 0, 'G': 0,
                 'B': 2, 'M': 0, 'J': 0}

truly_unknown = set()
for c1, c2 in letter_pairs:
    if c1 not in known_classes:
        truly_unknown.add(c1)
    if c2 not in known_classes:
        truly_unknown.add(c2)

print(f"\nTruly unknown letters in constraint pairs: {sorted(truly_unknown)}")
print(f"Count: {len(truly_unknown)}")

# Letters not in any constraint pair can be set to any value.
# For the search, fix them at 0 and only vary the truly unknown ones.

# DO THE SEARCH with spaces
from itertools import product

unknown_list = sorted(truly_unknown)
print(f"\nSearching over {len(unknown_list)} letters with 3 values each = {3**len(unknown_list)} combinations")

solutions_spaces = []
for vals in product(range(3), repeat=len(unknown_list)):
    cmap = dict(known_classes)
    for letter, val in zip(unknown_list, vals):
        cmap[letter] = val
    if check_all(cmap, keep_spaces=True):
        assignment = {l: v for l, v in zip(unknown_list, vals)}
        solutions_spaces.append(assignment)

print(f"\nFound {len(solutions_spaces)} solutions WITH spaces preserved")
for sol in solutions_spaces[:20]:
    print(f"  {sol}")

# Also try WITHOUT spaces
print("\n\nNow searching WITHOUT spaces...")
solutions_nospaces = []
for vals in product(range(3), repeat=len(unknown_list)):
    cmap = dict(known_classes)
    for letter, val in zip(unknown_list, vals):
        cmap[letter] = val
    if check_all(cmap, keep_spaces=False):
        assignment = {l: v for l, v in zip(unknown_list, vals)}
        solutions_nospaces.append(assignment)

print(f"\nFound {len(solutions_nospaces)} solutions WITHOUT spaces")
for sol in solutions_nospaces[:20]:
    print(f"  {sol}")
