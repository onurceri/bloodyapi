# The `bloody` command

```text
Usage: bloody <COMMAND>

Commands:
  new    Start a project with accounts, a database, an example feature and tests
  check  Type-check, find unserved or unsafe handlers, and run the tests

Options:
  -h, --help     Print help
  -V, --version  Print version
```

[Install](../index.md#install) builds it from a release. It runs `blood`, which must be on your
`PATH`.

## `bloody new`

```text
Usage: bloody new [OPTIONS] <NAME>

Arguments:
  <NAME>  The project's name, and the folder to make

Options:
      --from <FROM>  The Git repository to take Bloody from [default:
                     https://github.com/onurceri/bloodyapi]
  -h, --help         Print help
```

It writes the project into a new folder, fetches its packages with `blood pkg lock` and compiles
it. The dependencies point at the tag of the command's own version.

The name has 1 to 40 characters: lowercase letters, digits and `_`, starting with a letter.
`bloody`, `http`, `sql`, `std`, `cli`, `starter`, `tls`, `bsqlite` and `schedule` are taken. A
Blood keyword, such as `match`, is found only when the project is compiled; delete the folder
and choose another name.

| Exit code | When |
|---|---|
| `0` | the project is made |
| `1` | the files could not be written, the packages were not fetched, or it does not compile |
| `2` | the name is refused, or the folder exists; nothing was written |

## `bloody check`

```text
Usage: bloody check [OPTIONS]

Options:
      --json  Print one JSON object
  -h, --help  Print help
```

Run it in the project's root folder. It does three things:

1. `blood check`
2. `blood test`, when the first step passed
3. reads your source for [four mistakes](#the-rules)

| Exit code | When |
|---|---|
| `0` | all is well |
| `1` | a step failed or there is a finding |
| `2` | a source file could not be read or is not UTF-8, or the arguments are wrong |

!!! warning "A project needs a test"
    With no tests at all, `blood test` refuses, and `bloody check` says `not ok`.

### The rules

The rules read every `.blood` file below the current folder, except tests (`*_tests.blood`) and
hidden folders.

| Rule | Found when | To settle it |
|---|---|---|
| `unlisted_route` | no code calls `Route_for_<name>(` for a handler | add `Route_for_<name>(mut call)` to the routes |
| `repeatable_post` | a `post_` handler takes `bloody.CurrentUser` and no `bloody.Once` | take `bloody.Once`, or write `// repeats: <why that is fine>` above the handler |
| `unused_user` | a handler takes `bloody.CurrentUser` and never uses it | put the owner in the query, or name it `_user` |
| `renamed_field` | `@std.Json(rename...)` changes a name | name the field as clients should read it |

The rules read text, not types. They catch slips. They do not prove that a query is right; a
test with a second user does that.

### Text output

A new project with four mistakes made in it:

```text
notes.blood:6: renamed_field: `/openapi.json` cannot see this new name and shows the old one; name the field as callers should read it
notes.blood:25: repeatable_post: a repeated `post_notes` does its work twice; take `_once: bloody.Once`, or write `// repeats: <why that is fine>` above it
notes.blood:34: unused_user: `get_notes` never uses `user`, so any signed-in user gets the same rows; put the owner in the query, or name it `_user` if that is meant
notes.blood:44: unlisted_route: `get_notes_by_id` is not served; add `Route_for_get_notes_by_id(mut call)` to the app's routes
not ok
```

These lines come after the output of `check` and `test`. The last line is `ok` or `not ok`.

### JSON output

`bloody check --json` prints one object on one line. This is a passing project, shown on several
lines:

```json
{
  "ok": true,
  "steps": [
    {"name": "check", "ok": true, "output": "ok: check"},
    {"name": "test", "ok": true,
     "output": "ok listed=0 picked=2 executed=2 passed=2 failed=0 skipped=0 refused=0"}
  ],
  "findings": []
}
```

| Field | Holds |
|---|---|
| `ok` | whether all steps passed and there is no finding |
| `steps[]` | `name` (`check` or `test`), `ok`, and `output`: all that `blood` wrote |
| `findings[]` | `rule`, `file`, `line` (from 1) and `message` |

A finding looks like this:

```json
{"rule":"unlisted_route","file":"notes.blood","line":44,"message":"`get_notes_by_id` is not served; add `Route_for_get_notes_by_id(mut call)` to the app's routes"}
```

When `check` fails, there is no `test` step. When a source file cannot be read, a message goes
to standard error and there is no JSON.
