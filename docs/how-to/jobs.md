# Background jobs

Some work should not happen inside a request: an email, a call to another service, a long
calculation. `bloody.jobs` keeps each such job as a row in your database, written in the same
transaction as the work that causes it. A second process, the worker, runs the jobs one at a time.

The code here is from [`examples/jobs`](https://github.com/onurceri/bloodyapi/tree/main/examples/jobs),
where an order is followed by a receipt.

!!! warning
    A job runs **at least once**, not exactly once. It can run again after a crash or a lost
    database write. Write every job so that a second run does no harm.

## Add it to a project

These steps fit a project made by `bloody new`.

**1. The package.** Add a dependency to `package.blood`, next to the other Bloody packages. Give it
the same `url` and `tag` as they have, and `path: "jobs"`. `bloody.jobs` exists since `v0.5.0`,
so move all of them to that tag or a later one.

```rust
Dep { name: "bloody.jobs", source: .Git { url: "https://github.com/onurceri/bloodyapi", tag: "<the tag of your other Bloody packages>", path: "jobs" }, caps: [.Clock, .Env, .Fs, .Net, .Process, .Random, .Scheduler, .Stdio] }
```

Then run `blood pkg lock`.

**2. The table.** Add the migration at the end of your list, under a version that is new in your
app. A project from `bloody new` has 1 to 3, so it takes 4:

```rust
--8<-- "examples/jobs/main.blood:migration"
```

**3. Add jobs.** `enqueue` takes the transaction, a name and any `std.Json` value. The job exists
only if the transaction commits. `enqueue_in` adds a job that waits that many seconds.

```rust
--8<-- "examples/jobs/orders.blood:handler"
```

List the route, `Route_for_post_orders(mut call)`, as for any other handler. This one and its runner
use two tables of their own. To try them as they are, add this migration too, under your next
version, 5:

```rust
--8<-- "examples/jobs/main.blood:tables"
```

In a `bloody.Once` handler, a repeated request adds no second job.

**4. Run them.** Your app has one runner. It gets the job's `id`, `name`, `payload` and `attempt`,
and it succeeds by returning.

```rust
--8<-- "examples/jobs/orders.blood:runner"
```

A service outside your database does not know that a job ran before. Give it `job.id` as its
idempotency key: the id is the same in every attempt and is never used for another job.

**5. The mode.** The same program serves the API, or runs the jobs when `MODE` is `worker`. Add the
`mode` line and the `if` to your `main`, and keep your app's own names:

```rust
--8<-- "examples/jobs/main.blood:main"
```

## Run

Start the API first, then the worker, with the same `DATABASE`:

```sh
blood build jobs.main -o app
./app
```

```sh
MODE=worker ./app
```

When two processes start together and the database is new, or has a migration to run, one of them
can stop with `Error.Busy` or `Error.UniqueViolation`. Start it again. A supervisor does this for
you.

More than one worker may run. Each job is taken by one of them. With [Postgres](postgres.md) they
can run on several machines.

## Keep jobs short, and their transactions shorter

No transaction is open while a job runs. Do not open one around slow work inside a job. SQLite
allows one writer, and the API handles one request at a time: a request that writes waits for your
transaction, and every other request waits behind it, even one that reads nothing. In a test, one
slow transaction in a job stalled the whole API for as long as it was open. After 5 seconds the
waiting write fails with `500`.

A job must also finish within 5 minutes, or another worker may run it too.

## In production

Run the worker as a second service beside [the API's](deploying.md#a-supervisor), for example in
`/etc/systemd/system/myapi-worker.service`:

```ini
[Unit]
Description=My Bloody API, jobs
After=myapi.service
StartLimitIntervalSec=0

[Service]
User=myapi
WorkingDirectory=/srv/myapi
ExecStart=/srv/myapi/app
Environment=MODE=worker
Environment=DATABASE=/srv/myapi/app.db
Restart=on-failure
RestartSec=1
TimeoutStopSec=5min

[Install]
WantedBy=multi-user.target
```

`SIGTERM` lets the job under way finish, then the worker exits with `0`. `TimeoutStopSec` gives it
that time. `Restart=on-failure` also starts it again after a job that divides by zero, which ends
the whole worker but not the API. Without `StartLimitIntervalSec=0`, systemd gives up after five
restarts in ten seconds, and a few bad jobs can cause that many.

## Test

`bloody.jobs.run_next()` runs one due job and says whether there was one. With
`std.sys.Clock.Test`, a test moves the time instead of waiting:

```rust
--8<-- "examples/jobs/orders_tests.blood:worker-test"
```

Failed jobs, retries and the table are in the [reference](../reference/jobs.md).
