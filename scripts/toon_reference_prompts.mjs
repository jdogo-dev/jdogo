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
const DATA = 'Data:\n';
const QUESTION = '\n\nQuestion: ';

// Prompts are laid out as [instruction\n\n]Data:\n<payload>\n\nQuestion: <question>.
function split(prompt, id) {
  const d = prompt.indexOf(DATA);
  const q = prompt.lastIndexOf(QUESTION);
  if (d < 0 || q < 0 || q < d) throw new Error(`${id}: prompt is not in the Data/Question layout`);
  return { head: prompt.slice(0, d + DATA.length), payload: prompt.slice(d + DATA.length, q), tail: prompt.slice(q) };
}

for (const file of process.argv.slice(2)) {
  const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
  const cases = Array.isArray(doc) ? doc : doc.test_cases;
  let changed = 0;
  for (const tc of cases) {
    const p = tc.prompts;
    const data = JSON.parse(split(p.JSON, tc.id).payload);
    const toon = encode(data);
    if (JSON.stringify(decode(toon)) !== JSON.stringify(data)) throw new Error(`${file}: ${tc.id} reference TOON does not round-trip`);
    const t = split(p.TOON, tc.id);
    const next = t.head + toon + t.tail;
    if (next !== p.TOON) changed++;
    p.TOON = next;
  }
  if (!Array.isArray(doc)) doc.toon_encoder = encoderTag;
  fs.writeFileSync(file, JSON.stringify(doc));
  console.log(`${file}: ${cases.length} cases, ${changed} TOON prompts changed (${encoderTag})`);
}
