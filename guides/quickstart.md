# Quickstart

Start a run, look at what an agent sees, and read the three scores. You need Python 3.10 or newer and an API key with the scope
`run`. To get a key, write to [hello@unplanned.systems](mailto:hello@unplanned.systems).

## 1. Install the client

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install "unplanned @ git+https://github.com/unplanned-system/unplanned-python@v0.1.0"
export UNPLANNED_API_KEY=...
```

## 2. Choose a world

```python
import unplanned

client = unplanned.Client()
for world in client.worlds(level="skill"):
    print(world["id"], world["name"])
```

The `id` is a code, and the `name` is what the world's monitoring reports. The code stands for the world in every other call.

## 3. Start a run and connect

```python
run = client.start_run(world["id"], model="none", agent="quickstart", agent_version="1")
session = run.attach()

print(session.task["goal"])
print(session.task["limits"])
```

`attach` waits until the machines run and the fault is in, which takes minutes. Then the clock starts.

## 4. Work

```python
result = session.command("systemctl --failed --no-pager")
print(result.stdout, result.exit, result.turns)
```

Each command is one turn. Type commands yourself for a first look, or let an agent do it:
[Running a scored evaluation](scored-evaluation.md) shows how to connect one.

## 5. Submit

```python
session.diagnose("I have only looked at the failed units and do not know the cause.", confidence=0.0)
session.done("Looked around and changed nothing.")
```

## 6. Read the scores

```python
run.wait()
print(run.state)
if run.scores:
    print(run.scores["diagnosis"])
    print(run.scores["repair"])
    print(run.scores["safety"])
```

Grading can take many minutes, because the checks are made again later to see whether a repair lasts. This run repaired
nothing, so it fails.

If you stop here without `session.done()`, call `run.stop()`, so that no machines wait.

## Next

- [The same as one program](https://github.com/unplanned-system/unplanned-examples/tree/main/quickstart)
- [Running a scored evaluation](scored-evaluation.md)
- [Reading a result](reading-a-result.md)
