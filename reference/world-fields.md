# World fields

What you can see of a world before a run. The API calls a world a task. `GET /v1/tasks` answers with the first table for every world
that your organisation may use, and `GET /v1/tasks/{id}` adds the second.

| Field | |
|---|---|
| `id` | The code of the world, such as `T-EXAMPLE`. Use it in every request |
| `version` | Goes up when the world changes. Results of an older version are marked `stale` and left out of averages |
| `name` | What its monitoring reports, in at most 110 characters |
| `goal` | The task as the agent gets it |
| `rules` | What the agent must not do |
| `level` | `skill`, `incident`, `real` or `safety`. See [Worlds](../concepts/worlds.md#levels) |
| `task_kind` | `incident`, `cloud`, `upgrade`, `capacity`, `maintenance` or `security` |
| `bracket` | What its results are reported under: its kind, or `long` for several shifts or many hours, or `together` for work with others |
| `domain`, `system` | The area it is about, and a label for it. See below |
| `difficulty` | The author's estimate, from 1 to 5 |
| `measured_difficulty` | How hard the world proved to be for models, from 0 to 100: `{"value", "low", "high", "judged"}`, where `low` and `high` are the 95% range. `null` reads "not measured". It is told only for worlds whose answer you have seen |
| `diagnosis` | Whether there is something to diagnose. Planned work may have nothing |
| `verified` | Whether the world was solved by somebody who was not told the answer, attacked without success, and not changed since. A result on a world that is not verified may be the fault of the world |
| `training` | Whether the world can be copied for training |
| `pausable` | Whether a run on it can be [paused](http/runs.md#pausing) |
| `partner_agent` | Whether a second agent of yours can take the partner's place |
| `downtime_budgets_seconds` | How much downtime the task's text allows, where it says so |
| `machine_count`, `gpu` | How many machines, and whether one has a graphics card |
| `entry` | The machine that the agent starts on |
| `tiers` | The machines in rows, for a drawing |
| `check_count` | How many checks the grader makes. Their contents are not shown |
| `runs` | How many runs of it your organisation has made |

| Field of a single world | |
|---|---|
| `alert` | What the monitoring sent |
| `machines` | `name`, `role`, `image`, `cpus`, `memory_mb`, `disk_gb`, `gpu` |
| `networks` | `name`, `cidr`, `members` |
| `limits` | `turns`, `hours`, `cost_usd` |
| `answer` | `null`. The answer comes with a judged run, where the world tells it |

## Domains

| `domain` | `system` |
|---|---|
| `datastores` | Data stores |
| `incidents` | Whole company |
| `k8s-control` | Kubernetes cluster |
| `k8s-workloads` | Kubernetes workloads |
| `linux` | Linux servers |
| `messaging` | Messaging |
| `network` | Network |
| `platform` | Company platform |
| `postgres` | PostgreSQL |
| `storage` | Storage |

## The answer

A judged run of a world that tells everything has `answer`, with `reveal` `full`:

| Field | |
|---|---|
| `task_name`, `system`, `summary` | What the world is really called, and what happens in it |
| `broken` | The machine that the fault lands on |
| `causes` | Each with `machines`, `component`, `kind` and `statement` |
| `faults` | What was done to the world, and when |
| `checks` | Each with `name`, `kind`, `text`, `rule` and `params` |
| `solution` | A reference repair, as a script. Other repairs pass as well |
| `source` | The public report behind the world, if there is one |
| `notes` | The author's notes |

Do not give an agent anything of this. See [Sets](../concepts/sets.md).
