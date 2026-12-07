"""PIXBLEND Mapper bridge: WebSocket frames -> Syphon (macOS) or Spout (Windows).

The Mapper page (Inspector > Output > Stream to bridge) sends its output texture
to ws://127.0.0.1:<port>. This script receives it and republishes it as a
Syphon or Spout source that MadMapper, Resolume, TouchDesigner or OBS can pick up.

Install
  all systems:  pip install websockets numpy pillow
  macOS:        pip install syphon-python
  Windows:      pip install SpoutGL PyOpenGL glfw

Run
  python mapper_bridge.py --port 9100 --name "PIXBLEND Mapper"
  from another machine: add --host 0.0.0.0 and set Host in the Mapper to this computer's IP
  add --flip if the image arrives upside down in your mapping software.
"""
import argparse
import asyncio
import io
import json
import sys
import time

import numpy as np
from PIL import Image
import websockets


class SyphonOut:
    """macOS: Metal Syphon server (syphon-python)."""

    def __init__(self, name):
        import syphon
        from syphon.utils.numpy import copy_image_to_mtl_texture
        from syphon.utils.raw import create_mtl_texture
        self._copy, self._create = copy_image_to_mtl_texture, create_mtl_texture
        self.server = syphon.SyphonMetalServer(name)
        self.tex, self.size = None, None

    def send(self, rgba):
        h, w, _ = rgba.shape
        if self.size != (w, h):
            self.tex, self.size = self._create(self.server.device, w, h), (w, h)
        self._copy(rgba, self.tex)
        self.server.publish_frame_texture(self.tex)


class SpoutOut:
    """Windows: Spout sender (SpoutGL), with a hidden OpenGL context from glfw."""

    def __init__(self, name):
        import glfw
        import SpoutGL
        from OpenGL import GL
        if not glfw.init():
            raise RuntimeError("glfw could not start an OpenGL context")
        glfw.window_hint(glfw.VISIBLE, False)
        self.window = glfw.create_window(16, 16, name, None, None)
        glfw.make_context_current(self.window)
        self.GL, self.name = GL, name
        self.sender = SpoutGL.SpoutSender()
        self.sender.setSenderName(name)

    def send(self, rgba):
        h, w, _ = rgba.shape
        self.sender.sendImage(rgba.tobytes(), w, h, self.GL.GL_RGBA, False, 0)
        self.sender.setFrameSync(self.name)


def make_output(name):
    if sys.platform == "darwin":
        return SyphonOut(name)
    if sys.platform.startswith("win"):
        return SpoutOut(name)
    raise SystemExit("Syphon is macOS only and Spout is Windows only.")


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1", help="127.0.0.1 = this computer only; 0.0.0.0 = accept the Mapper from another machine")
    ap.add_argument("--port", type=int, default=9100)
    ap.add_argument("--name", default="PIXBLEND Mapper")
    ap.add_argument("--flip", action="store_true", help="flip the image vertically")
    args = ap.parse_args()
    out = make_output(args.name)
    print(f"Publishing '{args.name}' ({'Syphon' if sys.platform == 'darwin' else 'Spout'}); "
          f"waiting for the Mapper on ws://{args.host}:{args.port}")

    async def handler(ws):
        fmt = {"w": 0, "h": 0, "fmt": "jpeg"}
        frames, t0 = 0, time.time()
        print("Mapper connected")
        async for msg in ws:
            if isinstance(msg, str):
                fmt.update(json.loads(msg))
                print(f"format {fmt['w']}x{fmt['h']} {fmt['fmt']}")
                continue
            if fmt["fmt"] == "rgba":
                img = np.frombuffer(msg, np.uint8).reshape(fmt["h"], fmt["w"], 4)
            else:
                img = np.asarray(Image.open(io.BytesIO(msg)).convert("RGBA"))
            if args.flip:
                img = img[::-1]
            out.send(np.ascontiguousarray(img))
            frames += 1
            if time.time() - t0 >= 5:
                print(f"{frames / (time.time() - t0):.1f} fps")
                frames, t0 = 0, time.time()
        print("Mapper disconnected")

    async with websockets.serve(handler, args.host, args.port, max_size=None):
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
