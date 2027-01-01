# Training

A batch is one broken world, saved and copied many times and played over and over. The
[Python client](../../guides/training.md) does all of this for you.

## Batches

`POST /v1/batches` (scope `run`):

```json
{"task": "T-EXAMPLE", "model": "your-model", "policy": "remote", "copies": 50, "target": 1000}
```

| Field | |
|---|---|
| `task`, `model`, `copies` | Required |
| `policy` | `remote`: your trainer picks the commands. Default: `training.default_policy` of [`/v1/info`](tasks.md#get-v1info) |
| `target` | Attempts in all. Default: 20 for each copy |

The answer has `id`, `state` (`queued`, `running`, `done`, `stopped`, `error`), `copies`, `spares`, `done`, `reward` (up to 500 readings, oldest first),
`reset_ms`, `scores` and the times. A batch stops when the plan's machine hours run out.

`GET /v1/batches`, `GET /v1/batches/{id}`, and `POST /v1/batches/{id}/stop` (scope `run`).

Only worlds with `training` `true` can be used. Others answer `422`.

## Environments

An environment is the running side of a batch, with the same id. Opening one makes a batch.

| Request | |
|---|---|
| `POST /v1/train/envs` | Opens one. `202` while it is prepared |
| `GET /v1/train/envs` | All of them |
| `GET /v1/train/envs/{id}?wait=25s` | One. With `wait`, answers when it is ready or closed |
| `DELETE /v1/train/envs/{id}` | Closes it and deletes its copies. `202` |
| `GET /v1/train/envs/{id}/copies` | `copy`, `seq`, `done` and `n` of each copy, to go on where another trainer stopped |
| `POST /v1/train/envs/{id}/step?wait=30s` | Hands in operations and waits for their answers |
| `POST /v1/train/envs/{id}/ops` | Hands in operations, and answers `202` at once |
| `GET /v1/train/envs/{id}/results?after=0&min=1&wait=30s` | Answers newer than `after`. `stream=1` sends one JSON object a line and stays open |

Reading needs the scope `read`, and the rest `run`. `wait` is at most a minute.

Fields for opening one:

| Field | |
|---|---|
| `world`, `copies` | Required |
| `spares` | Clean copies kept ready. Default: a tenth of `copies`. -1 for none |
| `autoreset` | `next_step` (default), `same_step` or `disabled` |
| `max_turns`, `max_seconds` | Limits of an episode. Default: the world's |
| `reward` | `shaped`, `check_share`, `step_cost`, `rule_penalty`. Default: 1 for a pass, else 0 |
| `grade` | `full`, `max_wait_seconds`, `full_every`, `all_checks`. By default, checks that wait for minutes are skipped |
| `trace_every` | Record one episode in this many |
| `model`, `target` | Labels for the dashboard |
| `request_id` | Your own id, so that a repeated request makes one environment |

`state` is `preparing`, `ready`, `closing`, `closed` or `failed`. An environment that nobody uses for 15 minutes closes by itself.

## Operations

Each copy counts its operations from `seq` 1 and has at most one at a time. Sending the same one again is safe and never runs it twice.

```json
{"ops": [
  {"copy": 0, "seq": 1, "kind": "reset"},
  {"copy": 1, "seq": 4, "kind": "step", "command": "df -h"},
  {"copy": 2, "seq": 9, "kind": "step", "finish": true}
]}
```

Instead of `command` an operation can have `tool` and `arguments`, with the names of the [MCP server's tools](sessions.md#tool-mode).

`step` answers `results`, `pending` (copies that are still at work) and `rejected`. Send the same body again to wait for those pending. A result:

```json
{
  "n": 3, "seq": 9, "copy": 2, "episode": "...",
  "obs": {"text": "...", "turn": 8, "turns_left": 52, "seconds_left": 3100.5},
  "reward": 1, "terminated": true, "truncated": false,
  "info": {"success": true, "checks": [{"name": "Check 1", "state": "pass"}], "short_grade": true, "episode_return": 1, "episode_steps": 8}
}
```

`info.infra_error` means that the platform failed: leave the episode out of training. A result with `error` has a `code`: `needs_reset`, `no_copy`, `closed` or
`failed`.

## Signals

`info.signals` has numbers to build a reward from. What is missing was not measured, which is not the same as bad.

| Field | |
|---|---|
| `turns`, `seconds` | With every step |
| `probe` | `passing` of `of`: checks that failed in the broken world and pass now. With the last step, and for some worlds in between |
| `harms` | What was made worse, one entry for each finding, with the names of the [safety score](../../concepts/scores.md#safety) |
| `diagnosis` | The score of the **first** diagnosis of the episode. With the last step |
| `passed` | With the last step |
| `held` | Whether the repair lasted. Only if the episode was graded with its waits |

Keep these numbers out of what the agent reads.

## Errors

Errors of `/v1/train` have `code` and `message`.

| Status | `code` |
|---|---|
| 400 | `bad_request` |
| 401, 403 | `unauthorized`, `forbidden` |
| 402 | `over_quota` |
| 404 | `no_world`, `no_env` |
| 409 | `preparing` (try again), `request_id_used` |
| 410 | `closing`, `closed`, `failed` |
| 413 | `too_large` |
| 422 | `not_trainable`, `invalid` |
| 429 | `no_room` |
| 500, 503 | `internal`, `closing` |
