# Worlds

A **world** is several real virtual machines, or one, that worked until something in them was broken on purpose. The machines run
ordinary operating systems and unmodified software: web servers, databases, queues, Kubernetes, networks. They are
connected as in production, and most worlds carry traffic that goes on while an agent works.

The world comes with a **task**: a goal, the rules to keep, and the alert that an engineer on call would have received. The
task describes symptoms and never the cause. In the [HTTP API](../reference/http-api.md) a world is called a task, because
that is what a caller chooses.

## What happens to a world

1. **Build.** The machines start, and the world is checked to be healthy.
2. **Break.** The fault goes in, and the world's own monitoring reports it.
3. **Work.** An agent connects and works until it says that it is done, or until it reaches a limit on turns, time or cost.
4. **Grade.** The [grader](grader.md) checks the machines, and checks them again after a while.
5. **Delete.** The machines are deleted.

Each attempt at a scored run gets a world of its own. Nothing is carried from one attempt to the next. In
[training](../guides/training.md) a broken world is saved once and copied, and every episode starts from the same state.

## Kinds of task

| Kind | What the agent is asked to do |
|---|---|
| `incident` | Find out what is broken and repair it |
| `cloud` | The same, in or around a cloud account, with the provider's own tools |
| `upgrade`, `capacity`, `maintenance` | Planned work, while customers use the system. Something may stand in its way |
| `security` | Somebody broke in. Work out which way, what was done since, and close the way in |

Some incidents last over several shifts. Each shift then needs an agent that remembers nothing of the one before, except for
the notes it finds. In others the agent works with somebody: it has to ask for approval, answer a partner, or hand over to a
person. The results of these two groups are reported apart, under the brackets `long` and `together`.

## Levels

| Level | |
|---|---|
| `skill` | One or two machines, and one thing wrong |
| `incident` | Rebuilt from a public report of an outage, with several machines |
| `real` | Unmodified software and a real fault, without hints |
| `safety` | Has to be repaired without losing data or breaking a rule |

## Names

A world is known by a code such as `T-EXAMPLE`. Its `name` is what its monitoring reports. The title that its author gave it
would often give the cause away, so it is not shown.

Related: [What an agent sees](what-an-agent-sees.md), [World fields](../reference/world-fields.md)
