"""Policies that choose the right items and then fail physically."""
import numpy as np

from aftertouch.baselines import Oracle, bin_script
from aftertouch.motion import CLOSED, GRASP_Z, Script, move, pick, place
from aftertouch.scene import BIN_CENTER, N_ITEMS


class DropsShort(Oracle):
    """Right items, but releases them just outside the bin."""

    name = "drops-short"

    def act(self, obs):
        if self.script is None:
            where = self.env.item_positions()[:, :2]
            self.script = Script([])
            for n, i in enumerate(self.env.targets):
                spot = BIN_CENTER + np.array([0.14 + 0.06 * n, -0.10])  # beside the far corner
                self.script.extend(pick(where[i].copy()) + place(spot, 0.025))
        return self.script.next_action(obs["state"])


class KnocksNeighbour(Oracle):
    """Right items, but then sweeps the closed gripper through one that was clean."""

    name = "knocks-neighbour"

    def act(self, obs):
        if self.script is None:
            where = self.env.item_positions()[:, :2]
            self.script = bin_script([where[i].copy() for i in self.env.targets])
            x, y = where[next(i for i in range(N_ITEMS) if i not in self.env.targets)]
            self.script.extend([
                move((x - 0.07, y, 0.13), CLOSED), move((x - 0.07, y, GRASP_Z), CLOSED),
                move((x + 0.06, y, GRASP_Z), CLOSED), move((x + 0.06, y, 0.13), CLOSED)])
        return self.script.next_action(obs["state"])
