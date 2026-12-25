# NodePilot

**Understand. Organize. Debug. Create.**

NodePilot is a Blender add-on project under the MIT license for making node workflows easier to understand and troubleshoot. This local repository contains the first small foundation milestone: explanations for common shader nodes and a conservative check for a material's active output.

## Current status

Implemented in this initial milestone:

- A NodePilot tab in the Node Editor sidebar.
- Beginner-friendly guides for common shader nodes, including Principled BSDF, Material Output, Image Texture, Noise Texture, Voronoi Texture, Color Ramp, Bump, Math, Vector Math, and Mix.
- Live input and output connection summaries for selected nodes.
- A Graph Doctor check for a missing Material Output node or an unconnected Surface input on the active output of a material's root node tree.
- Blender-independent tests for the analysis services.

Not implemented yet: node organization, broader graph diagnostics, node search, a material library, or a workflow assistant. Graph Doctor does not assess shader quality or intent. It skips shader groups and other graph types to avoid flagging a valid setup based on incomplete context.

## Requirements

- Blender 4.5 LTS minimum in the extension manifest. Blender 5.3.1 has been checked with the smoke test and an interactive sidebar review.
- Python 3.12 can run the analysis tests without Blender; the add-on UI itself must run inside Blender.

Blender 4.5 has not yet been run in this environment. The checks on Blender 5.3.1 cover the current panel and material output cases.

## Install for local development

1. Build the extension from the project root with `blender --command extension build --output-dir outputs`.
2. In Blender, open **Edit > Preferences > Get Extensions**.
3. Use the menu to choose **Install from Disk** and select `outputs/nodepilot-0.1.0.zip`.
4. Enable NodePilot, then open a Shader Editor and show the sidebar with `N`.
5. Choose the **NodePilot** tab.

The add-on is not yet published to the Blender Extensions Platform. Blender's extension command line tool builds the installable archive:

```powershell
blender --command extension build
```

## Run the available tests

From the project root:

```powershell
python -m unittest discover -s tests -v
```

These tests exercise the explanation and graph-check logic with small stand-in node objects. They do not load Blender or verify panel drawing, extension installation, or Blender-version behavior.

When Blender is installed, run the Blender-hosted smoke test separately:

```powershell
blender --background --factory-startup --python tests/blender_smoke.py
```

It checks class registration, creation of the documented node types, live socket summaries, and the initial Graph Doctor cases. It does not replace a visual check of the sidebar in an interactive Blender window.

## Development scope

NodePilot prioritizes working tools, clear limits, and honest test reports. Planned features are tracked as future work, not advertised as implemented. See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).
