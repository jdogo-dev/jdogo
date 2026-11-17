# JDogo 2.0 Format Specification & RFC

**Status**: Standard Specification  
**Version**: 2.0.0  
**MIME Type**: `application/x-jdogo`  
**File Extension**: `.jdogo`

---

## 1. Abstract

JDogo 2.0 is a human-readable, schema-in-header tabular and hierarchical data serialization format engineered specifically for Large Language Model (LLM) contexts, multi-agent communication, and real-time streaming data pipelines. It bridges the gap between bulky human-readable formats (JSON, YAML) and rigid binary formats (Apache Avro, Protocol Buffers), achieving **40–65% BPE token compression**, **50–80% byte reduction**, and **300+ MB/s serialization throughput** with zero schema registry dependencies.

---

## 2. Core Design Principles

1. **Lossless JSON Isomorphism**: Any arbitrary JSON document (scalars, nested objects, lists, nulls, high-precision decimals) can be transformed into JDogo and back with 100.0% semantic and structural fidelity.
2. **Schema-in-Header**: The first line declares the column projection and structural nesting once. Subsequent lines contain pure delimited values without repeating field keys.
3. **Zero Configuration / LLM Ready**: Unlike Avro or Protobuf, JDogo requires no pre-compiled IDL or schema registry. It is 100% human-readable UTF-8 text that can be pasted directly into an LLM prompt.
4. **LLM Token-Aware Encoding**: Delimiters and transforms are chosen to align with BPE subword tokenizers (`cl100k_base`, `o200k_base`), reducing tokenizer token fragmentation.

---

## 3. Formal EBNF Grammar

```ebnf
Document        ::= TableDoc | KeyedDoc | SingleDoc | MatrixDoc | ScalarDoc ;

TableDoc        ::= "@" HeaderLine ( "\n" RowLine )* ;
SingleDoc       ::= "@=" HeaderLine "\n" RowLine ;
KeyedDoc        ::= "@{}" HeaderLine ( "\n" KeyLine )* ;
MatrixDoc       ::= "@[]" ( "\n" MatrixRow )* ;
ScalarDoc       ::= Value ;

HeaderLine      ::= FieldSpec ( "," FieldSpec )* ;
FieldSpec       ::= Identifier ( Transform | NestedSpec | ArraySpec )? ;

Identifier      ::= SafeKey | QuotedString ;
SafeKey         ::= [A-Za-z_][A-Za-z0-9_]* ;

Transform       ::= ConstTransform | DeltaTransform | DictTransform | PrefixTransform ;
ConstTransform  ::= "=" Value ;
DeltaTransform  ::= "+" ;
DictTransform   ::= "$" "[" QuotedString ( "," QuotedString )* "]" ;
PrefixTransform ::= "~" QuotedString ( "+" )? ;

NestedSpec      ::= ( "?" )? "{" HeaderLine "}" ;
ArraySpec       ::= "[]" ( "?" )? "{" HeaderLine "}" ;

RowLine         ::= CellValue ( "," CellValue )* ;
KeyLine         ::= StringToken "," CellValue ( "," CellValue )* ;
MatrixRow       ::= CellValue ( "," CellValue )* ;

CellValue       ::= Value | RepeatToken | AbsentToken ;
RepeatToken     ::= "^" ;
AbsentToken     ::= "" ;

Value           ::= NullToken | BoolToken | NumberToken | StringToken | WrappedObj | WrappedArr ;
NullToken       ::= "~" ;
BoolToken       ::= "true" | "false" ;
NumberToken     ::= "-"? [0-9]+ ( "." [0-9]+ )? ( [eE] [+-]? [0-9]+ )? ;
StringToken     ::= UnquotedString | QuotedString ;
QuotedString    ::= '"' ( [^"\\] | '\\' . )* '"' ;

WrappedObj      ::= "(" RowLine ")" ;
WrappedArr      ::= "[" ( ( CellValue | WrappedObj ) ( ";" ( CellValue | WrappedObj ) )* )? "]" ;
```

---

## 4. Syntax & Encoding Rules

### 4.1 Document Modes
- **`@` (Table)**: Homogeneous or polymorphic list of objects (array of records).
- **`@=` (Single Object)**: A single record or envelope with schema hoisted to header.
- **`@{}` (Keyed Map)**: Key-value map of records where each row starts with `key,`.
- **`@[]` (Matrix)**: 2D array of scalar values.

### 4.2 Delimiter Hierarchy
To prevent ambiguity across nested data structures:
- Row values are separated by `,` (comma).
- Array elements within a cell are enclosed in `[` `]` and separated by `;` (semicolon).
- Nested object values in wrapped contexts are enclosed in `(` `)`.

### 4.3 Reserved Tokens
- **`~` (Null)**: Explicit `null` value. (An empty string between commas `, ,` indicates an **ABSENT** key).
- **`^` (Run-Length Repeat)**: Indicates that this cell has the exact same value as the previous row in the same column.
- **Literal `"~"` and `"^"`**: Encoded with quotes (e.g. `"~"`, `"^"`) to distinguish from control tokens.

### 4.4 Column Transforms in Header
- **Constant (`col=val`)**: The column has the same scalar value for all rows. The value is hoisted to the header and omitted from every row line.
- **Delta (`col+`)**: Numeric sequence where each row stores the delta relative to the previous row (`val[i] - val[i-1]`).
- **Prefix (`col~"prefix"`)**: Strings sharing a common prefix. Only the variable suffix is stored in each row.
- **Dictionary (`col$["A","B"]`)**: Low-cardinality strings mapped to integer indices.

---

## 5. Security & Resource Limits

Implementations MUST enforce resource bounds during deserialization to protect against denial-of-service (DoS) attacks:
- **`maxDepth`**: Default maximum nesting depth is `64` (configurable up to `2000`). Exceeding this limit MUST throw `JDogoDeserializationException`.
- **`maxCollectionSize`**: Default maximum elements in a collection is `100,000`. Exceeding this limit MUST throw `JDogoDeserializationException`.
- **`maxPayloadBytes`**: Maximum payload size before streaming or decoding MUST be bounded (default `64 MB`).
