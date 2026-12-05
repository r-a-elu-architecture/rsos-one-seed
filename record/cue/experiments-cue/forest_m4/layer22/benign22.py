"""FOREST-M4: RSOS v22 = v21c (benign21c, frozen) + R22 (rsos_letter22). The forest1/layer directory must be on sys.path."""
import benign21c                                        # sets g17._LandingRuntime = v21c's letter runtime (p13_chosen flags)
import rsos_gate17 as g17, rsos_letter22 as L22
V21C = g17._LandingRuntime
g17._LandingRuntime = L22.make(V21C)                     # RSOSGateL sets rt.__class__ = _LandingRuntime at query time
from benign18 import build
