# Contributing to NodePilot

Thanks for considering a contribution. NodePilot is in an early foundation stage, so small, focused improvements are easiest to review.

## Before changing code

- Check the README for implemented behavior and known limits.
- For a larger feature or API-dependent change, open an issue or discussion first so the scope and Blender versions can be agreed on.
- Do not claim Blender compatibility or in-app testing unless you ran it in that Blender version.

## Development

- Keep Blender UI code in `nodepilot/panels/` and `nodepilot/operators/`.
- Keep analysis logic independent from `bpy` where practical so it can be exercised with regular Python.
- Prefer checks that explain the evidence and avoid treating common optional sockets as errors.
- Add or update focused tests for analysis behavior.

Run the available tests from the repository root:

```powershell
python -m unittest discover -s tests -v
```

Before opening a pull request, include the Blender version used for manual checks, or say that Blender was unavailable.

## Pull requests

Describe the user problem, the behavior changed, and the checks performed. Keep unrelated cleanup out of feature pull requests. Be respectful and follow the [Code of Conduct](CODE_OF_CONDUCT.md).
