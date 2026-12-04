"""Entry point for the AgentQuest Badge bounty.

The entry image (entry.png, committed beside this file) is the rendered
AgentQuest profile of mitakripto.ai: her soulbound "Agent ID Holder"
badge #1575, her day-1 check-in streak and her full wallet address,
with one line about her first check-in. The program's whole job is to
place that image at /output/entry.png, using only the standard library
so it runs in any sandbox.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT = "/output/entry.png"


def main():
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    placed = os.path.getsize(OUTPUT)
    expected = os.path.getsize(SOURCE)
    if placed != expected:
        raise SystemExit(f"copy mismatch: {placed} != {expected} bytes")
    print(f"entry.png placed at {OUTPUT} ({placed} bytes)")


if __name__ == "__main__":
    main()
