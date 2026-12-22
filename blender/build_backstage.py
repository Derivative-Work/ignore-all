"""Build the backstage library. preview=Door shot=b_plate isolates one assembly."""

import os, sys, time, traceback
from subprocess import run
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".", "ep")]
import bpy
import gr_kit as g
import gr_backstage as b


def main():
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    start = time.monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    b.finishes()
    for part, script, files in (
        ("Neighbour", "gr_evening", ["evening.png"]),
        ("Mirror", "gr_rouge", ["rouge16.png", "rouge34.png"]),
    ):
        if "preview" in opts and part not in opts["preview"].split(","):
            continue
        src = g.k.ROOT / f"blender/lib/{script}.py"
        signs = g.k.ROOT / "config/signs.json"
        spec = b.SIGNS["evening_paper" if part == "Neighbour" else "mirror_lipstick"]
        inputs = [src, signs, g.k.ROOT / "config/seeds.json"]
        inputs.extend(g.k.ROOT / "remotion/public/fonts" / name for name in spec["fonts"])
        targets = [b.LIB.with_name(file) for file in files]
        b.LIB.parent.mkdir(parents=True, exist_ok=True)
        if opts.get("renew") == "1" or any(
            not t.exists() or t.stat().st_mtime < max(p.stat().st_mtime for p in inputs)
            for t in targets
        ):
            run([str(g.k.ROOT / ".venv/bin/python"), "-B", str(src)], check=True)

    assets = []
    for name, fn in b.parts().items():
        if "preview" in opts and name not in opts["preview"].split(","):
            continue
        b.R.seed(g.seed)
        g.rng.seed(g.seed)
        assets.append(g.group(name))
        fn()
        print(name, len(g.current.objects), time.monotonic() - start, flush=True)
    g.current = None
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer), flush=True)
    if "preview" in opts:
        from backstage import render

        for view in opts["shot"].split(","):
            render({**opts, "shot": view})
    else:
        b.LIB.parent.mkdir(exist_ok=True, parents=True)
        # Append Backstage for the entire set, or its component collections
        # separately for the reverse angles in backstage.py.
        backstage = bpy.data.collections.new("Backstage")
        for col in assets:
            backstage.children.link(col)
        bpy.data.libraries.write(str(b.LIB), {backstage}, fake_user=True, path_remap="RELATIVE_ALL")
        print(
            "Build seconds",
            time.monotonic() - start,
            "polygons",
            sum(len(m.polygons) for m in bpy.data.meshes),
            flush=True,
        )


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
