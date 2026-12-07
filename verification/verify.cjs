const { createHash } = require("node:crypto");
const { createReadStream, readFileSync } = require("node:fs");
const path = require("node:path");

const manifest = readFileSync(path.join(__dirname, "SHA256SUMS"), "utf8");
const entries = manifest.trim().split(/\r?\n/).map(line => {
  const [digest, name] = line.split("  ");
  return [name, digest];
});
const expectedDigests = new Map(entries);

async function verify(file) {
  // GitHub replaces spaces with periods in release asset names.
  const canonical = path.basename(file).replace(/^The\.Narrows\./, "The Narrows.");
  const expected = expectedDigests.get(canonical);
  if (!expected) throw new Error("There is no release checksum for " + file);

  const hash = createHash("sha256");
  for await (const chunk of createReadStream(file)) hash.update(chunk);
  const actual = hash.digest("hex");
  if (expected !== actual) {
    throw new Error(file + " differs from the original. Expected " + expected + ", got " + actual);
  }
  console.log("Matches the original: %s  %s", actual, file);
}

async function main() {
  const paths = process.argv.slice(2);
  for (const file of paths.length ? paths : ["The Narrows.html"]) await verify(file);
}
main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
