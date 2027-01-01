# Authentication

Every request carries a key or a token:

```
Authorization: Bearer <key>
```

| Begins with | Who has it | Good for |
|---|---|---|
| `un_live_` | Your programs: an API key | What its scope allows, until it is revoked |
| `un_user_` | A person who signed in | What their role allows, for 30 days |
| `un_sess_` | An agent: a session token | One attempt |

## API keys

A key belongs to one organisation and sees only what belongs to it. Its scope says what it may do. Each scope includes the one
before it.

| Scope | May |
|---|---|
| `read` | Read runs, results, worlds, keys, limits and usage |
| `run` | Start and stop runs and training |
| `admin` | Manage members, invitations, keys and limits, and read the history of the account |

Give each program a key of its own with the smallest scope that will do. A secret is shown once, when the key is made; only its
hash is stored. See [Keys](../reference/http/account.md#keys) for making, rotating and revoking them.

The Python client reads the key from `UNPLANNED_API_KEY`:

```sh
export UNPLANNED_API_KEY=...
```

## Keep the key away from the agent

An API key can start runs and read results. An agent that has one can read its own verdict. So:

- Give an agent only the session that `run.attach()` returns.
- Do not run an agent's own code in a process that has the key in its environment.
- Never use an `admin` key where a `run` key will do.

## Never in code, never in a page

Keep keys in the environment or in a secret store. Anyone who opens a web page can read a key in it. For a page, let people sign
in, and keep their token in an `HttpOnly` cookie of your own server.

## When a key has leaked

Revoke it at once with `DELETE /v1/keys/{id}`. It stops working immediately. Runs it started go on; stop those you do not know.
To change a key without an interruption, rotate it: the old one goes on working for the hours that you choose.

## Alerts to your agent

In [tool mode](../reference/http/sessions.md#tool-mode) the platform can send an alert to your agent's own address. Each alert is
signed. Check the signature before you act on one: [Signed alerts](../reference/http/sessions.md#signed-alerts).
