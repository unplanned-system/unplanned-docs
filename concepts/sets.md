# Sets

A score measures something only while the answer is unknown. Somebody who has read the cause of a broken world can give it to an
agent, or train a model on it, and the next score on that world is worth nothing. So every world belongs to one of three sets,
and the set decides what a result tells.

| Set | For | What a judged run tells | Training |
|---|---|---|---|
| **Public** | Practice, and understanding why an agent failed | Everything: the cause, the checks by name, the reference repair, the full recording | yes |
| **Private** | Scored evaluation | The three scores without their reasons, the checks by number, and what the agent itself did and saw | no, unless your organisation holds its training package |
| **Held-out** | Averages that can be trusted over time | That the run took place, its turns and its cost. Results come only as averages over many worlds | no |

In the API this is the run's [`reveal`](../reference/http/runs.md#what-a-run-tells): `full`, `scored` or `totals`.

## You are not told the set in advance

Nothing says before a run which set a world is in. If it did, a run on a held-out world could be treated differently from the
rest. The set shows in what a judged run tells.

## Why held-out worlds are never released

Held-out worlds measure whether an agent can handle a failure that it has never met. That works only as long as nobody outside
can learn from them, one result at a time. So for held-out worlds:

- No single result is told. Averages grow by whole blocks of attempts at different worlds.
- They cannot be trained on, and are never part of a training package.
- They run only on Unplanned's hosts, and their content is not given to anyone.

The averages are in `held_out` of the [results](../reference/http/results.md#held-out-averages).

## When a world leaves a set

A world that was supplied to anybody in a training package no longer counts in anyone's scores. What happens to a world whose
content has become known is in [Leaked tasks](../policies/leaked-tasks.md).
