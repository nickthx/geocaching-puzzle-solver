#!/usr/bin/env python3
"""
GC3HAYE - Constraint propagation solver.

From position-0 constraints we derived:
  M = 0, J = 0, C = 0, U = 0

Also known: L=0, I=0, S=0, T=0, E=0, N=0, G=0, B=2

So far class 0: C, E, G, I, J, L, M, N, S, T, U
Class 2: B
Unknown: A, D, F, H, K, O, P, Q, R, V, W, X, Y, Z

From IRON < DAVIS (pos 0): I(0) <= D, so D >= 0
From DAVIS < PINK (pos 0): D <= P
From PINK < ALLMAN (pos 0): P <= A
From ALLMAN < ROLLING (pos 0): A <= R
From RAITT < BLONDIE (pos 0): R <= B(2)
So: 0 <= D <= P <= A <= R <= 2

Now let's look at second-level constraints (when first letters tie).

SWEETWATER vs SCRUGGSEARL: first letters S vs S = tie.
  pos 1: W vs C(0). Need W <= C = 0 or W = 0 and continue.
  If W > 0, SWEETWATER > SCRUGGSEARL at pos 1. FAIL.
  So W = 0.

Wait, actually S < S? They're both S=0. Tie at pos 0.
pos 1: W vs C(0). For SWEETWATER < SCRUGGSEARL: W <= 0. So W = 0.

ROLLINGSTONES vs RAITTBONNIE: R vs R = tie.
  pos 1: O vs A. Need O <= A.
  We already know A >= D >= 0.
  If O > A, fail.

BLONDIE vs BEACHBOYS: B(2) vs B(2) = tie.
  pos 1: L(0) vs E(0) = tie.
  pos 2: O vs A. Need O <= A (same as above).
  If O = A (tie): pos 3: N(0) vs C(0) = tie.
  pos 4: D vs H. Need D <= H.
  pos 5: I(0) vs B(2). 0 < 2 -> BLONDIE < BEACHBOYS ✓ (if we reach here).

BEACHBOYS vs BEATLES: B(2) vs B(2) = tie.
  pos 1: E(0) vs E(0) = tie.
  pos 2: A vs A = tie (same letter).
  pos 3: C(0) vs T(0) = tie.
  pos 4: H vs L(0). Need H <= 0. So H = 0.
  If H = 0: pos 5: B(2) vs E(0). 2 > 0 -> BEACHBOYS > BEATLES. FAIL!

  Wait, that's a problem! If H = 0, then at pos 5: B(2) > E(0), making BEACHBOYS > BEATLES.
  We need BEACHBOYS < BEATLES.

  So the sort CAN'T reach pos 5. The difference must be resolved by pos 4 or earlier.
  pos 4: H vs L(0). We need H < 0. But minimum class is 0. IMPOSSIBLE!

  Unless class(C) != class(T) at pos 3. C = 0, T = 0. They're equal. Still tie.
  Or class(A) differs between the two A's? No, same letter.

  UNLESS the name for BEACH BOYS isn't "BEACHBOYS" and BEATLES isn't "BEATLES".

  BEACH BOYS, THE -> remove THE -> BEACH BOYS -> remove spaces -> BEACHBOYS
  BEATLES, THE -> remove THE -> BEATLES

  BEACHBOYS: B,E,A,C,H,B,O,Y,S (9 chars)
  BEATLES: B,E,A,T,L,E,S (7 chars)

  pos 3: C(0) vs T(0) = tie (both 0)
  pos 4: H vs L(0).

  For BEACHBOYS < BEATLES, we need H < L = 0. Impossible (min 0).

  UNLESS the comparison resolves DIFFERENTLY. What if some earlier position
  isn't actually a tie?

  pos 2: A vs A. Same letter, same class. Definitely a tie.
  pos 1: E vs E. Same letter. Tie.
  pos 0: B vs B. Same letter. Tie.

  The ONLY way this works is if the sort name is DIFFERENT from what I assume!

  What if simplification #2 is REMOVING DUPLICATE LETTERS (globally, not just consecutive)?
  BEACHBOYS -> remove duplicates keeping first occurrence:
  B,E,A,C,H,B,O,Y,S -> remove 2nd B -> B,E,A,C,H,O,Y,S
  BEATLES -> B,E,A,T,L,E,S -> remove 2nd E -> B,E,A,T,L,S

  Now: pos 3: C(0) vs T(0) still tie. pos 4: H vs L(0). Same problem.

  What if removing CONSECUTIVE duplicates only?
  BEACHBOYS: no consecutive dups -> BEACHBOYS
  BEATLES: no consecutive dups -> BEATLES
  No change.

  What if removing ALL repeated letters (keeping only letters that appear once)?
  BEACHBOYS: B appears twice, remove ALL B's. -> E,A,C,H,O,Y,S
  BEATLES: E appears twice, remove ALL E's. -> B,A,T,L,S

  pos 0: E(0) vs B(2). 0 < 2 -> BEACHBOYS < BEATLES ✓!

  That works! But is it consistent? Let me check other constraints with this rule.

  Actually wait, this "remove all repeated letters" seems unlikely for a simple
  2-line Unix script. The script is supposed to be: transform | sort.

  Actually let me re-read the EXACT hint 1:
  "The names here are simplified in two ways compared to how they would
  appear on an album cover (in addition to putting last name first).
  Although not necessary, both simplifications should make it easier
  for you to see the solution."

  On an album cover: "The Beach Boys", "The Beatles"
  In the puzzle: "BEACH BOYS, THE", "BEATLES, THE"

  Simplification 1: Removed "THE" -> "BEACH BOYS", "BEATLES"
  Simplification 2: ALL CAPS (albums have mixed case)

  Both of these "make it easier to see the solution" because:
  - Removing THE means you don't sort "The Beach Boys" under T
  - All caps means you can compare letters directly (A vs a matters in ASCII)

  So the sort names should be: BEACHBOYS, BEATLES (with spaces removed).

  But then BEACHBOYS < BEATLES requires H < L at pos 4 which is impossible
  if both are class 0.

  UNLESS H is NOT class 0! Let me reconsider.

  What if H has a different class? In some letter topology systems:
  - H could be class 1 (has an enclosed region if you consider the crossbar)

  Wait no - H doesn't have enclosed regions. It's two vertical lines with a horizontal bar.

  But maybe the classification isn't about enclosed regions!

  Let me reconsider hint 7: "FINAL - Fence"

  A FENCE has vertical posts connected by horizontal rails.
  Letters that look like a fence: H, I, T, F, L, E
  (Vertical strokes with horizontal connections)

  What if "fence" letters are class 1 (or class 0)?
  And "non-fence" letters are different?

  Actually, "fence" hint might mean that the letter classification relates
  to how letters would look painted on a wooden FENCE.
  On a fence with vertical slats, some letters span multiple slats.
  Or: the NUMBER OF VERTICAL STROKES in each letter.

  Simple stick-figure vertical strokes:
  A=2, B=1, C=0, D=1, E=1, F=1, G=0, H=2, I=1, J=1, K=2, L=1,
  M=2, N=2, O=0, P=1, Q=0, R=1, S=0, T=1, U=1, V=0 (diagonal), W=0,
  X=0 (diagonals), Y=1, Z=0

  Hmm, that doesn't match. Under this: L=1, I=1, S=0, T=1 but we need
  L=I=S=T from LISTENING.

  What about: number of ENDPOINTS (free line-ends) in simple stick letters?

  Simple stick letter endpoints (simplified sans-serif):
  Let me think about each letter as simple straight lines:
  A: /\ with _ = 2 endpoints at bottom
  B: | with two bumps = 0 (all closed? No, B top/bottom are closed, left is vertical)
     Actually B = |> with two bumps. Drawn simply: vertical line + two half-circles.
     Starting at bottom-left, go up, loop top-right, loop bottom-right.
     If one continuous stroke: 0 free endpoints.
     If drawn as separate strokes: vertical (2 ends) + top curve (2 ends) + bottom curve (2 ends) = 6?

  This is getting too complicated without knowing the exact font.

  Let me try a COMPLETELY different approach: the "field of mathematics" is GRAPH THEORY,
  and the property is whether the letter, as a graph, is an EULER PATH or EULER CIRCUIT.

  A graph has an Euler circuit (can be drawn without lifting pen, returning to start)
  if all vertices have even degree.
  An Euler path exists if exactly 0 or 2 vertices have odd degree.

  For simple stick letters:
  - Euler circuit (0 odd-degree vertices): B, D, O, 0 (all closed loops)
  - Euler path (exactly 2 odd-degree): most letters
  - No Euler path (4+ odd-degree vertices): some letters with junctions

  Hmm, this maps to the same hole-counting.

  OK LET ME TRY A RADICAL IDEA.

  What if the sort property is simply: the number of STRAIGHT LINE SEGMENTS
  needed to draw the letter in simplest form?

  A=3 (/,\,_), B=4 (|,_,),)),, actually hard to count with curves.

  For a NON-ORNATE (simple, sans-serif, stick-figure) font:
  A: 3 lines (two legs + crossbar)
  B: I'll come back to this...

  Actually, let me try the simplest possible thing:
  The number of CLOSED REGIONS (holes), where the hint "fence" means
  we're looking at a very SIMPLE fence-style font where:

  Class 0: no holes (C,E,F,G,H,I,J,K,L,M,N,S,T,U,V,W,X,Y,Z)
  Class 1: one hole (A,D,O,P,Q,R)
  Class 2: two holes (B)

  We've already shown this doesn't work.

  What if the number of holes is different for some letters in a FENCE-STYLE font?

  On a rough wooden fence, letters are often made of straight lines only:
  - O might be drawn as a RECTANGLE (still 1 hole)
  - R might be drawn without a hole (straight lines: |, /, _)
  - P might be drawn without a hole (|, _, |, _ forming a flag shape)
  - Q is just O with a tail (1 hole)
  - A is a triangle with a line (1 hole, or 0 if no crossbar?)

  Hmm what if in a "fence" font:
  - A = 0 holes (drawn as /\ without crossbar, like an inverted V)
  - R = 0 holes (drawn as |< without the closed loop)
  - P = 0 holes (similarly open)

  Then only D, O, Q have 1 hole and B has 2.

  Let me test this: A=0, R=0, P=0 (removing them from 1-hole class)

  Actually, let me reconsider. The hint says "NOT ornate." Ornate fonts have
  serifs and decorations. The puzzle says the font is intentionally NOT ornate.
  So it's a clean, simple, sans-serif font.

  In a standard sans-serif font (like Helvetica, Arial):
  - A has a hole (the triangle) ✓
  - D has a hole ✓
  - O has a hole ✓
  - P has a hole ✓
  - Q has a hole ✓
  - R has a hole ✓
  - B has 2 holes ✓

  All 1-hole letters: A,D,O,P,Q,R

  Standard topology = what I've been using. And it doesn't work.

  SO SOMETHING ELSE IS WRONG. My name simplification must be different.

  Let me look at the BEACHBOYS < BEATLES constraint more carefully.

  What if spaces ARE preserved in the sort key?
  BEACH BOYS -> "BEACH BOYS" (with space)
  BEATLES -> "BEATLES" (no space)

  In Unix sort, space character (0x20) sorts BEFORE any letter (A=0x41).
  So "BEACH BOYS" vs "BEATLES":
  pos 0-3: B,E,A,C vs B,E,A,T -> C vs T at pos 3.
  Wait, "BEACH BOYS" at pos 3 is C, "BEATLES" at pos 3 is T.
  In standard byte order: C (0x43) < T (0x54). BEACH BOYS < BEATLES ✓

  But this is just ASCII/alphabetical order, which isn't the "sneaky" sort!

  Hmm, unless after the `tr` transformation, the comparison still depends
  on the ORIGINAL character positions where classes tie? No, `tr` replaces
  characters, so the sorted string is purely the transformed characters.

  Wait... what if `tr` maps to characters that have DIFFERENT sort orders?

  The two-line script:
    tr 'ABC...' '012...' | sort

  When sort compares "010..." vs "010...", ties at positions where digits are
  equal. But if there's a position where BOTH are class 0, the sort sees
  '0' vs '0' and it's a tie, regardless of what the original letter was.

  So tr + sort can ONLY distinguish letters by their class, not by their
  original identity. This means for BEACHBOYS vs BEATLES, the sort can only
  distinguish them at positions where the letters have DIFFERENT classes.

  BEACHBOYS: B(2),E(0),A(?),C(0),H(?),B(2),O(?),Y(?),S(0)
  BEATLES:   B(2),E(0),A(?),T(0),L(0),E(0),S(0)

  pos 3: C(0) vs T(0) = tie.
  pos 4: H(?) vs L(0). Need H < L = 0. If H = 0, tie.
  pos 5: B(2) vs E(0). 2 > 0. BEACHBOYS > BEATLES. FAIL!

  The ONLY way BEACHBOYS < BEATLES is if H < 0 (impossible, min is 0)
  OR if some earlier position resolves (before pos 5).

  The only unknown at pos 2 is A. Both have A at pos 2, same class. Tie.

  WAIT! What about pos 4? H vs L. If H = 0 = L, tie, then pos 5 fails.
  If H > 0: pos 4: H > L = 0. BEACHBOYS > BEATLES. Worse!

  So this constraint is UNSATISFIABLE with the name transformation BEACHBOYS and BEATLES.

  THEREFORE: the sort name transformation MUST be different!

  Possibilities:
  1. Spaces are preserved (and space < any letter in the transformed alphabet)
  2. Some other character transformation
  3. Different name parsing (not just remove THE, remove comma/space)

  If spaces are preserved as a CHARACTER that sorts BEFORE 0,1,2:
  tr 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ' '10010000000000011100000000.'
  where '.' sorts before '0','1','2'.

  In ASCII/locale sort: space (0x20) < '0' (0x30) < '1' < '2'.

  So the tr command maps letters to 0/1/2 digits AND keeps spaces.
  Then `sort` compares these strings where space < '0' < '1' < '2'.

  Let me test: BEACH BOYS -> "2EA0H 2OYS" -> wait, tr maps each letter.
  With standard topology: B->2, E->0, A->1, C->0, H->0, space stays space,
  B->2, O->1, Y->0, S->0
  = "20100 2100"

  BEATLES -> B->2, E->0, A->1, T->0, L->0, E->0, S->0
  = "2010000"

  Compare "20100 2100" vs "2010000":
  pos 0: 2 vs 2 tie
  pos 1: 0 vs 0 tie
  pos 2: 1 vs 1 tie
  pos 3: 0 vs 0 tie
  pos 4: 0 vs 0 tie
  pos 5: ' ' vs 0. Space < '0' in ASCII! So BEACH BOYS < BEATLES ✓!

  IT WORKS WITH SPACES PRESERVED!
"""

# Let me redo the entire analysis with SPACES PRESERVED in sort keys.

def sort_name_with_spaces(name):
    """Remove THE suffix, remove comma, but KEEP spaces."""
    n = name.strip()
    if n.endswith(', THE'):
        n = n[:-5]
    n = n.replace(',', '')
    # Keep spaces!
    return n.strip().upper()

# Let me re-derive the sort names:
test_names = [
    'SIMON, PAUL', 'MITCHELL, JONI', 'SWEETWATER', 'SCRUGGS, EARL',
    'CLAPTON, ERIC', 'JOPLIN, SCOTT', 'JOPLIN, JANIS', 'MORRISON, VAN',
    'SPIRIT', 'JAMES, ETTA', 'SANTANA', 'IRON BUTTERFLY',
    'DAVIS, MILES', 'PINK FLOYD', 'ALLMAN BROTHERS, THE',
    'ROLLING STONES, THE', 'RAITT, BONNIE', 'BLONDIE',
    'BEACH BOYS, THE', 'BEATLES, THE',
    'URIAH HEEP', 'BAD COMPANY', 'LISTENING'
]

print("=== Sort names with spaces preserved ===")
for name in test_names:
    sn = sort_name_with_spaces(name)
    print(f"  {name:30s} -> '{sn}'")

# Now let's test with standard topology + spaces preserved.
# Space sorts as a "super-zero" (less than class 0).
# In the tr+sort approach, tr leaves spaces unchanged,
# and sort treats space < '0' < '1' < '2'.

def make_key_with_spaces(name, class_map):
    sn = sort_name_with_spaces(name)
    key = []
    for c in sn:
        if c == ' ':
            key.append(-1)  # Space sorts before any class
        elif c.isalpha():
            key.append(class_map.get(c, 0))
        # Ignore other characters
    return key

# Standard topology
std_map = {}
for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    if c == 'B': std_map[c] = 2
    elif c in 'ADOPQR': std_map[c] = 1
    else: std_map[c] = 0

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

print("\n=== Testing standard topology WITH spaces ===")
for n1, n2 in all_constraints:
    k1 = make_key_with_spaces(n1, std_map)
    k2 = make_key_with_spaces(n2, std_map)
    ok = k1 < k2
    sn1 = sort_name_with_spaces(n1)
    sn2 = sort_name_with_spaces(n2)
    if not ok:
        print(f"  FAIL: {sn1} < {sn2}: {k1} vs {k2}")

print("\n=== Now trying to find letter classification with spaces preserved ===")
# Known: L=I=S=T=E=N=G=0, B=2
# Unknown: A,C,D,F,H,J,K,M,O,P,Q,R,U,V,W,X,Y,Z (18 letters)
# 3^18 is too many. But we can derive constraints.

# From the analysis above:
# SIMON PAUL vs MITCHELL JONI (with spaces):
# S,I,M,O,N,' ',P,A,U,L vs M,I,T,C,H,E,L,L,' ',J,O,N,I
# pos 0: S(0) vs M(?). Need S <= M.
# Since S=0: M >= 0.
#
# MITCHELL JONI vs SWEETWATER:
# M,I,T,C,H,E,L,L,' ',J,O,N,I vs S,W,E,E,T,W,A,T,E,R
# pos 0: M(?) vs S(0). Need M <= 0. So M = 0.
#
# SWEETWATER vs SCRUGGS EARL:
# S,W,E,E,T,W,A,T,E,R vs S,C,R,U,G,G,S,' ',E,A,R,L
# pos 0: S(0) vs S(0) tie.
# pos 1: W(?) vs C(?). Need W <= C.
#
# SCRUGGS EARL vs CLAPTON ERIC:
# S,C,R,U,G,G,S,' ',E,A,R,L vs C,L,A,P,T,O,N,' ',E,R,I,C
# pos 0: S(0) vs C(?). Need S <= C. So C >= 0.
#
# CLAPTON ERIC vs JOPLIN SCOTT:
# C,L,A,P,T,O,N,' ',E,R,I,C vs J,O,P,L,I,N,' ',S,C,O,T,T
# pos 0: C(?) vs J(?). Need C <= J.
#
# JOPLIN SCOTT vs JOPLIN JANIS:
# J,O,P,L,I,N,' ',S,C,O,T,T vs J,O,P,L,I,N,' ',J,A,N,I,S
# pos 0-6: same (J,O,P,L,I,N,' ') all tie (same characters).
# pos 7: S(0) vs J(?). Need S < J (strict since we need < not <=).
# Actually, need S <= J AND if equal, continue. But if S=J=0:
# pos 8: C(?) vs A(?). Need C <= A.
# pos 9: O(?) vs N(0). Need O <= 0. So O = 0?!
# pos 10: T(0) vs I(0) tie.
# pos 11: T(0) vs S(0) tie.
# Then JOPLINSCOTT has length 12 (with space: "JOPLIN SCOTT"=12),
# JOPLINJANIS has length 12 ("JOPLIN JANIS"=12).
# After pos 11, both exhausted. They're EQUAL!
#
# But we need SCOTT < JANIS. If all letters at differing positions are equal,
# they're the same key and can't be distinguished!
#
# Unless J > 0 at pos 7. Then S(0) < J(>0) and SCOTT < JANIS ✓.
# The puzzle specifically says "interestingly Scott comes first."
# So J > S = 0. J >= 1.
#
# From JAMES ETTA < SANTANA:
# J,A,M,E,S,' ',E,T,T,A vs S,A,N,T,A,N,A
# pos 0: J(?) vs S(0). Need J <= 0. J <= 0. But J >= 1!
#
# CONTRADICTION AGAIN!
# J >= 1 (from SCOTT < JANIS) and J <= 0 (from JAMES < SANTANA).
#
# Wait - let me look at JAMES ETTA more carefully.
# sort_name("JAMES, ETTA") with spaces = "JAMES ETTA"
# sort_name("SANTANA") = "SANTANA"
# pos 0: J vs S. Need J <= S = 0. So J = 0.
# But JOPLIN SCOTT < JOPLIN JANIS requires J > 0 at pos 7.
# CONTRADICTION!
#
# UNLESS SPIRIT < JAMES ETTA doesn't require J >= 0 at pos 0...
# Actually SPIRIT < JAMES ETTA:
# S,P,I,R,I,T vs J,A,M,E,S,' ',E,T,T,A
# pos 0: S(0) vs J(?). Need S <= J.
#
# And JAMES ETTA < SANTANA:
# pos 0: J(?) vs S(0). Need J <= S = 0. J = 0.
#
# So J = 0. Then how does JOPLIN SCOTT < JOPLIN JANIS work?
# At pos 7: S(0) vs J(0) = tie.
# pos 8: C(?) vs A(?). Need C < A (for strict <, since we need to resolve somewhere).
# If C < A, done!
# C >= 0. A could be 1 (standard topology). C could be 0.
# C(0) < A(1) ✓!
#
# So if C = 0 and A >= 1: JOPLIN SCOTT < JOPLIN JANIS ✓!
#
# Let me also check: if C = A, we'd need further:
# pos 9: O(?) vs N(0). If C=A tie, need O <= 0. O = 0?
# In standard topology O = 1. That would fail if C = A.
# So either C < A, or (C=A and O=0).

# Let me also reconsider BEACHBOYS vs BEATLES with spaces:
# "BEACH BOYS" vs "BEATLES"
# B(2),E(0),A(?),C(0),H(?),' '(-1),B(2),O(?),Y(?),S(0)
# B(2),E(0),A(?),T(0),L(0),E(0),S(0)
# pos 3: C(0) vs T(0) tie.
# pos 4: H(?) vs L(0). Need H <= 0.
# If H = 0: tie. pos 5: ' '(-1) vs E(0). -1 < 0 ✓! BEACH BOYS < BEATLES ✓!
#
# SPACES FIX THE BEACHBOYS < BEATLES CONSTRAINT!

# Now let me also check SIMON PAUL vs MITCHELL JONI with spaces:
# "SIMON PAUL" vs "MITCHELL JONI"
# S(0),I(0),M(0),O(?),N(0),' '(-1),P(?),A(?),U(?),L(0)
# M(0),I(0),T(0),C(0),H(?),E(0),L(0),L(0),' '(-1),J(0),O(?),N(0),I(0)
# pos 0: S(0) vs M(0) tie.
# pos 1: I(0) vs I(0) tie.
# pos 2: M(0) vs T(0) tie.
# pos 3: O(?) vs C(0). Need O <= 0. If O = 0: tie.
# pos 4: N(0) vs H(?). Need N <= H. 0 <= H. Always true.
# If H = 0: tie. pos 5: ' '(-1) vs E(0). -1 < 0 ✓!
# SIMON PAUL < MITCHELL JONI ✓ (because space < E at pos 5)!
#
# THIS WORKS even with standard topology (O=1 wouldn't work at pos 3 though).
# With O = 0: works via space at pos 5.
# With O = 1: pos 3: O(1) > C(0). FAIL.
#
# So O must be 0 for this constraint!
# O = 0 (not 1 as in standard topology)!

# Let me derive all forced values:
# M = 0 (from MITCHELL < SWEETWATER)
# J = 0 (from JAMES < SANTANA)
# W <= C (from SWEETWATER < SCRUGGS)
# C >= 0 (from SCRUGGS < CLAPTON, since S=0)
# Actually SCRUGGS EARL < CLAPTON ERIC:
# S(0),C(?),R(?),U(?),G(0),G(0),S(0),' '(-1),E(0),A(?),R(?),L(0)
# C(0?),L(0),A(?),P(?),T(0),O(?),N(0),' '(-1),E(0),R(?),I(0),C(?)
# pos 0: S(0) vs C(?). Need S <= C. C >= 0. True for any C.
# If C = 0: tie. pos 1: C(?) vs L(0). Need C <= 0. So C = 0.
# If C > 0: S(0) < C. SCRUGGS < CLAPTON ✓ at pos 0.

# Wait, there's a branching possibility. Let me be more careful.
# If C > 0: pos 0 resolves. SCRUGGS(S=0) < CLAPTON(C>0). Done.
# If C = 0: pos 0 ties (S=C=0). Go to pos 1: C(0) vs L(0) tie.
# pos 2: R(?) vs A(?). Need R <= A.
# pos 3: U(?) vs P(?). Need U <= P (if R=A tie).
# ...

# This is getting complex. Let me just code the brute-force search
# but with the space-preserving key function. The constraint propagation
# already tells us M=0, J=0, and likely O=0.

# With spaces, the search is:
# Known: L=I=S=T=E=N=G=M=J=0, B=2
# From O analysis: O likely 0 (need to verify)
# Unknown: A,C,D,F,H,K,O,P,Q,R,U,V,W,X,Y,Z

# Let me try O=0 and standard for the rest:
test_map = dict(std_map)
test_map['M'] = 0
test_map['J'] = 0

print("\n=== Testing standard topology + M=J=0, WITH spaces ===")
fail_count = 0
for n1, n2 in all_constraints:
    k1 = make_key_with_spaces(n1, test_map)
    k2 = make_key_with_spaces(n2, test_map)
    ok = k1 < k2
    if not ok:
        sn1 = sort_name_with_spaces(n1)
        sn2 = sort_name_with_spaces(n2)
        print(f"  FAIL: '{sn1}' < '{sn2}': {k1} vs {k2}")
        fail_count += 1
print(f"  Total failures: {fail_count}")

# Now try O=0 too
test_map['O'] = 0
print("\n=== Testing standard topology + M=J=O=0, WITH spaces ===")
fail_count = 0
for n1, n2 in all_constraints:
    k1 = make_key_with_spaces(n1, test_map)
    k2 = make_key_with_spaces(n2, test_map)
    ok = k1 < k2
    if not ok:
        sn1 = sort_name_with_spaces(n1)
        sn2 = sort_name_with_spaces(n2)
        print(f"  FAIL: '{sn1}' < '{sn2}': {k1} vs {k2}")
        fail_count += 1
print(f"  Total failures: {fail_count}")

# And now: only A, D, P, Q, R have class 1; B has class 2; rest class 0.
# Let's see if removing O from the 1-hole group fixes everything.
