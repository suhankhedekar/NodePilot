"""Regular-Python tests for NodePilot's Blender-independent analysis."""

import unittest

from nodepilot.services.graph_doctor import diagnose_material_tree
from nodepilot.services.node_explainer import explain_node


class FakeSocket:
    def __init__(self, name):
        self.name = name
        self.is_linked = False
        self.description = ""


class FakeNode:
    def __init__(self, bl_idname, name, inputs=(), outputs=(), active=False):
        self.bl_idname = bl_idname
        self.name = name
        self.label = ""
        self.bl_label = name
        self.inputs = list(inputs)
        self.outputs = list(outputs)
        self.is_active_output = active


class FakeLink:
    def __init__(self, from_node, from_socket, to_node, to_socket):
        self.from_node = from_node
        self.from_socket = from_socket
        self.to_node = to_node
        self.to_socket = to_socket
        from_socket.is_linked = True
        to_socket.is_linked = True


class FakeTree:
    def __init__(self, nodes=(), links=(), bl_idname="ShaderNodeTree"):
        self.nodes = list(nodes)
        self.links = list(links)
        self.bl_idname = bl_idname


class NodeExplainerTests(unittest.TestCase):
    def test_supported_node_has_beginner_guide(self):
        node = FakeNode(
            "ShaderNodeTexNoise",
            "Noise Texture",
            inputs=[FakeSocket("Vector")],
            outputs=[FakeSocket("Fac")],
        )
        result = explain_node(node, FakeTree([node]))
        self.assertTrue(result.supported)
        self.assertIn("procedural", result.purpose)
        self.assertIn("Color Ramp", result.typical_use)
        self.assertIn("Coordinates", result.inputs[0].description)

    def test_explanation_includes_real_neighbor_connection(self):
        source_output = FakeSocket("Generated")
        target_input = FakeSocket("Vector")
        source = FakeNode("ShaderNodeTexCoord", "Coordinates", outputs=[source_output])
        target = FakeNode("ShaderNodeTexNoise", "Noise", inputs=[target_input])
        tree = FakeTree([source, target], [FakeLink(source, source_output, target, target_input)])
        result = explain_node(target, tree)
        self.assertEqual(result.inputs[0].connections, ("from Coordinates: Generated",))
        self.assertEqual(explain_node(source, tree).outputs[0].connections, ("to Noise: Vector",))


class GraphDoctorTests(unittest.TestCase):
    def test_reports_missing_material_output(self):
        findings = diagnose_material_tree(FakeTree(), is_material_root=True)
        self.assertEqual(len(findings), 1)
        self.assertIn("missing", findings[0].title)

    def test_reports_unconnected_active_surface(self):
        surface = FakeSocket("Surface")
        output = FakeNode("ShaderNodeOutputMaterial", "Material Output", inputs=[surface], active=True)
        findings = diagnose_material_tree(FakeTree([output]), is_material_root=True)
        self.assertEqual(len(findings), 1)
        self.assertIn("Surface", findings[0].title)

    def test_connected_active_surface_has_no_finding(self):
        shader_output = FakeSocket("BSDF")
        surface = FakeSocket("Surface")
        shader = FakeNode("ShaderNodeBsdfPrincipled", "Principled BSDF", outputs=[shader_output])
        output = FakeNode("ShaderNodeOutputMaterial", "Material Output", inputs=[surface], active=True)
        tree = FakeTree([shader, output], [FakeLink(shader, shader_output, output, surface)])
        self.assertEqual(diagnose_material_tree(tree, is_material_root=True), ())

    def test_volume_only_material_is_not_flagged(self):
        volume = FakeSocket("Volume")
        volume_shader_output = FakeSocket("Volume")
        volume_shader = FakeNode("ShaderNodeVolumePrincipled", "Principled Volume", outputs=[volume_shader_output])
        output = FakeNode(
            "ShaderNodeOutputMaterial",
            "Material Output",
            inputs=[FakeSocket("Surface"), volume],
            active=True,
        )
        tree = FakeTree([volume_shader, output], [FakeLink(volume_shader, volume_shader_output, output, volume)])
        self.assertEqual(diagnose_material_tree(tree, is_material_root=True), ())

    def test_skips_shader_group_tree(self):
        self.assertEqual(diagnose_material_tree(FakeTree(), is_material_root=False), ())

    def test_skips_ambiguous_multiple_outputs(self):
        first = FakeNode("ShaderNodeOutputMaterial", "Output A", inputs=[FakeSocket("Surface")])
        second = FakeNode("ShaderNodeOutputMaterial", "Output B", inputs=[FakeSocket("Surface")])
        self.assertEqual(diagnose_material_tree(FakeTree([first, second]), is_material_root=True), ())


if __name__ == "__main__":
    unittest.main()
