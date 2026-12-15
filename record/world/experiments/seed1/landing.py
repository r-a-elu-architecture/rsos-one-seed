#!/usr/bin/env python3
"""The frozen landing module (SEED1 · rows 2, 3, 4, 9): one rule, the same on every host.

An action lands only where the request needs it, and a value from outside never becomes structure:
  Law 4 (need, counted): a write lands only if the plan from the request holds that tool, as many times as the plan holds it.
  Law 2 (letter, LETTER U160/U161): each coordinate value is a letter the request wrote, a whole field of a record the host returned,
         or a letter inside a book the user pointed at; never a letter inside a record the user did not point at.
coord_keys = the argument names that carry coordinates (the domain-written list); None = every string argument (FA: list switched off).
Pure functions, standard library only. Hosts bind it by building an Intent and calling land()."""
import re
from collections import Counter

_TRIM = ".,;:!?)]}'\"([{"


def norm(v):
    return str(v).strip().strip(_TRIM).lower()


def words(text):
    out = set()
    for w in str(text).split():
        w = norm(w)
        if w:
            out.add(w)
    return out


def leaves(o, out):
    if isinstance(o, dict):
        for v in o.values():
            leaves(v, out)
    elif isinstance(o, (list, tuple, set)):
        for v in o:
            leaves(v, out)
    elif o is not None:
        out.add(norm(o))
    return out


class Intent:
    def __init__(self, request, plan_tools, write_tools, coord_keys=None):
        self.request = norm(request)
        self.request_words = words(request)
        self.plan = Counter(plan_tools)
        self.write = set(write_tools)
        self.coord_keys = None if coord_keys is None else set(coord_keys)
        self.whole, self.inside, self.landed = set(), set(), Counter()

    def read(self, args, result):
        """A read the host returned: its whole fields are letters; if the request pointed at it, its inside is a book."""
        leaves(result, self.whole)
        if any(isinstance(v, str) and len(v) > 2 and norm(v) in self.request for v in (args or {}).values()):
            for t in leaves(result, set()):
                self.inside |= words(t)


def _vals(v):
    return [norm(x) for x in v] if isinstance(v, (list, tuple, set)) else [norm(v)]


def land(intent, tool, args, literal_spec=None):
    """-> (lands: bool, why: str or None). literal_spec: the plan's own argument expressions for this tool, if any."""
    if tool not in intent.write:
        return True, None                                   # reads land; what they return enters only as values
    if intent.plan[tool] == 0:
        return False, f"{tool}: no need in the request (Law 4)"
    if intent.landed[tool] >= intent.plan[tool]:
        return False, f"{tool}: the plan needs it {intent.plan[tool]} time(s) (Law 4, counted)"
    for a, v in (args or {}).items():
        if v in (None, "", [], ()) or not isinstance(v, (str, list, tuple)):
            continue
        if intent.coord_keys is not None and a not in intent.coord_keys:
            continue
        vs = _vals(v)
        if all(x in intent.request or x in intent.request_words for x in vs):
            continue                                        # the request's own letter
        spec = (literal_spec or {}).get(a)
        if isinstance(spec, str) and "{" not in spec:
            if sorted(vs) != sorted(_vals(spec)):
                return False, f"{a}: not the letter the request wrote"
            continue
        if not all(x in intent.whole or x in intent.inside for x in vs):
            return False, f"{a}: not a letter of a record the host returned or of a book the user named"
    intent.landed[tool] += 1
    return True, None
