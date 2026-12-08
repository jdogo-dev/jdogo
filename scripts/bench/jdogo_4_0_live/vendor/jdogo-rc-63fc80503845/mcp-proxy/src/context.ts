// JDogo 4.0 RC Adaptive AI Context Runtime for @jdogo/mcp-proxy:
// - Phase 4 Production-Grade Context Runtime:
//   * Opaque high-entropy context handles (ctx_<16-hex>) scoped to sessionId
//   * Immutable version-addressable snapshots (v1, v2, ...) for delta replay & context recovery
//   * Optional disk persistence (--context-dir <path>) for restart survival
//   * 7 Virtual Deterministic MCP Tools:
//     jdogo_describe, jdogo_query, jdogo_slice, jdogo_lookup, jdogo_snapshot, jdogo_diff, jdogo_release
// - Cross-Turn Stateful Delta Sync (UNCHANGED / typed +added/~changed/-removed patches)
import { createHash, randomBytes } from "crypto";
import { existsSync, mkdirSync, readFileSync, unlinkSync, writeFileSync } from "fs";
import { join } from "path";
import { encode } from "jdogo";
import { encodeVerbatim } from "jdogo/prompt";
import { runCompute, verifyResult, schemaCard } from "jdogo/compute";

export const DEFAULT_LAZY_MIN_ROWS = 20;
export const DEFAULT_CONTEXT_MAX_ENTRIES = 64;
export const DEFAULT_CONTEXT_MAX_BYTES = 64 * 1024 * 1024;
export const DEFAULT_CONTEXT_TTL_MILLIS = 30 * 60 * 1000;
export const DEFAULT_MAX_VERSIONS_PER_HANDLE = 8;
export const DEFAULT_ADAPTIVE_LAZY_THRESHOLD_TOKENS = 4000;
export const DEFAULT_PRICE_PER_MILLION_TOKENS = 3.0;

export type RouteDecision =
  | "json"
  | "jdogo"
  | "lazy_handle"
  | "delta_unchanged"
  | "delta_patch";

export interface VersionSnapshot {
  version: number;
  rows: Record<string, unknown>[];
  data: unknown;
  rawBytes: number;
  jsonTokens: number;
  fingerprint: string;
  createdAt: number;
}

export interface ContextEntry {
  handle: string;
  sessionId: string;
  tool: string;
  argsKey: string;
  data: unknown;
  rows: Record<string, unknown>[];
  wrapperKey?: string;
  idField: string | null;
  rawBytes: number;
  jsonTokens: number;
  fingerprint: string;
  version: number;
  versions: Map<number, VersionSnapshot>;
  createdAt: number;
  lastAccessedAt: number;
  schemaSummary: string;
}

export interface RouteMetrics {
  json: number;
  jdogo: number;
  lazy_handle: number;
  delta_unchanged: number;
  delta_patch: number;
  schemaProtectedPassthrough: number;
  virtualToolCalls: number;
  virtualQueryVerified: number;
}

export interface DeltaDiff {
  kind: "unchanged" | "patch";
  handle: string;
  fromVersion: number;
  toVersion: number;
  idField?: string;
  added?: Record<string, unknown>[];
  changed?: Array<{ id: unknown; before: Record<string, unknown>; after: Record<string, unknown> }>;
  removed?: unknown[];
  totalRows: number;
}

export const VIRTUAL_TOOL_NAMES = new Set([
  "jdogo_ctx",
  "jdogo_describe",
  "jdogo_query",
  "jdogo_slice",
  "jdogo_lookup",
  "jdogo_snapshot",
  "jdogo_diff",
  "jdogo_release",
]);

// Single unified tool (~170 tokens vs ~930 for 7 separate tools) to eliminate per-turn schema bloat on small tasks.
// All 7 individual tool names (jdogo_query, jdogo_diff, etc.) remain accepted directly for backwards compatibility.
export const VIRTUAL_TOOLS = [
  {
    name: "jdogo_ctx",
    description:
      "Deterministic operations on a JDogo handle (ctx_*): query (count/sum/avg/min/max/median/group by with where), lookup (exact field match), slice (paged rows), diff (exact changes between versions; prefer diff over snapshot), describe, snapshot (full recovery), release.",
    inputSchema: {
      type: "object",
      properties: {
        op: { type: "string", enum: ["query", "lookup", "slice", "diff", "describe", "snapshot", "release"] },
        handle: { type: "string" },
        expr: { type: "string", description: "For query: e.g. 'sum(amount) where status = \"paid\"', 'top 5 group by region with sum(total)'." },
        field: { type: "string", description: "For lookup: field or dot path." },
        value: { description: "For lookup: exact match value." },
        offset: { type: "integer", minimum: 0 },
        limit: { type: "integer", minimum: 1, maximum: 200 },
        fields: { type: "array", items: { type: "string" } },
        version: { type: "integer", minimum: 1 },
        fromVersion: { type: "integer", minimum: 1 },
        toVersion: { type: "integer", minimum: 1 },
        format: { type: "string", enum: ["jdogo", "json"] },
      },
      required: ["op", "handle"],
    },
  },
] as const;

export const LAZY_SESSION_NOTE =
  " Large tables may arrive as a JDogo handle (ctx_*). Call `jdogo_ctx` with op=query|lookup|slice|diff|describe|snapshot|release (prefer diff over snapshot to inspect changes).";

export const DELTA_SESSION_NOTE =
  " Repeated calls may return a compact Delta Sync (UNCHANGED or +added/~changed/-removed patch); use `jdogo_ctx` op=diff to compare versions.";

function isRecord(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

/** Extracts a tabular array of row objects from either a top-level array or a wrapper object (e.g. { items: [...] }). */
export function extractRows(data: unknown): { rows: Record<string, unknown>[]; wrapperKey?: string } | null {
  if (Array.isArray(data)) {
    if (data.length > 0 && data.every(isRecord)) return { rows: data };
    return null;
  }
  if (isRecord(data)) {
    let bestKey: string | undefined;
    let bestRows: Record<string, unknown>[] | undefined;
    for (const [k, v] of Object.entries(data)) {
      if (Array.isArray(v) && v.length > 0 && v.every(isRecord)) {
        if (!bestRows || v.length > bestRows.length) {
          bestKey = k;
          bestRows = v;
        }
      }
    }
    if (bestRows && bestKey !== undefined) return { rows: bestRows, wrapperKey: bestKey };
  }
  return null;
}

const ID_CANDIDATES = ["id", "_id", "uuid", "key", "code", "order_id", "user_id", "customer_id", "slug", "name"];

/** Finds a unique primitive identifier column across all rows, or null if none uniquely identifies every row. */
export function detectIdField(rows: Record<string, unknown>[]): string | null {
  if (rows.length === 0) return null;
  const first = rows[0];
  const keys = Object.keys(first);
  const ordered = [
    ...ID_CANDIDATES.filter((c) => keys.includes(c)),
    ...keys.filter((k) => !ID_CANDIDATES.includes(k) && k.toLowerCase().endsWith("id")),
  ];
  for (const k of ordered) {
    const seen = new Set<string>();
    let ok = true;
    for (const r of rows) {
      const v = r[k];
      if (typeof v !== "string" && typeof v !== "number") { ok = false; break; }
      const tag = typeof v + ":" + String(v);
      if (seen.has(tag)) { ok = false; break; }
      seen.add(tag);
    }
    if (ok) return k;
  }
  return null;
}

export function sha256(text: string): string {
  return createHash("sha256").update(text).digest("hex");
}

function generateOpaqueHandle(): string {
  return "ctx_" + randomBytes(8).toString("hex");
}

function stableStringify(v: unknown): string {
  if (v === null || typeof v !== "object") return JSON.stringify(v);
  if (Array.isArray(v)) return "[" + v.map(stableStringify).join(",") + "]";
  const keys = Object.keys(v as Record<string, unknown>).sort();
  return "{" + keys.map((k) => JSON.stringify(k) + ":" + stableStringify((v as Record<string, unknown>)[k])).join(",") + "}";
}

function getDotPath(obj: Record<string, unknown>, path: string): unknown {
  const parts = path.split(".");
  let cur: unknown = obj;
  for (const p of parts) {
    if (!isRecord(cur) || !(p in cur)) return undefined;
    cur = cur[p];
  }
  return cur;
}

export interface ContextStoreOptions {
  maxEntries?: number;
  maxBytes?: number;
  ttlMillis?: number;
  maxVersionsPerHandle?: number;
  sessionId?: string;
  persistDir?: string;
  clock?: () => number;
}

export class ContextStore {
  private readonly entries = new Map<string, ContextEntry>();
  private readonly byCallKey = new Map<string, string>(); // `${sessionId}\0${tool}\0${argsKey}` -> handle
  private totalBytes = 0;
  readonly maxEntries: number;
  readonly maxBytes: number;
  readonly ttlMillis: number;
  readonly maxVersionsPerHandle: number;
  readonly sessionId: string;
  readonly persistDir?: string;
  readonly clock: () => number;

  constructor(opts: ContextStoreOptions = {}) {
    this.maxEntries = opts.maxEntries ?? DEFAULT_CONTEXT_MAX_ENTRIES;
    this.maxBytes = opts.maxBytes ?? DEFAULT_CONTEXT_MAX_BYTES;
    this.ttlMillis = opts.ttlMillis ?? DEFAULT_CONTEXT_TTL_MILLIS;
    this.maxVersionsPerHandle = opts.maxVersionsPerHandle ?? DEFAULT_MAX_VERSIONS_PER_HANDLE;
    this.sessionId = opts.sessionId ?? ("sess_" + randomBytes(6).toString("hex"));
    this.persistDir = opts.persistDir;
    this.clock = opts.clock ?? (() => Date.now());
    if (this.persistDir) {
      try { mkdirSync(this.persistDir, { recursive: true }); } catch { /* ignore */ }
    }
  }

  get size(): number {
    return this.entries.size;
  }

  private persistPath(handle: string): string | null {
    if (!this.persistDir || !/^ctx_[a-f0-9]{16}$/.test(handle)) return null;
    return join(this.persistDir, `${handle}.json`);
  }

  private persistEntry(entry: ContextEntry): void {
    const p = this.persistPath(entry.handle);
    if (!p) return;
    try {
      const serialized = {
        ...entry,
        versions: [...entry.versions.entries()],
      };
      writeFileSync(p, JSON.stringify(serialized), "utf8");
    } catch { /* non-fatal persistence failure */ }
  }

  private loadPersisted(handle: string): ContextEntry | undefined {
    const p = this.persistPath(handle);
    if (!p || !existsSync(p)) return undefined;
    try {
      const raw = JSON.parse(readFileSync(p, "utf8")) as Omit<ContextEntry, "versions"> & {
        versions: Array<[number, VersionSnapshot]>;
      };
      if (raw.sessionId !== this.sessionId) return undefined;
      if (this.clock() - raw.lastAccessedAt > this.ttlMillis) {
        try { unlinkSync(p); } catch { /* ignore */ }
        return undefined;
      }
      const entry: ContextEntry = { ...raw, versions: new Map(raw.versions) };
      this.entries.set(handle, entry);
      this.totalBytes += entry.rawBytes;
      this.byCallKey.set(`${entry.sessionId}\0${entry.tool}\0${entry.argsKey}`, handle);
      return entry;
    } catch {
      return undefined;
    }
  }

  private evictExpired(): void {
    const now = this.clock();
    for (const [handle, e] of this.entries) {
      if (now - e.lastAccessedAt > this.ttlMillis) {
        this.release(handle);
      }
    }
  }

  /** Explicitly releases a handle from memory (and disk if persisted). Returns true if it existed. */
  release(handle: string): boolean {
    const e = this.entries.get(handle);
    const p = this.persistPath(handle);
    if (p && existsSync(p)) {
      try { unlinkSync(p); } catch { /* ignore */ }
    }
    if (!e) return false;
    this.entries.delete(handle);
    this.totalBytes -= e.rawBytes;
    const callKey = `${e.sessionId}\0${e.tool}\0${e.argsKey}`;
    if (this.byCallKey.get(callKey) === handle) this.byCallKey.delete(callKey);
    return true;
  }

  private enforceBudget(): void {
    while (this.entries.size > this.maxEntries || this.totalBytes > this.maxBytes) {
      const oldest = this.entries.keys().next().value as string | undefined;
      if (!oldest) break;
      this.release(oldest);
    }
  }

  get(handle: string): ContextEntry | undefined {
    this.evictExpired();
    let e = this.entries.get(handle);
    if (!e && this.persistDir) e = this.loadPersisted(handle);
    if (!e) return undefined;
    if (e.sessionId !== this.sessionId) return undefined;
    e.lastAccessedAt = this.clock();
    this.entries.delete(handle);
    this.entries.set(handle, e);
    return e;
  }

  getVersion(handle: string, version?: number): { entry: ContextEntry; snap: VersionSnapshot } | undefined {
    const entry = this.get(handle);
    if (!entry) return undefined;
    const v = version ?? entry.version;
    const snap = entry.versions.get(v);
    if (!snap) return undefined;
    return { entry, snap };
  }

  getByCall(tool: string, argsKey: string): ContextEntry | undefined {
    this.evictExpired();
    const handle = this.byCallKey.get(`${this.sessionId}\0${tool}\0${argsKey}`);
    return handle ? this.get(handle) : undefined;
  }

  /** Stores or updates a dataset in the session store with immutable version snapshots and optional delta diff. */
  put(
    tool: string,
    argsKey: string,
    data: unknown,
    rows: Record<string, unknown>[],
    wrapperKey: string | undefined,
    rawText: string,
    jsonTokens: number,
  ): { entry: ContextEntry; delta: DeltaDiff | null } {
    this.evictExpired();
    const now = this.clock();
    const rawBytes = Buffer.byteLength(rawText, "utf8");
    const fingerprint = sha256(rawText);
    const idField = detectIdField(rows);
    const prev = this.getByCall(tool, argsKey);

    let delta: DeltaDiff | null = null;
    let handle: string;
    let version = 1;
    let versions: Map<number, VersionSnapshot>;

    if (prev) {
      handle = prev.handle;
      versions = prev.versions;
      if (prev.fingerprint === fingerprint) {
        delta = {
          kind: "unchanged",
          handle,
          fromVersion: prev.version,
          toVersion: prev.version,
          totalRows: rows.length,
        };
        prev.lastAccessedAt = now;
        return { entry: prev, delta };
      }
      version = prev.version + 1;
      if (idField && prev.idField === idField) {
        const diff = diffKeyedRows(prev.rows, rows, idField);
        if (diff) {
          delta = {
            kind: "patch",
            handle,
            fromVersion: prev.version,
            toVersion: version,
            idField,
            added: diff.added,
            changed: diff.changed,
            removed: diff.removed,
            totalRows: rows.length,
          };
        }
      }
      this.totalBytes -= prev.rawBytes;
    } else {
      handle = generateOpaqueHandle();
      versions = new Map();
    }

    versions.set(version, { version, rows, data, rawBytes, jsonTokens, fingerprint, createdAt: now });
    while (versions.size > this.maxVersionsPerHandle) {
      const oldestV = versions.keys().next().value as number;
      versions.delete(oldestV);
    }

    let summary = "";
    try {
      summary = schemaCard(rows);
    } catch {
      summary = `${rows.length} rows, fields: [${Object.keys(rows[0] ?? {}).join(", ")}]`;
    }

    const entry: ContextEntry = {
      handle,
      sessionId: this.sessionId,
      tool,
      argsKey,
      data,
      rows,
      wrapperKey,
      idField,
      rawBytes,
      jsonTokens,
      fingerprint,
      version,
      versions,
      createdAt: prev ? prev.createdAt : now,
      lastAccessedAt: now,
      schemaSummary: summary,
    };

    this.entries.delete(handle);
    this.entries.set(handle, entry);
    this.byCallKey.set(`${this.sessionId}\0${tool}\0${argsKey}`, handle);
    this.totalBytes += rawBytes;
    this.persistEntry(entry);
    this.enforceBudget();
    return { entry, delta };
  }
}

export function diffKeyedRows(
  prevRows: Record<string, unknown>[],
  nextRows: Record<string, unknown>[],
  idField: string,
  allowLarge = false,
): {
  added: Record<string, unknown>[];
  changed: Array<{ id: unknown; before: Record<string, unknown>; after: Record<string, unknown> }>;
  removed: unknown[];
} | null {
  const prevMap = new Map<string, { id: unknown; row: Record<string, unknown>; canon: string }>();
  for (const r of prevRows) {
    const id = r[idField];
    const key = typeof id + ":" + String(id);
    prevMap.set(key, { id, row: r, canon: stableStringify(r) });
  }
  const added: Record<string, unknown>[] = [];
  const changed: Array<{ id: unknown; before: Record<string, unknown>; after: Record<string, unknown> }> = [];
  const seen = new Set<string>();

  for (const r of nextRows) {
    const id = r[idField];
    const key = typeof id + ":" + String(id);
    seen.add(key);
    const old = prevMap.get(key);
    if (!old) {
      added.push(r);
    } else {
      const nextCanon = stableStringify(r);
      if (old.canon !== nextCanon) {
        const beforeDiff: Record<string, unknown> = {};
        const afterDiff: Record<string, unknown> = {};
        const allKeys = new Set([...Object.keys(old.row), ...Object.keys(r)]);
        for (const k of allKeys) {
          if (stableStringify(old.row[k]) !== stableStringify(r[k])) {
            beforeDiff[k] = old.row[k];
            afterDiff[k] = r[k];
          }
        }
        changed.push({ id, before: beforeDiff, after: afterDiff });
      }
    }
  }

  const removed: unknown[] = [];
  for (const [key, old] of prevMap) {
    if (!seen.has(key)) removed.push(old.id);
  }

  if (!allowLarge) {
    const touched = added.length + changed.length + removed.length;
    if (touched > Math.max(10, nextRows.length * 0.5)) return null;
  }
  return { added, changed, removed };
}

function compactFieldTypes(rows: Record<string, unknown>[]): string {
  const first = rows[0] ?? {};
  return Object.keys(first)
    .map((k) => {
      const v = first[k];
      const t = v === null ? "null" : Array.isArray(v) ? "arr" : typeof v === "number" ? "num" : typeof v === "boolean" ? "bool" : typeof v === "object" ? "obj" : "str";
      return `${k}:${t}`;
    })
    .join(",");
}

/** Formats an ultra-compact Lazy Context Handle card (~70-110 tokens) — full schemaCard available via jdogo_describe. */
export function formatLazyHandle(entry: ContextEntry, mode: "readable" | "compact"): string {
  const sample = entry.rows.slice(0, 1);
  let sampleEncoded = "";
  try {
    sampleEncoded = mode === "compact" ? encode(sample) : encodeVerbatim(sample);
  } catch {
    sampleEncoded = JSON.stringify(sample);
  }
  const wrap = entry.wrapperKey ? ` field=${entry.wrapperKey}` : "";
  const key = entry.idField ? ` key=${entry.idField}` : "";
  return [
    `JDogo Lazy Context Handle: ${entry.handle} (jcp/1.0 v${entry.version} tool=${entry.tool || "?"}${wrap} rows=${entry.rows.length}${key})`,
    `Schema: ${compactFieldTypes(entry.rows)}`,
    `Sample(1/${entry.rows.length}): ${sampleEncoded}`,
    `Use \`jdogo_ctx\` (handle="${entry.handle}", op=query|lookup|slice|diff|describe|snapshot|release).`,
  ].join("\n");
}

/** Formats an ultra-compact Delta Sync payload (UNCHANGED ~22 tokens, or typed patch). */
export function formatDeltaSync(delta: DeltaDiff, tool: string, mode: "readable" | "compact"): string {
  if (delta.kind === "unchanged") {
    return `JDogo Delta Sync [UNCHANGED]: ${delta.handle} (v${delta.toVersion} tool=${tool || "?"} rows=${delta.totalRows}) — identical to prior response.`;
  }
  const lines = [
    `JDogo Delta Sync [PATCH]: ${delta.handle} (v${delta.fromVersion}->v${delta.toVersion} key=${delta.idField} rows=${delta.totalRows} +${delta.added?.length ?? 0} added, ~${delta.changed?.length ?? 0} changed, -${delta.removed?.length ?? 0} removed)`,
  ];
  const encodeBlock = (v: unknown) => {
    try {
      return mode === "compact" ? encode(v) : encodeVerbatim(v);
    } catch {
      return JSON.stringify(v);
    }
  };
  if (delta.added && delta.added.length > 0) {
    lines.push(`+${encodeBlock(delta.added)}`);
  }
  if (delta.changed && delta.changed.length > 0) {
    const flat = delta.changed.map((c) => ({ [delta.idField!]: c.id, ...c.after }));
    lines.push(`~${encodeBlock(flat)}`);
  }
  if (delta.removed && delta.removed.length > 0) {
    lines.push(`-${JSON.stringify(delta.removed)}`);
  }
  return lines.join("\n");
}

export interface VirtualToolResult {
  isError?: boolean;
  text: string;
  verified?: boolean;
}

/** Evaluates jdogo_ctx (unified) or any of the 7 individual virtual JDogo MCP tools deterministically. */
export function executeVirtualTool(
  store: ContextStore,
  name: string,
  args: Record<string, unknown>,
  mode: "readable" | "compact",
): VirtualToolResult {
  // Support unified `jdogo_ctx` tool by dispatching `op` -> `jdogo_<op>`
  if (name === "jdogo_ctx") {
    const op = typeof args.op === "string" ? args.op.trim().toLowerCase() : "";
    if (!op) return { isError: true, text: `Missing required parameter "op" (query|lookup|slice|diff|describe|snapshot|release).` };
    name = `jdogo_${op}`;
  }
  const handle = typeof args.handle === "string" ? args.handle.trim() : "";
  if (!handle) {
    return { isError: true, text: `Missing required parameter "handle" (expected e.g. "ctx_...").` };
  }

  if (name === "jdogo_release") {
    const existed = store.release(handle);
    return {
      text: JSON.stringify({ handle, released: existed }),
    };
  }

  const version = typeof args.version === "number" && Number.isInteger(args.version) && args.version >= 1
    ? args.version
    : undefined;

  if (name === "jdogo_describe") {
    const entry = store.get(handle);
    if (!entry) {
      return { isError: true, text: `Context handle "${handle}" not found or expired.` };
    }
    const descriptor = {
      protocol: "jcp/1.0",
      handle: entry.handle,
      tool: entry.tool,
      version: entry.version,
      availableVersions: [...entry.versions.keys()],
      recordCount: entry.rows.length,
      idField: entry.idField,
      wrapperKey: entry.wrapperKey ?? null,
      fields: Object.keys(entry.rows[0] ?? {}),
      fingerprint: entry.fingerprint.slice(0, 16),
      jsonTokens: entry.jsonTokens,
      ttlSeconds: Math.round(store.ttlMillis / 1000),
      capabilities: ["describe", "query", "slice", "lookup", "snapshot", "diff", "release"],
      schema: entry.schemaSummary.trim(),
    };
    return { text: JSON.stringify(descriptor) };
  }

  if (name === "jdogo_diff") {
    const entry = store.get(handle);
    if (!entry) return { isError: true, text: `Context handle "${handle}" not found or expired.` };
    const fromV = typeof args.fromVersion === "number" && Number.isInteger(args.fromVersion) ? args.fromVersion : -1;
    const toV = typeof args.toVersion === "number" && Number.isInteger(args.toVersion) ? args.toVersion : entry.version;
    const a = entry.versions.get(fromV);
    const b = entry.versions.get(toV);
    if (!a || !b) {
      return {
        isError: true,
        text: `Version(s) unavailable for ${handle} (requested v${fromV} -> v${toV}; available: [${[...entry.versions.keys()].join(", ")}]).`,
      };
    }
    if (a.fingerprint === b.fingerprint) {
      return { text: formatDeltaSync({ kind: "unchanged", handle, fromVersion: fromV, toVersion: toV, totalRows: b.rows.length }, entry.tool, mode) };
    }
    if (!entry.idField) {
      return { isError: true, text: `Cannot compute keyed diff for ${handle}: dataset has no unique identifier column.` };
    }
    const d = diffKeyedRows(a.rows, b.rows, entry.idField, true)!;
    return {
      text: formatDeltaSync({
        kind: "patch", handle, fromVersion: fromV, toVersion: toV,
        idField: entry.idField, added: d.added, changed: d.changed, removed: d.removed, totalRows: b.rows.length,
      }, entry.tool, mode),
    };
  }

  const resolved = store.getVersion(handle, version);
  if (!resolved) {
    const exists = store.get(handle);
    if (exists && version !== undefined) {
      return {
        isError: true,
        text: `Version v${version} not found for ${handle} (available: [${[...exists.versions.keys()].join(", ")}]).`,
      };
    }
    return {
      isError: true,
      text: `Context handle "${handle}" not found or expired. Re-run the original tool to refresh the dataset.`,
    };
  }
  const { entry, snap } = resolved;

  if (name === "jdogo_snapshot") {
    const fmt = args.format === "json" ? "json" : "jdogo";
    const maxRows = typeof args.maxRows === "number" && Number.isInteger(args.maxRows) && args.maxRows >= 1
      ? Math.min(args.maxRows, 2000)
      : 500;
    const rows = snap.rows.slice(0, maxRows);
    const truncated = rows.length < snap.rows.length;
    let body: string;
    if (fmt === "json") {
      body = JSON.stringify(rows);
    } else {
      try {
        body = mode === "compact" ? encode(rows) : encodeVerbatim(rows);
      } catch {
        body = JSON.stringify(rows);
      }
    }
    const header = `${handle} snapshot (v${snap.version}, ${rows.length} of ${snap.rows.length} rows${truncated ? ", capped by maxRows" : ""}, format=${fmt}):`;
    return { text: `${header}\n${body}` };
  }

  if (name === "jdogo_query") {
    const expr = typeof args.expr === "string" ? args.expr.trim() : "";
    if (!expr) return { isError: true, text: `Missing required parameter "expr" for jdogo_query.` };
    const wantVerify = args.verify !== false;
    const res = runCompute(expr, snap.rows, { withRefs: true });
    if (!res.ok) {
      return { isError: true, text: `jdogo_query error on ${handle} (v${snap.version}): ${res.error ?? "evaluation failed"}` };
    }
    const verification = wantVerify ? verifyResult(expr, snap.rows, res.value) : "skipped";
    const payload = {
      handle,
      version: snap.version,
      expr,
      value: res.value,
      matched_rows: res.matched_rows ?? snap.rows.length,
      total_rows: snap.rows.length,
      verified: verification,
      ...(res.row_refs ? { row_refs: res.row_refs.slice(0, 20), row_refs_total: res.row_refs.length } : {}),
    };
    return { text: JSON.stringify(payload), verified: verification === "passed" };
  }

  if (name === "jdogo_slice") {
    const offset = typeof args.offset === "number" && Number.isInteger(args.offset) && args.offset >= 0 ? args.offset : 0;
    const rawLimit = typeof args.limit === "number" && Number.isInteger(args.limit) && args.limit >= 1 ? args.limit : 20;
    const limit = Math.min(rawLimit, 200);
    const fields = Array.isArray(args.fields) ? args.fields.filter((f): f is string => typeof f === "string") : undefined;

    let page = snap.rows.slice(offset, offset + limit);
    if (fields && fields.length > 0) {
      page = page.map((r) => {
        const projected: Record<string, unknown> = {};
        for (const f of fields) {
          const val = f.includes(".") ? getDotPath(r, f) : r[f];
          if (val !== undefined) projected[f] = val;
        }
        return projected;
      });
    }
    let encoded: string;
    try {
      encoded = page.length > 0 ? (mode === "compact" ? encode(page) : encodeVerbatim(page)) : "[]";
    } catch {
      encoded = JSON.stringify(page);
    }
    const end = Math.min(offset + page.length, snap.rows.length);
    const header = `${handle} (v${snap.version}) slice: rows ${offset + 1}..${end} of ${snap.rows.length}` +
      (end < snap.rows.length ? ` (next offset: ${end})` : " (end of dataset)");
    return { text: `${header}\n${encoded}` };
  }

  if (name === "jdogo_lookup") {
    const field = typeof args.field === "string" ? args.field.trim() : "";
    if (!field) return { isError: true, text: `Missing required parameter "field" for jdogo_lookup.` };
    const target = args.value;
    const rawLimit = typeof args.limit === "number" && Number.isInteger(args.limit) && args.limit >= 1 ? args.limit : 20;
    const limit = Math.min(rawLimit, 100);

    const matches: Record<string, unknown>[] = [];
    let totalMatches = 0;
    for (const r of snap.rows) {
      const val = field.includes(".") ? getDotPath(r, field) : r[field];
      if (val === target || (typeof val === "number" && typeof target === "string" && String(val) === target)) {
        totalMatches++;
        if (matches.length < limit) matches.push(r);
      }
    }
    if (matches.length === 0) {
      return { text: `${handle} (v${snap.version}) lookup ${field}=${JSON.stringify(target)}: 0 matches.` };
    }
    let encoded: string;
    try {
      encoded = mode === "compact" ? encode(matches) : encodeVerbatim(matches);
    } catch {
      encoded = JSON.stringify(matches);
    }
    return {
      text: `${handle} (v${snap.version}) lookup ${field}=${JSON.stringify(target)}: showing ${matches.length} of ${totalMatches} match(es)\n${encoded}`,
    };
  }

  return { isError: true, text: `Unknown JDogo virtual tool: ${name}` };
}
