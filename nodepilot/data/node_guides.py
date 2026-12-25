"""Short, beginner-friendly descriptions for commonly used shader nodes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class NodeGuide:
    purpose: str
    typical_use: str
    interaction: str
    input_notes: tuple[tuple[str, str], ...] = ()
    output_notes: tuple[tuple[str, str], ...] = ()

    def socket_note(self, direction, socket_name):
        notes = self.input_notes if direction == "INPUT" else self.output_notes
        return next((note for name, note in notes if name.casefold() == socket_name.casefold()), "")


NODE_GUIDES = {
    "ShaderNodeBsdfPrincipled": NodeGuide(
        purpose="Builds a surface shader from familiar properties such as color, roughness, and metallic response.",
        typical_use="Use it as the main surface shader for most opaque materials, from plastic to metal and skin.",
        interaction="It combines its inputs into one shader output. Connect that output to a Material Output Surface input.",
        input_notes=(
            ("Base Color", "The main color of the surface before lighting is applied."),
            ("Metallic", "Controls how strongly the surface behaves like a metal."),
            ("Roughness", "Controls how sharp or broad reflected highlights appear."),
            ("IOR", "Controls how strongly light reflects at the surface for non-metals."),
            ("IOR Level", "Scales the surface's Fresnel reflection strength."),
            ("Alpha", "Controls surface coverage when the material uses transparency."),
            ("Normal", "Changes the shading normal; a Bump or Normal Map node can feed it."),
        ),
        output_notes=(("BSDF", "The combined surface shader, usually sent to Material Output: Surface."),),
    ),
    "ShaderNodeOutputMaterial": NodeGuide(
        purpose="Sends a shader, volume, and displacement result to the material used by an object.",
        typical_use="Most material graphs use one active Material Output node as their final destination.",
        interaction="The Surface input receives a shader such as Principled BSDF; Volume and Displacement are optional.",
        input_notes=(
            ("Surface", "The surface shader used to shade the outside of the material."),
            ("Volume", "An optional volume shader for effects inside the material, such as fog."),
            ("Displacement", "An optional displacement signal used by supported render settings."),
        ),
    ),
    "ShaderNodeTexImage": NodeGuide(
        purpose="Reads color or data from an image using the node's vector coordinates.",
        typical_use="Use an image for a painted base color, roughness map, normal map, or other texture data.",
        interaction="Its Color and Alpha outputs can feed shader inputs. Color-space settings should match the kind of image data.",
        input_notes=(("Vector", "Coordinates choose which part of the image is sampled."),),
        output_notes=(
            ("Color", "The sampled pixel color."),
            ("Alpha", "The sampled pixel's alpha value."),
        ),
    ),
    "ShaderNodeTexNoise": NodeGuide(
        purpose="Creates a procedural, smoothly varying pattern from coordinates and noise settings.",
        typical_use="Use it to make organic variation, then shape that variation with a Color Ramp or math node.",
        interaction="Its Fac output is a scalar pattern; Color gives a colored version. Downstream nodes turn the pattern into material properties.",
        input_notes=(
            ("Vector", "Coordinates determine where the pattern is sampled."),
            ("Scale", "Sets the size and frequency of the pattern."),
            ("Detail", "Adds smaller layers of variation to the pattern."),
            ("Roughness", "Controls how much the smaller detail layers affect the result."),
        ),
        output_notes=(
            ("Fac", "A grayscale value for each sampled position."),
            ("Color", "A colored version of the procedural pattern."),
        ),
    ),
    "ShaderNodeTexVoronoi": NodeGuide(
        purpose="Creates cell-like procedural patterns and can also output distance and cell information.",
        typical_use="Use it for cracked surfaces, scales, stone variation, or other cellular patterns.",
        interaction="Changing the feature and distance settings changes the pattern; outputs can drive color, bump, or displacement inputs.",
        input_notes=(
            ("Vector", "Coordinates determine where the cells are sampled."),
            ("Scale", "Sets the size and frequency of the cells."),
            ("Randomness", "Controls how regular or varied the cell points are."),
        ),
        output_notes=(
            ("Distance", "Distance to a cell feature, useful for edge and mask patterns."),
            ("Color", "A consistent color assigned to each cell."),
            ("Position", "The position of the nearest cell feature."),
        ),
    ),
    "ShaderNodeValToRGB": NodeGuide(
        purpose="Maps a numeric value into colors or scalar values using adjustable stops.",
        typical_use="Use it to control the range and contrast of a procedural texture before it reaches a shader input.",
        interaction="A Fac input chooses a position on the ramp. Color and Alpha outputs pass the remapped result to later nodes.",
        input_notes=(("Fac", "Chooses a position along the ramp from its input value."),),
        output_notes=(
            ("Color", "The color at the selected position on the ramp."),
            ("Alpha", "The alpha value at the selected position on the ramp."),
        ),
    ),
    "ShaderNodeBump": NodeGuide(
        purpose="Uses a height signal to alter the apparent direction of a surface normal.",
        typical_use="Use it for small surface detail such as pores, scratches, or roughness-driven texture.",
        interaction="Feed a height pattern into Height and connect Normal to a shader's Normal input. It changes shading, not mesh shape.",
        input_notes=(
            ("Strength", "Scales the apparent strength of the bump."),
            ("Distance", "Controls the height range used to create the bump."),
            ("Height", "A grayscale height signal that defines the bump detail."),
            ("Normal", "The incoming surface normal, often from another normal or bump node."),
        ),
        output_notes=(("Normal", "The adjusted normal to send to a shader's Normal input."),),
    ),
    "ShaderNodeMath": NodeGuide(
        purpose="Applies a mathematical operation to one or more numeric inputs.",
        typical_use="Use it to scale, clamp, compare, or combine values from procedural textures and controls.",
        interaction="The selected operation determines how the inputs are combined; the Value output can drive another node's numeric input.",
        input_notes=(("Value", "A number used by the selected operation."),),
        output_notes=(("Value", "The numeric result of the selected operation."),),
    ),
    "ShaderNodeVectorMath": NodeGuide(
        purpose="Applies a vector operation such as scaling, dot product, or distance to vector inputs.",
        typical_use="Use it to transform or compare coordinates and direction vectors in a shader graph.",
        interaction="The operation determines which vector or scalar results are available to downstream nodes.",
        input_notes=(
            ("Vector", "A direction or coordinate used by the selected operation."),
            ("Scale", "A multiplier used by vector scaling operations."),
        ),
        output_notes=(
            ("Vector", "The vector result of the selected operation."),
            ("Value", "A scalar result, such as distance or dot product."),
        ),
    ),
    "ShaderNodeMix": NodeGuide(
        purpose="Blends or combines two values, colors, or vectors according to its data type and blend mode.",
        typical_use="Use it to layer two colors or signals and control the blend with a factor.",
        interaction="The Factor controls the blend between A and B; the result output feeds another node. Available sockets depend on the data type.",
        input_notes=(
            ("Factor", "Controls how much of input B is blended with input A."),
            ("A", "The first value or color in the blend."),
            ("B", "The second value or color in the blend."),
        ),
        output_notes=(("Result", "The blended result."),),
    ),
}


def guide_for(bl_idname):
    """Return a guide for a Blender node type, or None if it is not covered."""
    return NODE_GUIDES.get(bl_idname)
