# `bloody.jobs`

Optional. Background jobs kept in your SQL database and run by a worker process. Since
0.5.0. See [the how-to](../how-to/jobs.md). Source:
[`jobs/jobs.blood`](https://github.com/onurceri/bloodyapi/blob/main/jobs/jobs.blood).

Delivery is **at least once**: a job can run more than once.

## `migration`

```rust
pub fn migration(version: i64, dialect: sql.Dialect = .Sqlite) -> sql.Migration
```

Creates the table `bloody_jobs`. For [Postgres](../how-to/postgres.md), pass `.Postgres`.

## `enqueue` and `enqueue_in`

```rust
pub fn enqueue<T: std.Json>(tx: sql.Tx, name: str, payload: T)
    needs { sql.Db, std.sys.Clock } fails { sql.Error }

pub fn enqueue_in<T: std.Json>(tx: sql.Tx, name: str, payload: T, seconds: u32)
    needs { sql.Db, std.sys.Clock } fails { sql.Error }
```

Adds a job inside `tx`, due now or in `seconds`. `payload` is stored as JSON text, readable by
anyone who can read the database. Jobs queued before a deploy keep their old payload, so a changed
payload type must still read them.

## `Runner`

```rust
pub struct Job { pub id: u64, pub name: str, pub payload: str, pub attempt: u32 }
pub struct Failed { pub reason: str }

pub service Runner {
    fn run(job: Job) fails { Failed }
}
```

Your layer provides it. `id` is the same in every attempt of a job and is never used again.
`attempt` starts at 1. Fail for a name you do not know: a job that returns is removed.

`reason` is kept in the table and written to standard error. The payload is never written there by
this package; keep it out of your reasons too.

## `work`

```rust
pub fn work(name: str) -> u8
    needs { sql.Db, std.sys.Clock, std.sys.Signals, std.sys.Stdio, Runner }
```

Runs due jobs one at a time, the longest due first, and looks for new ones every 100 ms. On
`SIGTERM` or Ctrl-C it finishes the job under way and answers `0`. `name` starts its messages.

## `run_next`

```rust
pub fn run_next() -> bool
    needs { sql.Db, std.sys.Clock, std.sys.Stdio, Runner } fails { sql.Error }
```

Runs one due job. Answers `false` when none was due. For tests.

## Attempts

A job has five attempts. After a failed one it waits:

| Failed attempt | Wait before the next |
|---|---|
| 1 | 10 seconds |
| 2 | 1 minute |
| 3 | 10 minutes |
| 4 | 1 hour |
| 5 | none: the row stays, with its reason |

## The lease

A worker has a job to itself for **5 minutes**. This is the same for every job and cannot be set.

- A job must finish within it, or another worker may run it too. The result of the slower one is
  then ignored in the table.
- When a worker dies in the middle of a job, by a crash or `kill -9`, the job waits until the 5
  minutes are over before it runs again.

While a worker has a job, its row says `the worker stopped before this job finished`. The words
stay if the worker dies, so a job that crashes the worker five times says why it stopped.

## Failed jobs

A failed job stays until you retry or delete it. List them:

```sql
SELECT id, name, attempts, error FROM bloody_jobs WHERE failed = 1;
```

Retry them all:

```sql
UPDATE bloody_jobs SET failed = 0, attempts = 0, run_at = 0, error = NULL WHERE failed = 1;
```

`run_at` is in milliseconds since 1970. A job whose worker died in the fifth attempt is marked as
failed when its lease is over.

## What it does not have

No schedules like cron, no priorities, no named queues, no settings for one job, and no dashboard.
