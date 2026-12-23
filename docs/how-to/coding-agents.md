# Working with coding agents

Bloody is made so that a coding agent can be checked by the computer and not only by reading.

## What helps an agent

- A new project has an `AGENTS.md` with the steps to add an endpoint and how to check the work.
- A handler states its access, or the project does not compile.
- Compiler refusals say what to write.
- `bloody check` finds mistakes that compile, and `--json` makes them easy to read.
- Tests call the whole app in memory.

## `AGENTS.md` in a new project

```markdown
--8<-- "examples/starter/AGENTS.md"
```

Add your project's own rules to it.

## The loop

1. The agent makes a change.
2. It runs `bloody check --json`.
3. It fixes each step that failed and each finding, and runs the check again.

```json
{"ok":true,"steps":[{"name":"check","ok":true,"output":"ok: check"},{"name":"test","ok":true,"output":"ok listed=0 picked=2 executed=2 passed=2 failed=0 skipped=0 refused=0"}],"findings":[]}
```

A finding has a `rule`, a `file`, a `line` and a `message`. See
[the command reference](../reference/cli.md#json-output).

## What to watch

- The findings come from reading source text. They catch slips and do not prove that a query is
  right. Ask for a test with a second user.
- A rule can be silenced in code, for example with `// repeats:` or a `_user` name. Review these.
- Weakening a type or a test makes a check pass and the app worse.

Blood has its own guide for agents: `blood guide`.

To work on Bloody itself, read
[AGENTS.md](https://github.com/onurceri/bloodyapi/blob/main/AGENTS.md) in the repository.
