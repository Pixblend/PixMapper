# PIXBLEND Mapper

**A browser console for generative projection mapping.**
Start from a blank canvas, write or pick a **sketch** (variables, setup, draw, in the spirit of Processing and glslEditor: reaction–diffusion, cellular automata, a bird flock, a vector field, or your own), let it live on the unwrap of a 3D surface, drive it with a timeline and with sound, and send it as light onto a real object.

Part of PIXBLEND, Tools · version 0.13.3 (prototype), December 2026.

---

## Versions

| Version | Open in the browser | Source |
|---|---|---|
| **v0.13.3** (current) · sketches, Code · Node, Explore GLSL | [https://pixblend.github.io/PixMapper/](https://pixblend.github.io/PixMapper/) | [`index.html`](https://github.com/Pixblend/PixMapper/blob/main/index.html) · commit [`b4e344b`](https://github.com/Pixblend/PixMapper/tree/b4e344b) |
| **v0.10** (first public version) · reaction–diffusion only, NodeFlow | [https://pixblend.github.io/PixMapper/versions/v0.10/](https://pixblend.github.io/PixMapper/versions/v0.10/) | [`versions/v0.10/index.html`](https://github.com/Pixblend/PixMapper/blob/main/versions/v0.10/index.html) · [its README](https://github.com/Pixblend/PixMapper/blob/main/versions/v0.10/README.md) · commit [`24e6590`](https://github.com/Pixblend/PixMapper/tree/24e6590) |

All versions are also listed at [https://pixblend.github.io/PixMapper/versions/](https://pixblend.github.io/PixMapper/versions/). The browser links work once GitHub Pages is on (*Settings › Pages › Deploy from branch › main*, root folder). Each version keeps its own saved project and window layout in the browser, so opening one does not change the other. v0.10 is kept as it was released; only its storage names were changed for that.

---

## Project page: the essentials

| | |
|---|---|
| **Name** | PIXBLEND Mapper |
| **Category** | Tools · real-time generative mapping |
| **Status** | Working prototype, v0.13.3 |
| **Runs in** | A recent desktop browser (Chrome recommended), or as a desktop app (Electron shell) |
| **Sketches** | One file each, GLSL (or JavaScript): variables · setup() · draw() · show(). Templates: Empty sketch · Reaction–diffusion · Cellular automata · Vector fields · Bird flocking (JS) |
| **Stack** | WebGL2 · three.js r170 · LiteGraph.js 0.7.18 · Web Audio API · plain HTML/CSS/JS, one file |
| **Output** | Full-screen output, a separate output window, or a Spout/Syphon stream through a small Python bridge |
| **Built for** | Coral Skeleton (Mucem, Marseille) and Sutra de Lumière (Musée des Arts asiatiques, Nice), as their shared generic engine |
| **Inspiration** | The in-house authoring tools of the AntiVJ collective (Objects / Inspector / Render / Preview / Flow / Timeline) |

**Short description (for cards and previews).**
PIXBLEND Mapper is a shader editor for projection mapping: a sketch (variables, setup, draw) runs on the UV unwrap of a surface and projects it, live, onto a 3D model of the real object. Every variable of the sketch can be fixed, keyframed on a timeline or driven by audio through a node graph. A virtual projector, set up like an Unreal camera, renders the clean light output for a projector or for MadMapper and Resolume.

**Long description.**
The Mapper started as the engine behind two architectural mapping projects and became a generic tool. Instead of playing back rendered video, it simulates a living system on the surface itself: two chemicals that react into coral and mazes, a grid of cells following the rules of life, a flock of birds, or light carried along a turning field. A new project is a blank canvas, an untextured model of the object; you then open a template or an empty sketch and edit its code live: every `uniform` you declare with a range becomes a slider, a timeline track and a node input. The simulation runs in the surface's own UV layout, so the pattern follows the geometry and stops cleanly at the edges of the areas you choose to light. A timeline animates the model over a show, the soundtrack can make the pattern bloom on each beat, and a virtual projector turns the result into exactly the light a real projector must send.

---

## How it works

```
 Timeline keys ─┐
 Audio → Node ─┼─► parameters ─► model (GPU or CPU, on the UV unwrap)
 Inspector values ─┘                         │
                                             ├─► Render: the 2D unwrap texture
                                             ├─► 3D Preview: the texture on the model
                                             └─► Output: unwrap texture or Live 3D (projector view)
                                                    → full screen · output window · Spout/Syphon
```

1. **Simulation.** The sketch's state lives in a floating-point texture laid out like the surface's UV unwrap (a cube unfolds into a cross). The GPU runs `setup()` on Reseed, then `draw()` for every cell at every step (a JavaScript sketch draws into the same texture with a 2D canvas). Cells outside the selected projection areas are frozen, so patterns end exactly on face and window edges.
2. **Display.** The sketch's `show()` (or its red channel) says how much light to project; the engine adds the ink and paper colours, Invert and brightness.
3. **Mapping.** The same texture is applied to the 3D model with its UVs. For output it is either sent flat (the unwrap, to be cut into faces in MadMapper/Resolume) or rendered from a virtual projector (*Live 3D*), which already places it on the object.

---

## The interface

The left column shows **Project**, **Inspector** and **Help** (the explanation of whatever is under the mouse), each a window that can be resized, minimized, floated or closed. The right side is organised in **tabs**: *2D · 3D · Timeline*, *Code · Node*, *Projector* (the projector's own image, full size), and any custom tab you create with **+** (for a shader-editor layout, a tab with *Code*, *Render* and *Timeline*). Any tab closes with its ×; *View › Workspace* reopens the built-in ones. Each window can be minimized (–), expanded (□, key W), floated as a movable window (⧉) or closed (×). Closed windows come back from *View › Windows*. Drag the gaps between windows to resize them; *View › Reset UI* restores the factory layout.

| Window | What it is for |
|---|---|
| **Project** | The hierarchy: **Sketch** (`sketch.frag`, and under it its variables *x* with live values and its functions *ƒ*: click one to jump to its line), **Node** (nodes) and **Engine · read-only** (everything around the sketch: Brush, Output look, Scene, Sound & time, whose values are set in the Inspector, and the shaders and scripts shared by every sketch, including your sketch assembled inside the engine). Clicking an item shows it in the Inspector and the Code window. |
| **Inspector** | *Sketch · Presets* (the sketch, its presets, Reseed / Clear / Pause), then *Variables* (read from the code), *Brush* (inject, brush size), *Output look* (brightness, colours, simulation size) and the other objects. Drag a value left or right to change it, click to type. |
| **Render** | The 2D unwrap with the live pattern. Hatched areas are not projected. Paint (inject) or select projection areas directly here. On a blank canvas it shows the sketch picker and *Resume*. |
| **3D Preview** | The pattern on the 3D model. Tools: 1 Navigate (left-drag pans, right-drag orbits, wheel or pinch zooms), 2 Select projection areas (Tri / Quad / Face, All / None / Invert), 3 Paint. *Projector view* shows exactly what the projector outputs. |
| **Projector view** | The Projector tab: exactly what the virtual projector sends (Live 3D), letterboxed to its aspect. *Aim* or C re-aims it at the object, *Use as output* sends it out. The 3D Preview always opens as a free viewport. |
| **Node** | The audio and modulation graph (LiteGraph.js), with the sketch as one *Model* node; right-click it › *Explore GLSL ›* to open the sketch's code as nodes (← *Node* returns). Left-drag on empty space moves around the graph, left-click selects and moves nodes. Right-drag draws a selection rectangle (Shift adds); right-click a node opens its menu. New nodes come from **Tab** or the **+** menus only; Tab again, Escape, or Enter on an empty search closes them. Wheel or pinch zooms, double-click collapses a node. |
| **Code** | The sketch editor, with syntax colours and line numbers: Ctrl/⌘ + Enter applies, *Go to* jumps to a function or variable, *+ var* and *+ ƒ* write the boilerplate, *Template* restores the original. Errors show on top with their line marked; the previous sketch keeps running. Other items (engine files, nodes) open read-only with live values. *Expressions* shows the whole graph as formulas with live values. |
| **Timeline** | One track per parameter, with keyframes (Ease, Linear, Step) and the audio waveform. |

## Sketches

A new project is a **blank canvas**: the surface is shown without texture and nothing is projected. The Mapper always opens that way, with **Resume** for the last sketch. Choose a sketch in the Render window, in the Inspector (*Sketch*) or with *File › Choose sketch*. Every template is plain, editable code; switching back to one restores the code and values you left.

```glsl
// Reaction–diffusion · Gray–Scott                    ← the first comment is the title
// @preset Coral feed=0.0545 kill=0.062               ← presets, in the Inspector's Preset menu
uniform float feed;   // 0.0545 [0.01, 0.1] how fast U is replenished   ← a variable
uniform float steps;  // 14 [1, 40] steps per frame                      ← steps: draw() runs per frame

vec4 setup(vec2 uv) { … }    // Reseed
vec4 draw(vec2 uv)  { … }    // every step, every cell
float show(vec2 uv) { … }    // optional: how much light, 0..1
```

- **Variables.** `uniform float|int name; // default [min, max] description` becomes a slider in the Inspector, a Timeline track and an input of the *Model* node in the Node window. Values survive when you edit and apply the code.
- **Built in:** `state(uv)`, `stateSmooth(uv)`, `brush(uv)`, `random(p)`, `noise(p)`, `inArea(uv)`, `u_time`, `u_dt`, `u_frame`, `u_resolution`, `u_texel`, `u_seed`.
- **Pragmas:** `// @preset Name a=1 b=2`, `// @cell 3` (cell size in pixels), `// @crisp` (square cells).
- **Engine variables**, always there: *inject* (random brush drops, plugged into the beat), *brushSize*, *brightness*.
- **JavaScript sketches** (the flock) use the same layout: `let birds = 800; // [50, 2500] size of the flock`, `function setup()`, `function draw(dt)`, drawing with `ctx` on the unwrap.

| Template | Variables | Presets |
|---|---|---|
| **Empty sketch** | fade | |
| **Reaction–diffusion** (Gray–Scott) | feed, kill, du, dv, steps, sharp | Coral, Mitosis, Maze, Worms, Solitons, Holes, Chaos, Waves |
| **Cellular automata** (Life-like, `@cell 3`) | rule, steps, trail, density, glow | Life, HighLife, Day&Night, Seeds, Maze, Coral, Diamoeba, Replicator |
| **Vector fields** (curl noise, streaks) | speed, scale, evolve, persist, sparks, streak, contrast, steps | Silk, Storm, Marble, Smoke, Hair |
| **Bird flocking** (JavaScript) | birds, speed, separation, alignment, cohesion, vision, scatter, trails, stroke | Murmuration, Schools, Swarm, Calm, Comets |

### Writing your own sketch

Step-by-step tutorial: **[TUTORIAL.md](TUTORIAL.md)**, a vector field written from an empty sketch.

`main()` is the entry point the GPU calls for every pixel; it belongs to the engine, is the same for every sketch and calls yours (Reseed → `setup`, running → `draw`, display → `show`). You never write it. *Project › Engine › Shaders › assembled-sim.frag* shows your sketch inside the engine.

### Three sources per variable

Each variable takes its value from one source, chosen in the Inspector or with the T / ♪ chips of the timeline:

- **Fixed:** the Inspector value.
- **Timeline:** keyframes, played while the timeline runs. Editing the value while on the timeline sets a key at the playhead.
- **Audio:** the value arriving on the matching input of the *Model* node in Node, live while playing.

Paused, everything is static.

### The sketch in the graph: Explore GLSL

In the Node window the sketch stays **one big node**, *Model* (Reaction–diffusion, Cellular automaton, Vector field…), whose inputs are its variables. To see its GLSL as nodes, **right-click the Model node › Explore GLSL ›**, or press **GLSL ›** in the Node header. The window opens the sketch's own graph (the path reads *Reaction–diffusion · GLSL*); **← Node** goes back.

Inside, read-only **code nodes** are rebuilt whenever the code changes:

- **Variables**: one output per variable of the sketch, plus *inject* and *brightness*. They carry what the Model node receives outside, so the sound arrives here.
- **ƒ setup()**, **ƒ draw()**, **ƒ show()** and helpers such as *ƒ flow()*: links show which variable each function reads and which helper it calls.
- **main()**: the engine, fed by setup, draw, show, steps and the shader graph.

Clicking a code node highlights its function in the code; clicking *main()* opens the assembled shader. Under each code node: its line number and the built-ins it uses (state, brush, noise…). The main graph keeps only sound, modulation and the Model node.

### Shader nodes: the graph writes code

Inside the GLSL view, the **+ Shader** menu adds nodes that do not run in the browser but **write GLSL into the sketch**: UV, Time, Number, Variable (a variable of the sketch), State (the current state), Noise, Random, Math, Function, Mix, Smoothstep, Polar, Transform, Vec2, and **Out**. Each Out becomes a function of the sketch, `float name(vec2 uv)`, in a block marked *Node graph · generated*, rewritten as soon as the graph changes:

```glsl
// ── Node graph · generated, edit it in Node › Model › Explore GLSL (#c = node number) ──
float rings(vec2 uv) {
  float n11_radius = length(uv - vec2(0.5, 0.5));       // Polar #11
  float n12 = u_time * 0.6;                              // Time #12
  ...
  float n19 = (n16 * n18);                               // Math #19
  return n19;                                            // Out #17
}
#define NODE_SHOW rings
#define NODE_SHOW_MODE 1
// ── end of Node graph ──
```

- **Out › target:** *function only* (call `rings(uv)` yourself in the code), *show · replace / add / multiply* (combined with `show()` by the engine), or *draw · add light* (added to the state at every step).
- **Sound into the shader:** in the main graph, plug the Beat, an AudioFFT band or an LFO into an input of the Model node (for example *inject*). Inside the GLSL view, take that value from the **Variables** node: the generated line reads the sketch's uniform (`u_inject`, or the variable's name), so the beat reaches each pixel.
- **Correspondence:** each shader node shows, under its title, the GLSL it writes; clicking it highlights its line in the code (lines end with `// Title #c12`, the node's number in the GLSL view). The generated block is tinted blue in the editor, its functions appear under `sketch.frag` in Project, and the live line of the Code window lists the values coming from Node.
- **+ Shader › Example: rings on the beat** builds a small graph to start from, with *inject* from the Variables node driving the rings.
- The block is rewritten from the graph: edit it in the Node window, not in the code. Shader nodes need a GLSL sketch (not the JavaScript flock).

### Node types

AudioTrack (FFT and level of the soundtrack) · AudioFFT (energy of a frequency band) · Beat (onset detector with decay) · Range · Smooth (attack/release) · Scale (with *fit to parameter*) · Clamp · Math · LFO · Value · Timeline (reads a parameter's curve) · Model (the destination: one input per variable of the current sketch; links survive edits and switches for variables with the same name).

Default patch: the bass band is plugged into *inject* and the track's level, smoothed and scaled, into *brightness*. *brightness* listens by default; set *inject* to ♪ to make the beat drop light into the sketch.

---

## Surface and projection areas

- **Cube** (1 to 8 segments per face), unfolded as a cross in the unwrap.
- **Any OBJ with UVs**: File › Load OBJ, or drop the file on the window. Its UV layout becomes the unwrap.
- **Projection areas**: switch triangles, quads or whole faces/parts on or off in Render or 3D Preview. The pattern grows only inside them; the rest stays black.

---

## Output

**Inspector › Output** chooses the source:

- **Unwrap texture.** The flat texture, re-rendered at the output resolution (1024 to 4096 wide, or custom), to cut into faces in MadMapper or Resolume. The cube cross is a 4 × 3 grid: top (¼–½, 0–⅓), left / front / right / back on the middle row, bottom (¼–½, ⅔–1).
- **Live 3D.** The object seen from the virtual **Projector**: only the projected light, no interface, grid, wireframe or text. Unlit areas are black, or transparent (alpha) if chosen.

It goes out three ways:

1. **Full screen:** key O, Esc to leave.
2. **New window:** a separate output window to drag onto the projector screen; double-click it for full screen. Not available inside the Claude preview; works on the website and in the desktop app.
3. **Stream:** *Stream › Start streaming* sends frames (JPEG or raw RGBA) over WebSocket to `mapper_bridge.py`, which republishes them as a **Spout** sender (Windows) named "PIXBLEND Mapper". Syphon (macOS) and NDI are planned. Host and port are set in the Output section and the Stream menu.

### Projector · Live 3D

A virtual projector set up like an Unreal camera:

- **Location** X Y Z (metres) and **Rotation** Pitch, Yaw, Roll (degrees)
- **Focal length** and **sensor width** (mm), linked to the **horizontal FOV**. For a real projector, FOV = 2 × atan(0.5 ÷ throw ratio).
- **Lens shift** X / Y (%); most projectors shoot upward.
- **Aspect**: 16:9, 16:10, 4:3, 17:9, 21:9, 1:1
- **Depth of field**: focus distance and f-stop
- **Background**: black or transparent
- Tools: *Look through* (Projector view), *Frustum* (draws the light cone), *Snap to viewport*, *Aim at object*, and **C** to recentre.

Workflow on a real piece: model the object (with UVs), place the virtual projector where the real one stands, match the lens, adjust until the projected image lands on the object, then send Live 3D to the projector.

### The bridge (Spout)

```
pip install websockets numpy pillow SpoutGL PyOpenGL glfw   # Windows
python mapper_bridge.py --port 9100 --name "PIXBLEND Mapper"
# from another machine: add --host 0.0.0.0 and set Host in the Mapper to this computer's IP
```

*Stream › Copy the bridge command* copies the right command. Browsers only allow `127.0.0.1` from an https page.

---

## Keyboard

| Key | Action |
|---|---|
| Space | Play / pause timeline and soundtrack |
| Home · ← → | Go to start · step one frame (Shift: 10) |
| K · Delete | Key the focused track at the playhead · delete the selected key |
| 1 · 2 · 3 | Navigate · Select projection areas · Paint (inject into the model) |
| F · W · C | Fit the view under the mouse · full window · recentre (re-aims the projector in Projector view) |
| O | Output full screen (Esc leaves) |
| G · P · R | Mesh grid · pause simulation · reseed |
| Tab (Node) | Node menu; Tab again closes it |

---

## Files and saving

The project (the sketch code and the code and values of every sketch you used, variables, sources, keys, projection areas, Node graph, output and projector settings) is saved automatically in the browser. Projects saved by v0.10 and v0.11 open as a blank canvas with their surface, projector, output and graph kept. *File › Copy project JSON* and *Import project JSON* move it between machines; a `.json`, `.obj` or audio file can be dropped on the window. The window layout is saved separately.

```
pixblend-mapper/
├─ index.html          the whole application (web version)
├─ mapper_bridge.py    WebSocket → Spout (Windows) / Syphon (macOS) bridge
├─ desktop/            Electron shell for a standalone desktop app
│  ├─ main.js
│  └─ package.json
├─ TUTORIAL.md         write your own model: a vector field, step by step
├─ docs/               images of the tutorial
├─ versions/           index.html lists every version
│  └─ v0.10/           the first public version, kept as released (index.html and its README)
└─ README.md           this file
```

---

## Install

**Website (pixblend.art).** Copy `index.html` to a folder such as `/lab/mapper/index.html` and deploy (Netlify, Vercel, GitHub Pages). No build step. three.js, LiteGraph.js and the fonts load from public CDNs.

**GitHub.** Commit the folder as it is. To publish with GitHub Pages: *Settings › Pages › Deploy from branch*, root folder.

**Desktop app.** Needs Node.js.

```
cd desktop
npm install
npm start        # runs the app
npm run dist     # builds an installer: .dmg (macOS), .exe (Windows), .AppImage (Linux)
```

Electron 32 is used on purpose: it is the last version that still runs on macOS 10.15 Catalina (Electron 33+ needs macOS 11). Build it with Node.js 20 LTS, which also supports Catalina; Node 24+ needs macOS 13.5.

The desktop app is the same `index.html` in an Electron window, so web and desktop stay one codebase. On desktop, output windows and the local bridge work without browser restrictions.

---

## Architecture notes

- **One WebGL2 context** draws every 3D view: the canvas sits behind the interface, and each window is rendered into its own rectangle (scissor). Floating windows copy their pixels into their own canvas.
- **Sketches**: the code is read for its variables, functions and pragmas, then assembled between the engine API (uniforms, helpers) and the engine main() (reset, brush, projection mask), and compiled off screen before it replaces the running one. JavaScript sketches compile with `new Function`, their variables injected from the Inspector each frame.
- **Simulation**: two float32 render targets in ping-pong (float16 fallback), drops passed as uniforms, a mask texture for projection areas. Reaction–diffusion uses a 9-tap Laplacian (Karl Sims weights); cellular automata use birth/survival bit masks in two arrays; the flock uses a spatial grid in JavaScript and a canvas texture.
- **Display / output**: manual bilinear sampling of the state (nearest for cellular automata, for square cells), so output above the simulation size stays sharp; Live 3D renders the surface from the projector camera with multisampling, then a post pass handles depth of field and alpha.
- **Audio**: Web Audio API (AnalyserNode, 2048-point FFT), synced to the timeline clock. A 48-second demo track is synthesised in the browser at start-up.
- **Graph**: LiteGraph.js nodes run once per frame, in dependency order; the Model node writes its inputs into the parameter resolver.

---

## Limitations and roadmap

- The cube unwrap is continuous only across neighbouring faces of the cross; the other edges show seams. Next: stitching faces in the shader.
- Projector placement is manual; next is point-based calibration (click points on the model and in the projected image).
- Syphon and NDI streaming are planned; Spout works through the bridge.
- Needs a desktop GPU with WebGL2; float render targets fall back to half precision.
- The desktop app still loads three.js and LiteGraph from CDNs; for offline shows, copy them into the folder and point the import map at the local files.

---

## Credits

- Concept, design and direction: Alexandre Panizzoli (PIXBLEND)
- Interface inspired by the in-house tools of the AntiVJ collective
- Reaction–diffusion: the Gray–Scott model, popularised for pattern formation by J. E. Pearson, *Complex Patterns in a Simple System*, Science, 1993; parameters after Karl Sims' reaction–diffusion tutorial
- Cellular automata: John Conway's Game of Life (1970) and the Life-like rule family (HighLife, Day & Night, Seeds…)
- Bird flocking: Craig Reynolds, *Flocks, Herds, and Schools: A Distributed Behavioral Model* (boids), SIGGRAPH 1987
- Vector fields: curl noise after Robert Bridson et al., SIGGRAPH 2007; streaks by line integral convolution (Cabral & Leedom, 1993)
- Libraries: three.js (MIT), LiteGraph.js by Javi Agenjo (MIT), IBM Plex typefaces (SIL Open Font License)
