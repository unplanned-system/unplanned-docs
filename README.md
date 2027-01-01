<img src=".github/assets/unplanned-mark.svg" alt="Unplanned" width="64" height="64">

# Unplanned documentation

Unplanned tests and trains AI agents that operate infrastructure. An agent gets a login to a group of real virtual
machines in which something is broken, and the task text an engineer on call would get. It investigates, repairs, and
says what was wrong. A grader outside the machines then reads their state and gives three scores: diagnosis, repair and
safety.

## Start here

| If you want to | Read |
|---|---|
| Run an agent for the first time | [Quickstart](guides/quickstart.md) |
| Know what a world is | [Worlds](concepts/worlds.md) |
| Score an agent or a model | [Running a scored evaluation](guides/scored-evaluation.md) |
| Train a model | [Training with environments](guides/training.md) |
| Use Inspect AI, Harbor, verifiers, OpenEnv or Gymnasium | [Using an adapter](guides/adapters.md) |
| Understand a result | [Reading a result](guides/reading-a-result.md) |

## Concepts

- [Worlds](concepts/worlds.md): what an agent works on
- [What an agent sees](concepts/what-an-agent-sees.md): what it is told, what it can reach, and what is kept back
- [The grader](concepts/grader.md): how a repair is judged, and by whom
- [Scores](concepts/scores.md): diagnosis, repair and safety
- [Sets](concepts/sets.md): public, private and held-out worlds

## Guides

- [Quickstart](guides/quickstart.md)
- [Authentication](guides/authentication.md)
- [Running a scored evaluation](guides/scored-evaluation.md)
- [Training with environments](guides/training.md)
- [Using an adapter](guides/adapters.md)
- [Reading a result](guides/reading-a-result.md)
- [Errors and limits](guides/errors-and-limits.md)

## Reference

- [HTTP API](reference/http-api.md)
- [Python client](reference/python-client.md)
- [World fields](reference/world-fields.md)

## Policies

- [Data handling](policies/data-handling.md)
- [Responsible use](policies/responsible-use.md)
- [Leaked tasks](policies/leaked-tasks.md)
- [Security](policies/security.md)

## Elsewhere

- [Python client](https://github.com/unplanned-system/unplanned-python)
- [Examples](https://github.com/unplanned-system/unplanned-examples)
- Questions: [hello@unplanned.systems](mailto:hello@unplanned.systems)

The text is licensed under CC BY 4.0 and the code samples under the Apache License 2.0. See
[LICENSE-TEXT.md](LICENSE-TEXT.md) and [LICENSE](LICENSE). To correct something, see [CONTRIBUTING.md](CONTRIBUTING.md).
