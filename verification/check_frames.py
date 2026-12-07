"""Render four frames from scene.js and compare them with the original film."""

import base64
import io
import sys
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FRAME_NUMBERS = (72, 498, 513, 663)
WIDTH, HEIGHT = 3840, 1620
FPS = 30
MAX_MEAN_ERROR = 8.0  # Mean absolute difference in 8-bit RGB levels.

# Use exactly the module entry points and capture callback of the original render.
DOCUMENT = """<!doctype html>
<script type="importmap">{"imports":{
  "three":"/node_modules/three/build/three.module.js",
  "three/addons/":"/node_modules/three/examples/jsm/"
}}</script>
<canvas id="scene"></canvas>
<script type="module">
import { film } from "/scene.js";
const canvas = document.getElementById("scene");
const scene = await film(canvas, ["/noise.png", "/inlet.png", "/bolts.png"], true);
window.capture = ({width, height, time}) => {
  scene.resize(width, height);
  scene.expose(time, 5);
  const preview = document.createElement("canvas");
  preview.width = 768;
  preview.height = 324;
  const context = preview.getContext("2d");
  context.imageSmoothingQuality = "high";
  context.drawImage(canvas, 0, 0, preview.width, preview.height);
  return preview.toDataURL("image/png").split(",")[1];
};
</script>"""


def local_asset(route):
    url = urlsplit(route.request.url)
    if url.netloc != "narrows.test":
        return route.abort()
    if url.path == "/":
        return route.fulfill(content_type="text/html", body=DOCUMENT)

    file = (ROOT / url.path.lstrip("/")).resolve()
    types = {".js": "application/javascript", ".png": "image/png"}
    if not file.is_relative_to(ROOT) or file.suffix not in types or not file.is_file():
        return route.fulfill(status=404, body="")
    return route.fulfill(path=file, content_type=types[file.suffix])


def main():
    failures = []
    with sync_playwright() as driver:
        flags = ["--enable-gpu", "--enable-webgl"]
        if sys.platform == "win32":
            flags.append("--use-angle=d3d11")
        browser = driver.chromium.launch(channel="chrome", headless=True, args=flags)
        page = browser.new_page()
        page.on("pageerror", lambda error: print(error, file=sys.stderr))
        page.route("**/*", local_asset)
        page.goto("http://narrows.test/")
        page.wait_for_function("typeof window.capture === 'function'", timeout=90000)
        for frame in FRAME_NUMBERS:
            data = page.evaluate("options => window.capture(options)", {
                "width": WIDTH, "height": HEIGHT, "time": frame / FPS,
            })
            rendered = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
            ref_path = ROOT / "verification" / "frames" / f"frame-{frame}.png"
            with Image.open(ref_path) as reference:
                diff = ImageChops.difference(reference.convert("RGB"), rendered)
            error = sum(ImageStat.Stat(diff).mean) / 3
            print(f"Frame {frame:3d} at {frame / FPS:5.2f} s  |  mean RGB error {error:.2f} / 255", flush=True)
            if error > MAX_MEAN_ERROR:
                failures.append(frame)
        browser.close()
    if failures:
        raise SystemExit(f"Frames outside the {MAX_MEAN_ERROR:g}-level tolerance: {failures}")


if __name__ == "__main__":
    main()
