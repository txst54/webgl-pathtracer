# ReSTIR GI · Abandoned apartment

[Web showcase design and Nanite implementation plan](docs/nanite.md)

![Apartment at 36 samples per pixel](captures/apartment.png)

[Leaf detail](captures/leaves.png) · [Steel and wood detail](captures/steel.png) · Detail views were captured before narrowing the rear opening.

Run these commands in the repository with Python 3.9 or later.

```sh
git submodule update --init
python3 serve.py
```

Open [localhost:8000](http://localhost:8000/) in a WebGPU browser. The first run builds four local BVHs and may take a minute. Later runs reuse them. No package install or asset service is required. Use `python3 serve.py 8080` to change the port.

The opening shot reconstructs the cluttered hallway from [ReSTIR GI](https://d1qx31qr3h6wln.cloudfront.net/publications/ReSTIR%20GI.pdf). Switch to [the red panel](http://localhost:8000/?scene=bleed) for the color bleed experiment. The sun can reach the balcony doorway and the bay behind the eye. Look at the opposite wall, floorboards and ceiling as you switch between **5** for direct sunlight and sky, **6** for bounced light and **4** for both. Hold still to accumulate samples. The [cloister](http://localhost:8000/?scene=arcade) and [pond](http://localhost:8000/?scene=pond) offer clearer views of reflection and refraction.

* Drag to orbit, scroll to dolly, WASD to move and QE to descend or ascend. R resets the view.
* 1 uses fresh samples, 2 reuses temporal history and 3 adds spatial reuse and a surface-aware irradiance filter. P toggles progressive averaging independently.
* O toggles mirror and dielectric transport. The disabled view treats optical materials as diffuse for inspection.
* Pick 320 × 180 for slower adapters. Larger sizes trace more rays per frame.

## How the scene renders

The code has four parts.

| Folder | Contents |
| --- | --- |
| [restir/](restir/main.gpu) | The renderer. Start with `main.gpu`, which lists the passes in order. |
| [scenes/](scenes/build/hall.py) | One small `.gpu` file per scene, the textures and models, and the Python scripts in `scenes/build/` that place the geometry. |
| [gpukit/](https://github.com/txst54/gpukit) | A library shared between projects: ray queries, camera, film, sampling and scene files. A submodule. |
| [cornell/](cornell/main.gpu) | The earlier path tracer. |

[The scene builder](scenes/build/hall.py) places geometry in metres. `gpukit` orders the triangles and spheres into a tree so a ray can skip whole subtrees, and traverses it on the GPU. [The surface code](restir/surface.gpu) reads mesh UVs for scanned models and projects materials onto walls, floors and props. See [asset sources](ASSETS.md).

To add a material, add a row to [the material table](scenes/build/materials.py). A shader change is needed only for a new color formula or texture file. To rebuild a scene by hand, run `python3 -m scenes.build corridor`.

Both apartment views have live sliders below the canvas. **Direct gate** slides the outer wall beside the balcony door to change the sunbeam. **Indirect gate** moves the rear wall edge behind the camera to control the daylight that bounces down the hall. Values are geometric opening widths in metres. The two openings share the same light transport, so either can affect both direct and indirect light. Moving a slider clears lighting history and restarts accumulation. The URL keeps the widths across reloads. **Reset gates** restores 0.58 m and 0.40 m.

The BVH stores the bounds of each closed wall. [The `slide` hook](restir/surface.gpu) shortens the solid box at intersection time, including its end face. This lets camera rays, reflections, shadows and bounces see the same geometry without a rebuild.

The floorboards have staggered joints. Leaning boards have bevels and a local grain direction. Each pail uses cylindrical UVs to wrap the oxide pattern around its dents and rolled lip. Small strips of lifted plaster cast shadows onto the exposed wall.

The plaster, wood and rust have separate geometry and shading normals. Rays start above the actual triangle, even when a detail map tilts the shading normal. The first visible surface evaluates a rough GGX highlight and diffuse cosine for the sun and each reused light direction. Neighbouring pixels share incoming light, keeping local grain and scratches in focus. The specular response and grazing-angle correction are bounded to limit bright outliers. Secondary diffuse hits use the simpler geometric response.

The hanging vines use four scanned leaf textures. Each blade has a curved midrib, two lobes and an individual stem. The trace tests opacity before accepting a triangle hit, so the cutout affects camera rays, shadows and indirect paths. Live leaves scatter diffusely through a thin sheet. The texture supplies a proxy for vein thickness, and wavelength-dependent attenuation colors the light that passes through the leaf. This approximation omits lateral diffusion inside the blade. Fallen leaves use a dry tint and ordinary diffuse reflection. Edit `Hall.vine` in [hall.py](scenes/build/hall.py) and `Foliage.blade` in [foliage.py](scenes/build/foliage.py) to change the growth pattern, then rerun `python3 serve.py` to rebuild both variants.

[Transport](restir/transport.gpu) follows perfect mirrors and smooth dielectrics to a diffuse receiver. Fresnel sampling chooses reflection or transmission, with total internal reflection and absorption inside the medium. The shadow test uses straight transmission, so it cannot focus caustics.

[Reuse](restir/reuse.gpu) keeps separate sun and hemisphere reservoirs. It traces up to two further diffuse hits, projects previous samples into the current view, and tests connections to neighbouring samples. The display averages linear radiance over time. In spatial mode it also filters the result across nearby pixels with similar depth, orientation and tint before tone mapping. This last filter fades as the sample count rises. Limited bounce depth, finite history, spatial filtering, approximate visibility reuse and the tone-mapped sky introduce bias. This study uses an independent renderer and reconstructed scene.

## Try another mesh

Export a triangulated, Y-up OBJ in metres with a local MTL and run the following from the repository.

```sh
python3 -m scenes.build.custom room.obj --eye 0 1.5 3 --target 0 1.2 0
```

Open [the imported scene](http://localhost:8000/?scene=custom). The importer preserves positions and reads diffuse Kd colors, mirror illum 5 and glass illum 6 or 7. Glass needs outward winding and closed geometry. Texture maps, vertex normals and UE materials are unsupported. The generated custom files stay local.

## Original path tracer

The earlier demo is available at [original.html](http://localhost:8000/original.html).
Start with [cornell/main.gpu](cornell/main.gpu) and follow its imports. Edit a module and reload.

Use keys 1–5 for MIS, RIS, spatial ReSTIR DI, temporal and spatial ReSTIR DI, or ReSTIR GI. Drag to look, move with WASD and press R to reset the camera.

[Scene and sampling](cornell/scene.gpu) loads the mesh, builds its BVH with `gpukit` and traces rays. [Reservoirs](cornell/reservoirs.gpu) defines the direct and indirect samples and how to reuse them. [Integrators](cornell/integrators.gpu) connects the passes. All four modules use typed script functions, including the GPU code.

The frame loop selects a function with `draw screen with modes[mode]`. Reading `sample(gather, uv).direct` schedules the selected producer and reads one field of its result. The compiler packs spatial DI, temporal DI and GI into two, four and six RGBA32F attachments respectively. It keeps history for `previous(uv)`. GI needs at least 96 color attachment bytes per sample.

See the [language guide](https://github.com/txst54/wgpudl/blob/2a125c14537bb90b226fa95ad808fddffede1527/LANGUAGE.md) and [comparison tests](https://github.com/txst54/wgpudl/tree/prototype/tests/parity).
The original implementation remains on [master](https://github.com/txst54/webgl-pathtracer/tree/master).
