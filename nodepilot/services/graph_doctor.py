"""Conservative checks for a material's root shader node tree."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    severity: str
    title: str
    detail: str


def diagnose_material_tree(tree, *, is_material_root):
    """Return clear material-output findings; do not guess at group-tree intent.

    Only the active material root is checked. Shader groups, geometry nodes,
    compositor graphs, and other node trees are intentionally left unscored.
    """
    if not is_material_root or tree is None:
        return ()

    nodes = tuple(getattr(tree, "nodes", ()))
    output_nodes = tuple(
        node
        for node in nodes
        if getattr(node, "bl_idname", "") == "ShaderNodeOutputMaterial"
    )
    if not output_nodes:
        return (
            Finding(
                severity="WARNING",
                title="Material Output node is missing",
                detail="Add a Material Output node, then connect the shader you want the material to use to its Surface input.",
            ),
        )

    active_outputs = tuple(node for node in output_nodes if getattr(node, "is_active_output", False))
    if len(active_outputs) == 1:
        active_output = active_outputs[0]
    elif len(output_nodes) == 1:
        active_output = output_nodes[0]
    else:
        # Several outputs with no unambiguous active output: avoid selecting one
        # and reporting a potentially irrelevant disconnected socket.
        return ()

    surface = next(
        (socket for socket in getattr(active_output, "inputs", ()) if getattr(socket, "name", "").casefold() == "surface"),
        None,
    )
    volume = next(
        (socket for socket in getattr(active_output, "inputs", ()) if getattr(socket, "name", "").casefold() == "volume"),
        None,
    )
    volume_is_connected = volume is not None and getattr(volume, "is_linked", False)
    if surface is not None and not getattr(surface, "is_linked", False) and not volume_is_connected:
        return (
            Finding(
                severity="WARNING",
                title="Active Material Output has no Surface connection",
                detail="Connect a surface shader to Surface. For a transparent material, use a shader setup that produces the intended transparency.",
            ),
        )

    return ()
