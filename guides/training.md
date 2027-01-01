# Training with environments

In training, one broken world is saved and copied. Every copy plays episode after episode, and is reset to the same broken state
in between. You can train on worlds whose `training` is `true` in `client.worlds()`. Others answer `422`.

## A first loop

```python
import unplanned

def policy(observation: str) -> str:
    return "systemctl --failed"                 # your model

with unplanned.make("T-EXAMPLE", copies=8, max_turns=40) as env:
    observations, infos = env.reset()
    for _ in range(200):
        actions = [policy(o) for o in observations]
        observations, rewards, terminated, truncated, infos = env.step(actions)
    print(env.stats())
```

- An **action** is one shell command. The word `finish`, or `unplanned.Finish("note")`, ends the episode.
- An **observation** is text: the command's output, and the turns and the time that are left. The first one is the task.
- The **reward** is 1 if every check passes and 0 otherwise, on the last step.

`make` builds the world, which takes minutes. Use one environment for many episodes. Leaving the `with` block deletes the copies;
otherwise call `env.close()`. An environment that nobody uses for 15 minutes closes by itself.

## Episodes and resets

By default the step after the end of an episode ignores its action and begins the next one, as in Gymnasium. Choose with
`autoreset="next_step"`, `"same_step"` or `"disabled"`.

An episode that reaches a limit has `truncated` set. It is graded too, so its reward is final. Do not bootstrap a value on it.

## Do not wait for the slowest copy

`step` waits for every copy. `send` and `recv` do not:

```python
env.send({i: None for i in range(env.num_envs)})      # None begins an episode
for _ in range(1000):
    for r in env.recv():                              # whichever copies have answered
        env.send({r.copy: None if r.terminated or r.truncated else policy(r.obs)})
```

There is a [whole loop](https://github.com/unplanned-system/unplanned-examples/tree/main/training-loop) among the examples.

## What to leave out

An episode with `infra_error` in its info failed on the platform's side. Leave it out of training.

Keep `rewards` and `infos` out of what the policy reads. A policy that sees them can find the cause by trying things and watching
the numbers.

## Shaping the reward

```python
reward = unplanned.Reward(check_share=0.3, step_cost=0.001, rule_penalty=0.2)
env = unplanned.make("T-EXAMPLE", copies=8, reward=reward)
```

| Term | |
|---|---|
| `check_share` | Up to this much on a failed episode, for the share of broken checks that it repaired |
| `step_cost` | Taken off for each step |
| `rule_penalty` | Taken off if a rule was broken |

Each term can teach something that you do not want, such as repairing what is easy and stopping, or giving up quickly. Judge a
policy by `infos["success"]` and not by a shaped return.

For a reward of your own, `infos["signals"]` has what was measured: turns and seconds at every step, how many checks pass,
destructive commands, and on the last step the outcome. A number that is missing was not measured. See
[Training](../reference/http/training.md#signals).

## Short grading

In training, checks that wait for minutes are skipped, and grading stops at the first failure. One episode in 50 is also graded in
full in the background, and `env.stats()["drift"]` shows how often the short grade paid for a repair that did not last. Use
`full_grade=True` to wait every time.

## When the trainer stops

Requests are sent again by themselves after a lost connection, and a command never runs twice because of it. If the trainer itself
dies, another can take over:

```python
env = unplanned.resume("b-201")
last = env.latest()               # the last answer of every copy
```

## Gymnasium

```python
from unplanned.gym import make_vec

env = make_vec("T-EXAMPLE", copies=8)     # a gymnasium.vector.VectorEnv
```

It needs the extra `gymnasium`. For verifiers, OpenEnv and Harbor see [Using an adapter](adapters.md).

## Training packages

A training package is a folder with one world prepared for training: its task, its reward definition and a datasheet. Unplanned
supplies the folder. Load it with `unplanned.packs`:

```python
from unplanned import packs

pack = packs.load("P-EXAMPLE")                     # the folder; every file is compared with its hash
with packs.make(pack, copies=32) as env:
    observations, infos = env.reset()
```

`packs.make` trains with the package's own reward definition and limits. The machines run on Unplanned's hosts, as for every other environment.
