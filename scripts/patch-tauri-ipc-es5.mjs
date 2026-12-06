/**
 * Tauri CLI 2.10 injects an inline IPC bootstrap script that uses object spread
 * (`{ ...options, customProtocolIpcBlocked }`). Android 7.1's WebView (Chrome 52)
 * throws a SyntaxError parsing that script, so __TAURI_INTERNALS__.postMessage is
 * never defined and the whole app dies with "postMessage is not a function".
 *
 * Vite's build.target cannot reach this CLI-injected inline script, so patch the
 * CLI's source template before `tauri android build` injects it.
 */
import { readdirSync, readFileSync, writeFileSync, statSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const searchRoots = [
  join(root, "node_modules", "@tauri-apps"),
  join(root, "node_modules", ".pnpm"),
];
const NEEDLE = "customProtocolIpcFailed";
const SPREAD = "{ ...options, customProtocolIpcBlocked: customProtocolIpcFailed }";
const REPLACEMENT =
  "Object.assign({}, options, { customProtocolIpcBlocked: customProtocolIpcFailed })";

let patched = 0;
function walk(dir, depth = 0) {
  if (depth > 8) return;
  let entries;
  try { entries = readdirSync(dir); } catch { return; }
  for (const name of entries) {
    const p = join(dir, name);
    let st;
    try { st = statSync(p); } catch { continue; }
    if (st.isDirectory()) { walk(p, depth + 1); continue; }
    if (!/\.(js|mjs|cjs|ts)$/.test(name)) continue;
    let text;
    try { text = readFileSync(p, "utf8"); } catch { continue; }
    if (!text.includes(NEEDLE) || !text.includes(SPREAD)) continue;
    writeFileSync(p, text.split(SPREAD).join(REPLACEMENT));
    console.log(`[ipc-es5] patched ${p}`);
    patched++;
  }
}
for (const r of searchRoots) walk(r);
console.log(`[ipc-es5] ${patched} file(s) patched`);
if (patched === 0) {
  console.warn("[ipc-es5] WARNING: no CLI template patched - WebView 52 may still fail");
}
