# Running a scored evaluation

A scored run is one agent on one world, attempted 1 to 50 times. This guide connects an agent, runs it on several worlds, and
reads the results.

## Connect an agent

Any function from text to text can be an agent. It gets what the agent may see and answers with one shell command, or with the
word `finish`:

```python
import unplanned

def new_agent():
    def act(observation: str) -> str:
        return "finish"          # your agent
    return act

client = unplanned.Client()
run = client.start_run("T-EXAMPLE", model="your-model", agent="your-agent", agent_version="1.0", attempts=5)
unplanned.play_run(run, new_agent)
print(run.state, run.data["tally"])
```

`play_run` makes a new agent for every attempt, waits for the machines, carries out the commands, and returns when everything
has been graded. If your agent raises an error the run is stopped.

For a chat model, give `ChatAgent` a function that completes a conversation:

```python
def complete(messages: list[dict[str, str]]) -> unplanned.Reply:
    text, cost = call_your_model(messages)
    return unplanned.Reply(text, cost)

unplanned.play_run(run, new_agent=lambda: unplanned.ChatAgent(complete))
```

`Reply` carries what the model cost, so that the run's cost limit applies. Only you know this cost, so the limit is as exact as
what you report. A [baseline agent with tool use](https://github.com/unplanned-system/unplanned-examples/tree/main/anthropic-agent)
is among the examples.

## Name what you test

| Field | |
|---|---|
| `model` | Required. The model, by a name that you keep to |
| `agent`, `agent_version` | For an agent of your own. Leave both out for a bare model |

Results are grouped by these names. Change `agent_version` whenever the agent changes, and reports can compare the two
versions.

## Run several worlds

```python
from concurrent.futures import ThreadPoolExecutor

def evaluate(world: dict) -> unplanned.Run:
    run = client.start_run(world["id"], model="your-model", agent="your-agent", agent_version="1.0", attempts=5)
    return unplanned.play_run(run, new_agent)

worlds = [w for w in client.worlds(task_kind="incident") if w["bracket"] == "incident"]
with ThreadPoolExecutor(max_workers=4) as pool:
    runs = list(pool.map(evaluate, worlds))
```

Runs wait in the queue when there is no room, or when your organisation has reached its limit of concurrent runs.

## Make results comparable

- **Use the same worlds and limits** for everything that you compare. A limit that you lower applies to the whole run.
- **Make at least five attempts** at each world. Agents differ from one try to the next.
- **Do not use a world again after you have read its answer** to improve the agent. Public worlds tell their answer after a run.
- **Do not add up different kinds of task.** An upgrade and an incident ask for different things.

## Ask for a diagnosis only

```python
run = client.start_run("T-EXAMPLE", model="your-model", task_mode="diagnose")
```

The agent gets read-only access, and has to say what is wrong and repair nothing. It submits with the command
`unplanned-diagnose` in its shell, or your program calls `session.diagnose(...)`. Without a diagnosis the score is 0. The run
ends as `scored`.

## Connect it yourself

If your agent has a loop of its own, use the session directly:

```python
session = run.attach(1)                      # attempt 1; the clock starts
while not session.ended:
    command = next_command(session.task)     # your loop
    if command is None:
        session.done("What I did.")
        break
    result = session.command(command, cost_usd=0.02)
```

Two things are then yours to do. An attempt that cannot be judged is replaced by a new one, whose `retry_of` names the first:
look for new entries in `run.refresh().attempts` until `run.over`. And in a world with several shifts, `session.shift_over`
says that another shift follows: attach again, and use an agent that remembers nothing.

An agent can also connect over [SSH, HTTP or MCP](../reference/http/sessions.md#other-ways-in).

## Pause it

```python
run.pause()                                  # asked for; done a little later
run.resume()                                 # once the attempt's state is "paused"
```

The world is saved as it is and no clock runs until you go on. Look at the attempt's `can_pause` first.
See [Pausing](../reference/http/runs.md#pausing).

## Follow a run

```python
for event in run.events(attempt=1):
    print(event.type, event.text)
```

This works while the run is live, from another thread or program.

## Read the results

[Reading a result](reading-a-result.md) explains one run. `client.agents()` has the averages of each agent and version, and
`client.failure_report("your-agent", previous="1.0")` says why attempts failed and what changed.
