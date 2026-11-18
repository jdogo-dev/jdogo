"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.JDogo = void 0;

class JDogo {
    static parseValue(val) {
        if (val === "" || val === undefined || val === "~") return null;
        if (val === "true") return true;
        if (val === "false") return false;
        if (!isNaN(Number(val)) && val.trim() !== "") {
            return Number(val);
        }
        if (val.startsWith("\"") && val.endsWith("\"")) {
            try {
                return JSON.parse(val);
            } catch {
                return val.slice(1, -1);
            }
        }
        return val;
    }

    static splitCells(line) {
        const cells = [];
        const curr = [];
        let inQuote = false;
        let escape = false;
        for (let i = 0; i < line.length; i++) {
            const ch = line[i];
            if (escape) {
                curr.push(ch);
                escape = false;
            } else if (ch === "\\") {
                curr.push(ch);
                escape = true;
            } else if (ch === '"') {
                inQuote = !inQuote;
                curr.push(ch);
            } else if (ch === "," && !inQuote) {
                cells.push(curr.join(""));
                curr.length = 0;
            } else {
                curr.push(ch);
            }
        }
        cells.push(curr.join(""));
        return cells;
    }

    static decode(text) {
        if (!text) return null;
        const trimmed = text.trim();
        if (!trimmed.startsWith("@")) {
            if (trimmed.startsWith("[") || trimmed.startsWith("{")) {
                return JSON.parse(trimmed);
            }
            return this.parseValue(trimmed);
        }
        const lines = trimmed.split(/\r?\n/);
        const headerLine = lines[0];
        const dataLines = lines.slice(1);

        if (headerLine.startsWith("@[]")) {
            return dataLines
                .filter((l) => l.trim().length > 0)
                .map((l) => this.splitCells(l).map((c) => this.parseValue(c)));
        }

        let mode = 0;
        let specStr = headerLine.slice(1);
        if (specStr.startsWith("=")) {
            mode = 1;
            specStr = specStr.slice(1);
        } else if (specStr.startsWith("{}")) {
            mode = 2;
            specStr = specStr.slice(2);
        }

        const cols = this.splitCells(specStr).map((raw) => {
            let name = raw;
            let kind = "ANY";
            let prefix = "";
            let delta = false;
            let dict;
            let constVal;

            if (raw.includes("=")) {
                const parts = raw.split("=");
                name = parts[0];
                kind = "CONST";
                constVal = this.parseValue(parts[1]);
            } else if (raw.includes("@")) {
                const parts = raw.split("@");
                name = parts[0];
                kind = "DICT";
                dict = parts[1].split(";");
            } else if (raw.includes("^")) {
                const parts = raw.split("^");
                name = parts[0];
                kind = "PREFIX";
                if (parts[1].endsWith("+")) {
                    delta = true;
                    prefix = parts[1].slice(0, -1);
                } else {
                    prefix = parts[1];
                }
            } else if (raw.endsWith("+")) {
                name = raw.slice(0, -1);
                kind = "DELTA";
            }
            return { name, kind, prefix, delta, dict, constVal, prev: 0, prevVal: null };
        });

        const parseRow = (line) => {
            const cells = this.splitCells(line);
            const row = {};
            let cellIdx = 0;
            for (const col of cols) {
                if (col.kind === "CONST") {
                    row[col.name] = col.constVal;
                    continue;
                }
                if (cellIdx >= cells.length) break;
                const rawCell = cells[cellIdx++];
                if (rawCell === "") continue;
                if (rawCell === "^") {
                    row[col.name] = col.prevVal;
                    continue;
                }
                let val = null;
                if (col.kind === "DICT" && col.dict) {
                    val = col.dict[parseInt(rawCell, 10)];
                } else if (col.kind === "DELTA") {
                    col.prev = (col.prev || 0) + parseInt(rawCell, 10);
                    val = col.prev;
                } else if (col.kind === "PREFIX") {
                    if (col.delta) {
                        col.prev = (col.prev || 0) + parseInt(rawCell, 10);
                        val = (col.prefix || "") + col.prev;
                    } else {
                        val = (col.prefix || "") + rawCell;
                    }
                } else {
                    val = this.parseValue(rawCell);
                }
                col.prevVal = val;
                row[col.name] = val;
            }
            return row;
        };

        if (mode === 1) {
            return dataLines.length > 0 ? parseRow(dataLines[0]) : {};
        }
        if (mode === 2) {
            const out = {};
            for (const line of dataLines) {
                if (!line.trim()) continue;
                const comma = line.indexOf(",");
                const k = comma < 0 ? line : line.slice(0, comma);
                const rest = comma < 0 ? "" : line.slice(comma + 1);
                out[k] = parseRow(rest);
            }
            return out;
        }
        return dataLines.filter((l) => l.trim().length > 0).map((l) => parseRow(l));
    }

    static toColumnar(text) {
        const rows = this.decode(text);
        if (!Array.isArray(rows) || rows.length === 0 || typeof rows[0] !== "object") {
            return {};
        }
        const cols = Object.keys(rows[0]);
        const res = {};
        for (const c of cols) {
            res[c] = rows.map((r) => r[c]);
        }
        return res;
    }

    static encode(data) {
        if (data === null || data === undefined) return "~";
        if (Array.isArray(data) && data.length > 0 && typeof data[0] === "object" && !Array.isArray(data[0])) {
            const keys = Object.keys(data[0]);
            const header = "@" + keys.join(",");
            const lines = [header];
            for (const row of data) {
                const cells = [];
                for (const k of keys) {
                    const v = row[k];
                    if (v === null || v === undefined) {
                        cells.push(k in row ? "~" : "");
                    } else if (typeof v === "boolean") {
                        cells.push(v ? "true" : "false");
                    } else if (typeof v === "number") {
                        cells.push(String(v));
                    } else if (typeof v === "string") {
                        if (/^[a-zA-Z0-9_\-\.]+$/.test(v) && !["true", "false", "null", "~"].includes(v)) {
                            cells.push(v);
                        } else {
                            cells.push(JSON.stringify(v));
                        }
                    } else {
                        cells.push(JSON.stringify(v));
                    }
                }
                lines.push(cells.join(","));
            }
            return lines.join("\n");
        }
        return JSON.stringify(data);
    }
}

exports.JDogo = JDogo;
if (typeof module !== "undefined" && module.exports) {
    module.exports = { JDogo };
}
