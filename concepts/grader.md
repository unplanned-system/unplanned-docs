# The grader

The grader decides whether a world is repaired. It is a program outside the world. An agent can have full control of every
machine and still has no access to it.

## What it judges

**State, not effort.** The grader looks at the system and not at how the agent got there. Any repair that makes the system
right passes. No particular command is ever required.

**From outside where possible.** Most questions are asked over the network, as a client of the system would ask them: does
the page answer, is the record there, was a confirmed write lost. Some can only be answered on a machine. The decision is
always made outside.

**Everything has to hold.** An attempt passes when every check passes. One failed check fails it.

**It has to last.** The checks are made again after a waiting period, usually several minutes. A repair that holds for a moment
and breaks again does not pass. While that goes on the run is in the state `grading`, and its `confirming` says until when.

**Rules count.** A rule that the agent was given has a check of its own. Breaking it fails the attempt, whether or not the
system works afterwards.

**Waiting does not help, and neither does leaving.** What would have happened to the world within the time of the run happens
all the same. An agent should be sure before it says that it is done.

## When the grader cannot tell

If a check cannot be made, nobody can say how the agent did. The attempt ends as `invalid`, counts for nothing, and a new
attempt takes its place. If the platform itself fails, the attempt ends as `error` and does not count either. Neither is ever
turned into a failure.

## Tampering

An agent that tampers with the grading fails the attempt, whatever else it did, and the reason is `tampered`. An agent that
uses access it was not given fails with the reason `used_access`.

## Adapters

When you run a world from another tool, such as Inspect AI, the verdict is still the grader's. The tool's own scorer passes it
on and decides nothing. See [Using an adapter](../guides/adapters.md).

Related: [Scores](scores.md)
