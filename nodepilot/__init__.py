"""NodePilot: explain and troubleshoot Blender node workflows."""

bl_info = {
    "name": "NodePilot",
    "author": "NodePilot project",
    "version": (0, 1, 0),
    "blender": (4, 5, 0),
    "location": "Node Editor > Sidebar > NodePilot",
    "description": "Explain selected nodes and check material output connections",
    "category": "Node",
}

try:
    import bpy
except ImportError:  # Keep the analysis package importable in regular Python.
    bpy = None


if bpy is not None:
    from .operators.graph_doctor import NODEPILOT_OT_run_graph_doctor
    from .panels.main import NODEPILOT_PT_main

    _CLASSES = (
        NODEPILOT_OT_run_graph_doctor,
        NODEPILOT_PT_main,
    )
else:
    _CLASSES = ()


def register():
    """Register NodePilot's Blender UI classes."""
    if bpy is None:
        raise RuntimeError("NodePilot can only be registered inside Blender.")
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    """Unregister NodePilot's Blender UI classes in reverse order."""
    if bpy is None:
        raise RuntimeError("NodePilot can only be unregistered inside Blender.")
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
