"""Square-cut cloth tape on the upper surface of the stage boards."""
import gr_kit as g

THICKNESS = .00028
CENTRE = .450 + THICKNESS/2
BEVEL = .000045


def cloth():
    m = g.finish("ink", 1240, .66, grain=(.52, 1.5, 1))
    nodes = m.node_tree.nodes
    nodes["Bump"].inputs["Distance"].default_value = .000032
    nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .085
    return m


def seat(deck):
    """Correct the three local copies, including when the library is rebuilt."""
    mat = cloth()
    for strip in deck.objects:
        if not strip.name.startswith("Gaffer"):
            continue
        strip.location.z = CENTRE
        for v in strip.data.vertices:
            v.co.z = THICKNESS/2 if v.co.z > 0 else -THICKNESS/2
        for mod in strip.modifiers:
            if mod.type == 'BEVEL':
                mod.width = BEVEL
        strip.active_material = mat
