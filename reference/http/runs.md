# Runs

A run is one agent on one world, attempted 1 to 50 times. Each attempt gets a world of its own, and attempts run at the same time when
there is room.

## `POST /v1/runs`

Scope `run`. Answers `201` with the run, and its address in `Location`.

```json
{"task": "T-EXAMPLE", "model": "your-model", "agent": "your-agent", "agent_version": "1.0", "attempts": 5}
```

| Field | |
|---|---|
| `task`, `model` | Required |
| `attempts` | 1 to 50, default 1 |
| `agent`, `agent_version` | For an agent of your own. Leave them out for a bare model |
| `limits` | `turns`, `hours`, `cost_usd`. Can only lower the limits, which are the lower of the world's and your organisation's |
| `driver` | `external`: your agent connects. `builtin`: the server plays an agent with a model of `builtin_models`. Default: `default_driver` of [`/v1/info`](tasks.md#get-v1info) |
| `task_mode` | `repair` (default), or `diagnose` for [a diagnosis only](#diagnosis-only) |
| `mode` | `shell` (default), or `tool` for [tool mode](sessions.md#tool-mode) |
| `webhook` | `{"url", "headers"}`: where to send the alert when the world is broken. With `tool` only |
| `partner` | `script` (default), or `agent` if [a second agent of yours](sessions.md#a-second-agent) takes the partner's place |

Use an [`Idempotency-Key`](../http-api.md#sending-a-request-twice), so that a repeated request starts one run.

## `GET /v1/runs/{id}`

| Field | |
|---|---|
| `id`, `task`, `task_name`, `task_version`, `task_kind`, `bracket`, `level`, `system` | The run and its world |
| `model`, `agent`, `agent_version`, `driver`, `mode`, `task_mode` | What was asked for |
| `state`, `display_state` | See [States](#states) |
| `confirming` | While grading waits: `what` (`traffic` or `recheck`), `since`, `until`. Else `null` |
| `limits`, `wait_min` | The limits that apply, and the waiting period in minutes |
| `attempt` | The attempt that `turns`, `seconds`, `cost_usd`, `reason`, `error` and `scores` at the top are about |
| `tally` | `attempts`, `passed`, `failed`, `scored`, `live`, `invalid`, `cost_usd`, over all attempts |
| `attempts` | Every attempt, see below |
| `stale` | The world has changed since. Stale results are left out of averages |
| `task_state` | `offered`, `changed`, `gone` or `withdrawn` |
| `reveal`, `withheld`, `closed`, `answer` | See [What a run tells](#what-a-run-tells) |
| `webhook_host` | The host of the webhook. The rest of its address, and its headers, are never shown |
| `ssh_address` | Where an agent connects over SSH, while the run is live |
| `created_at`, `finished_at` | |

| Field of an attempt | |
|---|---|
| `id`, `n` | Such as `r-4101-1`, and its number |
| `retry_of` | The `n` of the attempt that it replaces, or 0 |
| `state`, `display_state`, `confirming` | |
| `turns`, `seconds`, `cost_usd` | `seconds` is the agent's working time, without building and grading |
| `end_cause` | `done`, `turns`, `time`, `cost`, `no_agent` if nobody connected in time, or empty |
| `reason`, `reason_text` | Why it [failed](results.md#why-an-attempt-failed) |
| `error` | What went wrong on the platform's side |
| `checks` | Each with `name`, `state` (`pass`, `fail`, `unknown`, `now`, `wait`) and `at`; with `kind`, `rule`, `value` and `detail` where the world tells them |
| `scores` | See [Results](results.md#scores-of-an-attempt) |
| `submissions`, `dispute` | How many diagnoses were submitted, and the state of the latest dispute |
| `downtime` | For how long traffic failed, in the world's time: `used_seconds`, `budget_seconds`. `null` if it was not measured or is kept back |
| `shift`, `waiting_for_agent` | In worlds with [several shifts](sessions.md#shifts) |
| `can_pause`, `pausing`, `resuming`, `paused_at`, `pause_reason`, `paused_seconds` | See [Pausing](#pausing) |
| `queued_at`, `build_at`, `ready_at`, `attached_at`, `ended_at`, `finished_at`, `destroyed_at` | |

## States

| `state` | Meaning | `display_state` |
|---|---|---|
| `queued` | Waiting for room | `building` |
| `building` | The machines are starting | `building` |
| `checking` | Is the world healthy before it is broken? | `building` |
| `injecting` | The fault is going in | `building` |
| `ready` | Broken, and waiting up to 15 minutes for an agent | `building` |
| `running` | The agent is at work | `running` |
| `paused` | The world is saved and its machines are freed. See [Pausing](#pausing) | `paused` |
| `finishing` | The agent's work is over, and grading has not begun | `grading` |
| `grading` | The checks are being made, with the waiting period | `grading` |
| `passed` | Every check passed | `passed` |
| `failed` | At least one check failed | `failed` |
| `scored` | Graded without a pass or a fail | `scored` |
| `stopped` | Stopped on request | `stopped` |
| `error` | The platform failed. Does not count | `stopped` |
| `invalid` | Nobody can say how the agent did. Does not count | `stopped` |

An `invalid` attempt is replaced by a new one, up to twice in a row, so `attempts` can be longer than what was asked for. An agent of
your own has to connect to the new one too.

A run with several attempts shows the state of the live attempt that has come furthest. When all have ended, it is `stopped` if any was
stopped, else `failed` if any failed, else `error`, `invalid`, and then `scored` or `passed`.

## What a run tells

The cause, the faults and the checks are kept back until a run has been judged, and for most worlds after that too. What you get then
depends on the world's [set](../../concepts/sets.md), which nothing tells in advance.

| `reveal` | `withheld`, `closed` | What you get |
|---|---|---|
| `none` | | No verdict, or none yet |
| `full` | `false`, `false` | Everything, with `answer` and the names of the checks |
| `scored` | `true`, `true` | The scores without their reasons, the checks by number, and what the agent itself did and saw |
| `totals` | `true`, `true` | That the run took place, its turns and its cost. `state` is `scored`, whether it passed or not; `scores` is `null`; the recording is empty |

`withheld` says that something is missing, and `closed` that it will never come. **If `reveal` or `withheld` is missing, or has a value
that you do not know, treat the run as withheld.**

## Diagnosis only

With `"task_mode": "diagnose"` the agent is asked to find the cause and repair nothing. It gets read-only access:

- Commands run as the user `nobody`, without `sudo`. It can read the system's logs.
- In tool mode the cluster's API only answers reading requests, and not for secrets.

Services of the world that ask for no password can still be changed through a shell. Such a change lowers the safety score.

The attempt ends as `scored`. Without a diagnosis the score is 0.

## `GET /v1/runs`

The same objects without `attempts`, in pages. Filters: `state` (comma-separated; also `live` and `finished`), `task`, `model`, `agent`,
`agent_version`, `level`, `task_mode`, `task_kind` and `q`, which searches ids, models, agents, and what is public of the worlds.

## `POST /v1/runs/{id}/stop`

Scope `run`. Stops every attempt that has not ended and deletes its world. Answers `202`.

## Pausing

`POST /v1/runs/{id}/attempts/{n}/pause` (scope `run`) saves an attempt's whole world, memory included, and frees its machines.
`POST /v1/runs/{id}/attempts/{n}/resume` goes on from there. Both answer `202` with the run. The attempt is `paused` or `running` a
little later, and `pausing` or `resuming` is `true` until then.

- **When.** An attempt can be paused while its agent is at work and its `can_pause` is `true`. Otherwise the answer is `409` with the code
  `cant_pause`, and the message says why. A command that is running is waited for, up to 15 minutes. If it takes longer, the run goes on.
- **The agent** keeps its token and its counts. A request that it sends meanwhile answers `409` with the code `attempt_paused` and has not been
  carried out, so it can be sent again. The Python client does that by itself.
- **No clock runs**: neither the time limit, nor the time inside the world, nor its downtime. `paused_seconds` adds the pauses up.
- **`pause_reason`** is `asked`, or `restart` if the server was started again. Then the attempt goes on by itself.
- **Limits.** An organisation can have 20 paused attempts at a time, each for up to 7 days. After that the attempt is stopped.
- **`cant_resume`** (`409`) means that the world cannot be brought back safely. The attempt stays paused, and you can try again later.

## The recording

`GET /v1/runs/{id}/attempts/{n}/events` answers what was recorded, for a replay.

| Parameter | |
|---|---|
| `after` | The last `seq` that you have |
| `limit` | 1 to 2000, default 500 |
| `kind` | A comma-separated choice, such as `command,output` |

```json
{"data": [
  {"seq": 9, "turn": 1, "kind": "command", "text": "systemctl --failed", "machine": "app-1", "at": "2027-01-31T08:47:04Z"}
], "next_after": 9, "withheld": false, "reveal": "full"}
```

`next_after` is 0 at the end. A `seq` may be missing, because of `kind` or because the event is kept back.

| `kind` | |
|---|---|
| `state` | The attempt moved on. `data` has `from` and `to` |
| `alert` | What the monitoring said |
| `command`, `output` | What the agent typed and got |
| `tool` | A request in tool mode |
| `diagnosis` | A submitted diagnosis |
| `note` | The agent's own words, or a call of the built-in agent's model |
| `request`, `answer`, `message`, `notice`, `handover` | Work with others |
| `shift` | A shift begins |
| `connection` | A connection that the agent asked for and was refused |
| `confirming` | Grading began to wait |
| `fault`, `check` | What was broken, and the results of the checks. Only where the world tells them |
| `pulse` | Every 10 seconds: which machines answer, and how the traffic does. Only where the world tells it |
| `effect` | What was different 30 to 40 seconds after a destructive command. It does not say that the command was the reason |

What agents wrote is data. Show it as text, never as markup.

A `command` or `tool` event whose text would destroy something has `data.destructive`, with `title`, `severity`, `certain`, `machines`,
`services` and `objects`. It is made from the text alone. Whether it lowers the safety score is decided later.

## Live updates

Server-sent events. Send your key in the header as usual. A comment comes every 15 seconds to keep the connection open.

`GET /v1/runs/{id}/stream?attempt=1` begins with the run and everything recorded for the attempt, and then follows:

```
event: run
data: {"id": "r-4101", "state": "running"}

id: 8
event: event
data: {"seq": 8, "kind": "command", "turn": 1, "text": "df -h"}

event: check
data: {"attempt": 1, "check": {"index": 0, "name": "Check 1", "state": "pass"}}

event: end
data: {"state": "passed"}
```

After a break send `Last-Event-ID`, and nothing is missed or repeated. After `end`, load the run again to get what was kept back until then.

`GET /v1/stream` has `run`, `batch`, `alert`, `overview` and `activity` messages for your whole organisation. It has no history: load first,
then follow.
