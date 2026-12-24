// Renders looping male demos from TalktoFit 3D Exercises into MP4 files.
//   git clone --depth 1 https://github.com/cihataykas/talktofit-3d-exercises /tmp/talktofit
//   npm install --no-save three@0.188.0 esbuild playwright   (ffmpeg must be on the PATH)
//   node tools/render_3d.js /tmp/talktofit dist/media dead_bug=dead-bug push_up=push-up
// Credits for what it renders are in docs/MEDIA_SOURCES.md.
const fs = require("node:fs"), os = require("node:os"), path = require("node:path");
const { execFileSync } = require("node:child_process");
const { chromium } = require("playwright");
const esbuild = require("esbuild");

const [library, outDir, ...pairs] = process.argv.slice(2);
if (!pairs.length) throw new Error("usage: node tools/render_3d.js <library clone> <out dir> <drop50_id>=<library-id> ...");
const data = path.resolve(library, "data");
const catalog = JSON.parse(fs.readFileSync(path.join(data, "catalog.json")));

const page = `
import { ExercisePlayer } from ${JSON.stringify(path.resolve(library, "web/src/player/index.ts"))};
const canvas = document.querySelector("canvas");
const player = new ExercisePlayer(canvas, { data: "/data", background: 0xe9e9e6 });
window.open3d = async (id, muscles) => { await player.load(id, "male", muscles); player.pause(); return player.frames; };
window.frame = (i) => {
  player.seek(i);
  player.look(player.view(player.loaded.skin.clip.header.camera));  // fixed view, no auto-rotate
  player.renderer.render(player.scene, player.camera);
  return canvas.toDataURL("image/jpeg", 0.95);
};`;

(async () => {
  const bundle = esbuild.buildSync({ stdin: { contents: page, resolveDir: process.cwd(), loader: "js" }, bundle: true, format: "esm", write: false, nodePaths: [path.resolve("node_modules")] }).outputFiles[0].text;
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const tab = await browser.newPage({ viewport: { width: 480, height: 360 }, deviceScaleFactor: 2 });
  tab.on("pageerror", (e) => console.error(e.message));
  await tab.route("http://render.local/**", (route) => {
    const url = new URL(route.request().url()).pathname;
    if (url === "/") return route.fulfill({ contentType: "text/html", body: '<body style="margin:0"><canvas style="width:480px;height:360px;display:block"></canvas><script type="module" src="/page.js"></script>' });
    if (url === "/page.js") return route.fulfill({ contentType: "text/javascript", body: bundle });
    const file = path.join(data, url.replace(/^\/data\//, ""));
    if (!file.startsWith(data + path.sep) || !fs.existsSync(file)) return route.fulfill({ status: 404 });
    const type = { ".json": "application/json", ".jpg": "image/jpeg" }[path.extname(file)] || "application/octet-stream";
    return route.fulfill({ contentType: type, body: fs.readFileSync(file) });
  });
  await tab.goto("http://render.local/");
  await tab.waitForFunction(() => window.open3d);
  for (const pair of pairs) {
    const [id, source] = pair.split("=");
    const entry = catalog.find((x) => x.id === source);
    if (!entry) throw new Error(`no exercise "${source}" in the library`);
    const frames = await tab.evaluate(([s, m]) => window.open3d(s, m), [source, entry.muscles.map((m) => m.share)]);
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), "render-"));
    for (let i = 0; i < frames; i++) {
      const url = await tab.evaluate((f) => window.frame(f), i);
      fs.writeFileSync(path.join(temp, `${String(i).padStart(4, "0")}.jpg`), Buffer.from(url.split(",")[1], "base64"));
    }
    const out = path.join(outDir, `${id}.mp4`);
    execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", String(entry.fps), "-i", path.join(temp, "%04d.jpg"),
      "-vf", "scale=720:540", "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", out]);
    fs.rmSync(temp, { recursive: true });
    console.log(out, frames, "frames", Math.round(fs.statSync(out).size / 1024), "KB");
  }
  await browser.close();
})();
