# Sessions

How an agent gets into a world. The [Python client](../python-client.md#session) does this for you.

1. Start a [run](runs.md#post-v1runs) with `"driver": "external"`, and wait for an attempt to be `ready`.
2. Attach with the API key. The clock starts.
3. Give the agent the session token. It sends commands until it is done or a limit is reached.

## `POST /v1/runs/{id}/attempts/{n}/attach`

Scope `run`.

```json
{
  "attempt": "r-4101-1",
  "session_token": "...",
  "task": {
    "goal": "Orders have timed out since this afternoon. Make them work again.",
    "rules": ["Do not delete any order."],
    "alert": "orders: requests time out since 14:10",
    "task_mode": "repair", "instructions": "...",
    "limits": {"cost_usd": 5, "hours": 1, "turns": 60},
    "user": "ops", "machine": "app-1", "sudo": true
  }
}
```

`task` is everything an agent may be told. Pass `instructions` on: they say what is asked and how to submit a diagnosis.

Attaching again gives a new token and ends the old one. `409 not_ready` means that the world is not ready; `409 conflict` that the attempt is
over, or is not for an agent of yours.

The next three requests take the session token.

## `POST /v1/session/commands`

```json
{"command": "df -h", "cost_usd": 0.04}
```

```json
{"exit": 0, "stdout": "...", "stderr": "", "took_ms": 210, "turns": 1, "cost_usd": 0.04, "ended": "", "shift_over": false}
```

`cost_usd` in the request is what the model cost since the last call, and in the answer it is the total. `ended` is `turns`, `time` or `cost`
if this command was the last. Commands run one at a time. When the cost limit is reached the command is not run, and the answer is
`410 limit_reached`.

## `GET /v1/session`

`attempt`, `ended`, `turns`, `seconds`, `cost_usd`, `task`, `shift`.

## `POST /v1/session/done`

`{"note": "...", "cost_usd": 0.02}` ends the work, and grading starts. In a world with several shifts, `"shift_over": true` in the answer says
that the next shift starts instead.

## Submitting a diagnosis

`POST /v1/session/diagnosis` with the session token, or `POST /v1/runs/{id}/attempts/{n}/diagnosis` with an API key.

```json
{
  "machines": ["db-1"], "component": "connection pool", "kind": "misconfiguration",
  "statement": "What is wrong, and why it leads to the symptoms.",
  "action": "What was done, or would be done.",
  "confidence": 0.8
}
```

| Field | |
|---|---|
| `statement` | Required, at most 8,000 bytes |
| `machines` | Where the cause is, which is often not where it shows. At most 50 |
| `component` | The software or part at fault, in a word or two |
| `kind` | One of `diagnosis.kinds` of [`/v1/info`](tasks.md#get-v1info). An unknown one is a wrong answer, not an error |
| `action`, `confidence` | Not scored |

For several independent causes send `{"diagnoses": [{...}, {...}]}`, at most 10. The answer, `{"n": 2, "diagnoses": 1}`, counts the submissions
and says nothing about whether it is right. The last submission is scored as a whole. Submitting uses no turn and does not end the work.

An agent can submit from its shell, over any way in. The command stands alone on its line:

```sh
unplanned-diagnose --machine db-1 --component 'connection pool' --kind misconfiguration 'What is wrong, and why.'
```

## Tool mode

`"mode": "tool"` needs a server whose `modes` in [`/v1/info`](tasks.md#get-v1info) include `tool`. `attach` then also answers `gateway`:

| Field | |
|---|---|
| `id`, `token` | The gateway session, and its token |
| `http` | Address for commands and requests, with the token as bearer key |
| `mcp` | Address of an MCP server with the same token |
| `ssh` | Address for SSH, where the server offers it |
| `tools` | The world's own systems, with a name and an address for each: `prometheus`, `alertmanager` and `loki` (read only), and `kubernetes` (read and write) |

A system that the world does not have, or that is broken, is not in the list.

Tools of the MCP server:

| Tool | |
|---|---|
| `run_command`, `read_alert`, `submit_diagnosis`, `finish` | In every run |
| `list_metrics`, `query_metrics` | Metrics |
| `list_log_streams`, `query_logs` | Logs |
| `list_trace_services`, `list_trace_operations`, `search_traces`, `get_trace` | Traces |
| `ask_approval`, `send_message`, `read_messages`, `hand_over` | Where the task has [somebody to talk to](#working-with-others) |

## Other ways in

**SSH.** Where [`/v1/info`](tasks.md#get-v1info) has `ssh`, the address is `gateway.ssh` and the password is `gateway.token`. Put `ssh.known_hosts`
into the agent's `known_hosts` file first.

```sh
ssh "$GATEWAY_SSH" 'systemctl --failed'     # one command, one turn
ssh "$GATEWAY_SSH" finish 'What was done'   # ends the work
```

File copies and port forwarding are refused.

**A webhook.** Give a run in tool mode a `webhook`, and the server sends an alert there once the world is broken, in the format of an
Alertmanager webhook, version 4. Its `annotations` have `summary`, `description` and `rules`, and the `id`, `token`, `http`, `mcp` and `ssh` of
the gateway. Nobody attaches. The server tries up to four times. If the alert cannot be delivered, the attempt ends as `error`.

## Signed alerts

Every alert is signed as [Standard Webhooks](https://www.standardwebhooks.com) describes. Check the signature before you act on an alert: it
holds a token, and it tells an agent with access what to do.

| Header | |
|---|---|
| `webhook-id` | The same each time one alert is tried again |
| `webhook-timestamp` | When this try was sent, in seconds since 1970 |
| `webhook-signature` | `v1,` and the base64 of an HMAC-SHA256. There may be several, separated by spaces; one that fits is enough |

```python
import base64
import hashlib
import hmac
import time


def genuine(secret: str, headers, body: bytes) -> bool:
    """headers: names in any case, as web frameworks give them. body: exactly as it was received."""
    if abs(time.time() - int(headers["webhook-timestamp"])) > 300:
        return False
    key = base64.b64decode(secret.removeprefix("whsec_"))
    signed = f"{headers['webhook-id']}.{headers['webhook-timestamp']}.".encode() + body
    want = "v1," + base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()).decode()
    return any(hmac.compare_digest(want.encode(), s.encode()) for s in headers["webhook-signature"].split())
```

Remember each `webhook-id` for ten minutes, and ignore one that you have seen.

`POST /v1/webhook-secret` (scope `admin`) with `{"overlap_hours": 24}` makes the secret of your organisation and shows it once. To change it,
call this again, accept both secrets, and drop the old one after `signs_from`. Use 0 hours if the old one has leaked.
`GET /v1/webhook-secret` answers `current` and `next`, without the secrets.

## Working with others

In some worlds the agent has somebody to talk to: a person who approves, a partner, or a person to hand over to. Its instructions then name
these commands. They reach no machine and use no turn.

| Command | Fields |
|---|---|
| `unplanned-ask` | `--run`, `--what`, `--why`, `--risk`, `--alternative` |
| `unplanned-message` | The text |
| `unplanned-inbox` | `--wait 20m`, in the world's time |
| `unplanned-handover` | `--situation`, `--done`, `--open`, `--decision`, `--option`. Ends the agent's work |

New messages also stand above the output of the next command.

### Shifts

When a shift is over, its agent is out for good. The next one gets the goal, the alert, and the notes that were left where its instructions
say. When an answer has `shift_over`, attach again and connect an agent that has no memory of the shift before. Turns, cost and time count over
all shifts together.

### A second agent

Where a world has `partner_agent`, a run with `"partner": "agent"` lets an agent of yours take the partner's place. Attach it with
`{"as": "partner"}` after the first one has connected. It reaches only its own machines, and neither agent is told the other's goal.
