// Recomputes jdogo_ctx query answers over given rows with a pinned build's queryRows (L2c proxy correctness).
// stdin: one JSON object per line {rows, args}; stdout: one JSON answer (or {"error": ...}) per line.
// Usage: node l2c_query.js <vendor dir>/<build>
const path = require("path");
const { queryRows } = require(path.join(process.argv[2], "mcp-proxy/dist/context.js"));
const lines = require("fs").readFileSync(0, "utf8").split("\n").filter(Boolean);
for (const l of lines) {
  const { rows, args } = JSON.parse(l);
  const r = queryRows({ handle: "ctx_check", version: 1, tool: "check" }, rows, args);
  let out;
  try { out = r.isError ? { error: r.text } : JSON.parse(r.text); } catch { out = { text: r.text }; }
  process.stdout.write(JSON.stringify(out) + "\n");
}
