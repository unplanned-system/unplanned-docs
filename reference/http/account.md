# Account

## Signing in

There are no passwords. A person gives an address and gets a mail with a code of six digits and a link. Either works once, for 10 minutes.

| Request | |
|---|---|
| `POST /v1/auth/start` | `{"email"}`. Answers `202` with `login_id`, whether or not the address is known |
| `POST /v1/auth/finish` | `{"login_id", "code"}`, or `{"token"}` from the link. Answers `token`, `expires_at`, `user`, `organisation`, `organisations` |
| `POST /v1/auth/sign-out` | Ends this session |
| `GET /v1/auth/sessions`, `DELETE /v1/auth/sessions/{id}` | Where the person is signed in, and ending one |
| `POST /v1/auth/organisation` | `{"organisation"}` changes to another of the person's organisations |

The token is good for 30 days and is used like a key.

## People

| Role | Scope | Besides |
|---|---|---|
| `owner` | `admin` | Makes and removes owners |
| `admin` | `admin` | |
| `member` | `run` | |
| `read-only` | `read` | |

An organisation always keeps one owner.

| Request | |
|---|---|
| `GET /v1/me`, `PUT /v1/me` | The person or key that asks. A person can change their `name` |
| `POST /v1/organisations`, `PUT /v1/organisation` | `{"name"}` makes one, or renames it |
| `GET /v1/members` | `id`, `email`, `name`, `role`, `joined_at`, `last_seen_at` |
| `PUT /v1/members/{id}`, `DELETE /v1/members/{id}` | Changes a role, or removes somebody. Keys that they made go on working |
| `GET /v1/invitations`, `POST /v1/invitations`, `DELETE /v1/invitations/{id}` | `{"email", "role"}`. An invitation works once, for 7 days |
| `POST /v1/invitations/accept` | `{"token"}` |
| `GET /v1/audit` | Who changed what, newest first: `at`, `actor_kind`, `actor`, `action`, `target`, `detail` |

Changing anything here but one's own name, and reading invitations and the audit log, needs the scope `admin`.

## Keys

| Request | |
|---|---|
| `GET /v1/keys` | `id`, `name`, `prefix`, `scope`, `max_concurrent`, `rate_per_minute`, `created_by`, `last_used_at`, `expires_at` |
| `POST /v1/keys` | `{"name", "scope", "max_concurrent", "rate_per_minute"}`. The answer has `secret`, which is never shown again |
| `POST /v1/keys/{id}/rotate` | `{"overlap_hours": 24}` makes a new key like this one. The old one goes on working for so long, 0 to 168 hours |
| `DELETE /v1/keys/{id}` | The key stops working at once. Runs that it started go on |

`scope` is `read`, `run` or `admin`. `max_concurrent` is how many attempts and batches the key may have at once; 0 uses the organisation's setting. All but the first need the
scope `admin`.

## Limits

`GET /v1/settings`, and `PUT /v1/settings` (scope `admin`), which changes the fields that it is given.

| Field | Range | |
|---|---|---|
| `turns` | 10 to 1,000 | Most turns of an attempt |
| `hours` | 1 to 24 | Most hours |
| `cost_usd` | 1 to 500 | Most that the model may cost |
| `wait_min` | 1 to 60 | The least waiting period before checks are made again |
| `max_concurrent` | 1 to 10,000 | Attempts and batches at once |
| `monitoring_days` | 0 to 365 | How long a world's metrics, logs and traces are kept. 0 keeps nothing |
| `monitoring_max_gb` | 0.1 to 1,000 | How much of them. The oldest go first |

The lower of these and a world's own limits applies to new runs. For the waiting period it is the longer, so a setting never weakens a check.

## Alerts

`GET /v1/alerts` has messages for your organisation: `id`, `at`, `tone` (`fault` or `info`), `text`, `read`. `POST /v1/alerts/read` marks all as read.

## Usage

`GET /v1/usage?month=2027-01` has what was used in a month, in UTC.

| Field | |
|---|---|
| `machine_seconds` | The machines of your worlds, for as long as they were there. `run_machine_seconds` and `training_machine_seconds` are its parts |
| `runs`, `attempts` | Scored runs, and their attempts |
| `training_copies` | Copies that were opened for training |
| `not_billed_machine_seconds` | For attempts that the platform failed, or that could not be judged |
| `storage_bytes`, `storage_gb_days` | Metrics, logs and traces that are kept |
| `days` | The month day by day |
| `quota`, `over_quota` | What the plan allows, and whether something can no longer be started. `null` means no limit |

When the quota is used up, nothing new starts, and the answer is `402 over_quota`. Scored runs that are going may finish. Training stops when the machine hours run out.
