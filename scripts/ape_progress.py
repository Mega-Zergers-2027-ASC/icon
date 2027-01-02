"""Check timewarp markers for the pinned APE restart and time whole radiation cycles."""
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import re
from statistics import median

START = datetime(1979, 7, 1)
STOP = datetime(1979, 9, 1)
TOTAL = (STOP - START).days * 1440
CYCLE = 20
STEP = re.compile(r"^(\S+):\s+Time step:\s+(\d+) model time (.+)$")


def measure(lines, limit=None, expected=TOTAL):
    times = []
    success = False
    for line in lines:
        if "Script run successfully: OK" in line:
            success = True
        if "Time step:" not in line:
            continue
        match = STEP.match(line)
        if not match:
            raise ValueError(f"Unexpected step marker: {line.strip()}")
        wall, step, model = match.groups()
        n = len(times) + 1
        if (int(step) != 65160 + n or n > expected or
                datetime.fromisoformat(model) != START + timedelta(minutes=n)):
            raise ValueError(f"Unexpected APE step or model time at marker {n}")
        times.append(datetime.fromisoformat(wall))
        # The marker is written at the beginning of the step.
        if limit and n == limit + 1:
            break
    if success and len(times) != expected:
        raise ValueError("Success marker without the expected interval")
    if len(times) < (limit or CYCLE) + 1:
        raise ValueError("Waiting for the next step marker after the requested interval")
    cycles = [(times[i] - times[i - CYCLE]).total_seconds()
              for i in range(CYCLE, len(times), CYCLE)]
    if min(cycles) <= 0:
        raise ValueError("Invalid wall clock interval")
    return len(times), cycles, success


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--steps", type=int, help="time the first N steps, a multiple of 20")
    parser.add_argument("--expected-steps", type=int, default=TOTAL,
                        help="planned duration in minutes for a local trial")
    args = parser.parse_args()
    if not CYCLE < args.expected_steps <= TOTAL:
        parser.error(f"expected duration must exceed {CYCLE} steps and be at most {TOTAL}")
    if args.steps is not None and (args.steps <= 0 or args.steps % CYCLE or args.steps >= args.expected_steps):
        parser.error(f"use a positive multiple of {CYCLE} below {args.expected_steps}")
    try:
        with args.log.open(errors="replace") as log:
            count, cycles, success = measure(log, args.steps, args.expected_steps)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    steps = len(cycles) * CYCLE
    elapsed = sum(cycles)
    print(f"markers={count}/{args.expected_steps}  last_marker={START + timedelta(minutes=count)}")
    print(f"timed_steps={steps}  elapsed_s={elapsed:.3f}  s/step={elapsed / steps:.4f}")
    print(f"{CYCLE}-step seconds  min={min(cycles):.3f}  median={median(cycles):.4f}  max={max(cycles):.3f}")
    if args.steps:
        print("Window only. Full-run status was not checked.")
    else:
        print("Requested interval reported OK." if success else "No successful completion marker yet.")
