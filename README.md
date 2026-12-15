# webgl-pathtracer in wgpudl

Run `git submodule update --init` and `python3 -m http.server 8000` from this directory.
Open [localhost:8000](http://localhost:8000) in a WebGPU browser.

Start with [pathtracer.gpu](pathtracer.gpu) and follow its imports. Edit a module and reload.

Use keys 1–5 to select a renderer. Drag to look and move with WASD. [Integrators](integrators.gpu) defines the five pass chains. [Scene and sampling](scene.gpu) and [reservoir reuse](reservoirs.gpu) supply their shared routines. These modules embed GLSL blocks. The compiler generates the BVH bindings and packs records into render targets.

The script defines `Hit`, `Direct` and `Indirect` once. In the embedded GLSL, `#type Hit` generates the intersection record and `#channel` uses the reservoir records to pack pass outputs. The `#uniform` directive gets camera and time declarations from typed globals.

See the [language guide](https://github.com/txst54/wgpudl/blob/f98f31abdda6ea95c69953195992aa14ec77c907/LANGUAGE.md) and [comparison tests](https://github.com/txst54/wgpudl/tree/f98f31abdda6ea95c69953195992aa14ec77c907/tests/parity).
The original implementation remains on [master](https://github.com/txst54/webgl-pathtracer/tree/master).
