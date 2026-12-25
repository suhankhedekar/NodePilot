"""NodePilot's sidebar panel for node explanations and graph checks."""

from textwrap import wrap

import bpy

from ..operators.graph_doctor import _is_material_root
from ..services.graph_doctor import diagnose_material_tree
from ..services.node_explainer import explain_node


def _draw_wrapped(layout, text, width=38):
    for line in wrap(text, width=width) or [""]:
        layout.label(text=line)


def _draw_socket_list(layout, heading, sockets):
    layout.label(text=heading)
    if not sockets:
        layout.label(text="None", icon="DOT")
        return
    for socket in sockets:
        if socket.connections:
            detail = "; ".join(socket.connections)
        else:
            detail = "not connected"
        socket_text = f"{socket.name}: {socket.description}. {detail}" if socket.description else f"{socket.name}: {detail}"
        _draw_wrapped(layout, socket_text)


class NODEPILOT_PT_main(bpy.types.Panel):
    """Explain selected nodes and offer the initial Graph Doctor check."""

    bl_label = "NodePilot"
    bl_idname = "NODEPILOT_PT_main"
    bl_space_type = "NODE_EDITOR"
    bl_region_type = "UI"
    bl_category = "NodePilot"

    @classmethod
    def poll(cls, context):
        return getattr(getattr(context, "space_data", None), "edit_tree", None) is not None

    def draw(self, context):
        layout = self.layout
        space = context.space_data
        tree = space.edit_tree

        layout.label(text="Understand. Organize. Debug. Create.")

        # Keep the actionable graph check above long node explanations so it
        # remains visible when a node has many sockets.
        layout.label(text="Graph Doctor", icon="SHADERFX")
        is_material_root = _is_material_root(context, tree)
        if is_material_root:
            findings = diagnose_material_tree(tree, is_material_root=True)
            if findings:
                layout.label(text=findings[0].title, icon="ERROR")
            else:
                layout.label(text="No output issue found by the current check.", icon="CHECKMARK")
        else:
            layout.label(text="Material root output check is available in material graphs.", icon="INFO")

        layout.operator_context = "INVOKE_DEFAULT"
        layout.operator("nodepilot.run_graph_doctor", text="Run Graph Doctor", icon="VIEWZOOM")
        layout.separator()

        selected = [node for node in tree.nodes if getattr(node, "select", False)]
        if not selected:
            layout.label(text="Select one or more nodes to see an explanation.", icon="INFO")
        else:
            layout.label(text=f"Selected nodes: {len(selected)}")
            for node in selected[:3]:
                explanation = explain_node(node, tree)
                box = layout.box()
                box.label(text=explanation.title, icon="NODE")
                _draw_wrapped(box, explanation.purpose)
                _draw_wrapped(box, f"Common use: {explanation.typical_use}")
                _draw_wrapped(box, f"Connections: {explanation.interaction}")
                _draw_socket_list(box, "Inputs", explanation.inputs)
                _draw_socket_list(box, "Outputs", explanation.outputs)
            if len(selected) > 3:
                layout.label(text=f"Showing 3 of {len(selected)} selected nodes.")
