# JDogo — Format Specification & Parser Gap Analysis

**Document Version:** 2.0.0-GAP  
**Date:** November 2026  
**Auditor Role:** Principal Software Architect & Data Serialization Specialist  
**Target Focus:** Syntax evolution, delimiter collision, parser ambiguity, format versioning, and migration mechanics

---

## 1. Syntax Comparison: Evolution Across Versions

JDogo's wire format has evolved across three major revisions. The table below delineates the structural differences across these specifications:

| Grammar Component | Legacy JDogo 1.0.0 (`LEGACY`) | JDogo 2.0 Compact (`COMPACT`) | JDogo 2.0 Typed (`TYPED`) |
|---|---|---|---|
| **Magic Header** | None (implicit syntax) | Optional (`!JDOGO/2 @mode COMPACT`) | Mandatory (`!JDOGO/2 @mode TYPED`) |
| **Schema Declaration** | `#com.model.Customer#id\|name#` | `@id,name` | `@fields id:int32,name:string` |
| **Row Delimiter** | Newline (`\n`) | Newline (`\n`) | Newline (`\n`) |
| **Field Delimiter** | Pipe (`\|`) | Pipe (`\|`) | Pipe (`\|`) |
| **Record Boundaries** | Angle brackets `<val1\|val2>` | Raw line `val1\|val2` | Raw line `val1\|val2` |
| **Null Value Representation** | Empty string (ambiguous with `""`) | Tilde `~` or empty `\|\|` | Tilde `~` or `null` |
| **Empty Collection** | Unspecified / missing | `@empty[]` | `@list empty` |
| **Null Collection** | Unspecified | `@nulls[count]` | `@list nulls count=N` |
| **Scalar Primitives** | Unspecified / unsupported | Raw string `123`, `true` | `@type int32\n123` |
| **Scalar Arrays** | Unspecified / unsupported | `[item1,item2,item3]` | `@type list<string>\n[a,b]` |
| **Nested Objects** | Bracketed sub-objects `#sub#...` | Key-value `{k1=v1,k2=v2}` | Sub-bracketed or expanded |

---

## 2. Delimiter Conflicts & Escaping Ambiguities

### 2.1 The Legacy Delimiter Collapse
In JDogo 1.0.0, parsing was performed by simple `String.split("\\|")` and index-based substring operations without any character escape processing:
```java
// Legacy v1.0.0 vulnerability in com.dogo.parser.DocAnalyzer:
String[] values = data.split("\\|");
// If user input contained a pipe (e.g. "Acme | Inc"), the array shifted,
// corrupting subsequent column assignments silently or throwing ArrayIndexOutOfBoundsException.
```
Furthermore, the legacy format used `<` and `>` as record markers. If a text string contained XML, HTML, or mathematical inequalities (e.g. `<tag>` or `age > 21`), the legacy parser prematurely closed the record envelope.

### 2.2 JDogo 2.0 Lexer & Escaping Architecture
JDogo 2.0 resolved this through [`StringEscapeUtils.java`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/lexer/StringEscapeUtils.java):
- **Special Metacharacters**: Backslash (`\`), pipe (`|`), comma (`,`), colon (`:`), exclamation (`!`), and control characters (`\n`, `\r`, `\t`) are escaped with a leading `\`.
- **Lexical Scan**: The parser scans input character-by-character while maintaining an `escaped` boolean state:
  ```java
  for (int i = 0; i < len; i++) {
      char c = text.charAt(i);
      if (escaped) {
          current.append(unescapeChar(c));
          escaped = false;
      } else if (c == '\\') {
          escaped = true;
      } else if (c == delimiter) {
          tokens.add(current.toString());
          current.setLength(0);
      } else {
          current.append(c);
      }
  }
  ```

### 2.3 Remaining Ambiguities & Edge Cases
1. **Trailing Slashes**: If a malformed payload terminates with an unescaped backslash `\`, the parser must not read out-of-bounds. In JDogo 2.0, trailing escape characters are cleanly appended as literal slashes.
2. **Nested Braces in Tabular Cells**: When complex sub-objects are serialized within a compact row, they use `{key=val,key2=val2}`. If a nested string value contains commas or equal signs, it must undergo secondary escaping to prevent premature key-value splitting.
3. **Multi-line Text Fields**: While newline `\n` is the record delimiter, multiline strings within a field are serialized as the literal two-character sequence `\n`. However, if an external tool emits raw unescaped CRLF within quotes (CSV-style), JDogo’s line-based splitter will treat it as a new row unless a full streaming quote-state machine is active.

---

## 3. Parser Ambiguities & Type Inference Gaps

### 3.1 Untyped Compact Mode Inference
In `COMPACT` mode, the wire header (`@id,name,active,score`) lacks explicit type declarations. Deserialization relies on:
1. Target Java POJO / Record class structure via [`ClassIntrospector`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/reflect/ClassIntrospector.java).
2. Dynamic inference in Python/TypeScript SDKs when target type schemas are absent:
   - `"true"` / `"false"` -> `Boolean`
   - Numeric digits without decimal -> `Long` or `Integer`
   - Numeric digits with decimal -> `Double`
   - `"~"` or `""` -> `null`
   - Everything else -> `String`

**Gap / Ambiguity**: When an actual string contains `"12345"` or `"true"` (e.g., zip code or phone number), untyped dynamic deserialization in Python/TypeScript erroneously infers a numeric or boolean primitive unless target schemas or quotes are provided.
**Resolution**: The `TYPED` format (`!JDOGO/2 @mode TYPED @fields zip:string`) guarantees type preservation across language boundaries.

### 3.2 Heterogeneous Collection Inconsistencies
When a collection contains polymorphic implementations of an interface (e.g. `List<Shape>` containing `Circle` and `Rectangle`), compact tabular serialization is structurally ill-suited because each subclass possesses distinct fields.
**Current Behavior**: JDogo either serializes the intersection of fields, or falls back to JSON representation with polymorphic type annotations.
**Recommendation**: Explicit polymorphic union discrimination in schema definitions (`@union Shape = Circle | Rectangle`).

---

## 4. Format Versioning & Migration Architecture

### 4.1 Wire Format Version Negotiation
To guarantee long-term stability, JDogo 2.0 implements explicit format versioning in its magic header:
```
!JDOGO/<version> @mode <MODE> [@schema <id>] [@v <schema_version>]
```
- `!JDOGO/1`: Legacy compatibility mode (`DOC` envelope).
- `!JDOGO/2`: JDogo 2.0 specification (supporting `COMPACT`, `TYPED`, `DELTA`, and `JSON`).

### 4.2 Migration Mechanics (v1 to v2)
1. **Zero-Breaking-Change Guarantee**: The legacy format parser is preserved in module `jdogo-legacy` (`com.dogo.*` and `com.jdogo.response.*`).
2. **Auto-Detection**: [`JDogoCoreMapper`](file:///home/genius/__Z/Workspaces/Dogo_Workspace/jdogo/jdogo-core/src/main/java/com/jdogo/core/mapper/JDogoCoreMapper.java) inspects incoming wire payloads:
   - If starting with `#` and containing `<...>`, it routes to `LegacyDocCodec`.
   - If starting with `!JDOGO/2`, it parses the declared mode.
   - If starting with `@`, it routes to `CompactFormatCodec`.
   - If starting with `{` or `[`, it routes to `JsonFormatCodec`.
3. **Migration Utilities**:
   - CLI command `jdogo convert --from legacy --to compact <input>` allows one-line batch upgrading of legacy wire records.

---

## 5. Specification Gaps & Roadmap Recommendations

1. **Standard BNF Grammar Specification**: Publish a formal EBNF grammar file in `docs/specification/JDOGO_GRAMMAR.ebnf` defining tokenization, escape rules, headers, rows, and delta operations.
2. **Strict Quote Machine for Free-form Text**: Add support for optional quoted strings (`"..."`) when fields contain extensive special characters or arbitrary markdown.
3. **Streaming Frame Markers**: Standardize record separator bytes (e.g., ASCII `0x1E` Record Separator or `0x0A` Newline) for TCP socket streaming where HTTP chunk framing is absent.
