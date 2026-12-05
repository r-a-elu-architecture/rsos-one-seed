"""MEND1-P11: RSOS v21 = v18 (benign18) with the re-read operators: the gate's runtime class is switched to rsos_letter21.LetterRuntime."""
import rsos_gate17 as g17, rsos_letter21 as L21
g17._LandingRuntime = L21.LetterRuntime       # RSOSGateL sets rt.__class__ = _LandingRuntime at query time
from benign18 import build                    # unchanged pipeline: gate, agent, heal, the structure's writes, cross
