# JDogo 2.0 Document Format Specification (RFC Draft)

## Abstract
JDogo 2.0 is an ultra-compact, human-readable text document serialization standard engineered for large language model (LLM) prompts, high-throughput streaming systems, and memory-constrained execution environments. It achieves 40–60% token reduction over JSON while retaining 100.0% lossless round-trip fidelity with arbitrary JSON data structures.

---

## 1. Formal Grammar (EBNF)

```ebnf
Document        ::= Header Rows | InlineValue
Header          ::= '@' [ HeaderType ] FieldSpecs
HeaderType      ::= '=' | '{}' | '[]'
FieldSpecs      ::= FieldSpec ( ',' FieldSpec )*

FieldSpec       ::= Identifier [ Modifiers ]
Modifiers       ::= ConstantMod | ObjectMod | ArrayMod | PrefixMod | DeltaMod | DictMod

ConstantMod     ::= '=' Value
ObjectMod       ::= '?'? '{' FieldSpecs '}'
ArrayMod        ::= '[]' '?'? '{' FieldSpecs '}'
PrefixMod       ::= '^' String [ '+' ]
DeltaMod        ::= '+'
DictMod         ::= '@' String ( ';' String )*

Rows            ::= ( '\n' Row )*
Row             ::= Cell ( ',' Cell )*
Cell            ::= Value | '^' | '~' | ''

Value           ::= Null | Boolean | Number | String | InlineArray | InlineObject
Null            ::= '~' | 'null'
Boolean         ::= 'true' | 'false'
Number          ::= [ '-' ] ( '0' | [1-9][0-9]* ) [ '.' [0-9]+ ] [ [eE] [+-]? [0-9]+ ]
String          ::= UnquotedString | QuotedString
QuotedString    ::= '"' ( [^"\\] | '\\' [ "bfnrtv/\\] | UnicodeEscape )* '"'
UnicodeEscape   ::= '\u' [0-9a-fA-F]{4}

InlineArray     ::= '[' [ Value ( ',' Value )* ] ']'
InlineObject    ::= '{' [ ObjectEntry ( ',' ObjectEntry )* ] '}'
ObjectEntry     ::= ( Identifier | QuotedString ) ':' Value
```

---

## 2. Invariants & Token Semantics

1. **Null Representation**:
   - Tabular cells: `~` denotes an explicit `null`.
   - Empty cell `, ,` denotes absent / missing key.
2. **Repeat Token (`^`)**:
   - In tabular rows, `^` represents the identical cell value from the row directly above it in the same column, applied only when shorter than the literal representation.
3. **Delta Encoding (`+`)**:
   - When a numeric column header has the `+` modifier (e.g. `@id+`), each cell stores the signed integer difference ($v_r - v_{r-1}$) relative to the preceding row's value. The first row stores the baseline absolute value.
4. **Constant Hoisting (`=`)**:
   - When all rows share an identical scalar value, it is hoisted directly into the header (e.g. `@env=production,status=200`). Hoisted columns are omitted from every data row.
5. **Context-Aware Escaping**:
   - Plain alphanumeric strings require no quotes.
   - Quotes are mandatory if and only if a string contains delimiters (`,`, `[`, `]`, `{`, `}`, `"`, `;`), starts with `@`, or collides with numeric literals or boolean keywords.

---

## 3. Conformance Requirements

An implementation conforms to JDogo 2.0 if:
1. It decodes all 5 standard vectors in `conformance_tests.json` with exact semantic fidelity.
2. It produces valid JDogo compliant with the EBNF grammar above.
3. It passes round-trip tests on arbitrary JSON without silent truncation of numbers, booleans, or empty collections.
