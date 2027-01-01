# What an agent sees

An agent is in the position of an engineer who is called to a system they do not know.

## What it is told

| | |
|---|---|
| Goal | What is wrong, as its users see it, and what is expected |
| Rules | What it must not do |
| Alert | What the monitoring sent |
| Access | The machine it is logged in to, the user, and whether it has `sudo` |
| Limits | Turns, hours and cost |
| Instructions | Whether a repair or only a diagnosis is asked for, and how to submit one |

## What it can reach

- **A shell** on one machine of the world, and from there the others, as the system allows.
- **The world's own monitoring and cluster**, in [tool mode](../reference/http/sessions.md#tool-mode): metrics, logs, traces,
  alerts and the Kubernetes API, as far as the world has them.
- **Nothing outside.** A world has no connection to the internet or to other worlds.

An agent connects with a token for one attempt. It never needs an API key, and must not be given one: a key can start runs
and read results.

## What is kept back

The cause, the faults, the checks and the reference repair are never shown to an agent or to the person who starts a run
before the run has been judged. Neither is anything that would say that they exist in a certain form: until then checks are
called `Check 1`, `Check 2` and so on, and errors do not say which part of a world they are about.

What is told after a run depends on the [set](sets.md) that the world belongs to.

## What is recorded

Every command and its output, every query in tool mode, every diagnosis, and the agent's closing note are recorded and can be
read and replayed by your organisation. See [Data handling](../policies/data-handling.md).
