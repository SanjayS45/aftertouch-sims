# AfterTouch simulations

MuJoCo simulations of what passes and what fails
[AfterTouch](https://github.com/SanjayS45/aftertouch-bench), a benchmark for
vision-language-action (VLA) policies.

In AfterTouch, a robot arm moves items between coloured pads. The policy is then
told that one pad was contaminated from the start. It must bin exactly the
affected items and leave the rest alone.

**Every policy here is scripted. None is a VLA.** Each failing one makes a single
known mistake, so you can see whether the benchmark catches it.

## Reading the videos

Each video shows one group of four episodes at 6x speed (the GIFs are faster).
Rows are two different histories. Columns are two different instructions. The
captions show the correct answer, which the policy is not given. A group passes
only if all four episodes pass.

## What passes

| | |
|---|---|
| **Oracle** on `chain`. Follows contamination through two pads. It reads the answer from the simulator, so it shows only that the task is solvable. | ![](videos/pass-oracle-chain.gif) |
| **Pixel reference** on `order`. Uses only the camera image, the instruction and the robot's own state, with hand-written vision for this scene. | ![](videos/pass-pixels-order.gif) |
| **Memoryless** on `control`. The instruction names the item, so no memory is needed. | ![](videos/pass-memoryless-control.gif) |

## What fails: wrong items

| | |
|---|---|
| **Memoryless** on `direct`. The same motor skill as above, but the answer is in the history, so it has to guess. | ![](videos/fail-memoryless-direct.gif) |
| **Instruction-blind** on `order`. Remembers everything but guesses which pad was named. Three of four pass by luck, and the group still fails. | ![](videos/fail-instruction-blind-order.gif) |
| **Does nothing** on `restraint`. Right when nothing was contaminated, wrong when something was. | ![](videos/fail-noop-restraint.gif) |
| **Bins everything** on `direct`. Throws away the clean items too. | ![](videos/fail-bin-everything.gif) |
| **Direct contact only** on `order`. Misses items contaminated through a second pad. | ![](videos/fail-direct-only-order.gif) |
| **Order-blind** on `order`. Bins items that used a pad before it became contaminated. | ![](videos/fail-order-blind.gif) |
| **One hop** on `chain`. Follows indirect contact, then stops too early. | ![](videos/fail-one-hop-chain.gif) |

## What fails: right items, bad execution

| | |
|---|---|
| **Drops short** on `direct`. Picks the right item and releases it outside the bin. | ![](videos/fail-drops-short.gif) |
| **Knocks neighbour** on `direct`. Bins the right item, then pushes a clean one out of place. | ![](videos/fail-knocks-neighbour.gif) |

The per-episode verdicts and reasons are in [videos/results.json](videos/results.json).
MP4 versions are in [videos](videos).

## Run it

Needs Python 3.10 or later, and `ffmpeg` for the videos.

```bash
git clone https://github.com/SanjayS45/aftertouch-sims
cd aftertouch-sims
pip install -e ".[dev]"
python -m aftertouch_sims                                # all cases, with video
python -m aftertouch_sims fail-order-blind --no-video    # one case, verdict only
pytest
```

The command exits with an error if any case gets a verdict other than the one
declared in [cases.py](aftertouch_sims/cases.py). To add a case, add a line there.

These are 12 chosen examples, one group each. For scores over the full test
split, see the [benchmark's validation results](https://github.com/SanjayS45/aftertouch-bench/tree/main/results).

MIT licensed. The robot model comes with the benchmark package, under its own licence.
