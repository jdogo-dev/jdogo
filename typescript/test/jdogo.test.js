const assert = require("assert");
const { JDogo } = require("../jdogo");

console.log("Running TypeScript/Node JDogo test suite...");

// 1. Tabular roundtrip
const dataset = [
  { id: 1, name: "Alice", score: 98.5, active: true },
  { id: 2, name: "Bob", score: 84.0, active: false }
];
const encoded = JDogo.encode(dataset);
assert(encoded.startsWith("@id,name,score,active"));
const decoded = JDogo.decode(encoded);
assert.strictEqual(decoded.length, 2);
assert.strictEqual(decoded[0].name, "Alice");
assert.strictEqual(decoded[0].score, 98.5);
assert.strictEqual(decoded[1].active, false);

// 2. Escaping and quoted commas
const escaped = [{ text: "Hello, world!", desc: "Line1\nLine2", quote: "a \"quoted\" word" }];
const encEscaped = JDogo.encode(escaped);
const decEscaped = JDogo.decode(encEscaped);
assert.strictEqual(decEscaped[0].text, "Hello, world!");
assert.strictEqual(decEscaped[0].desc, "Line1\nLine2");
assert.strictEqual(decEscaped[0].quote, "a \"quoted\" word");

// 3. Columnar Extraction
const col = JDogo.toColumnar(encoded);
assert.deepStrictEqual(col.id, [1, 2]);
assert.deepStrictEqual(col.name, ["Alice", "Bob"]);
assert.deepStrictEqual(col.score, [98.5, 84]);

console.log("All TypeScript / Node.js test cases PASSED!");
