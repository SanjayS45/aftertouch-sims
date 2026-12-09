"""Simulate a case and film its four episodes: histories as rows, instructions as columns."""
import subprocess

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from aftertouch.env import AfterTouchEnv
from aftertouch.episodes import make_group
from aftertouch.runner import run_episode
from aftertouch.scene import ITEM_SHAPES

W, H = 480, 290
FULL_H = 360  # the empty foreground below H is cropped
HEAD, FOOT = 56, 58
CELL = H + FOOT
EVERY = 8  # control steps per video frame
FPS = 15  # so playback is 6x real time
HOLD = 30
INK, PAPER, PASS, FAIL = (25, 28, 33), (250, 249, 246), (20, 120, 60), (190, 40, 35)


def font(size):
    return ImageFont.load_default(size)


def describe(items, episode):
    return ", ".join(f"{episode.item_colors[i]} {ITEM_SHAPES[i]}" for i in items) or "nothing"


class Camera:
    """Collects frames and the true contamination state while an episode runs."""

    def __init__(self, env):
        self.renderer = mujoco.Renderer(env.model, FULL_H, W)
        self.frames, self.count = [], 0

    def __call__(self, env):
        self.count += 1
        if self.count % EVERY == 0:
            self.shoot(env)

    def shoot(self, env):
        ep = env.episode
        self.renderer.update_scene(env.data, camera="agentview")
        if env.phase == "history":
            visited = [f"{ep.item_colors[int(a[4:])]} {ITEM_SHAPES[int(a[4:])]} on {ep.pad_colors[int(b[3:])]}"
                       for a, b in env.log.pairs() if b.startswith("pad")]
            stage, note = "History", "last contact: " + visited[-1] if visited else "no contacts yet"
        else:
            told = "bin " + describe(ep.named, ep) if ep.named else f"the {ep.pad_colors[ep.bad_pad]} pad was contaminated"
            stage, note = "Told " + told, "should bin: " + describe(env.targets, ep)
        self.frames.append((self.renderer.render()[:H].copy(), stage, note))


def reasons(grade, ep):
    out = []
    if grade.missed:
        out.append("missed " + describe(grade.missed, ep))
    if grade.wrongly_binned:
        out.append("wrongly binned " + describe(grade.wrongly_binned, ep))
    if grade.displaced:
        out.append("moved " + describe(grade.displaced, ep))
    return "; ".join(out) or "binned " + describe(grade.binned, ep)


def compose(case, episodes, clips, grades):
    n = max(len(c) for c in clips)
    won = all(g.success for g in grades)
    for k in range(n + HOLD):
        canvas = Image.new("RGB", (2 * W, HEAD + 2 * CELL), PAPER)
        draw = ImageDraw.Draw(canvas)
        draw.text((12, 6), f"{case.policy.name}  |  {case.suite}", INK, font(18))
        draw.text((12, 32), case.why, INK, font(14))
        if k >= n:
            text = f"Group {'passes' if won else 'fails'}: {sum(g.success for g in grades)} of 4"
            draw.text((2 * W - 12, 6), text, PASS if won else FAIL, font(18), anchor="ra")
        for ep, clip, g in zip(episodes, clips, grades):
            image, stage, note = clip[min(k, len(clip) - 1)]
            left, top = ep.reveal * W, HEAD + ep.history * CELL
            canvas.paste(Image.fromarray(image), (left, top))
            x, y = left + 12, top + H + 5
            if k >= n:
                draw.rectangle([left, top + H, left + W, top + CELL], PASS if g.success else FAIL)
                draw.text((x, y), "PASS" if g.success else "FAIL", "white", font(18))
                draw.text((x, y + 25), reasons(g, ep), "white", font(14))
            else:
                draw.text((x, y), f"{'ab'[ep.history]}{ep.reveal + 1}  {stage}", INK, font(15))
                draw.text((x, y + 25), note, INK, font(14))
        draw.line([W, HEAD, W, HEAD + 2 * CELL], PAPER, 3)
        draw.line([0, HEAD + CELL, 2 * W, HEAD + CELL], PAPER, 3)
        yield np.asarray(canvas)


def simulate(case, film=True):
    """Run all four episodes. Returns episodes, grades and, if filming, the clips."""
    env = AfterTouchEnv(render=not case.policy.privileged)
    episodes, grades, clips = make_group(case.suite, case.group), [], []
    for ep in episodes:
        camera = Camera(env) if film else None
        grades.append(run_episode(env, case.policy(), ep, on_step=camera).grade)
        if film:
            camera.shoot(env)
            camera.renderer.close()
            clips.append(camera.frames)
    env.close()
    return episodes, grades, clips


def encode(frames, path):
    """Write an H.264 video with ffmpeg."""
    frames = iter(frames)
    first = next(frames)
    h, w = first.shape[:2]
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "26", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
    proc.stdin.write(first.tobytes())
    for f in frames:
        proc.stdin.write(f.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg failed")


def gif(video, path):
    """A smaller copy that GitHub shows inline."""
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf",
         "setpts=0.6*PTS,fps=10,scale=720:-1:flags=lanczos,split[a][b];"
         "[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none", str(path)], check=True)
