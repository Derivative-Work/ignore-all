"""A test of scripts/codex_gpu.sh's signal handling (production log 82): no scene, no render; it prints a line a second
for secs= seconds and exits 0. Written by the agent, not Codex.
Usage: scripts/codex_gpu.sh render <name> blender/wrapper_test.py secs=8 out=scratch/wrapper_test
"""
import sys
import time

args = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:])
for i in range(int(args.get("secs", "8"))):
    print("tick", i + 1, flush=True)
    time.sleep(1)
print("wrapper_test done", flush=True)
