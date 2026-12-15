# webgl-pathtracer in wgpudl

Run `git submodule update --init` and `python3 -m http.server 8000` from this directory.
Open [localhost:8000](http://localhost:8000) in a WebGPU browser.

Start with [pathtracer.gpu](pathtracer.gpu) and follow its imports. Edit a module and reload.

Use keys 1–5 for MIS, RIS, spatial ReSTIR DI, temporal and spatial ReSTIR DI, or ReSTIR GI. Drag to look, move with WASD and press R to reset the camera.

[Scene and sampling](scene.gpu) loads the mesh, builds its BVH and traces rays. [Reservoirs](reservoirs.gpu) defines the direct and indirect samples and how to reuse them. [Integrators](integrators.gpu) connects the passes. All four modules use typed script functions, including the GPU code.

The frame loop selects a function with `draw screen with modes[mode]`. Reading `sample(gather, uv).direct` schedules the selected producer and reads one field of its result. The compiler packs spatial DI, temporal DI and GI into two, four and six RGBA32F attachments respectively. It keeps history for `previous(uv)`. GI needs at least 96 color attachment bytes per sample.

See the [language guide](https://github.com/txst54/wgpudl/blob/243fc0b29d248d76dcf1ebed40b60bdecd5ca734/LANGUAGE.md) and [comparison tests](https://github.com/txst54/wgpudl/tree/243fc0b29d248d76dcf1ebed40b60bdecd5ca734/tests/parity).
The original implementation remains on [master](https://github.com/txst54/webgl-pathtracer/tree/master).
