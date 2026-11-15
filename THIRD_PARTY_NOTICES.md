# Attribution and third-party dependencies

This repository is a private backup of project-owned research source and test notes. It does not grant a license to the original game, its executable, text, font bitmaps, images, audio, or other assets. Such data is excluded. Chrono Cross belongs to its respective rights holders.

External dependencies are not vendored:

- PCSXR-ReARMed / libretro: emulator used for HLE/interpreter experiments. Original project copyright and GPL terms apply to that project. Local diagnostic patch files retain their context and should be applied only to the corresponding separately obtained upstream source. Emulator results are not hardware results.
- libretro API headers: required by the local test harness, obtained from the official upstream project under its own license.
- libchdr / MAME CD-ROM EDC/ECC implementation: Aaron Giles and upstream contributors; BSD-3-Clause attribution is retained in rebuild scripts. Obtain its source and full license from upstream; no compiled ECC library is included.
- Zig, Python, Pillow and other build/test tools: obtain from official distributions under their respective licenses.

Project-owned source does not relicense any upstream dependency. This backup has no newly assigned blanket open-source license. Preserve all existing notices when continuing development.
