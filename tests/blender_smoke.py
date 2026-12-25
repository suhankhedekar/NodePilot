"""Blender-hosted smoke test for NodePilot's extension entry point and APIs.

Run from the project root with:
    blender --background --factory-startup --python tests/blender_smoke.py
"""

import importlib
import importlib.util
import sys
from pathlib import Path

import bpy


project_root = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "nodepilot_smoke",
    project_root / "__init__.py",
    submodule_search_locations=[str(project_root)],
)
extension = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = extension
spec.loader.exec_module(extension)

extension.register()
guides = importlib.import_module("nodepilot_smoke.nodepilot.data.node_guides")
explainer = importlib.import_module("nodepilot_smoke.nodepilot.services.node_explainer")
doctor = importlib.import_module("nodepilot_smoke.nodepilot.services.graph_doctor")

shader_tree = bpy.data.node_groups.new("NodePilot Smoke Shader Group", "ShaderNodeTree")
created_types = []
for bl_idname in guides.NODE_GUIDES:
    node = shader_tree.nodes.new(bl_idname)
    created_types.append(node.bl_idname)
assert len(created_types) == len(guides.NODE_GUIDES)
noise = next(node for node in shader_tree.nodes if node.bl_idname == "ShaderNodeTexNoise")
explanation = explainer.explain_node(noise, shader_tree)
assert explanation.supported and explanation.inputs

material_tree = bpy.data.node_groups.new("NodePilot Smoke Material Tree", "ShaderNodeTree")
shader = material_tree.nodes.new("ShaderNodeBsdfPrincipled")
output = material_tree.nodes.new("ShaderNodeOutputMaterial")
material_tree.links.new(shader.outputs["BSDF"], output.inputs["Surface"])
assert doctor.diagnose_material_tree(material_tree, is_material_root=True) == ()

material_tree.nodes.clear()
output = material_tree.nodes.new("ShaderNodeOutputMaterial")
missing_surface = doctor.diagnose_material_tree(material_tree, is_material_root=True)
assert len(missing_surface) == 1 and "Surface" in missing_surface[0].title

material_tree.nodes.clear()
output = material_tree.nodes.new("ShaderNodeOutputMaterial")
volume = material_tree.nodes.new("ShaderNodeVolumePrincipled")
material_tree.links.new(volume.outputs["Volume"], output.inputs["Volume"])
assert doctor.diagnose_material_tree(material_tree, is_material_root=True) == ()

extension.unregister()
print(
    "NodePilot smoke test passed in Blender "
    f"{bpy.app.version_string}: panel/operator registration, {len(created_types)} guided node types, "
    "socket explanation, and material output checks."
)
