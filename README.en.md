[README.en.md](https://github.com/user-attachments/files/36973499/README.en.md)# sw-rough-modeling

[中文](README.md) | English

**A DeepSeek Harness (DSH) Skill for quickly modeling rough mechanical parts and simple assemblies in a running SOLIDWORKS session, using natural language.**

The Skill turns an underspecified request such as "make me a mounting plate, roughly 80×60×10" into a parameter table, fills reasonable engineering defaults, models in SOLIDWORKS, verifies the result, and reports all assumptions. It is for rough concepts — not for controlled drawings, tolerance-chain design, or precision redesigns.

## Highlights

- Explicit, real SOLIDWORKS bridge tools. No invented `sw_*` names.
- Checks `sw_status` first and never cold-starts SOLIDWORKS.
- Fills non-critical dimensions with stated engineering defaults.
- Shows the SolidWorks window for about 0.5 s after each major feature using `pwsh`.
- Independently checks bounding box (≤ 1 mm deviation), rebuild status, volume, and mass before saving.
- Saves with the `DSH_<description>.sldprt` / `.sldasm` naming rule and never overwrites an existing user file.
- Produces a drawing with `sw_drawing` only when the user explicitly asks for a drawing.

## Tested environment

- DSH `0.4.0-rc.2`
- Windows with SOLIDWORKS 2020 SP0 (the upstream bridge supports 2016 and later; this repository was exercised on 2020 SP0)
- [`@dshworks/dsh-solidworks@0.2.3`](https://www.npmjs.com/package/@dshworks/dsh-solidworks) (MIT) — **install separately; not bundled in this repository**
- PowerShell (`pwsh`) available to DSH for foregrounding SOLIDWORKS and checking target paths

## Install and use

1. Install and enable `@dshworks/dsh-solidworks@0.2.3` in your DSH profile (for example through the DSH Plugins manager). Restart DSH if your version requires it.
2. Start SOLIDWORKS manually and leave it running. The Skill intentionally does not start it.
3. Put this repository folder at `<your-project>/.agents/skills/sw-rough-modeling/`, so `SKILL.md` sits at that folder's root. For example, from your project root:

   ```powershell
   git clone <repository-url> .agents/skills/sw-rough-modeling
   ```

   You can also copy the folder to `%USERPROFILE%\.agents\skills\sw-rough-modeling` to make it user-level.
4. Start a new DSH session in the project. Trigger the Skill with natural language, or explicitly:

   ```text
   /sw-rough-modeling make a rough 120×80×8 flange: φ40 through bore, four M8 through holes at the corners, mild steel, no drawing yet.
   ```

By default the bridge writes new files to its output folder (normally `%USERPROFILE%\Documents\dsh-solidworks`) and refuses to overwrite source files. The Skill verifies a new target name before saving.

`@dshworks/dsh-solidworks@0.2.3` does not expose a `material` parameter in `sw_edit`. The Skill documents this limitation instead of pretending that material was assigned. The example parts were assigned "普通碳钢" (plain carbon steel, 7800 kg/m³) through a separate COM helper and read back with `sw_inspect`; the mass values in this repository are based on that actual density.

## Examples

| Example | Preview | Contents |
| --- | --- | --- |
| [Worm gear assembly](examples/worm-gear-assembly/README.md) | ![preview](examples/worm-gear-assembly/preview.png) | Open-top housing, 30-tooth simplified worm wheel, stepped worm with ring grooves, assembly |
| [Mounting plate](examples/mounting-plate/README.md) | ![preview](examples/mounting-plate/preview.png) | 80×60×10 plate, four φ6.6 through holes, central φ20 through hole |

The worm gear assembly is deliberately a **concept model**. Its worm uses annular grooves instead of a true helix, its worm wheel uses a simplified polygon tooth profile, and the assembly has fixed components with no motion mates. Do not use it for manufacturing, motion analysis, or strength calculations.

## Repository layout

```text
.
├── SKILL.md
├── README.md / README.en.md
├── LICENSE
├── examples/
│   ├── mounting-plate/
│   └── worm-gear-assembly/
├── scripts/validate_repo.py
└── .github/workflows/validate.yml
```

## Validation

Run the dependency-free metadata check locally:

```powershell
python scripts/validate_repo.py
```

The GitHub Actions workflow runs the same check on pushes and pull requests. It validates the Skill's exact name and trigger description, required sections, real tool names, and the presence of the example assets. The workflow does not run SOLIDWORKS; CAD verification was performed locally as recorded in the example READMEs.

To build release archives locally:

```powershell
python scripts/package_release.py
```

The script writes a full repository ZIP, a `SKILL.md`-only install ZIP, and `SHA256SUMS.txt` under `dist/`.

## Credits and license

The SOLIDWORKS bridge used by this Skill is [`@dshworks/dsh-solidworks`](https://github.com/dshworks/dsh-solidworks), MIT licensed, Copyright (c) 2026 dshworks. It is not included in this repository. This repository's Skill and example content are released under the [MIT License](LICENSE).

