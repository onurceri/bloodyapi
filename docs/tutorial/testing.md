# Testing

A test calls the whole app in memory: routing, access, checks, your handler and real SQL. No
socket is opened. You have `tutorial_tests.blood` since the first page:

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:helpers"
```

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:first-test"
```

Each test provides what the app needs:

| Provided | Stands for |
|---|---|
| `sql.sqlite.MemoryWith(.{ migrations: migrations() })` | a fresh database in memory |
| `std.sys.Clock.Test` | a clock that the test moves |
| `std.sys.Random.Live` | randomness, for session tokens |
| `std.sys.Stdio.Capture` | standard error, kept for the test to read |
| `Routes`, `bloody.App(...)` | your app |

## What to test

For each endpoint: success, no session, bad input, and another user's record.

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:owner-test"
```

## Time

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:clock-test"
```

## Replacing a service

A *service* is a set of functions that a program *provides*. A handler that needs one can get
another in a test. Create `motd.blood`:

```rust
--8<-- "examples/tutorial/motd.blood"
```

Add to `all_routes`:

```rust
--8<-- "examples/tutorial/main.blood:motd-route"
```

In a test, provide a different layer for `Motd`:

```rust
--8<-- "examples/tutorial/tutorial_tests.blood:fake"
```

## Run

`bloody check` type-checks, runs the tests and reads your source. `blood test` runs only the
tests. After the tests of this page:

```text
check: ok: check
test: ok listed=0 picked=5 executed=5 passed=5 failed=0 skipped=0 refused=0
ok
```

`blood guide testing` describes Blood's test tools.

Next: [OpenAPI and /docs](openapi.md).
