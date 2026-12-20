"""Build the street library or isolate one component with preview=Neon shot=s_neon."""

import sys, os, time, traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".")]
import bpy
import gr_kit as g
import gr_street as street


def main():
    start = time.monotonic()
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    street.finishes()
    if "preview" not in opts or any(t in opts["preview"] for t in ("Posters", "Rival")):
        import subprocess

        subprocess.run(
            [str(g.k.ROOT / ".venv/bin/python"), str(g.k.ROOT / "blender/lib/gr_prints.py")],
            check=True,
        )
    avenue = g.group("Avenue")
    for name, (make, pos, angle) in street.assets().items():
        if "preview" in opts and name != "Light" and name not in opts["preview"].split(","):
            continue
        group = g.group("Exterior " + name)
        street.rng.seed(g.seed)
        make()
        scene.collection.children.unlink(group)
        g.current = avenue
        g.place(group.name, pos, angle)
        print(name, len(group.objects), round(time.monotonic() - start, 2), flush=True)
    g.current = None
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer))
    if "preview" not in opts:
        street.library.parent.mkdir(exist_ok=True, parents=True)
        bpy.data.libraries.write(
            str(street.library), {avenue}, fake_user=True, path_remap="RELATIVE_ALL"
        )
    print(
        "Build seconds",
        time.monotonic() - start,
        "mesh polygons",
        sum(len(m.polygons) for m in bpy.data.meshes),
        flush=True,
    )
    if "preview" in opts:
        from street import render, window

        if "Window" in opts["preview"].split(","):
            window()
        render(opts)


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
