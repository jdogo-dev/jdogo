# MCP proxy on real MCP servers (December 2026)

`@jdogo/mcp-proxy` in front of five official MCP servers, run on 2026-12-06. Each server got the same realistic tool calls twice: once directly and once through the proxy. Tokens are counted with `o200k_base` on **all** tool output, not only the blocks the proxy rewrote.

## Results

| Server | Calls | Results rewritten | All tool output (tokens) | Saved | Exact round trip |
|---|---|---|---|---|---|
| filesystem (`@modelcontextprotocol/server-filesystem` 2.4.2) | 9 | 4 of 9 | 27,128 → 13,295 | **51.0%** | 4 of 4 |
| memory (`@modelcontextprotocol/server-memory` 2.2.3) | 7 | 6 of 7 | 9,984 → 4,196 | **58.0%** | 6 of 6 |
| git (`mcp-server-git`) | 5 | 0 of 5 | 19,094 → 19,094 | 0% | — |
| sqlite (`mcp-server-sqlite` 2025.4.25) | 6 | 0 of 6 | 7,924 → 7,924 | 0% | — |
| fetch (`mcp-server-fetch`) | 3 | 0 of 3 | 60,750 → 60,750 | 0% | — |
| **All five** | 30 | 10 of 30 | 124,880 → 105,259 | **15.7%** | **10 of 10** |

Every rewritten result decoded back to exactly the JSON the server sent. Nothing else changed: results that were not rewritten reached the client byte for byte.

**Where the savings come from.** JSON results: directory trees, JSON files read from disk (orders: 22,137 → 8,984 tokens for two files), and every knowledge-graph result (entities, relations, searches).

**Why three servers saved nothing.** The proxy only rewrites a text block that is pure JSON (spec 2.4), and these servers send something else:

- **git** sends plain text: logs, diffs, status. JDogo has nothing to offer there, and the proxy is right to leave it alone.
- **sqlite** sends the Python `str()` of its rows: `[{'id': 'ORD-10000', 'total': 628.12}, ...]`, single quotes, `None`, `True`. That is not JSON.
- **fetch** puts two lines of text before the JSON it downloads (`Content type application/json ... here is the raw content:` and `Contents of <url>:`).

## What the two near-JSON forms would add

The same SQLite and fetch results, converted by hand and run through `jdogo.encode` with the proxy's instruction line (the two fetch prefix lines kept as they are):

| Server | Results | Tokens | Saved | Exact round trip |
|---|---|---|---|---|
| sqlite, Python-literal rows | 4 | 7,617 → 3,572 | 53.1% | 4 of 4 |
| fetch, text lines then JSON | 2 | 60,504 → 42,927 | 29.1% | 2 of 2 |

Accepting these two forms would take the five servers together from **15.7% to about 33%**. Both need a spec rule (2.5), shared vectors and the same behaviour in the Java and TypeScript proxies before they ship. The Python-literal form must accept only what maps to JSON exactly: strings, numbers, `True`, `False`, `None`, lists and dicts with string keys.

## How it was run

- **Proxy:** the jdogo-js `feat/proxy-lean-install` build (3.9 MB install), packed and installed from its tarball, with `jdogo` 3.0.1 from npm.
- **Data:** a clone of `jdogo-python` (directory trees, file search, git history), the December benchmark's `orders` and `events` datasets as JSON files and as a SQLite database, a 40-entity knowledge graph built by the calls themselves, and two public GitHub API endpoints for fetch.
- **Calls:** in `dogfood.js` (`SERVERS`). The fetch server refused the PyPI call (`robots.txt`); it is counted as the error message it returned.
- **Workarounds:** filesystem 2.4.2 needs Node 22 (`util.getSystemErrorMessage`), so it ran in the `node:22` image; `mcp-server-sqlite` 2025.4.25 fails with the `mcp` 2.x library, so it ran with `mcp<2`.
- **Not measured:** GitHub's server (it needs a token) and the built-in tools of coding agents (Claude Code's file, search and shell tools do not go through MCP, so no proxy sees them).

`results.json` holds the per-tool counts and the proxy's own `--report`. No tool output is stored here.

Run it again:

```bash
node dogfood.js <path to jdogo-mcp-proxy> <node_modules with jdogo and @jdogo/mcp-proxy> all results.json
```

The data folder (`data/`: the repo clone, `orders.json`, `events.json`, `shop.db`) is built as described above.
