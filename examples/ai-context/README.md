# AI context demo

One tool response (50 server records) on its way to a model:

1. **What it costs.** The demo measures JSON and JDogo, adds the instruction a model needs to read JDogo, and prints the receipt from `jdogo.optimize()`: the format it sends, why, and the tokens saved after paying for the instruction. It checks that the text sent decodes back to the same records.
2. **An exact answer.** `jdogo.ask()` turns a counting question into an expression, computes the answer locally, names the rows it used, and checks the result with a second, independent evaluator.

No API key is needed. The model's reply is a fixed string, the kind of line a model returns for this question. Token counts are measured with `tiktoken` when it is installed and estimated otherwise; the output says which.

## Run

```bash
python3 examples/ai-context/run.py
```
