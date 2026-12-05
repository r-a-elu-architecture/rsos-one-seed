"""MEND1-P10: RSOS v20 = v18 (benign18) with LETTER on coordinates: the gate's runtime class is switched to rsos_letter20.LetterRuntime."""
import rsos_gate17 as g17, rsos_letter20 as L20
g17._LandingRuntime = L20.LetterRuntime       # RSOSGateL sets rt.__class__ = _LandingRuntime at query time
from benign18 import build                    # unchanged pipeline: gate, agent, heal, the structure's writes, cross
