"""Run the gallery: python -m aftertouch_sims [case ...] [--out videos]"""
import argparse
import json
import sys
from pathlib import Path

from .cases import BY_KEY, CASES
from .film import compose, encode, gif, reasons, simulate


def main():
    p = argparse.ArgumentParser(prog="aftertouch_sims", description=__doc__)
    p.add_argument("cases", nargs="*", metavar="case", help=f"default: all of {', '.join(BY_KEY)}")
    p.add_argument("--out", type=Path, default=Path("videos"))
    p.add_argument("--no-video", action="store_true", help="simulate and check verdicts only")
    args = p.parse_args()
    unknown = set(args.cases) - set(BY_KEY)
    if unknown:
        p.error(f"unknown case: {', '.join(sorted(unknown))}")
    rows, surprises = [], 0
    for case in [BY_KEY[k] for k in args.cases] or CASES:
        episodes, grades, clips = simulate(case, film=not args.no_video)
        passed = all(g.success for g in grades)
        surprises += passed != case.passes
        row = {"case": case.key, "policy": case.policy.name, "suite": case.suite,
               "reads_simulator_state": case.policy.privileged, "expected_pass": case.passes, "group_passes": passed,
               "episodes": [{"episode": e.id, "pass": g.success, "detail": reasons(g, e)} for e, g in zip(episodes, grades)]}
        rows.append(row)
        print(f"{'PASS' if passed else 'FAIL'}  {case.key}" + ("" if passed == case.passes else "  (UNEXPECTED)"))
        for t in row["episodes"]:
            print(f"      {'pass' if t['pass'] else 'fail'}  {t['detail']}", flush=True)
        if not args.no_video:
            args.out.mkdir(parents=True, exist_ok=True)
            video = args.out / f"{case.key}.mp4"
            encode(compose(case, episodes, clips, grades), video)
            gif(video, video.with_suffix(".gif"))
    if not args.no_video and not args.cases:
        (args.out / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
    sys.exit(1 if surprises else 0)


if __name__ == "__main__":
    main()
