"""Popup operator for the initial Graph Doctor checks."""

import json
from textwrap import wrap

import bpy
from bpy.props import StringProperty

from ..services.graph_doctor import diagnose_material_tree


def _is_material_root(context, tree):
    space = getattr(context, "space_data", None)
    owner = getattr(space, "id", None)
    if owner is None or getattr(getattr(owner, "bl_rna", None), "identifier", "") != "Material":
        return False
    return getattr(owner, "node_tree", None) == tree


class NODEPILOT_OT_run_graph_doctor(bpy.types.Operator):
    """Check a material's active surface output for a missing connection."""

    bl_idname = "nodepilot.run_graph_doctor"
    bl_label = "Run Graph Doctor"
    bl_description = "Check the active material output for a missing Surface connection"

    findings_json: StringProperty(default="[]", options={"HIDDEN"})
    supported_scope: StringProperty(default="", options={"HIDDEN"})

    def invoke(self, context, event):
        tree = getattr(getattr(context, "space_data", None), "edit_tree", None)
        is_material_root = _is_material_root(context, tree)
        findings = diagnose_material_tree(tree, is_material_root=is_material_root)
        self.findings_json = json.dumps(
            [{"severity": item.severity, "title": item.title, "detail": item.detail} for item in findings]
        )
        self.supported_scope = "material" if is_material_root else "unsupported"
        return context.window_manager.invoke_popup(self, width=440)

    def execute(self, context):
        tree = getattr(getattr(context, "space_data", None), "edit_tree", None)
        is_material_root = _is_material_root(context, tree)
        findings = diagnose_material_tree(tree, is_material_root=is_material_root)
        if findings:
            for finding in findings:
                self.report({finding.severity}, finding.title)
        elif is_material_root:
            self.report({"INFO"}, "No issues found by the current material output check")
        else:
            self.report({"INFO"}, "This node tree is outside the current material output check")
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        if self.supported_scope != "material":
            layout.label(text="Checks currently support material root graphs.", icon="INFO")
            layout.label(text="Groups, geometry, and compositor checks are not included yet.")
            return

        findings = json.loads(self.findings_json or "[]")
        if not findings:
            layout.label(text="No issues found by the current check.", icon="CHECKMARK")
            layout.label(text="Checked the active Material Output Surface input.")
            return

        for finding in findings:
            box = layout.box()
            box.label(text=finding["title"], icon="ERROR" if finding["severity"] == "ERROR" else "INFO")
            for line in wrap(finding["detail"], width=58) or [""]:
                box.label(text=line)
