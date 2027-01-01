# Using an adapter

An adapter presents a world in the form of a tool that you already use. It is a thin client of the API, holds no checks and no
answers, and returns the verdict of Unplanned's [grader](../concepts/grader.md).

| Tool | Extra | Python | Scored runs | Training |
|---|---|---|---|---|
| [Inspect AI](#inspect-ai) | `inspect` | 3.11+ | yes | |
| [Harbor](#harbor) | `harbor` | 3.12+ | yes | yes |
| [verifiers](#verifiers) | `verifiers` | 3.11+ | yes | yes |
| [OpenEnv](#openenv) | `openenv` | 3.10+ | | yes |
| [Gymnasium](#gymnasium) | `gymnasium` | 3.10+ | | yes |

```sh
pip install "unplanned[inspect] @ git+https://github.com/unplanned-system/unplanned-python@v0.1.0"
export UNPLANNED_API_KEY=...
```

Use one virtual environment for each. Harbor and verifiers cannot be installed together.

## What is the same in all of them

| In the tool | In Unplanned |
|---|---|
| A task, sample or row | One world, by its code |
| The prompt | The goal, the rules, the alert and the limits |
| A shell tool or a sandbox | One command in the world. Each is a turn, and is recorded |
| The score or reward | The grader's verdict: 1 for a pass and 0 for a fail. In training, the reward of the episode |
| Details | The run's id, the numbers of the scores, checks by number, and turns |

- **Only results are passed on.** The cause, the reasons and the names of checks do not get into another tool's logs, even if your
  key may see them.
- **A world that does not tell single results** gives an episode without a score, and never a 0. See
  [Sets](../concepts/sets.md).
- **If the platform fails**, the episode ends as an error in the tool, and never as a failure.
- **Nothing is left running.** A run is stopped, and a copy given back, when its episode ends, fails or is cancelled.
- **Keep rewards and scores out of the model's context.**

Worlds with several shifts are not offered by the adapters. Use `unplanned.play_run` for them.

## Inspect AI

For scored runs. The [Inspect AI](https://inspect.aisi.org.uk) task `unplanned/worlds` is found by name:

```sh
inspect eval unplanned/worlds --model openai/your-model -T level=skill --epochs 5
```

With an agent of your own:

```python
from inspect_ai import eval
from inspect_ai.agent import react
from inspect_ai.tool import bash
from unplanned.adapters.inspect import worlds

eval(worlds(["T-EXAMPLE"], solver=react(tools=[bash()])), model="openai/your-model", epochs=5)
```

| Inspect AI | Here |
|---|---|
| `Sample` | One world. Each epoch is a run of its own |
| Sandbox `unplanned` | The world. `bash()` and every tool that runs plain commands work in it |
| `monitoring=True` | The agent also gets read-only tools for metrics, logs and traces. It needs a server whose `modes` include `tool` |
| Scorer `verdict` | Ends the attempt, waits for the grade and reports it as `C` or `I` |

Other parameters of `worlds` are `domain`, `task_kind`, `turns`, `hours`, `agent` and `agent_version`.

Files cannot be copied in or out, commands run as the world's own user, and tools that install something in the sandbox, such as
`bash_session` and `text_editor`, do not work. The model's cost is not counted against the limit of the run.

## Harbor

For scored runs and training. A [Harbor](https://github.com/harbor-framework/harbor) task is a folder. Unplanned supplies one for
each world that your organisation may hold. It has the task's text and its limits, and no checks, cause or solution.

```sh
harbor run -p tasks/T-EXAMPLE -a unplanned.adapters.harbor:ShellAgent -m openai/your-model \
  --env unplanned.adapters.harbor:UnplannedEnvironment \
  --verifier unplanned.adapters.harbor:UnplannedVerifier
```

| Harbor | Here |
|---|---|
| The environment | The world, on Unplanned's hosts. No container starts on yours |
| The verifier | Waits for the grade and writes it as the reward |
| `tests/test.sh` | Always fails, so that a task cannot pass with another verifier by mistake |

`--environment-kwarg mode=training` uses a training copy instead of a scored run. Set `copies=` to the number of trials that run
at once.

An agent has to run on your side and send plain commands. `ShellAgent` is a small one: each answer of the model is one command.
Your own is a subclass of Harbor's `BaseAgent` that calls `environment.exec`. Agents that Harbor installs in the environment do
not fit, because a world has no internet access and takes no uploads.

If a world has changed since its folder was made, the trial ends with an error that says so. Ask for a new folder.

Harbor sends usage data to its makers unless `HARBOR_TELEMETRY=off` is set.

## verifiers

For scored runs and training, with the v1 interface of [verifiers](https://github.com/PrimeIntellect-ai/verifiers).

```sh
vf-run unplanned-verifiers --env.taskset.worlds '["T-EXAMPLE"]' --env.taskset.mode scored \
  -m your-model --client.base-url https://models.example.com/v1 --client.api-key-var MODEL_API_KEY
```

```python
import verifiers.v1 as vf
from unplanned.adapters.verifiers import WorldsConfig, WorldsEnvConfig

taskset = WorldsConfig(id="unplanned-verifiers", worlds=["T-EXAMPLE"], mode="training", copies=8)
env = vf.load_environment(WorldsEnvConfig(taskset=taskset))
```

| verifiers | Here |
|---|---|
| `Taskset` | The worlds you name, or all that your key may use |
| `Env` | One episode: each answer of the model is one command, and each output the next turn of the user |
| Reward `unplanned` | The verdict, or in training the sum of the episode's rewards |
| `trace.info["unplanned"]` | The run's id and the details |

`mode="scored"` is the default. In training, `copies`, `max_turns` and `package` apply. An episode whose result is not told is
dropped with the reason `unplanned_not_told`. Harnesses that bring a shell of their own are refused, because they would not work
in the world.

## OpenEnv

For training. A small server runs beside your trainer, holds the key, and serves
[OpenEnv](https://github.com/openenv/OpenEnv) clients:

```sh
python -m unplanned.adapters.openenv --world T-EXAMPLE --copies 8
```

```python
from openenv import GenericEnvClient

async with GenericEnvClient(base_url="http://127.0.0.1:8000", message_timeout_s=900) as env:
    result = await env.reset(world="T-EXAMPLE")
    while not result.done:
        result = await env.step({"command": policy(result.observation["text"])})
    state = await env.state()
```

| OpenEnv | Here |
|---|---|
| A session | One copy of the world |
| Action | `command`, or `tool` with `arguments` |
| Observation | The text an agent may see, with the turns and the time that are left |
| State | Pass or fail, the parts of the reward, and the checks by number |

The server builds its worlds before it listens. It listens on `127.0.0.1` unless you give `--host`, because anyone who can reach it
can use the worlds of your key.

## Gymnasium

For training, with real [Gymnasium](https://gymnasium.farama.org) classes:

```python
from unplanned.gym import make_env, make_vec

env = make_vec("T-EXAMPLE", copies=8)     # gymnasium.vector.VectorEnv
one = make_env("T-EXAMPLE")               # gymnasium.Env
```

Both take the options of `unplanned.make`. See [Training with environments](training.md).

## Examples

There is a [runnable example](https://github.com/unplanned-system/unplanned-examples) for each of the first four.
