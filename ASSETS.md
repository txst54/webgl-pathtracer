# Scene references and assets

The apartment is an original reconstruction of the hallway in figures 8 and 13 of [ReSTIR GI](https://d1qx31qr3h6wln.cloudfront.net/publications/ReSTIR%20GI.pdf). The paper credits Quixel Megascans. See also [Isac Crafoord's Abandoned Apartment](https://www.isaccrafoord.com/projects/YamvdY). No UE project, Quixel data or paper images are distributed here.

These [Poly Haven CC0 assets](https://polyhaven.com/license) are bundled locally.

* [Potted Plant 02](https://polyhaven.com/a/potted_plant_02) supplies the four arrowhead blades in `arrowhead.png`. Their opacity masks come from the UV outlines of the original geometry.
* [Fern 02](https://polyhaven.com/a/fern_02) and [Marble Bust 01](https://polyhaven.com/a/marble_bust_01) supply glTF geometry and UVs. The loader reads only mesh data from the binary buffers. Foliage opacity is stored separately.
* The 3 × 3 albedo atlas contains the fern and bust followed by [Sandstone Blocks 05](https://polyhaven.com/a/sandstone_blocks_05), [Stone Tiles 02](https://polyhaven.com/a/stone_tiles_02), [Brown Planks 03](https://polyhaven.com/a/brown_planks_03), [Worn Cracked Plaster](https://polyhaven.com/a/worn_cracked_plaster), [Worn Mossy Plasterwall](https://polyhaven.com/a/worn_mossy_plasterwall), [Rusty Metal 02](https://polyhaven.com/a/rusty_metal_02) and [Weathered Planks](https://polyhaven.com/a/weathered_planks).
* `detail.jpg` stores tangent-space normal X and Y in red and green, with linear roughness in blue. Its tiles use the same Poly Haven sources as Brown Planks 03, Worn Cracked Plaster, Worn Mossy Plasterwall, Rusty Metal 02, Weathered Planks and Potted Plant 02, in that order. The leaf tile uses a constant roughness of 0.45.
* [Chinese Garden](https://polyhaven.com/a/chinese_garden) and [Bellapais Abbey Cloister](https://polyhaven.com/a/bellapais_abbey_cloister) are resized, tone-mapped panoramas used for scene backgrounds and sky lighting.
