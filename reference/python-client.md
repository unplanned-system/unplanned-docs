# Python client

The package [`unplanned`](https://github.com/unplanned-system/unplanned-python). It needs Python 3.10 or newer and nothing else.
Every class and function has a docstring, and the package is typed. This page is an overview.

## Client

```python
unplanned.Client(api_key=None, base_url=None, *, timeout=30.0, retries=6, insecure=False)
```

Without arguments it reads `UNPLANNED_API_KEY` and `UNPLANNED_BASE_URL`. `insecure=True` allows a server without TLS that is not on
this computer. Do not use it over a network that you do not control.

| Method | |
|---|---|
| `info()` | What the server offers |
| `worlds(level=, domain=, task_kind=)`, `world(id)` | The worlds you may use. See [World fields](world-fields.md) |
| `start_run(world, *, model, agent=, agent_version=, attempts=, turns=, hours=, cost_usd=, mode=, task_mode=, webhook=, webhook_headers=, partner=, idempotency_key=)` | Starts a scored run and returns a `Run` |
| `run(id)`, `runs(**filters)` | One run, or all that fit, newest first |
| `agents()` | Your agents with their versions and averages |
| `failure_report(agent, version=, previous=, task_kind=)` | Why attempts failed, and what changed |
| `usage(month=)` | What your organisation used |
| `start_batch(world, *, model, copies, target=, policy=)`, `batch(id)`, `batches()` | Training batches |
| `pages(path, **query)` | Every item of any list in the API |

## Run

| Property | |
|---|---|
| `id`, `state`, `over` | The run, its [state](http/runs.md#states), and whether it has ended |
| `passed` | `True`, `False`, or `None` without a verdict |
| `scores` | The [scores](http/results.md#scores-of-an-attempt) of the latest attempt, or `None` |
| `attempts` | Every attempt with its state, reason, checks and scores |
| `reveal`, `closed`, `answer` | [How much the result tells](http/runs.md#what-a-run-tells) |
| `confirming` | What grading waits for, and until when |
| `data` | The run as the API gave it |

Properties show the run as of the last `refresh()`.

| Method | |
|---|---|
| `attach(attempt=1, timeout=1800.0)` | Waits for the world and returns a `Session`. The clock starts |
| `attach_partner(attempt=1, timeout=1800.0)` | Lets [a second agent of yours](http/sessions.md#a-second-agent) in |
| `pause(attempt=1)`, `resume(attempt=1)` | Saves the attempt's world and goes on with it later. See [Pausing](http/runs.md#pausing) |
| `wait(timeout=None)` | Waits until every attempt is graded |
| `refresh()`, `stop()` | |
| `events(attempt=1)` | The recording from its start, then live |
| `recording(attempt=1)` | The stored recording |
| `timeline(attempt=1, kind=, machine=)`, `timeline_summary(attempt=1)` | Everything on one time axis |
| `monitoring()`, `series()`, `logs()`, `traces()`, `trace(id)`, `queries()` | What was kept of the world's [monitoring](http/monitoring.md) |
| `diagnosis(attempt=1)`, `dispute(note, attempt=1)` | What was submitted, and saying that it was judged wrongly |
| `failure(attempt=1)` | Why an attempt failed, with the evidence |

## Session

An agent's way into one attempt. It holds a token for that attempt and not your API key.

| | |
|---|---|
| `task` | Everything the agent may be told |
| `command(command, cost_usd=0.0)` | One turn. Returns a `CommandResult` with `exit`, `stdout`, `stderr`, `turns`, `ended` and `shift_over` |
| `diagnose(statement, *, machines=, component=, kind=, action=, confidence=)` | Submits a diagnosis. The last one counts |
| `done(note="", cost_usd=0.0)` | Ends the work |
| `ended`, `shift_over` | Whether the session is over, and whether another shift follows |
| `ask_approval(...)`, `message(text)`, `inbox(wait=)`, `hand_over(...)` | For tasks with [somebody to talk to](http/sessions.md#working-with-others) |

## Connecting an agent

| | |
|---|---|
| `play_run(run, new_agent, parallel=4)` | Plays every attempt, each with a new agent, and waits for the grades |
| `play(session, act)` | Plays one session |
| `ChatAgent(complete)` | Makes an agent of a function that completes a list of chat messages |
| `Reply(command, cost_usd)` | A command with what the model cost |

An agent is a function from text to text, or to a `Reply`. The answer `finish` ends its work.

## Training environments

```python
unplanned.make(world, copies=1, *, spares=None, autoreset="next_step", reward=Reward(), max_turns=None, max_seconds=None,
               full_grade=False, model=..., timeout=...)
```

| | |
|---|---|
| `make` | Builds a world with copies and returns a `VectorEnv` |
| `make_single` | One copy, as an `Env` with the shape of a Gymnasium environment |
| `resume(env_id)` | Connects to one that is already running |
| `VectorEnv.reset()`, `.step(actions)` | All copies together |
| `VectorEnv.send(actions)`, `.recv(min_results=1, timeout=None)` | Each copy at its own pace. `recv` returns `StepResult`s |
| `VectorEnv.reset_copies(copies)`, `.step_copies(actions)` | Some of the copies |
| `VectorEnv.latest()` | The last answer of every copy, after `resume` |
| `VectorEnv.stats()`, `.close()` | |
| `Finish(note)`, `Tool(name, arguments)` | Actions besides a text |
| `Reward(check_share, step_cost, rule_penalty)` | A shaped reward |

A `StepResult` has `copy`, `obs`, `reward`, `terminated`, `truncated` and `info`.
`unplanned.gym` has `make_vec` and `make_env`, which return Gymnasium's own classes.

## Training packages in Python

| `unplanned.packs` | |
|---|---|
| `load(folder)` | Reads the folder of a package and compares every file with its hash |
| `make(pack, copies=1)`, `make_single(pack)` | Environments with the package's own reward and limits |

## Exceptions

`APIError`, `InfraError`, `EnvFailed` and `EnvClosed` are all `UnplannedError`. See [Errors and limits](../guides/errors-and-limits.md).
