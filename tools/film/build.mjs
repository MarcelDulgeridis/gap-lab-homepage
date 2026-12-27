/* Baut die Bühne des Imagefilms: tools/film/buehne-film.js + three -> tools/film/www/buehne.film.js (nicht eingecheckt).
   Braucht die Pakete der Bühne: cd tools/buehne && npm install. Aufruf: node tools/film/build.mjs */
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const hier = dirname(fileURLToPath(import.meta.url));
const module = process.env.FILM_MODULE || join(hier, "..", "buehne", "node_modules");
const { build } = createRequire(join(module, "x.js"))("esbuild");
await build({ entryPoints: [join(hier, "buehne-film.js")], outfile: join(hier, "www", "buehne.film.js"), bundle: true, minify: false, format: "iife",
  target: ["es2020"], nodePaths: [module], logLevel: "warning" });
console.log("gebaut: tools/film/www/buehne.film.js");
