# JDogo 2.0 TypeScript & JavaScript SDK

Ultra-high-performance, token-efficient tabular serialization and context exchange protocol for AI agents, RAG, and streaming microservices.

- **Zero dependencies**: Works out of the box in Node.js, Next.js, Vercel AI SDK, Bun, and modern browsers.
- **-68% prompt token reduction** compared to raw JSON in LLM context windows.
- **Zero-Copy Columnar Vectors**: Direct extraction into columnar arrays for Arrow, charts, or vector analytics.
- **100% Lossless Fidelity**: Exact preservation of nulls (`~`), omitted keys, numbers, and strings.

## Installation

```bash
npm install jdogo
```

## Quick Start

```typescript
import { JDogo } from "jdogo";

const data = [
  { id: 1, name: "Alice", score: 98.5, active: true },
  { id: 2, name: "Bob", score: 84.0, active: false }
];

// Encode to compact JDogo
const wire = JDogo.encode(data);
console.log(wire);
// Output:
// @id,name,score,active
// 1,Alice,98.5,true
// 2,Bob,84,false

// Decode back to objects
const decoded = JDogo.decode(wire);

// Extract zero-copy columnar vectors
const columnar = JDogo.toColumnar(wire);
console.log(columnar);
// { id: [1, 2], name: ['Alice', 'Bob'], score: [98.5, 84], active: [true, false] }
```
