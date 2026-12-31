# reimagined-horizon

[Português](README.pt-BR.md)

> [!IMPORTANT]
> **FOR HORIZON ONLY.** The resource pack this script creates is made for [Horizon](https://playhorizon.dev), the Rust reimplementation of Minecraft: Java
> Edition. It is **not** meant for the original Minecraft, Fabric, Forge, NeoForge or Bedrock, and was not tested there.
>
> **Game version:** Minecraft **26.4.1**, on Horizon `nightly-2026-12-30-66610a2`.

Converts the [Reimagined](https://modrinth.com/resourcepack/reimagined) resource pack v1.63.7 for [Horizon](https://playhorizon.dev), the Rust reimplementation of
Minecraft: Java Edition. It repeats the changes [Horizon Translator](https://github.com/merenotnoonereal/Horizon-Translator) 1.0.10 made to this pack.

**This repository does not contain Reimagined.** The pack is all rights reserved, so the script downloads the official file from
the author's Modrinth page, checks its SHA-512 and converts it on your computer. Do not redistribute the result.

## How to use it

Requirement: Python 3.10 or newer.

```bash
curl -fsSL https://raw.githubusercontent.com/CaioSeniuk/reimagined-horizon/v1.0.0/convert.py | python3 -
horizon-launcher packs add Reimagined_v1.63.7-horizon.zip
```

In the game, open **Options → Resource Packs** and enable it. To convert a file you already have:

```bash
python3 convert.py my-pack.zip -o converted.zip
```

The script never changes the original file or overwrites an existing one.

## What the conversion changes

Out of 14,928 files:

- 58 are renamed: 55 lose spaces and capital letters, which the game refuses, and three block textures get new names
- 3 armor textures are copied to the folder newer versions use
- 20 grass models point at the renamed texture
- 11 language files lose their comment lines, because Horizon reads strict JSON
- `pack.mcmeta` declares the pack formats 15 to 999

The result matches the Horizon Translator output except for one icon, `air_empty.png` (the empty air bubble), which is not in
the official pack. The game uses its default one.

## Known conflicts

- **Broken chests:** with this pack, the chest lid floats and the body disappears. Fix the converted file with
  [reimagined-horizon-chest-fix](https://github.com/CaioSeniuk/reimagined-horizon-chest-fix):
  `python3 fix_chests.py Reimagined_v1.63.7-horizon.zip`
- **Fresh Animations:** when Reimagined is above it, cows, pigs, chickens and other mobs may lose their animations
- **Distant Panoramas:** when Reimagined is above it, the menu background does not change

## Compatibility

Reimagined 1.63.7, Horizon `nightly-2026-12-30-66610a2`, Minecraft 26.4.1. Other versions were not tested.

## Is it safe?

[![Verify](https://github.com/CaioSeniuk/reimagined-horizon/actions/workflows/verify.yml/badge.svg)](https://github.com/CaioSeniuk/reimagined-horizon/actions/workflows/verify.yml)

Do not take our word for it. [SECURITY.md](SECURITY.md) shows how to read the script first and how to compare its result with
the official pack.

## Tests

```bash
python3 -m unittest
```

## Credits

Reimagined is by **Reijvi**. Download and support it on the [official page](https://modrinth.com/resourcepack/reimagined). This project is not affiliated with the
author, Horizon or Horizon Translator.

## License

Code in this repository is under the [MIT license](LICENSE). It does not cover the game, mods, packs or shaders, which
belong to their authors.
