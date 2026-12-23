# A short Blood primer

Blood is a new language that looks much like Rust. This page covers only what you meet in
Bloody apps. Blood's own [documentation](https://github.com/anomalyco/blood/tree/main/docs)
and the `blood guide` command cover the rest.

## Files and names

Every file starts with `namespace name`. Files with the same namespace see each other; there are
no imports. `pub` makes a name visible to other namespaces, such as to Bloody.

```rust
let total: u64 = 3          // `let` declares a variable; it can change
let title = "Dune"          // the type can be left out
"hello, ${title}"           // text with a value in it
```

The last expression of a function is its result.

## Types with rules

```rust
--8<-- "examples/tutorial/paths.blood:shelf"
```

A value of `ShelfNumber` always fits the rule. To get the plain number, write
`let number: u64 = shelf`.

## Structs, enums and `derive`

```rust
--8<-- "examples/tutorial/reviews.blood:types"
```

`@derive(...)` asks the compiler to write code for a type: `std.Json` for JSON, `Copy` for
values that are copied and not moved, `bloody.Query`, `bloody.Error` and `sql.Row`.

`Option<str>` is either `.None` or `.Some(text)`. Read it with `if value is .Some(text)`, or give
a default with `value ?? "none"`.

## Errors

```rust
--8<-- "examples/tutorial/books.blood:book"
```

`fails { ... }` lists how a function can fail. `fail` fails, and `?` passes a failure on. A
caller handles failures with `try { ... } catch { ... }`.

## Services and layers

A **service** is a set of functions without a body. A **layer** implements it. `needs { ... }`
says that a function uses a service, and `provide { ... } { ... }` says which layer does the
work inside the braces.

```rust
--8<-- "examples/tutorial/motd.blood:motd"
```

The system is used the same way: reading the clock needs `std.sys.Clock`, and a test can
provide another one.

A missing `provide` is a compile error.

## Things that cost time

- A closure cannot declare `needs`, and a trait method cannot either. Pass services through a
  named function's `needs`.
- `catch { err => ... }` can use `err` only when one error type is left. Name the others first.
- `s.len()` counts bytes. For characters use `std.text.char_count(s)`.
- `sql"... ${value}"` sends `value` as a parameter, never as SQL text.
- To hand a parameter on as your own value, you may need `.clone()` or `move`.

## In your editor

For VS Code, [Bloodier](https://marketplace.visualstudio.com/items?itemName=bloodier.bloodier) adds highlighting, formatting and compiler errors as you type:

```sh
code --install-extension bloodier.bloodier
```

It is a community extension by the author of Bloody, and optional.

## Look things up

```sh
blood map std.text      # list a module
blood show NAME         # explain a definition
blood guide TOPIC       # a subject
```
