# Security

Report a vulnerability in Unplanned's services, client libraries or worlds to [security@unplanned.systems](mailto:security@unplanned.systems). Do not open a public issue for it.

What to include, what is in scope, and what you can expect are in the [security policy](https://github.com/unplanned-system/.github/blob/main/SECURITY.md).

## Keeping your account safe

- Give each program an API key of its own, with the [smallest scope](../guides/authentication.md#api-keys) that will do.
- Never give an agent an API key. It needs only the session of one attempt.
- Rotate keys, and revoke those that nobody uses. `last_used_at` shows which these are.
- Check the [signature](../reference/http/sessions.md#signed-alerts) of every alert before an agent acts on it.
- Look at `GET /v1/audit` now and then for changes that nobody in your organisation made.

## How worlds are contained

A world runs in virtual machines of its own on Unplanned's hosts. It has no connection to the internet or to other worlds, and is deleted after use. The grader is outside the
world, and its answers are never stored in it.
