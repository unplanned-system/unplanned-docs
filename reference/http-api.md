# HTTP API

Everything in Unplanned is available over HTTP with JSON. The [Python client](python-client.md) covers most of it.

| | |
|---|---|
| Base address | `https://api.unplanned.systems` |
| Version | `/v1` |
| Authentication | `Authorization: Bearer <key>`. See [Authentication](../guides/authentication.md) |

## Endpoints

| Page | What it covers |
|---|---|
| [Tasks and models](http/tasks.md) | `/v1/info`, `/v1/tasks`, `/v1/models` |
| [Runs](http/runs.md) | `/v1/runs`, its states, the recording, and live updates |
| [Sessions](http/sessions.md) | Connecting an agent, commands, diagnoses, tool mode, SSH and signed alerts |
| [Results](http/results.md) | Scores, failure analysis, disputes, averages and reports |
| [Training](http/training.md) | `/v1/batches`, `/v1/train` |
| [Monitoring](http/monitoring.md) | The timeline of an attempt, and a world's metrics, logs and traces |
| [Account](http/account.md) | Signing in, people, keys, limits, alerts and usage |

`GET /healthz` needs no key and answers `{"ok": true}`.

## Values

- Times are RFC 3339 in UTC. Money is in US dollars. Rates are from 0 to 1.
- A rate or an average over nothing is `null`, never 0.
- Fields may be added within a version. Ignore names and values that you do not know.

## Lists

Lists answer `{"data": [...], "next_cursor": "..."}`, newest first. Pass `cursor` to go on, and `limit` from 1 to 200 (default
50). An empty `next_cursor` means the end. Runs, batches, disputes and the history of the account come in pages; other lists come
whole unless their section says otherwise.

## Sending a request twice

Send `Idempotency-Key`, up to 200 characters without spaces, with `POST /v1/runs` and `POST /v1/batches`. Use a new one for each
thing that you mean to start, such as a UUID. If an answer gets lost, send the same request again. You get the run that was made the
first time, as it is now, with the header `Idempotency-Replayed: true`. The same key with another body is `409`.

`POST /v1/train/envs` has the field `request_id` for this.

## Errors

Every error has this form. `field` is there when one input is at fault.

```json
{"error": {"code": "invalid", "message": "attempts must be from 1 to 50.", "field": "attempts"}}
```

| Status | `code` | Meaning |
|---|---|---|
| 400 | `bad_json` | Not JSON, or a field that this endpoint does not know |
| 401 | `unauthorized` | No key or token, or one that is wrong, revoked or expired |
| 401 | `sign_in_failed` | The code or link is wrong, used or expired |
| 402 | `over_quota` | The plan's month is used up. The message says what, and when it starts again |
| 403 | `forbidden` | The key's scope or the person's role does not allow it |
| 403 | `withheld` | Kept back until the run has been judged, or for good if the run is `closed` |
| 403 | `closed` | This would tell what was wrong in a world that does not tell it |
| 403 | `no_organisation` | Signed in, but not a member of any organisation |
| 404 | `not_found` | Not there, or another organisation's |
| 405 | `method_not_allowed` | The address exists, and does not take this method |
| 409 | `not_ready` | Not ready. Try again later |
| 409 | `attempt_paused` | The attempt is [paused](http/runs.md#pausing). Nothing was done; send the same again later |
| 409 | `cant_pause`, `not_paused`, `cant_resume` | Pausing or going on is not possible. The message says why |
| 409 | `conflict` | Not possible in this state |
| 409 | `idempotency_key_used` | The key was used for a different request |
| 410 | `session_ended`, `limit_reached` | The agent's session is over |
| 410 | `shift_over` | This shift is over and another follows. Connect again, with an agent that knows nothing of it |
| 410 | `invitation_ended` | The invitation was used, withdrawn, or has expired |
| 422 | `invalid` | A value is out of range |
| 429 | `rate_limited`, `too_many` | Too many requests or tries. `Retry-After` says how many seconds to wait |
| 500 | `internal` | The platform failed. The message has a code to quote |
| 501 | `not_available` | This server does not have that part |
| 502 | `command_failed` | A machine could not run the command |

`/v1/train` has [codes of its own](http/training.md#errors).

## Rate limits

Each key and each person may send 1,200 requests a minute, and a quarter of that at once. `rate_per_minute` gives a key less.
Requests to `/v1/train` are counted apart, and ten times as many are allowed. A stream counts as one request. An agent's own
`/v1/session` is not counted.

Answers carry `RateLimit-Limit`, the number for a minute, and `RateLimit-Remaining`, what can be sent at once.
