# Roots 38 and 226 mapped to retained runtime evidence

The read-only mapper searched 179 retained 2MiB RAM snapshots. It required at least two independent exact48-byte anchors at common file offsets0x200,0x300,0x500 to agree on one loaded base. This avoids identifying a module from a single common instruction sequence. It does not prove every branch ran or match all patched bytes.

Root38 matches loaded code at801d2800 in retained naming-route snapshots. More importantly, module161_newgame_name.png was inspected: it visibly contains Serge's portrait, alphabet keyboard, Name and Change name/Confirm/Default controls. The matching RAM anchors establish the naming-screen code identity. Later default_name captures can show cinematic imagery while the old code remains resident; those filenames alone are not proof of an active naming screen.

Root226 matches at801d2800 in actual195 shop Buy/List/Quantity/Purchased snapshots. Inspected module195_shop_buy.png visibly shows the element shop inventory and purchase prompt. The prior SHOP67_OVERLAY_ENTRYPOINTS.md independently establishes root226/local189 (group9 base37), loaderID4 and the native allocation extent. This is not root41.

Therefore these confirmed448 constructors are known naming and shop paths, not newly identified credits code. Their broader subpaths may still need coverage; multiple constructors do not imply every variant was tested. Neither module mapping establishes a universal geometry conversion. All matches and file names are recorded in root_mapping.json; no pixels or executable bytes were exported by the mapper.
