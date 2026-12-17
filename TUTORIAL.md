# Tutorial · Write your own sketch: a vector field

PIXBLEND Mapper runs **sketches**, in the spirit of Processing, p5.js or glslEditor. A sketch is a single file with three parts:

```glsl
uniform float speed;   // 0.5 [0, 2] how fast       ← variables: they appear in the Inspector
vec4 setup(vec2 uv) { … }                           ← the start (Reseed)
vec4 draw(vec2 uv)  { … }                           ← every step
```

In this tutorial you build a **vector field**: sparks of light appear on the surface, flow along invisible currents that turn slowly, and leave trails. Then you turn the trails into silky streaks and drive everything with the timeline and the music.

| Step 6: light with trails | Step 7: streaks along the field |
|---|---|
| ![Trails](docs/tutorial-trails.png) | ![Streaks](docs/tutorial-streaks.png) |

About 20 minutes. Every block below has been run as it is.

---

## 0 · Set up

1. Open the Mapper. It starts on a **blank canvas**: the cube has no texture.
2. In the Render window, choose **Empty sketch**. The code is in the **Code · Node** tab. To see the code and the surface side by side, like a shader editor with its preview, create a custom tab with **+** and tick *Code*, *Render* and *Timeline*.
3. The surface stays black. Try the Paint tool (key 3) on the Render window: the light you paint fades slowly.
4. Keys and buttons in the Code window:
   - **Ctrl + Enter** (⌘ + Enter on a Mac) or **Apply** runs your edits.
   - **Revert** drops the edits you have not applied.
   - **Template** puts back the original code.
   - **Go to…** jumps to a function or a variable.
   - **+ var** and **+ ƒ** write a variable or a function for you.

### How a sketch runs

The surface is unwrapped into a flat texture, the **unwrap**. Every pixel of the unwrap is a **cell**, and each cell stores a `vec4`: four numbers (`r g b a`) that you use as you like. Here `r` holds the amount of light (0 to 1).

The GPU does not run your code once. It runs it **for every cell at the same time**, at every step. Your code therefore answers one question: *"given where I am (`uv`), what is my new value?"*

| You write | Called when |
|---|---|
| `uniform float name; // default [min, max] text` | A **variable**: a slider in the Inspector, a track on the Timeline and an input of the Model node in Node |
| `vec4 setup(vec2 uv)` | **Reseed** (key R): the state of every cell at the start |
| `vec4 draw(vec2 uv)` | At every step: returns the new state of the cell |
| `float show(vec2 uv)` | Optional: how much light to project, 0 to 1. Without it the engine uses `state(uv).r`. |
| any other function | A helper you call from the three above |

You never write `main()`. It is the entry point the GPU calls for every cell; it belongs to the engine and is the same for all sketches. It calls `setup()` on Reseed and `draw()` while running, freezes the cells outside the projection areas, and after `show()` it applies Ink/Paper colours, Invert and brightness. To see your sketch inside the engine, open *Project › Engine › Shaders › assembled-sim.frag*.

The built-in helpers:

| Name | What it gives |
|---|---|
| `state(uv)` | The cell at `uv` before this step |
| `stateSmooth(uv)` | The same, interpolated between cells |
| `brush(uv)` | The paint brush and *inject* at this cell, this step: 0 to 1 when painting, 0 to −1 with Shift |
| `random(p)` | A random number 0 to 1 from a `vec2` |
| `noise(p)` | Smooth noise 0 to 1 |
| `inArea(uv)` | 1 inside the projection areas, 0 outside |
| `u_time`, `u_dt`, `u_frame` | Time in seconds, length of this step, steps since Reseed |
| `u_resolution`, `u_texel` | Size of the unwrap in cells, size of one cell in uv |
| `u_seed` | A new random number at each Reseed |

---

## 1 · Variables

Replace the whole sketch with:

```glsl
// My vector field: sparks of light flowing along a turning field

uniform float speed;    // 0.5  [0, 2]     how fast the light travels
uniform float scale;    // 2    [0.5, 10]  size of the swirls
uniform float trail;    // 0.97 [0.8, 1]   how long the trails stay
uniform float sparks;   // 0.5  [0, 1]     new sparks at each step
uniform float contrast; // 0.5  [0, 1]     low keeps faint tails, high only bright heads

vec4 setup(vec2 uv) {                     // Reseed: one cell in a hundred lights up
  return vec4(step(.99, random(uv * u_resolution + u_seed)));
}

vec4 draw(vec2 uv) {
  return state(uv) * trail;
}
```

Apply, then Reseed.

- The five variables appear in the Inspector (*Variables*), as Timeline tracks, and as inputs of the *Model* node in the Node window. The comment gives the default value, the range, then a description, which shows up in the help panel when you hover the variable.
- `setup`: `random()` gives each cell a number between 0 and 1, and `step(.99, x)` keeps about one cell in a hundred. You get a sky of sparks.
- `draw`: each step, each cell keeps its value multiplied by `trail` (0.97), so the sparks fade.
- `draw` does not call `brush()` yet, so the engine applies the brush for you: paint with tool 3 and you add light.

> **+ var** writes a variable line for you: name, default, range, description.

---

## 2 · The field: a direction at every point

A vector field gives a direction at every point of the surface. To make one that swirls without ever piling up, the classic trick is the **curl** of a noise:

1. Draw a smooth landscape of hills that drifts with time.
2. At each point, measure the slope.
3. Turn the slope by 90°. The flow then goes *around* the hills instead of into the valleys, so it makes whirlpools and never clumps.

Add these two functions **above `setup()`**. You can use **+ ƒ** to create them, then fill in their bodies.

```glsl
float hills(vec2 p) {                     // a smooth landscape that drifts with time
  float t = u_time * .1;
  return noise(p + vec2(t, -t)) + .5 * noise(2. * p - vec2(t, 2. * t) + 7.);
}

vec2 flow(vec2 uv) {                      // the vector field: a direction at every point
  vec2 q = uv * scale * vec2(u_resolution.x / u_resolution.y, 1.);
  float h = .01;
  float dx = hills(q + vec2(h, 0.)) - hills(q - vec2(h, 0.));
  float dy = hills(q + vec2(0., h)) - hills(q - vec2(0., h));
  vec2 v = vec2(dy, -dx);                 // the slope turned by 90°: around the hills
  return length(v) > 0. ? normalize(v) : vec2(0.);
}
```

- `scale` sets how many swirls fit across the unwrap.
- Multiplying by `u_resolution.x / u_resolution.y` keeps the swirls round on a 4:3 unwrap.
- `dx` and `dy` are the slope, measured between two points `h` apart.
- `normalize` keeps only the direction.

They now appear in *Project* under `sketch.frag` and in **Go to…**. Nothing moves yet: the field exists, but nothing follows it.

---

## 3 · Move the light along the field

Replace `draw`:

```glsl
vec4 draw(vec2 uv) {
  float light = stateSmooth(uv - flow(uv) * speed * 2. * u_texel).r * trail;   // arrives from upstream
  return vec4(light);
}
```

This is the key idea of any shader simulation. A cell cannot *push* its light to a neighbour, because every cell is computed separately. Instead, each cell **looks upstream** and takes the light that is about to arrive:

- `u_texel` is one cell. `flow(uv) * speed * 2. * u_texel` means "*speed × 2* cells back along the current".
- `stateSmooth` reads between cells, because the point upstream rarely falls exactly on one.

Apply and Reseed: the sparks drift along the currents.

---

## 4 · Trails

So that each cell keeps a trace, it also keeps what it already had, slightly dimmer. Add this line before `return`:

```glsl
  light = max(light, state(uv).r * trail);                                     // and leaves a trail
```

`trail` now sets the length of the trails: 0.9 gives short ones and 0.99 long ones.

---

## 5 · New sparks, and the brush

Without new light, everything ends up fading. Add sparks at every step, and handle the brush yourself:

```glsl
  float spark = step(1. - sparks * .001, random(uv * u_resolution + fract(u_time) * 100.));
  light = max(light, spark);
  float b = brush(uv);                    // paint adds light, Shift-paint removes it
  light = b > 0. ? max(light, b) : light * (1. + b);
```

- `sparks` sets the density: 1 lights about one cell in a thousand at each step.
- As soon as `draw()` calls `brush()`, the engine stops applying the brush for you while the sketch runs. You decide what painting does.

---

## 6 · How much light: show()

Add at the end of the sketch:

```glsl
float show(vec2 uv) {
  return smoothstep(contrast * .3, 1. - contrast * .5, state(uv).r);
}
```

`smoothstep(a, b, v)` sends everything below `a` to 0 and everything above `b` to 1, with a soft ramp in between. **contrast** decides how much of the faint tails you keep.

**Checkpoint.** The complete sketch (the left image at the top):

```glsl
// My vector field: sparks of light flowing along a turning field

uniform float speed;    // 0.5  [0, 2]     how fast the light travels
uniform float scale;    // 2    [0.5, 10]  size of the swirls
uniform float trail;    // 0.97 [0.8, 1]   how long the trails stay
uniform float sparks;   // 0.5  [0, 1]     new sparks at each step
uniform float contrast; // 0.5  [0, 1]     low keeps faint tails, high only bright heads

float hills(vec2 p) {                     // a smooth landscape that drifts with time
  float t = u_time * .1;
  return noise(p + vec2(t, -t)) + .5 * noise(2. * p - vec2(t, 2. * t) + 7.);
}

vec2 flow(vec2 uv) {                      // the vector field: a direction at every point
  vec2 q = uv * scale * vec2(u_resolution.x / u_resolution.y, 1.);
  float h = .01;
  float dx = hills(q + vec2(h, 0.)) - hills(q - vec2(h, 0.));
  float dy = hills(q + vec2(0., h)) - hills(q - vec2(0., h));
  vec2 v = vec2(dy, -dx);                 // the slope turned by 90°: around the hills
  return length(v) > 0. ? normalize(v) : vec2(0.);
}

vec4 setup(vec2 uv) {                     // Reseed: one cell in a hundred lights up
  return vec4(step(.99, random(uv * u_resolution + u_seed)));
}

vec4 draw(vec2 uv) {
  float light = stateSmooth(uv - flow(uv) * speed * 2. * u_texel).r * trail;   // arrives from upstream
  light = max(light, state(uv).r * trail);                                     // and leaves a trail
  float spark = step(1. - sparks * .001, random(uv * u_resolution + fract(u_time) * 100.));
  light = max(light, spark);
  float b = brush(uv);                    // paint adds light, Shift-paint removes it
  light = b > 0. ? max(light, b) : light * (1. + b);
  return vec4(light);
}

float show(vec2 uv) {
  return smoothstep(contrast * .3, 1. - contrast * .5, state(uv).r);
}
```

---

## 7 · Going further: silky streaks

`show()` can also average the light **along the field line** through each pixel, a technique called *line integral convolution*. The trails melt into continuous strands (the right image at the top). Since the sketch is a single file, `show()` simply calls the same `flow()` as `draw()`.

Replace `show()`:

```glsl
float show(vec2 uv) {                     // average the light along the field line: streaks
  float sum = state(uv).r, weight = 1.;
  for (int side = -1; side <= 1; side += 2) {          // walk backward, then forward
    vec2 p = uv;
    for (int i = 1; i <= 10; i++) {
      p += float(side) * flow(p) * 1.5 / u_resolution;   // 1.5 cells along the line
      float k = 1. - float(i) / 11.;                     // nearer samples count more
      sum += state(p).r * k; weight += k;
    }
  }
  return smoothstep(.1 + contrast * .3, 1., sum / weight * 1.5);
}
```

More steps in the loop give longer, softer streaks, but cost GPU time: `show()` also runs at the Output resolution.

---

## 8 · Make it perform

| Variable | Good range | Try |
|---|---|---|
| speed | 0.3 to 1 | Faster currents |
| scale | 1 to 8 | 1 for large swirls, 8 for fine hair |
| trail | 0.9 to 0.995 | Long trails at 0.99 |
| sparks | 0 to 1 | 0 so only the brush and *inject* bring light |
| contrast | 0 to 1 | High for sharp heads |

- **Timeline.** Click **T** on *scale* and set keys, for example 2 → 6 → 2 over 48 s, and the field slowly tightens and relaxes.
- **Speed.** Add `uniform float steps; // 1 [1, 6] steps per frame`. The variable named **steps** tells the engine how many times to run `draw()` per frame. It can be fractional: 0.2 means one step every 5 frames.
- **Music.** In Node the beat is plugged into *inject*. Set the source of *inject* to ♪ in the Inspector and press Play: on each kick, `brush()` receives drops of light that flow away. *brightness* already follows the level of the track.
- **More inputs.** Plug an LFO or an AudioFFT band into *sparks* on the Model node and set its source to ♪.
- **Presets.** Add lines like `// @preset Calm speed=0.3 scale=1.5 trail=0.99` to the comments at the top. They appear in the Inspector's *Preset* menu.
- **Grid size.** `// @cell 3` makes cells 3 pixels wide: a coarser and faster grid. `// @crisp` keeps them square instead of smooth.

Everything is saved with the project, including your code and the values of each sketch. *File › Copy project JSON* shares it.

---

## 9 · Bonus: build part of it with nodes

In the **Node** window, right-click the **Model** node (your sketch) and choose **Explore GLSL ›**. You are now inside the sketch: a *Variables* node (your five variables, plus *inject* and *brightness*), *ƒ setup()*, *ƒ draw()*, *ƒ show()* and *main()*. Open **+ Shader** and choose **Example: rings on the beat**. A small graph appears: UV → Polar → Math → Function → Smoothstep → Out, with *inject* (the beat, plugged into the Model node outside) pumping the rings. **← Node** takes you back to the main graph.

- Look at your sketch: a blue block *Node graph · generated* now holds `float rings(vec2 uv)`, one line per node, and `#define NODE_SHOW rings`. The rings are added to your streaks by `show()`.
- Click a node: its line lights up in the code. Under each node you can read the expression it writes.
- Change the Smoothstep edges or the Math multiplier: the code rewrites itself and the surface follows.
- On the Out node, set *target* to **function only**: the block keeps `rings()`, and you call it yourself, for example `light = max(light, rings(uv) * .2);` in `draw()`.
- Plug a **Variable** node set to `scale`: the slider of your sketch now also drives the graph.

The block is rewritten from the graph, so edit it in the Node window rather than in the code.

---

## Troubleshooting

| Symptom | Cause |
|---|---|
| A red **✕** line at the top of the Code window, a line marked in red | A compile error, with the line number in your sketch. The previous sketch keeps running until one compiles. Usual suspects: a missing `;`, `1` instead of `1.` (GLSL wants decimals: `2.`, `.5`), or a function used above the place where it is written. |
| A variable does not appear in the Inspector | Its comment must start with the default value then `[min, max]`: `uniform float x; // 0.5 [0, 1]`. Without it, it is an ordinary uniform, stuck at 0. |
| Everything is black | Press **Reseed**. Check the projection areas (outside them, cells are frozen) and that a timeline curve is not holding a variable at 0 (a coral value means the variable is driven). |
| Everything turns white | `trail` is too close to 1, or there are too many `sparks`. |
| It runs slowly | Fewer steps in the loops of `show()`, a lower Output resolution, or `// @cell 2`. |

## Other ideas with the same structure

- **Rain:** sparks only along the top edge (`uv.y > .98`), with a `flow()` pointing down.
- **Stripes carried by the field:** in `setup()`, `return vec4(step(.5, fract(uv.x * 20.)));` and set `sparks` to 0.
- **Ripples:** a height in `r` and its speed in `g`, updated from the 4 neighbours.
- **Your own automaton:** start from the *Cellular automata* template; its rules are two arrays of numbers.
