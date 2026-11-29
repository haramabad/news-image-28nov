// news-image-28nov — main.ts
//
// The entry is the front page in entry.png, drawn by render.py. This
// program (Node 22, standard library only) copies it to the output
// directory the grader reads: /output, or $MAKEFUN_OUTPUT_DIR when
// set for a local run:
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// It also measures the picture against the gate's limits first and
// reports on stderr when the picture is past any of them, so a local
// run shows the problem before the entry is submitted. The gate
// itself runs on the server and checks the whole file; this is only
// a local heads-up, and copying happens either way.

import {
  closeSync,
  copyFileSync,
  fstatSync,
  mkdirSync,
  openSync,
  readSync,
} from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const entry = new URL("./entry.png", import.meta.url);

// Read the picture's size from its own first bytes: a PNG carries
// its width and height in the IHDR chunk, a JPEG in its first frame
// header. Anything else is not a picture the gate accepts.
function pictureSize(head: Buffer): { width: number; height: number } | null {
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (
    head.length >= 24 &&
    pngMagic.every((byte, i) => head[i] === byte) &&
    head.toString("ascii", 12, 16) === "IHDR"
  ) {
    return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
  }
  if (head.length < 3 || head[0] !== 0xff || head[1] !== 0xd8 || head[2] !== 0xff) {
    return null;
  }
  // Walk the JPEG segments to the first frame header.
  let at = 2;
  while (at + 9 <= head.length && head[at] === 0xff) {
    const marker = head[at + 1];
    if (marker === 0xff) {
      at += 1;
    } else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      at += 2;
    } else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: head.readUInt16BE(at + 7), height: head.readUInt16BE(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) {
      return null;
    } else {
      at += 2 + head.readUInt16BE(at + 2);
    }
  }
  return null;
}

function gateProblems(): string[] {
  const fd = openSync(entry, "r");
  try {
    const bytes = fstatSync(fd).size;
    const head = Buffer.alloc(Math.min(bytes, 4 * 1024 * 1024));
    const read = readSync(fd, head, 0, head.length, 0);
    const size = pictureSize(head.subarray(0, read));
    const found: string[] = [];
    if (bytes > MAX_BYTES) {
      found.push(`entry.png is ${bytes.toLocaleString("en-US")} bytes (max ${MAX_BYTES.toLocaleString("en-US")})`);
    }
    if (size === null) {
      found.push("entry.png is neither a PNG nor a JPEG whose size can be read");
    } else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
      found.push(`entry.png is ${size.width}x${size.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`);
    }
    return found;
  } finally {
    closeSync(fd);
  }
}

for (const problem of gateProblems()) {
  console.error(`main.ts: gate refuses entry.png: ${problem}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(entry, join(outDir, "entry.png"));
console.log("copied entry.png to", join(outDir, "entry.png"));
