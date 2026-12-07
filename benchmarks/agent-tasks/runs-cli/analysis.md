Regraded with the current scorer: 3 runs changed.

576 task runs; compared: 576; left out: 0 errors, 0 bypasses

| Model | Tier | Format | Solved | Input tokens | Tool-output tokens | Results rewritten |
|---|---|---|---|---|---|---|
| agy-gemini-4-neon | A | JSON | 48/48 | 3,044,139 | 275,928 | 0 |
| agy-gemini-4-neon | A | minified JSON | 48/48 | 2,954,663 | 194,615 | 25 |
| agy-gemini-4-neon | A | TOON | 48/48 | 2,859,928 | 186,414 | 26 |
| agy-gemini-4-neon | A | JDogo | 48/48 | 2,456,837 | 142,581 | 26 |
| claude-sonnet | A | JSON | 47/48 | 6,473,487 | 219,091 | 0 |
| claude-sonnet | A | minified JSON | 46/48 | 6,222,219 | 181,902 | 16 |
| claude-sonnet | A | TOON | 46/48 | 5,935,188 | 166,476 | 17 |
| claude-sonnet | A | JDogo | 48/48 | 6,011,691 | 135,688 | 16 |
| codex | A | JSON | 48/48 | 2,977,251 | 267,657 | 0 |
| codex | A | minified JSON | 48/48 | 2,970,678 | 187,259 | 24 |
| codex | A | TOON | 48/48 | 2,915,861 | 194,586 | 27 |
| codex | A | JDogo | 48/48 | 3,030,194 | 147,604 | 27 |
| **all** |  | JSON | 143/144 | 12,494,877 | 762,676 | 0 |
| **all** |  | minified JSON | 142/144 | 12,147,560 | 563,776 | 65 |
| **all** |  | TOON | 142/144 | 11,710,977 | 547,476 | 70 |
| **all** |  | JDogo | 144/144 | 11,498,722 | 425,873 | 69 |

All models

| JDogo against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy, points (95% CI) | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|---|---|---|---|---|
| JSON | 144 | 144 / 143 | 1 / 0 | 1.000 | +0.7 (-0.7 to +2.1) | -8.0% (-12.4 to -3.3) | -44.2% |
| minified JSON | 144 | 144 / 142 | 2 / 0 | 0.500 | +1.4 (-0.5 to +3.3) | -5.3% (-10.0 to -0.7) | -24.5% |
| TOON | 144 | 144 / 142 | 2 / 0 | 0.500 | +1.4 (-0.5 to +3.3) | -1.8% (-6.0 to +2.8) | -22.2% |

Tier A

| JDogo against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy, points (95% CI) | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|---|---|---|---|---|
| JSON | 144 | 144 / 143 | 1 / 0 | 1.000 | +0.7 (-0.7 to +2.1) | -8.0% (-12.4 to -3.3) | -44.2% |
| minified JSON | 144 | 144 / 142 | 2 / 0 | 0.500 | +1.4 (-0.5 to +3.3) | -5.3% (-10.0 to -0.7) | -24.5% |
| TOON | 144 | 144 / 142 | 2 / 0 | 0.500 | +1.4 (-0.5 to +3.3) | -1.8% (-6.0 to +2.8) | -22.2% |

Tier B

| JDogo against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy, points (95% CI) | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|---|---|---|---|---|

Tier C

| JDogo against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy, points (95% CI) | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|---|---|---|---|---|

Only pairs where every format was applied (a result big enough and whole)

| JDogo against | Pairs | Solved JDogo / other | Only JDogo / only other | McNemar p | Accuracy, points (95% CI) | Input tokens (95% CI) | Tool-output tokens |
|---|---|---|---|---|---|---|---|
| JSON | 62 | 62 / 62 | 0 / 0 | 1.000 | +0.0 (+0.0 to +0.0) | -14.5% (-20.4 to -8.8) | -48.9% |
| minified JSON | 62 | 62 / 62 | 0 / 0 | 1.000 | +0.0 (+0.0 to +0.0) | -10.7% (-15.8 to -5.6) | -25.5% |
| TOON | 62 | 62 / 62 | 0 / 0 | 1.000 | +0.0 (+0.0 to +0.0) | -7.9% (-14.7 to +0.3) | -25.3% |
