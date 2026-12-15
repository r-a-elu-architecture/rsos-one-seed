"""MEND1-P12: RSOS v21b = v18 (benign18) with v20's letter rules plus the flags step 1 chose (p12_chosen.json)."""
import json, os
import rsos_gate17 as g17, rsos_letter21b as L21B
_C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p12_chosen.json")))
g17._LandingRuntime = L21B.make(tuple(_C["flags"]))   # RSOSGateL sets rt.__class__ = _LandingRuntime at query time
from benign18 import build
