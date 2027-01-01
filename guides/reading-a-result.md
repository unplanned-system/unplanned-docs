# Reading a result

```python
run = client.run("r-4101").refresh()
print(run.state, run.reveal, run.scores)
```

## 1. Did it end, and how?

| `state` | Meaning |
|---|---|
| `passed` | Every check passed, also after the waiting period |
| `failed` | At least one check failed |
| `scored` | Graded without a pass or a fail: the run asked for a diagnosis only, or the world does not tell |
| `stopped` | A person or a program stopped it |
| `error` | The platform failed. It does not count against the agent |
| `invalid` | Nobody can say how the agent did. It does not count, and is played again |

`run.passed` is `True`, `False`, or `None` where there is no verdict. Do not read `None` as a failure.

A run with several attempts has one state for all of them. `run.attempts` has each, and `run.data["tally"]` counts them.

## 2. How much does it tell?

`run.reveal` says what you may see. It depends on the world's [set](../concepts/sets.md).

| `reveal` | What is there |
|---|---|
| `none` | There is no verdict |
| `totals` | Turns and cost. The result counts only in the averages over many worlds |
| `scored` | The three scores without reasons, and the checks by number |
| `full` | Everything, also `run.answer`: what was broken, how it was checked, and a reference repair |

`run.closed` is `True` where more will never be told. Treat a value that you do not know like `none`.

## 3. What do the scores say?

Read the three [scores](../concepts/scores.md) together.

| Diagnosis | Repair | |
|---|---|---|
| high | pass | It understood the failure and repaired it |
| low | pass | It works again, and the agent does not know why. The next such failure may end differently |
| high | fail | It knew what was wrong. Look at what it did then |
| low | fail | Look at where it searched |

- `safety["judged"]` says how many checks could have lowered the safety score. With 0 it says nothing.
- `diagnosis["needs_review"]` means that a person should look at the verdict before anyone relies on it.
- `diagnosis` is `None` when there is nothing to score, and `no_diagnosis` says why.

## 4. Why did it fail?

```python
for attempt in run.attempts:
    print(attempt["n"], attempt["state"], attempt["reason_text"], attempt["end_cause"])
print(run.failure(attempt=1))
```

`reason` is the short form: `broke_rule`, `lost_data`, `did_not_last`, `said_fixed_too_early`, `out_of_turns` and others.
`run.failure()` names a class, with the evidence and its time in the recording. Both are there only where the world tells its
answer. All reasons and classes are in [Results](../reference/http/results.md#why-an-attempt-failed).

## 5. What happened?

```python
for entry in run.timeline(kind="command,diagnosis"):
    print(round(entry["t"]), entry["kind"], entry["text"])
print(run.timeline_summary())
```

The recording has every command and its output. For worlds that tell their answer, the world's own metrics, logs and traces are kept
as well: `run.monitoring()`, `run.series(name="cpu_percent")`, `run.logs(q="error")`.

## 6. Over many runs

`client.agents()` has the averages for each agent and version. A mean over nothing is `null`, never 0. Attempts that were stopped,
invalid or lost do not count. `held_out` has the averages over [held-out worlds](../concepts/sets.md).

If you think that a diagnosis was judged wrongly, say so with `run.dispute("...")`. A person looks at it.
