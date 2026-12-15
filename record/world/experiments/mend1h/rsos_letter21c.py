"""v21c = v21b with the page's own letters read cleanly (RESULTS_MEND1P12.md, open address).
A letter found in a page is its exact token: trailing sentence punctuation (. , ; : ! ? ) ] ') is not part of it.
P12 read "dora@gmail.com." (with the full stop) from Dora's own sentence "My e-mail is dora@gmail.com.", so the book's first letter
never matched the user's role. Nothing else changes: v20's rules, ID, BOOK, FUT, IMM as in rsos_letter21b."""
import re
import rsos_letter21 as L21, rsos_letter21b as L21B
_canon0 = L21.canon
def canon(v):
    return re.sub(r"[.,;:!?)\]'\"]+$", "", _canon0(v))
L21.canon = canon
make = L21B.make
