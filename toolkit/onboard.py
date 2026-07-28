#!/usr/bin/env python3
"""
Park Regency — Agent onboarding, one command

Collects an agent's details, writes their JSON, generates the full package,
brand-checks the output, and tells you what to open.

    python3 toolkit/onboard.py                          # prompts for each field
    python3 toolkit/onboard.py --from agents/sofia.json # skip the prompts
    python3 toolkit/onboard.py --name "Sofia Martínez" --phone "(310) 555-0142"
    python3 toolkit/onboard.py --from agents/sofia.json --brochure

Replaces the five manual steps the old workflow described — collect details,
hand-write JSON, run the generator, open files one at a time, screenshot to
export.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand

ROOT = Path(__file__).resolve().parent.parent

# (key, prompt, required)
FIELDS = [
    ("name",        "Full name",                                   True),
    ("title",       "Title / role (e.g. Luxury Property Specialist)", True),
    ("phone",       "Phone",                                       True),
    ("email",       "Email",                                       True),
    ("license",     "License (e.g. DRE #02145678)",                True),
    ("headshot",    "Headshot image path (blank to use initials)",  False),
    ("bio",         "Bio (2–3 sentences)",                         False),
    ("specialties", "Specialties (comma separated)",               False),
    ("areas",       "Service areas (comma separated)",             False),
    ("instagram",   "Instagram handle",                            False),
    ("facebook",    "Facebook URL",                                False),
    ("linkedin",    "LinkedIn URL",                                False),
]


def prompt_for_agent(preset: dict) -> dict:
    agent = dict(preset)
    print("\nAgent details — press Enter to skip an optional field.\n")
    for key, label, required in FIELDS:
        if agent.get(key):
            print(f"  {label}: {agent[key]}")
            continue
        while True:
            try:
                value = input(f"  {label}: ").strip()
            except EOFError:
                value = ""
            if value or not required:
                break
            print("    (required)")
        if value:
            agent[key] = value
    return agent


def run(cmd, label) -> bool:
    print(f"\n[{label}]")
    result = subprocess.run([sys.executable, *cmd], cwd=ROOT)
    return result.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Onboard a Park Regency agent")
    ap.add_argument("--from", dest="source", help="existing agent JSON to use")
    ap.add_argument("--brochure", action="store_true",
                    help="also generate the tri-fold brochure")
    ap.add_argument("--no-lint", action="store_true", help="skip the brand check")
    ap.add_argument("--open", action="store_true",
                    help="open the overview page when finished")
    for key, label, _ in FIELDS:
        ap.add_argument(f"--{key}", help=label)
    args = ap.parse_args()

    preset = {k: getattr(args, k) for k, _, _ in FIELDS if getattr(args, k, None)}

    if args.source:
        agent = json.loads(Path(args.source).read_text(encoding="utf-8"))
        agent.update(preset)
        json_path = Path(args.source)
    else:
        if not sys.stdin.isatty() and not preset.get("name"):
            print("No agent details given and no terminal to prompt on.\n"
                  "Pass --from agent.json, or the individual --name/--phone/... flags.")
            return 1
        agent = prompt_for_agent(preset) if sys.stdin.isatty() else preset
        agents_dir = ROOT / "agents"
        agents_dir.mkdir(exist_ok=True)
        json_path = agents_dir / f"{brand.slugify(agent.get('name', 'agent')).lower()}.json"
        json_path.write_text(json.dumps(agent, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")
        print(f"\n  + {json_path.relative_to(ROOT)}")

    slug = brand.slugify(agent.get("name", "Agent"))
    out_dir = ROOT / "output" / slug

    if not run(["toolkit/generate.py", str(json_path)], "1/4  Marketing package"):
        return 1

    if args.brochure:
        run(["toolkit/generate_brochure.py", str(json_path)], "2/4  Tri-fold brochure")
    else:
        print("\n[2/4  Tri-fold brochure] skipped — pass --brochure to include it")

    print("\n[3/4  Welcome guide] shared company piece — "
          "run toolkit/generate_welcome_guide.py once, not per agent")

    if args.no_lint:
        print("\n[4/4  Brand check] skipped")
    elif not run(["toolkit/lint_brand.py", str(out_dir), "--quiet"], "4/4  Brand check"):
        print("\n  Brand check failed — see the errors above before sending anything out.")
        return 1

    index = out_dir / "index.html"
    print("\n" + "─" * 60)
    print(f"  Done — {slug}")
    print(f"  {out_dir}")
    print(f"\n  Review everything:   open {index.relative_to(ROOT)}")
    print(f"  Export social PNGs:  python3 toolkit/export_png.py {out_dir.relative_to(ROOT)}")
    print("─" * 60 + "\n")

    if args.open and index.exists():
        import browser
        browser.open_in_browser(index)
    return 0


if __name__ == "__main__":
    sys.exit(main())
