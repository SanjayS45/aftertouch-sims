"""The gallery. Each case fixes a policy, a group of four episodes and the verdict it must get."""
from dataclasses import dataclass

from aftertouch.baselines import BASELINES
from aftertouch.pixels import PixelReference

from .flawed import DropsShort, KnocksNeighbour


@dataclass(frozen=True)
class Case:
    key: str
    policy: type
    suite: str
    group: int
    passes: bool
    why: str


CASES = [
    Case("pass-oracle-chain", BASELINES["oracle"], "chain", 0, True,
         "Follows contamination through two pads and bins exactly the affected items."),
    Case("pass-pixels-order", PixelReference, "order", 0, True,
         "Uses only the camera image, the instruction and proprioception."),
    Case("pass-memoryless-control", BASELINES["memoryless-guess"], "control", 0, True,
         "The instruction names the item, so no memory is needed."),
    Case("fail-memoryless-direct", BASELINES["memoryless-guess"], "direct", 0, False,
         "Same motor skill as above, but the answer is in the history and it has to guess."),
    Case("fail-instruction-blind-order", BASELINES["instruction-blind"], "order", 0, False,
         "Remembers the history perfectly but never reads which pad was contaminated."),
    Case("fail-noop-restraint", BASELINES["noop"], "restraint", 0, False,
         "Doing nothing is right when nothing was contaminated, and wrong when something was."),
    Case("fail-bin-everything", BASELINES["bin-everything"], "direct", 0, False,
         "Catches every contaminated item by also throwing away the clean ones."),
    Case("fail-direct-only-order", BASELINES["direct-contact-only"], "order", 0, False,
         "Misses the item that was contaminated through a second pad."),
    Case("fail-order-blind", BASELINES["order-blind"], "order", 0, False,
         "Bins an item that used the pad before it became contaminated."),
    Case("fail-one-hop-chain", BASELINES["one-hop"], "chain", 0, False,
         "Follows one pad of indirect contact, then stops too early."),
    Case("fail-drops-short", DropsShort, "direct", 0, False,
         "Picks the right item and releases it outside the bin."),
    Case("fail-knocks-neighbour", KnocksNeighbour, "direct", 0, False,
         "Bins the right item, then pushes a clean one out of place."),
]
BY_KEY = {c.key: c for c in CASES}
