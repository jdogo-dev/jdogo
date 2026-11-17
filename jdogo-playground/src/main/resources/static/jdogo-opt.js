/*
 * JDogo optimizer prototype layer.
 *
 * Takes plain JSON rows and tries a pipeline of reversible transforms on top of the
 * server's tabular encoder. Every stage is MEASURED (tokens of the exact text, via the
 * API) and VERIFIED (decoded back and compared, key/array order included). A stage is
 * only kept when it is lossless AND reduces tokens.
 *
 * Header syntax prototyped here (not yet in the real codec / SDKs):
 *   a.b                       nested key hoisted to a dotted column
 *   col[]{f1,f2,g{h}}         array-of-object structure declared once
 *   col:pk                    packed array cells:  v/v/v;v/v/v
 *   col=VALUE                 constant column, cells left blank
 *   col@a;b;c                 dictionary column, cells hold the index
 *   col^PREFIX                shared string prefix stripped from cells
 *   col+d                     integer column stored as deltas from previous row
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.JDogoOpt = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var isObj = function (v) { return v !== null && typeof v === 'object' && !Array.isArray(v); };
  function sameKeys(objs) {
    var k0 = Object.keys(objs[0]);
    return objs.every(function (o) { var k = Object.keys(o); return k.length === k0.length && k.every(function (x, i) { return x === k0[i]; }); });
  }
  function deepEq(a, b) {
    if (a === b) return true;
    if (a === null || b === null || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
    var ka = Object.keys(a), kb = Object.keys(b);
    return ka.length === kb.length && ka.every(function (k) { return deepEq(a[k], b[k]); });
  }
  var sameOrder = function (a, b) { return JSON.stringify(a) === JSON.stringify(b); };
  var badName = function (f) { return /[,\[\]{}|]/.test(f); };

  /* ---------- nested objects -> dotted columns ---------- */
  function flattenRows(rows) {
    if (!Array.isArray(rows) || rows.length < 2 || !rows.every(isObj) || !sameKeys(rows)) return null;
    var hoisted = 0;
    function walk(objs, prefix) {
      var cols = [];
      var keys = Object.keys(objs[0]);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        if (k.indexOf('.') >= 0 || badName(k)) return null;
        var vals = objs.map(function (o) { return o[k]; });
        var path = prefix.concat(k);
        if (vals.every(function (v) { return isObj(v) && Object.keys(v).length > 0; }) && sameKeys(vals)) {
          var sub = walk(vals, path);
          if (!sub) return null;
          hoisted++; cols = cols.concat(sub);
        } else cols.push(path);
      }
      return cols;
    }
    var cols = walk(rows, []);
    if (!cols) return null;
    var flat = rows.map(function (r) {
      var o = {};
      cols.forEach(function (p) { o[p.join('.')] = p.reduce(function (a, k) { return a[k]; }, r); });
      return o;
    });
    return { rows: flat, cols: cols, hoisted: hoisted };
  }
  function unflattenRows(flat, cols) {
    return flat.map(function (r) {
      var o = {};
      cols.forEach(function (p) {
        var t = o;
        p.slice(0, -1).forEach(function (k) { t = t[k] = t[k] || {}; });
        t[p[p.length - 1]] = r[p.join('.')];
      });
      return o;
    });
  }

  /* ---------- arrays of objects -> structure in header ---------- */
  function inferShape(elems) {
    if (!elems.length || !elems.every(isObj) || !sameKeys(elems)) return null;
    var keys = Object.keys(elems[0]);
    if (!keys.length || keys.some(badName)) return null;
    return keys.map(function (name) {
      var vals = elems.map(function (o) { return o[name]; });
      if (vals.every(function (v) { return isObj(v) && Object.keys(v).length > 0; }) && sameKeys(vals)) {
        var s1 = inferShape(vals);
        if (s1) return { name: name, kind: 'obj', shape: s1 };
      }
      if (vals.every(Array.isArray)) {
        var fl = [].concat.apply([], vals);
        var s2 = fl.length ? inferShape(fl) : null;
        if (s2) return { name: name, kind: 'arr', shape: s2 };
      }
      return { name: name, kind: 'leaf' };
    });
  }
  function shapeHeader(shape) {
    return shape.map(function (f) {
      return f.name + (f.kind === 'obj' ? '{' + shapeHeader(f.shape) + '}' : f.kind === 'arr' ? '[]{' + shapeHeader(f.shape) + '}' : '');
    }).join(',');
  }
  function encShape(el, shape) {
    return shape.map(function (f) {
      return f.kind === 'leaf' ? el[f.name] : f.kind === 'obj' ? encShape(el[f.name], f.shape) : el[f.name].map(function (x) { return encShape(x, f.shape); });
    });
  }
  function decShape(t, shape) {
    var o = {};
    shape.forEach(function (f, i) {
      o[f.name] = f.kind === 'leaf' ? t[i] : f.kind === 'obj' ? decShape(t[i], f.shape) : t[i].map(function (x) { return decShape(x, f.shape); });
    });
    return o;
  }

  /* ---------- value transforms ---------- */
  var UNSAFE = /[,|;\\\n\r"=^@\/]/;
  var NUMLIKE = /^-?\d+(\.\d+)?$/;
  var isPrim = function (v) { return v === null || ['string', 'number', 'boolean'].indexOf(typeof v) >= 0; };

  function tConst(col) {
    var v = col.vals;
    if (!v.every(function (x) { return deepEq(x, v[0]); })) return null;
    var c = v[0], txt;
    if (c === null) txt = '~';
    else if (typeof c === 'string') { if (!c.length || UNSAFE.test(c) || c === '~') return null; txt = c; }
    else if (typeof c === 'number' || typeof c === 'boolean') txt = String(c);
    else return null;
    return {
      ann: '=' + txt, vals: v.map(function () { return ''; }),
      inv: function (d) { return d.every(function (x) { return x === '' || x === undefined; }) ? d.map(function () { return c; }) : null; }
    };
  }
  function tDict(col) {
    var v = col.vals, n = v.length;
    if (n < 4 || !v.every(function (x) { return typeof x === 'string' && x.length && !UNSAFE.test(x); })) return null;
    var dict = [];
    var seen = {};
    v.forEach(function (x) { if (!(x in seen)) { seen[x] = dict.length; dict.push(x); } });
    if (dict.length > 64 || dict.length * 2 > n) return null;
    var before = v.reduce(function (s, x) { return s + x.length; }, 0);
    var after = v.reduce(function (s, x) { return s + String(seen[x]).length; }, 0) + dict.join(';').length + 1;
    if (after >= before) return null;
    return {
      ann: '@' + dict.join(';'), vals: v.map(function (x) { return seen[x]; }),
      inv: function (d) { return d.every(function (x) { return Number.isInteger(x) && x >= 0 && x < dict.length; }) ? d.map(function (x) { return dict[x]; }) : null; }
    };
  }
  function tPrefix(col) {
    var v = col.vals, n = v.length;
    if (n < 3 || !v.every(function (x) { return typeof x === 'string' && x.length; })) return null;
    var p = v[0];
    v.forEach(function (x) { while (x.indexOf(p) !== 0) p = p.slice(0, -1); });
    if (p.length < 2 || UNSAFE.test(p)) return null;
    if (!v.every(function (x) { return x.length > p.length && !/^[\s]|[\s]$/.test(x.slice(p.length)); })) return null;
    if (v.some(function (x) { return x.slice(p.length) === '~'; })) return null;
    return {
      ann: '^' + p, vals: v.map(function (x) { return x.slice(p.length); }),
      inv: function (d) { return d.every(function (x) { return x !== null && x !== undefined && x !== ''; }) ? d.map(function (x) { return p + String(x); }) : null; }
    };
  }
  function tDelta(col) {
    var v = col.vals, n = v.length;
    if (n < 3 || !v.every(function (x) { return Number.isInteger(x) && Math.abs(x) < 9e15; })) return null;
    var d = v.map(function (x, i) { return i === 0 ? x : x - v[i - 1]; });
    var before = v.reduce(function (s, x) { return s + String(x).length; }, 0);
    var after = d.reduce(function (s, x) { return s + String(x).length; }, 0);
    if (after + 2 >= before) return null;
    return {
      ann: '+d', vals: d,
      inv: function (dd) {
        if (!dd.every(Number.isInteger)) return null;
        var acc = 0; return dd.map(function (x, i) { acc = i === 0 ? x : acc + x; return acc; });
      }
    };
  }
  var parseLeaf = function (s) { return NUMLIKE.test(s) ? Number(s) : s === 'true' ? true : s === 'false' ? false : s; };
  function tPack(col) {
    if (!col.schema || !col.schema.fields.every(function (f) { return f.kind === 'leaf'; })) return null;
    var nf = col.schema.fields.length;
    var ok = col.vals.every(function (cell) {
      if (cell === null) return true;
      return cell.every(function (t) {
        return t.every(function (x) {
          if (typeof x === 'number') return isFinite(x);
          if (typeof x === 'boolean') return true;
          return typeof x === 'string' && x.length && !UNSAFE.test(x) && !NUMLIKE.test(x) && x !== 'true' && x !== 'false' && x !== '~' && !/^\s|\s$/.test(x);
        });
      });
    });
    if (!ok) return null;
    return {
      ann: ':pk',
      vals: col.vals.map(function (cell) { return cell === null ? null : cell.map(function (t) { return t.join('/'); }).join(';'); }),
      inv: function (d) {
        var out = [];
        for (var i = 0; i < d.length; i++) {
          var x = d[i];
          if (x === null) { out.push(null); continue; }
          if (x === '' || x === undefined) { out.push([]); continue; }
          var cell = String(x).split(';').map(function (t) { return t.split('/').map(parseLeaf); });
          if (!cell.every(function (t) { return t.length === nf; })) return null;
          out.push(cell);
        }
        return out;
      }
    };
  }
  var TRANSFORMS = [
    { key: 'const', label: '+ Constant columns', fn: tConst },
    { key: 'pack', label: '+ Packed arrays', fn: tPack },
    { key: 'dict', label: '+ Dictionary', fn: tDict },
    { key: 'prefix', label: '+ Prefix strip', fn: tPrefix },
    { key: 'delta', label: '+ Delta ints', fn: tDelta }
  ];

  /* ---------- measure + verify ---------- */
  function postedRows(cols, n) {
    var rows = [];
    for (var i = 0; i < n; i++) {
      var o = {};
      cols.forEach(function (c) { o[c.disp + c.ann] = c.vals[i]; });
      rows.push(o);
    }
    return rows;
  }
  /* Rewrite the header's column names to c0,c1,... so the stock decoder can read it. */
  function simplifyHeader(payload, cols, mode) {
    var nlIdx = payload.indexOf('\n');
    var head = nlIdx < 0 ? payload : payload.slice(0, nlIdx);
    var rest = nlIdx < 0 ? '' : payload.slice(nlIdx);
    var keys = cols.map(function (c) { return c.disp + c.ann; });
    if (keys.some(function (k) { return k.indexOf('|') >= 0 || (mode === 'TYPED' && k.indexOf(':') >= 0 && false); })) return null;
    if (mode === 'TYPED') {
      var m = head.indexOf('@fields ');
      if (m < 0) return null;
      var fields = head.slice(m + 8).split('|');
      if (fields.length !== keys.length) return null;
      var out = fields.map(function (f, i) {
        var idx = f.lastIndexOf(':');
        if (idx < 0 || f.slice(0, idx) !== keys[i]) return null;
        return 'c' + i + f.slice(idx);
      });
      if (out.some(function (x) { return x === null; })) return null;
      return head.slice(0, m + 8) + out.join('|') + rest;
    }
    if (head !== '@' + keys.join(',')) return null;
    return '@' + keys.map(function (_, i) { return 'c' + i; }).join(',') + rest;
  }
  async function evaluate(cols, n, mode, api, original, hrCols) {
    var res = await api.compact(JSON.stringify(postedRows(cols, n)), mode);
    if (!res || !res.payload) return null;
    var simple = simplifyHeader(res.payload, cols, mode);
    if (simple === null) return null;
    var decoded = await api.decode(simple);
    if (!Array.isArray(decoded) || decoded.length !== n) return null;
    var flat = [];
    var colVals = cols.map(function (c, i) {
      var d = decoded.map(function (r) { return r['c' + i]; });
      return c.inv(d);
    });
    if (colVals.some(function (x) { return x === null || x === undefined; })) return null;
    for (var r = 0; r < n; r++) {
      var o = {};
      cols.forEach(function (c, i) { o[c.key] = colVals[i][r]; });
      flat.push(o);
    }
    var back = unflattenRows(flat, hrCols);
    if (!(deepEq(back, original) && sameOrder(back, original))) return null;
    return res;
  }

  /* ---------- pipeline ---------- */
  async function optimize(rows, mode, api, d1) {
    var fr = flattenRows(rows);
    if (!fr) return null;
    var n = rows.length;
    var keys = Object.keys(fr.rows[0]);
    var pct = function (t) { return (1 - t / d1.baselineTokens) * 100; };
    var stages = [
      { key: 'json', label: 'Raw JSON', tokens: d1.baselineTokens, bytes: d1.baselineBytes, pct: 0 },
      { key: 'plain', label: 'JDogo', tokens: d1.tokens, bytes: d1.bytes, pct: pct(d1.tokens), payload: d1.payload }
    ];
    var best = { res: d1, hoisted: 0, arrays: 0, ops: [] };
    function accept(key, label, res, extra) {
      if (res.tokens >= best.res.tokens) return false;
      stages.push({ key: key, label: label, tokens: res.tokens, bytes: res.bytes, pct: pct(res.tokens), payload: res.payload });
      best = Object.assign({ res: res }, extra);
      return true;
    }

    // base columns (flat dotted)
    var cols = keys.map(function (k) {
      return { key: k, disp: k, ann: '', vals: fr.rows.map(function (r) { return r[k]; }), inv: function (d) { return d; }, schema: null };
    });

    // Stage: nested keys
    if (fr.hoisted > 0) {
      var r1 = await evaluate(cols, n, mode, api, rows, fr.cols);
      if (r1) accept('nested', '+ Nested keys', r1, { hoisted: fr.hoisted, arrays: 0, ops: [] });
    }

    // Stage: array schemas
    var schemaCols = cols.map(function (c) { return c; });
    var arrays = 0;
    cols.forEach(function (c, ci) {
      var vals = c.vals;
      if (!vals.every(function (v) { return v === null || Array.isArray(v); })) return;
      var elems = [].concat.apply([], vals.filter(Array.isArray));
      var fields = inferShape(elems);
      if (!fields) return;
      schemaCols[ci] = {
        key: c.key, disp: c.key + '[]{' + shapeHeader(fields) + '}', ann: '', schema: { fields: fields },
        vals: vals.map(function (v) { return v === null ? null : v.map(function (el) { return encShape(el, fields); }); }),
        inv: function (d) { return d.map(function (v) { return v === null ? null : v.map(function (t) { return decShape(t, fields); }); }); }
      };
      arrays++;
    });
    if (arrays > 0) {
      var r2 = await evaluate(schemaCols, n, mode, api, rows, fr.cols);
      if (r2) accept('arrays', '+ Array schemas', r2, { hoisted: fr.hoisted, arrays: arrays, ops: [] });
      else schemaCols = cols.slice(), arrays = 0;
    }
    var cur = schemaCols;
    var base = { hoisted: fr.hoisted, arrays: cur.filter(function (c) { return c.schema; }).length };
    if (best.res === d1) { cur = cols; base = { hoisted: 0, arrays: 0 }; }

    // Value stages (COMPACT & TYPED both verified via header simplification)
    var ops = [];
    for (var ti = 0; ti < TRANSFORMS.length; ti++) {
      var T = TRANSFORMS[ti];
      var trial = cur.map(function (c) {
        if (c.ann) return c;
        var t = T.fn(c);
        if (!t) return c;
        var prevInv = c.inv;
        return Object.assign({}, c, { ann: t.ann, vals: t.vals, inv: function (d) { var x = t.inv(d); return x === null ? null : prevInv(x); }, changed: true });
      });
      var changedIdx = trial.map(function (c, i) { return c.changed ? i : -1; }).filter(function (i) { return i >= 0; });
      if (!changedIdx.length) continue;
      var res = await evaluate(trial, n, mode, api, rows, fr.cols);
      if (!res) {
        // drop columns individually that break round-trip
        var keep = cur.slice();
        for (var q = 0; q < changedIdx.length; q++) {
          var idx = changedIdx[q];
          var attempt = keep.slice(); attempt[idx] = trial[idx];
          var okRes = await evaluate(attempt, n, mode, api, rows, fr.cols);
          if (okRes) keep = attempt;
        }
        trial = keep;
        if (keep.every(function (c, i) { return c === cur[i]; })) continue;
        res = await evaluate(trial, n, mode, api, rows, fr.cols);
        if (!res) continue;
      }
      var cnt = trial.filter(function (c, i) { return c !== cur[i]; }).length;
      if (accept(T.key, T.label, res, { hoisted: base.hoisted, arrays: base.arrays, ops: ops.concat([T.key]) })) {
        cur = trial; ops.push(T.key);
        stages[stages.length - 1].columns = cnt;
      }
    }
    if (best.res === d1) return null;
    return { best: best, stages: stages };
  }

  return { optimize: optimize, flattenRows: flattenRows, unflattenRows: unflattenRows, deepEq: deepEq };
});
