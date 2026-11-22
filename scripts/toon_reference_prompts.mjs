// Rewrites the TOON prompts in the live benchmark files using the reference TOON encoder
// (@toon-format/toon), so live runs compare against real TOON instead of the in-repo adapter.
// The in-repo jdogo-toon-adapter drops fields on non-uniform arrays, writes nested objects as
// Java Map.toString(), and emits an invalid "\," escape; on uniform flat tables it is close but
// still writes 5.0 where the reference writes 5.
//
// Usage (run after LivePromptExporter / LiveTestItemGenerator):
//   npm install --prefix <dir> @toon-format/toon@4.4.0
//   TOON_MODULE=<dir>/node_modules/@toon-format/toon/dist/index.mjs \
//     node scripts/toon_reference_prompts.mjs scripts/live_test_items.json scripts/live_test_items_short.json scripts/live_test_prompts.json
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const modPath = process.env.TOON_MODULE;
if (!modPath) {
  console.error('Set TOON_MODULE to the reference encoder entry point (…/@toon-format/toon/dist/index.mjs).');
  process.exit(2);
}
const { encode, decode } = await import(pathToFileURL(path.resolve(modPath)).href);
const pkg = JSON.parse(fs.readFileSync(path.join(path.dirname(path.resolve(modPath)), '..', 'package.json'), 'utf8'));
const encoderTag = `${pkg.name}@${pkg.version}`;
const MARK = '\n\nData:\n';

for (const file of process.argv.slice(2)) {
  const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
  const cases = Array.isArray(doc) ? doc : doc.test_cases;
  let changed = 0;
  for (const tc of cases) {
    const p = tc.prompts;
    const jsonAt = p.JSON.indexOf(MARK);
    const toonAt = p.TOON.indexOf(MARK);
    if (jsonAt < 0 || toonAt < 0) throw new Error(`${file}: ${tc.id} has no Data: section`);
    const data = JSON.parse(p.JSON.slice(jsonAt + MARK.length));
    const toon = encode(data);
    if (JSON.stringify(decode(toon)) !== JSON.stringify(data)) throw new Error(`${file}: ${tc.id} reference TOON does not round-trip`);
    const next = p.TOON.slice(0, toonAt + MARK.length) + toon;
    if (next !== p.TOON) changed++;
    p.TOON = next;
  }
  if (!Array.isArray(doc)) doc.toon_encoder = encoderTag;
  fs.writeFileSync(file, JSON.stringify(doc));
  console.log(`${file}: ${cases.length} cases, ${changed} TOON prompts changed (${encoderTag})`);
}
