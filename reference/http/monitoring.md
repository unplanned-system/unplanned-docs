# Monitoring

What happened in an attempt, and what the world's own monitoring saw. Points for charts are `[time, value]`, with the time in milliseconds since 1970. A
value is `null` where nothing was measured; leave a gap there.

What is [kept back](runs.md#what-a-run-tells) is missing from every answer here. For a world that does not tell its answer, you get what the agent itself did and
saw.

## Timeline

`GET /v1/runs/{id}/attempts/{n}/timeline` has everything that is known about an attempt on one time axis, oldest first. It works while the attempt is live.

| Parameter | |
|---|---|
| `kind` | A comma-separated choice |
| `machine` | Comma-separated names of machines |
| `limit`, `cursor` | 1 to 1000, default 200 |

| Field | |
|---|---|
| `data` | Entries with `id`, `at`, `t` (seconds since `zero`), `kind`, `machine`, `turn`, `text`, `data` and `output` |
| `zero` | When building began |
| `machines` | Every machine that appears |
| `summary` | `counts` of each kind, and the seconds to the first command, the first change and the submission. The first change is a guess from the text of the commands |
| `traffic` | How requests to the world did, in steps of some seconds. `null` if it was not measured |

Kinds are those of [the recording](runs.md#the-recording), with `query` for requests in tool mode and `recheck` for checks that were made again. A command's entry has its
output in `output`, up to 16 KB.

A `connection` entry has `seen`: `gateway` for what the platform itself carried or refused, and `command` for what was read from the text of a command. Connections that
programs inside the world open are not recorded.

## What was kept

When an attempt has been graded, the metrics, logs, alerts and traces of its time span are copied out of the world. Nothing is kept for attempts that were stopped, or for
training.

`GET /v1/runs/{id}/attempts/{n}/monitoring`

| `state` | |
|---|---|
| `ready` | There is something to show |
| `pending`, `collecting` | The attempt has not ended, or the copy is being made |
| `withheld` | [Kept back](runs.md#what-a-run-tells) |
| `none` | Nothing was kept. `reason` says why |
| `failed` | The world's monitoring did not answer |
| `expired` | It has been deleted, for its age or for room |

| Field | |
|---|---|
| `from`, `to`, `step_seconds` | The time span, and the distance between points |
| `series` | `id`, `name`, `title`, `unit`, `machine`, `labels`, `query`, `min`, `max`, `last` |
| `streams` | Logs: `id`, `machine`, `unit`, `level`, `lines`, `bytes`, `truncated` |
| `alerts` | `name`, `severity`, `machine`, `labels`, `state`, `started_at`, `ended_at` |
| `problems` | Parts that could not be copied, in words |
| `expires_at` | When it is deleted. See [Limits](account.md#limits) |

Standard series: `up`, `cpu_percent`, `memory_percent`, `disk_percent`, `load1`, `disk_busy_percent`, `disk_read_bytes`, `disk_write_bytes`, `network_receive_bytes`,
`network_transmit_bytes` and `failed_units`.

For each attempt at most 720 points a series, 600 series, 200 streams, 2 MB a stream and 24 MB in all are kept. A stream that is too long keeps its newest lines.

## Metrics

`GET .../monitoring/series` with `name` and `machine`, or `id`, each a comma-separated choice, at most 100 series at once. `from` and `to` narrow the time, and `points` (10 to
1000, default 300) is the most for each series.

## Logs

`GET .../monitoring/logs` with `stream`, or `machine`, `unit` and `level`; `from`, `to`; `q`, a text that a line must contain; and `limit`, `cursor`. Lines of all streams come
together, oldest first. `matched` counts all that fit.

## Traces

`GET .../monitoring/traces` with `service`, `operation`, `error`, `from`, `to`, `limit`, `cursor`. `instrumented` is `false` if the system sends no traces.
`GET .../monitoring/traces/{id}` is one trace, with its spans as a tree.

## Queries of the agent

`GET .../monitoring/queries` has what the agent asked the world's monitoring in [tool mode](sessions.md#tool-mode): `tool`, `type`, `query`, `from`, `to`, `status`, and the `series` that it
touches. It works in every state and while the run is live.
