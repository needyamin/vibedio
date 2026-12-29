// HyperFrames-powered frame snapshot & render wrapper for SIX. ONE FOUNDATION.
// Supports:
//   node render.mjs --preview                -> 11 scene midpoint PNGs in ../preview/
//   node render.mjs --review                 -> HyperFrames review sheets (beats, seams, phone)
//   node render.mjs --render [--out=file]    -> Full MP4 render via HyperFrames CLI
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PREVIEW = process.argv.includes('--preview');
const REVIEW = process.argv.includes('--review');
const RENDER = process.argv.includes('--render');

const getArg = (name, def = '') => {
  const pref = `--${name}=`;
  const found = process.argv.find(a => a.startsWith(pref));
  return found ? found.slice(pref.length) : def;
};

const QUALITY = getArg('quality', 'delivery');
const FPS = getArg('fps', '30');
const OUT = getArg('out', '');

function runHF(args) {
  const isWin = process.platform === 'win32';
  const globalMjs = isWin
    ? path.join(process.env.APPDATA || '', 'npm', 'node_modules', 'hyperframes', 'bin', 'hyperframes.mjs')
    : '';
  const res = (isWin && globalMjs && fs.existsSync(globalMjs))
    ? spawnSync(process.execPath, [globalMjs, ...args], {
        cwd: ROOT,
        stdio: 'inherit',
        env: process.env,
      })
    : spawnSync(isWin ? 'hyperframes.cmd' : 'hyperframes', args, {
        cwd: ROOT,
        stdio: 'inherit',
        shell: isWin,
        env: process.env,
      });
  if (res.status !== 0) {
    throw new Error(`hyperframes ${args.join(' ')} failed with exit code ${res.status}`);
  }
}

function loadTimings() {
  const timingsPath = path.join(ROOT, 'timings.js');
  if (fs.existsSync(timingsPath)) {
    const code = fs.readFileSync(timingsPath, 'utf8');
    const ctx = { window: {} };
    vm.runInNewContext(code, ctx);
    if (ctx.window.TIMINGS && Array.isArray(ctx.window.TIMINGS.slides)) {
      return ctx.window.TIMINGS;
    }
  }
  return {
    duration: 250,
    fps: 30,
    slides: [
      { id: 'cold', start: 0, end: 16 },
      { id: 'thesis', start: 16, end: 36 },
      { id: 'six', start: 36, end: 52 },
      { id: 'spid3r', start: 52, end: 76 },
      { id: 'yamos', start: 76, end: 102 },
      { id: 'ysbase', start: 102, end: 130 },
      { id: 'ide', start: 130, end: 154 },
      { id: 'yconnect', start: 154, end: 176 },
      { id: 'web', start: 176, end: 198 },
      { id: 'one', start: 198, end: 228 },
      { id: 'closing', start: 228, end: 250 },
    ],
  };
}

function fmtAt(sec) {
  return String(Number(sec.toFixed(2)));
}

if (PREVIEW) {
  const T = loadTimings();
  const outDir = path.join(ROOT, '..', 'preview');
  const tmpDir = path.join(ROOT, '.hyperframes', 'preview_tmp');
  fs.rmSync(tmpDir, { recursive: true, force: true });
  fs.mkdirSync(outDir, { recursive: true });
  fs.mkdirSync(tmpDir, { recursive: true });

  const targets = T.slides.map((s, i) => {
    const t = Math.min(s.end - 0.6, s.start + Math.min(14.0, (s.end - s.start) * 0.62));
    return { i, id: s.id, t: Number(t.toFixed(2)) };
  });

  const atList = targets.map(x => fmtAt(x.t)).join(',');
  console.log(`Snapshotting ${targets.length} scene previews via HyperFrames: ${atList}`);
  runHF(['snapshot', ROOT, '--at', atList, '--keep', '--output', tmpDir]);

  for (const tgt of targets) {
    const srcName = `at-${fmtAt(tgt.t)}s.png`;
    const srcFile = path.join(tmpDir, srcName);
    const dstName = `scene_${String(tgt.i).padStart(2, '0')}_${tgt.id}.png`;
    const dstFile = path.join(outDir, dstName);
    if (!fs.existsSync(srcFile)) {
      throw new Error(`Expected snapshot file missing: ${srcFile}`);
    }
    fs.copyFileSync(srcFile, dstFile);
    const bytes = fs.statSync(dstFile).size;
    console.log(`preview ${dstName} @${tgt.t.toFixed(2)}s ${bytes} bytes`);
  }
  fs.rmSync(tmpDir, { recursive: true, force: true });
} else if (REVIEW) {
  runHF(['snapshot', ROOT, '--review']);
} else if (RENDER || process.argv.length <= 2) {
  const defaultOut = path.join(ROOT, '..', 'YamOS_Ecosystem_Keynote_2027_Film.mp4');
  const target = OUT ? path.resolve(OUT) : defaultOut;
  runHF(['render', ROOT, '--fps', FPS, '--quality', QUALITY, '-o', target]);
  console.log('RENDER DONE:', target);
} else {
  console.log('Usage: node render.mjs [--preview | --review | --render --out=<file> --quality=delivery --fps=30]');
}
