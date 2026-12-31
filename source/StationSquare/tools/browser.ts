const root = process.env.VERON_ROOT;
if (!root) throw Error("Set VERON_ROOT to a VWF-capable Veron checkout.");
const web = root + "/web";
await import(web + "/scripts/program.ts");
const { program, read, taken } = await import(web + "/src/program/mod.ts");
const { put } = await import(web + "/src/program/veron.ts");
const { unpack } = await import(web + "/src/app/vwf.ts");
const { readMesh } = await import(web + "/src/render/meshes.ts");
import assert from "node:assert/strict";
const bytes = await Bun.file("StationSquare.vwf").bytes();
const files = await unpack(bytes);
const source = {
  id: "StationSquare",
  name: "Station Square",
  url: "https://example.invalid/StationSquare.vwf",
  size: bytes.length,
  sha256: new Bun.CryptoHasher("sha256").update(bytes).digest("hex"),
};
const tell = JSON.stringify([
  source,
  await files.get("world.json").text(),
  await files.get("prints.json").text(),
]);
const own = read(program.world_came(put(tell)));
assert(own);
console.log(
  own.world,
  own.about.name,
  own.about.plan.seats.length,
  own.about.plan.parts.length,
  own.about.items,
  taken(program.world_items(own.index)).length,
);
assert.equal(own.about.plan.seats.length, 68);
assert.equal(own.about.plan.parts.length, 3);
assert.equal(own.about.items, 1);
for (const k of ["mesh.gz", "mesh-light.gz"]) {
  const mesh = readMesh(
    await new Response(
      files.get(k).stream().pipeThrough(new DecompressionStream("gzip")),
    ).arrayBuffer(),
  );
  const N = mesh.streams[0].length / 3;
  assert(mesh.indices.every((i) => i < N));
  assert(mesh.clusters.every((c) => c.first + c.count <= mesh.indices.length));
  assert(
    mesh.layers.every(
      (l) =>
        l < 64 ||
        (files.has("print-" + (l - 64) + ".jpg") &&
          files.has("print-" + (l - 64) + "-relief.jpg")),
    ),
  );
  console.log(
    k,
    N,
    mesh.indices.length / 3,
    mesh.clusters.length,
    mesh.layers.length,
  );
}
