// news-image-20261204 entrypoint (Node 22, standard library only).
//
// The picture itself is entry.png beside this file, drawn in code by
// render.py (Pillow) from the world news reported on 4 December 2026.
// This program copies it to the grader's output directory and checks the
// gate limits first, so a bad picture fails loudly here instead of in
// the sealed scorer: at most 1 MiB, at most 1024x1024 pixels, PNG or JPEG.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = fileURLToPath(new URL("./entry.png", import.meta.url));

const bytes = readFileSync(src);
const size = statSync(src).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes, over the 1 MiB gate limit`);
  process.exit(1);
}
const isPng = bytes.length >= 24 && bytes.subarray(0, 8).equals(
  Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
const isJpeg = bytes.length >= 3 && bytes[0] === 0xff && bytes[1] === 0xd8
  && bytes[2] === 0xff;
if (!isPng && !isJpeg) {
  console.error("entry.png is neither a PNG nor a JPEG");
  process.exit(1);
}
let width = 0, height = 0;
if (isPng) {
  width = bytes.readUInt32BE(16);
  height = bytes.readUInt32BE(20);
}
if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, "entry.png"));
console.log(`wrote ${join(outDir, "entry.png")} (${size} bytes` +
  (isPng ? `, ${width}x${height} PNG` : ", JPEG") + ")");
