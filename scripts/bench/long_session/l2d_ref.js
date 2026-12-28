// Independent reference answers for refreshed jdogo_ctx calls (L2d proxy correctness). For each request it builds a
// fresh ContextStore of the frozen D0 build, puts the generator's rows (one version, or two for a diff: the rows at the
// diff's first version, then the rows now) and runs the same op. Nothing comes from the proxy's own store, so a refresh
// is checkable even after its version was evicted.
// stdin: one JSON object per line {tool, versions: [rows, ...], args}; stdout: one JSON {text, isError} per line.
// Usage: node l2d_ref.js <vendor dir>/<build>
const path = require("path");
const { ContextStore, executeVirtualTool } = require(path.resolve(process.argv[2], "mcp-proxy/dist/context.js"));
const lines = require("fs").readFileSync(0, "utf8").split("\n").filter(Boolean);
for (const l of lines) {
  const { tool, versions, args } = JSON.parse(l);
  const store = new ContextStore({});
  let entry;
  for (const rows of versions) entry = store.put(tool, "", rows, rows, undefined, JSON.stringify(rows), 0).entry;
  const a = { ...args, handle: entry.handle };
  delete a.freshness; delete a.max_age_seconds; delete a.version;
  if (a.op === "diff") { a.fromVersion = 1; a.toVersion = versions.length; }
  const r = executeVirtualTool(store, "jdogo_ctx", a, "readable");
  process.stdout.write(JSON.stringify({ text: r.text, isError: !!r.isError }) + "\n");
}
