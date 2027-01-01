# Tasks and models

A world is called a task in the API.

## `GET /v1/info`

What the server offers and who you are.

| Field | |
|---|---|
| `version` | The version of the server |
| `simulated` | `true` if the server runs no real machines. None of its numbers are measurements |
| `organisation`, `key`, `user`, `role` | Who is asking. `user` and `role` are set for a person who signed in |
| `requests_per_minute` | How much this key may send |
| `task_modes` | `repair`, `diagnose` |
| `modes` | `shell`, and `tool` where the server offers [tool mode](sessions.md#tool-mode) |
| `drivers`, `default_driver` | `external`: your agent connects. `builtin`: the server plays an agent of its own |
| `builtin_models` | The models that the built-in agent can use |
| `ssh` | Where agents connect over SSH: `address`, `fingerprint` and `known_hosts`. `null` without SSH |
| `diagnosis.kinds` | The kinds of cause that a diagnosis can name, each with `id` and `text` |
| `pause` | `available`: whether the server can [pause](runs.md#pausing) a run. `survives_restart`: whether a paused run is still there after the server was started again |
| `training` | `available`, `policies`, `default_policy`, `max_copies` |

## `GET /v1/tasks`

The worlds that your organisation may use. Filters: `level`, `domain`, `task_kind`. All fields are in
[World fields](../world-fields.md).

```json
{"data": [{
  "id": "T-EXAMPLE", "version": 1, "name": "orders: requests time out since 14:10",
  "level": "skill", "domain": "linux", "system": "Linux servers", "difficulty": 2, "measured_difficulty": null,
  "task_kind": "incident", "bracket": "incident", "diagnosis": true, "verified": true, "training": true,
  "goal": "Orders have timed out since this afternoon. Make them work again.",
  "rules": ["Do not delete any order."],
  "machine_count": 2, "gpu": false, "tiers": [["app-1"], ["db-1"]], "entry": "app-1", "check_count": 5,
  "downtime_budgets_seconds": [], "pausable": true, "partner_agent": false, "runs": 0
}], "next_cursor": ""}
```

## `GET /v1/tasks/{id}`

The same with `alert`, `machines`, `networks`, `limits` and `answer`, which is `null`.

## `GET /v1/models`

The models that your organisation has run, and those of the built-in agent: `name`, `runs`, `builtin`.
