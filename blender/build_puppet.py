"""Build the clerk's library or run a close study with preview=p_face."""

import os, sys, time, traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]
import bpy
import gr_kit as g
import gr_puppet as p


def main():
    start = time.monotonic()
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    g.materials()
    p.materials()
    preview = opts.get("preview")
    if preview:
        p.study(preview, opts)
        return
    groups = p.build()
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer))
    p.LIB.parent.mkdir(parents=True, exist_ok=True)
    bpy.data.libraries.write(str(p.LIB), set(groups), fake_user=True, path_remap="RELATIVE_ALL")
    print(
        "Build seconds",
        round(time.monotonic() - start, 2),
        "mesh polygons",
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
