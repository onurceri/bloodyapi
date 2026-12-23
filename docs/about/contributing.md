# Contributing

Issues and pull requests are welcome. Read
[AGENTS.md](https://github.com/onurceri/bloodyapi/blob/main/AGENTS.md) first: it maps the code.

## Check your change

In a clone of the repository:

```sh
blood pkg lock
blood run embed.main -- --check
blood build bloody.cli.main -o .blood/bloody
.blood/bloody check
```

`blood lint` also reports advice about Blood's own packages; fix only what is Bloody's.

After a change in `examples/starter`, run `blood run embed.main`, which updates the copy that
`bloody new` writes.

## The documentation

The site is in `docs/`, built with MkDocs and Material for MkDocs. Python is needed only for
this.

```sh
python3 -m venv /tmp/bloody-docs
/tmp/bloody-docs/bin/pip install -r docs/requirements.txt
/tmp/bloody-docs/bin/mkdocs serve
```

Code in the pages comes from files under `examples/`, between `--8<-- [start:name]` and
`[end:name]` comments. A missing file or section fails the build. Change the code there, not in
the page. The tutorial's code is in `examples/tutorial`, so `bloody check` covers it.

A push to `main` publishes the site; a pull request only builds it.

## Ideas for the framework

Bloody stays small. See [why](why-small.md) before you propose a feature.
