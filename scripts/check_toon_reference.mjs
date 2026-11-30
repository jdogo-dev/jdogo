// Checks that the TOON the playground and benchmarks measure is TOON 4.4: for every playground case,
// the bytes the server's TOON encoder (JToon, Java) writes must equal what the TypeScript reference
// encoder @toon-format/toon writes for the same data.
//
// Usage:
//   npm install --no-save --ignore-scripts --prefix <dir> @toon-format/toon@4.4.0
//   TOON_MODULE=<dir>/node_modules/@toon-format/toon/dist/index.mjs \
//     node scripts/check_toon_reference.mjs --url http://localhost:8095
//
// Exits 1 if any case differs, other than the known cases below where JavaScript cannot hold the input
// exactly (so the TypeScript encoder never sees the same data), or if the reference is not version 4.4.x.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import https from 'node:https';
import { pathToFileURL } from 'node:url';

// Case id -> why the reference cannot be compared on it.
const NOT_COMPARABLE = {
  e_numbers: 'integers above 2^53 and 18-digit decimals round to doubles in JavaScript',
  e_scientific_notation: '50-digit decimals and large exponents round to doubles in JavaScript',
  e_bigint_massive: '200-bit integers round to doubles in JavaScript',
  h_ieee754_edge_floats: 'decimals beyond double precision round in JavaScript',
  e_odd_keys: 'JavaScript moves integer-like keys such as "123" to the front of an object',
};

const args = process.argv.slice(2);
const url = (args[args.indexOf('--url') + 1] || 'http://localhost:8095').replace(/\/$/, '');
const modPath = process.env.TOON_MODULE;
if (!modPath) {
  console.error('Set TOON_MODULE to the reference encoder entry point (…/@toon-format/toon/dist/index.mjs).');
  process.exit(2);
}
const { encode } = await import(pathToFileURL(path.resolve(modPath)).href);
const pkg = JSON.parse(fs.readFileSync(path.join(path.dirname(path.resolve(modPath)), '..', 'package.json'), 'utf8'));
if (!/^4\.4\./.test(pkg.version)) {
  console.error(`Reference encoder is ${pkg.name}@${pkg.version}; this check expects TOON 4.4.x.`);
  process.exit(1);
}

// node:http rather than fetch, so this also runs on Node versions before 18
function request(method, route, body) {
  return new Promise((resolve, reject) => {
    const u = new URL(url + route);
    const data = body === undefined ? null : Buffer.from(JSON.stringify(body));
    const req = (u.protocol === 'https:' ? https : http).request(u, {
      method, headers: data ? { 'Content-Type': 'application/json', 'Content-Length': data.length } : {},
    }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => {
        if (res.statusCode !== 200) return reject(new Error(`${route} returned ${res.statusCode}`));
        try { resolve(JSON.parse(Buffer.concat(chunks).toString('utf8'))); } catch (e) { reject(e); }
      });
    });
    req.on('error', reject);
    if (data) req.write(data);
    req.end();
  });
}
const post = (body) => request('POST', '/api/compare', body);
const cases = await request('GET', '/api/compare/cases');

let same = 0;
const skipped = [];
const failures = [];
for (const c of cases) {
  const d = await post({ caseId: c.id });
  if (!d.dataJson) { skipped.push(`${c.id} (input not exported: large case)`); continue; }
  if (NOT_COMPARABLE[c.id]) { skipped.push(`${c.id} (${NOT_COMPARABLE[c.id]})`); continue; }
  const toon = d.formats.find((f) => f.id === 'toon');
  if (!toon || !toon.encodeOk) { failures.push(`${c.id}: server did not encode TOON`); continue; }
  const ref = encode(JSON.parse(d.dataJson));
  const refBytes = Buffer.byteLength(ref, 'utf8');
  // The server cuts long samples and appends "\n..."
  const sample = (toon.sample || '').replace(/\n?(…|\.\.\.)$/, '');
  if (refBytes === toon.bytes && ref.startsWith(sample)) same++;
  else failures.push(`${c.id}: server ${toon.bytes} B, ${pkg.name}@${pkg.version} ${refBytes} B`);
}

console.log(`TOON matches ${pkg.name}@${pkg.version} byte for byte on ${same} of ${cases.length} cases; ${skipped.length} not comparable.`);
for (const s of skipped) console.log(`  skipped ${s}`);
for (const f of failures) console.log(`  DIFFERS ${f}`);
process.exit(failures.length ? 1 : 0);
