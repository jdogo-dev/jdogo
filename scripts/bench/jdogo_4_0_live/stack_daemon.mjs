#!/usr/bin/env node
// Keeps one run's MCP stack alive across agent-CLI invocations, as in an interactive session.
// `claude -p`, `codex exec` and `gemini -p` start their MCP servers again on every call (and on resume), which
// would restart the JDogo proxy each turn and drop its session state. So the stack runs once in this daemon, and
// the CLI's MCP command is a bridge that pipes its stdio to the daemon's socket.
//
//   node stack_daemon.mjs serve <socket> -- <stack command...>    # started by the runner, one per run
//   node stack_daemon.mjs bridge <socket>                         # the MCP server command the CLI starts
//
// One bridge at a time. On SIGTERM the daemon closes the stack's stdin and waits, so the proxy writes its insights.
import { spawn } from "node:child_process";
import { existsSync, unlinkSync } from "node:fs";
import { createConnection, createServer } from "node:net";

const [role, sock, sep, ...cmd] = process.argv.slice(2);

if (role === "bridge") {
  const c = createConnection(sock);
  process.stdin.pipe(c);
  c.pipe(process.stdout);
  c.on("close", () => process.exit(0));
  c.on("error", (e) => { process.stderr.write(`bridge: ${e.message}\n`); process.exit(1); });
  process.stdin.on("end", () => c.end());
} else if (role === "serve" && sep === "--" && cmd.length) {
  if (existsSync(sock)) unlinkSync(sock);
  const child = spawn(cmd[0], cmd.slice(1), { stdio: ["pipe", "pipe", "inherit"], env: process.env });
  let current = null;
  let buf = "";
  child.stdout.on("data", (d) => { if (current) current.write(d); else buf += d; });
  child.on("exit", () => { try { unlinkSync(sock); } catch { /* gone */ } process.exit(0); });
  // A CLI may open a second connection while the first is still open (Antigravity does at times). Older
  // connections are kept open; replies go to the connection that sent the latest request.
  const server = createServer((c) => {
    current = c;
    if (buf) { c.write(buf); buf = ""; }
    let pending = "";
    c.on("data", (d) => {
      // forward whole lines only, so a closed bridge never leaves half a message in the stack
      current = c;
      pending += d;
      const i = pending.lastIndexOf("\n");
      if (i >= 0) { child.stdin.write(pending.slice(0, i + 1)); pending = pending.slice(i + 1); }
    });
    c.on("close", () => { if (current === c) current = null; });
    c.on("error", () => {});
  });
  server.listen(sock);
  const stop = () => { server.close(); child.stdin.end(); setTimeout(() => process.exit(0), 10000).unref(); };
  process.on("SIGTERM", stop);
  process.on("SIGINT", stop);
} else {
  process.stderr.write("usage: stack_daemon.mjs serve <socket> -- <cmd...> | bridge <socket>\n");
  process.exit(2);
}
