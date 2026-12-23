---
hide:
  - navigation
---

# Bloody

<div class="bloody-hero" markdown>

![Bloody: a smiling red drop between two curly braces](assets/icon.png)

**An API framework for [Blood](https://github.com/anomalyco/blood). Write a function. Its signature is the contract.**

[Start the tutorial](tutorial/index.md){ .md-button .md-button--primary }
[Reference](reference/index.md){ .md-button }

</div>

!!! warning "Pre-alpha: not for production"
    Blood is pre-alpha and its cryptography is unaudited. Bloody is just as young, and its API may
    still change. Read the [limits](about/limits.md) before you build on it.

These pages describe Bloody 0.4.2, which works with Blood 0.0.19.

## One function, one endpoint

This handler records pages that a signed-in user has read:

```rust
--8<-- "examples/tutorial/logs.blood:log"
```

Add `Route_for_post_logs(mut call)` to the app's list of routes, and `POST /logs` is served.
Bloody reads the rest from the signature:

| You write | You get |
|---|---|
| `post_logs` | `POST /logs`, answering `201` |
| `user: bloody.CurrentUser` | `401` without a session, before the input is checked |
| `_once: bloody.Once` | a repeated request gets the first answer, not a second row |
| `input: NewLog` | a checked JSON body, with `minimum` and `maximum` in the document |
| `needs { sql.Db }` | what the endpoint touches, in the document |
| `fails { BookError }` | each error's status and code, in the answer and the document |
| `fails { sql.Error }` | a plain `500` for the caller, and the reason in your log |

Ask for 5000 pages of a book, and the answer is:

```json
{"title":"Unprocessable Content","status":422,"code":"bad_input","detail":"pages: expected PagesRead (1 <= self && self <= 1000)"}
```

## Install

You need [Blood 0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19), on macOS on
Apple silicon or on Linux, and Git. Blood's own README lists the
[system requirements](https://github.com/anomalyco/blood#readme).

=== "1. Blood"

    ```sh
    curl -fsSLO https://github.com/anomalyco/blood/raw/v0.0.19/tools/install/install.sh
    sh install.sh --version 0.0.19
    export PATH="$HOME/.blood/bin:$PATH"
    ```

=== "2. The bloody command"

    `~/.local/bin` must be on your `PATH`.

    ```sh
    git clone --branch v0.4.2 https://github.com/onurceri/bloodyapi && cd bloodyapi
    blood pkg lock
    blood build bloody.cli.main -o ~/.local/bin/bloody
    ```

=== "3. A project"

    In any folder outside the clone:

    ```sh
    bloody new journal && cd journal
    bloody check
    blood run journal.main
    ```

    Open <http://127.0.0.1:8080/docs>.

The [first project](tutorial/first-project.md) page explains each step.
