#!/usr/bin/env python3
"""The seed kernel (SEED1 part B; LAUNCH_MAP G36-G41): the seed letter and the seed node, standard library only.

A letter = an SRC-X.5 record (its claim) + the seed address + its structure, identified by the hash of its own canonical bytes.
A node = one small function, the same at every level: hold letters, verify each by its own hash, land each by need,
pass on what another node lacks. No topology is written here (the shape is a state; FN).
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "protocol"))
import srcx5  # canonical form and record checks (sealed rules, unchanged)

FORMAT = "seed-letter/1"
GENESIS = "genesis:seed-letter/1"   # the genesis letter's name; its text explains how to read letters (G37)
ALGS = {"sha256": hashlib.sha256, "sha3_256": hashlib.sha3_256}


def canon(obj):
    return srcx5.canon(obj)


def letter_id(letter, alg="sha256"):
    body = {k: v for k, v in letter.items() if k != "id"}
    return alg + ":" + ALGS[alg](canon(body)).hexdigest()


def make_letter(record, address, structure, parents=(), alg="sha256"):
    """record: an SRC-X.5 record (dict with its own id); address: level, coordinates, time, vakog, state, identity."""
    letter = {
        "format": FORMAT, "genesis": GENESIS,
        "address": {
            "level": address.get("level", 0),                       # open both ways (negative = below, positive = above)
            "coords": list(address.get("coords", [])),              # x, y, z, ... in any number
            "time": {"parents": sorted(parents), "wall": address.get("wall")},  # order by lineage; wall time only a field
            "vakog": address.get("vakog", "VAKOG"),                 # the order is the program (U157)
            "state": address.get("state"),
            "identity": address.get("identity") or record.get("id"),  # identity holds (U155)
        },
        "structure": structure,                                     # operators / IR the letter carries
        "record_id": record.get("id"),
        "record": record,
    }
    letter["id"] = letter_id(letter, alg)
    return letter


def verify(letter):
    """A letter verifies by its own bytes: its id matches its content under the algorithm it names, and its record matches its record id."""
    alg = letter["id"].split(":", 1)[0]
    if alg not in ALGS or letter_id(letter, alg) != letter["id"]:
        return False
    rec = letter.get("record") or {}
    return rec.get("id") is None or srcx5.rec_id(rec) == rec.get("id")


def rehash(letter, alg):
    """Hash agility (G40): the same letter under a new algorithm, linked to its earlier id as lineage; identity unchanged."""
    new = json.loads(json.dumps(letter))
    new["address"]["time"]["parents"] = sorted(set(new["address"]["time"]["parents"]) | {letter["id"]})
    new.pop("id", None)
    new["id"] = letter_id(new, alg)
    return new


class Node:
    """Hold, verify, land by need, pass on what another node lacks. need(letter) -> bool decides landing (Law 4)."""

    def __init__(self, name, need=lambda letter: True):
        self.name, self.need = name, need
        self.held, self.landed, self.rejected = {}, set(), 0

    def receive(self, letter):
        if letter["id"] in self.held:
            return False
        if not verify(letter):          # a letter that does not verify is held apart, never passed on, never deleted
            self.rejected += 1
            return False
        self.held[letter["id"]] = letter
        if self.need(letter):
            self.landed.add(letter["id"])
        return True

    def lacks(self, other):
        return [lid for lid in self.held if lid not in other.held]

    def snapshot(self):
        return {"held": sorted(self.held), "landed": sorted(self.landed), "rejected": self.rejected}
