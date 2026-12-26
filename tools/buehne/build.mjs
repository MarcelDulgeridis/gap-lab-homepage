/* Baut die Bühne: assets/src/buehne.js + three -> assets/buehne.build.js (eine Datei, minimiert, ohne Quelltextkarte).
   Aufruf: cd tools/buehne && npm install && node build.mjs. Die fertige Datei wird eingecheckt; tools/build.py hängt den Hash an. */
import { build } from "esbuild";
import { gzipSync } from "node:zlib";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const hier = dirname(fileURLToPath(import.meta.url)), wurzel = join(hier, "..", "..");
const ziel = join(wurzel, "assets", "buehne.build.js");
await build({
  entryPoints: [join(wurzel, "assets", "src", "buehne.js")], outfile: ziel, bundle: true, minify: true, format: "iife",
  target: ["es2020"], legalComments: "none", nodePaths: [join(hier, "node_modules")], logLevel: "warning",
  banner: { js: "/* THE GAP Lab: Bühne der Startseite. Erzeugt aus assets/src (node tools/buehne/build.mjs). Enthält three.js (MIT). */" },
});
const roh = readFileSync(ziel);
console.log(`buehne.build.js  ${(roh.length / 1024).toFixed(0)} KB, gepackt ${(gzipSync(roh, { level: 9 }).length / 1024).toFixed(0)} KB`);
