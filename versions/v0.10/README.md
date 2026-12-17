# PIXBLEND Mapper

**A browser console for generative projection mapping.**
A living reaction–diffusion pattern grows on the unwrap of a 3D surface, is driven by a timeline and by sound, and is sent as light onto a real object.

Part of PIXBLEND, Tools · version 0.10 (prototype), December 2026.

---

## Project page: the essentials

| | |
|---|---|
| **Name** | PIXBLEND Mapper |
| **Category** | Tools · real-time generative mapping |
| **Status** | Working prototype, v0.10 |
| **Runs in** | A recent desktop browser (Chrome recommended), or as a desktop app (Electron shell) |
| **Stack** | WebGL2 · three.js r170 · LiteGraph.js 0.7.18 · Web Audio API · plain HTML/CSS/JS, one file |
| **Output** | Full-screen output, a separate output window, or a Spout/Syphon stream through a small Python bridge |
| **Built for** | Coral Skeleton (Mucem, Marseille) and Sutra de Lumière (Musée des Arts asiatiques, Nice), as their shared generic engine |
| **Inspiration** | The in-house authoring tools of the AntiVJ collective (Objects / Inspector / Render / Preview / Flow / Timeline) |

**Short description (for cards and previews).**
PIXBLEND Mapper grows a Gray–Scott reaction–diffusion pattern on the UV unwrap of a surface and projects it, live, onto a 3D model of the real object. Every parameter can be fixed, keyframed on a timeline or driven by audio through a node graph. A virtual projector, set up like an Unreal camera, renders the clean light output for a projector or for MadMapper and Resolume.

**Long description.**
The Mapper started as the engine behind two architectural mapping projects and became a generic tool. Instead of playing back rendered video, it simulates two virtual chemicals that diffuse and react on the surface: depending on two rates, *feed* and *kill*, they form coral, mazes, cells or waves. The simulation runs on the GPU in the surface's own UV layout, so the pattern follows the geometry and stops cleanly at the edges of the areas you choose to light. A timeline animates the chemistry over a show, the soundtrack can make the pattern bloom on each beat, and a virtual projector turns the result into exactly the light a real projector must send.

---

## How it works

```
 Timeline keys ─┐
 Audio → NodeFlow ─┼─► parameters ─► reaction–diffusion (GPU, on the UV unwrap)
 Inspector values ─┘                         │
                                             ├─► Render: the 2D unwrap texture
                                             ├─► 3D Preview: the texture on the model
                                             └─► Output: unwrap texture or Live 3D (projector view)
                                                    → full screen · output window · Spout/Syphon
```

1. **Simulation.** Two chemicals, U and V, live in a floating-point texture laid out like the surface's UV unwrap (a cube unfolds into a cross). Each frame the GPU runs the Gray–Scott update several times (*Iterations*). Cells outside the selected projection areas are held empty, so patterns end exactly on face and window edges.
2. **Display.** A second shader turns the chemicals into light: ink colour where V is high, paper colour elsewhere, with adjustable edge sharpness and brightness.
3. **Mapping.** The same texture is applied to the 3D model with its UVs. For output it is either sent flat (the unwrap, to be cut into faces in MadMapper/Resolume) or rendered from a virtual projector (*Live 3D*), which already places it on the object.

---

## The interface

The left column always shows **Project** and **Inspector**. The right side is organised in **tabs**: *2D · 3D · Timeline*, *Code · Nodal*, and any custom tab you create with **+**. Each window can be minimized (–), expanded (□, key W), floated as a movable window (⧉) or closed (×). Closed windows come back from *View › Windows*. Drag the gaps between windows to resize them; *View › Reset UI* restores the factory layout.

| Window | What it is for |
|---|---|
| **Project** | The whole hierarchy: systems, objects, parameters with live values, NodeFlow nodes and the code files. Clicking an item shows it in the Inspector and the Code window. |
| **Inspector** | *Presets* (Gray–Scott presets, global Reseed / Clear / Pause), then the parameters of the selected object. Drag a value left or right to change it, click to type. The help panel at the bottom explains whatever is under the mouse. |
| **Render** | The 2D unwrap with the live pattern. Hatched areas are not projected. Paint chemical or select projection areas directly here. |
| **3D Preview** | The pattern on the 3D model. Tools: 1 Navigate (left-drag pans, right-drag orbits, wheel or pinch zooms), 2 Select projection areas (Tri / Quad / Face, All / None / Invert), 3 Paint. *Projector view* shows exactly what the projector outputs. |
| **NodeFlow** | The audio and modulation graph (LiteGraph.js). Left-click selects, left-drag on empty space draws a selection rectangle, right-drag pans, right-click or Tab opens the node menu, wheel or pinch zooms, double-click collapses a node. |
| **Code** | Read-only view of the code actually running: shaders and JavaScript for the selected object, file, parameter or node, with live values on top. *Expressions* shows the whole graph as formulas with live values. |
| **Timeline** | One track per parameter, with keyframes (Ease, Linear, Step) and the audio waveform. |

### Parameters

| Parameter | Group | Effect |
|---|---|---|
| Feed | Simulation | Replenishment rate of U. With Kill, selects the pattern family. |
| Kill | Simulation | Removal rate of V. |
| DiffusionU / DiffusionV | Simulation | Spread speeds; their ratio sets the pattern scale (classic 1.0 / 0.5). |
| Iterations | Simulation | Simulation steps per frame, so the growth speed. |
| Drift | Simulation | Slides the whole field sideways so the pattern flows across faces. |
| Inject | Seeder | Random drops of chemical in the projected area; patched to a beat, the pattern blooms with the music. |
| BrushSize | Seeder | Radius of drops and of the paint brush. |
| Sharpness | Rendering | Contrast of the edge between ink and paper. |
| Brightness | Rendering | Overall light level. |

Presets: Coral, Mitosis, Maze, Worms, Solitons, Holes, Chaos, Waves.

### Three sources per parameter

Each parameter takes its value from one source, chosen in the Inspector or with the T / ♪ chips of the timeline:

- **Fixed:** the Inspector value.
- **Timeline:** keyframes, played while the timeline runs. Editing the value while on the timeline sets a key at the playhead.
- **Audio:** the value arriving on the matching input of the *ReactionDiffusion* node in NodeFlow, live while playing.

Paused, everything is static.

### NodeFlow nodes

AudioTrack (FFT and level of the soundtrack) · AudioFFT (energy of a frequency band) · Beat (onset detector with decay) · Range · Smooth (attack/release) · Scale (with *fit to parameter*) · Clamp · Math · LFO · Value · Timeline (reads a parameter's curve) · ReactionDiffusion (the destination: one input per parameter).

Default patch: the bass band triggers *Inject* on each beat, and the track's level, smoothed and scaled, pumps *Brightness*.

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
| 1 · 2 · 3 | Navigate · Select projection areas · Paint chemical |
| F · W · C | Fit the view under the mouse · full window · recentre (re-aims the projector in Projector view) |
| O | Output full screen (Esc leaves) |
| G · P · R | Mesh grid · pause simulation · reseed |
| Tab (NodeFlow) | Node menu |

---

## Files and saving

The project (parameters, sources, keys, projection areas, NodeFlow graph, output and projector settings) is saved automatically in the browser. *File › Copy project JSON* and *Import project JSON* move it between machines; a `.json`, `.obj` or audio file can be dropped on the window. The window layout is saved separately.

```
pixblend-mapper/
├─ index.html          the whole application (web version)
├─ mapper_bridge.py    WebSocket → Spout (Windows) / Syphon (macOS) bridge
├─ desktop/            Electron shell for a standalone desktop app
│  ├─ main.js
│  └─ package.json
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

The desktop app is the same `index.html` in an Electron window, so web and desktop stay one codebase. On desktop, output windows and the local bridge work without browser restrictions.

---

## Architecture notes

- **One WebGL2 context** draws every 3D view: the canvas sits behind the interface, and each window is rendered into its own rectangle (scissor). Floating windows copy their pixels into their own canvas.
- **Simulation**: two float32 render targets in ping-pong (float16 fallback), a 9-tap Laplacian (Karl Sims weights), drops passed as uniforms, a mask texture for projection areas.
- **Display / output**: manual bilinear sampling of the chemical field, so output above the simulation size stays sharp; Live 3D renders the surface from the projector camera with multisampling, then a post pass handles depth of field and alpha.
- **Audio**: Web Audio API (AnalyserNode, 2048-point FFT), synced to the timeline clock. A 48-second demo track is synthesised in the browser at start-up.
- **Graph**: LiteGraph.js nodes run once per frame, in dependency order; the ReactionDiffusion node writes its inputs into the parameter resolver.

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
- Libraries: three.js (MIT), LiteGraph.js by Javi Agenjo (MIT), IBM Plex typefaces (SIL Open Font License)
