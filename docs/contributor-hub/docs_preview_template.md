# Previewing and Checking Docs Locally

Every tutorial, Contributor Hub guide, and Python docstring in `py-simple-wrap` is rendered by [MkDocs](https://www.mkdocs.org/) with Material for MkDocs and `mkdocstrings`. You can preview your exact rendered page in a browser and catch broken links or formatting errors before you open a pull request.

## Quick start (copy-paste)

Run these commands from the repository root:

=== "Using uv"
    ```bash
    # 1. Install the docs dependencies
    uv sync --extra docs

    # 2. Start a local live-reloading preview server
    uv run mkdocs serve
    ```

=== "Using pip"
    ```bash
    # 1. Install the package with the docs extra inside your virtual environment
    pip install -e ".[docs]"

    # 2. Start a local live-reloading preview server
    mkdocs serve
    ```

Open `http://127.0.0.1:8000` in your browser. Saving a `.md` file reloads the page; `mkdocs.yml` also watches `py_simple_package/src/py_simple/` so changes to Python docstrings trigger a reload. Press `Ctrl+C` in your terminal to stop the server.

## Run a strict build check before pushing

Before you commit and push, run a strict build to catch broken internal links, missing nav entries, or docstring parsing warnings:

=== "Using uv"
    ```bash
    uv run mkdocs build --strict
    ```

=== "Using pip"
    ```bash
    mkdocs build --strict
    ```

If the command exits with `0`, your docs build cleanly. The generated `site/` folder is local output. Check `git status --short -- site/` and stage only the source files you intended to change; leave generated files unstaged. Do not run a restore command on `site/`, since it may contain local work you want to keep.

## Pre-PR docs checklist

Use this quick fill-in-the-blanks checklist before opening your PR:

- [ ] New page is saved in the right folder (`docs/tutorial/`, `docs/contributor-hub/`, or `docs/reference/`).
- [ ] New page is registered under `nav:` in `mkdocs.yml` with matching indentation.
- [ ] If adding a Contributor Hub guide, it is also linked from `docs/contributor-hub/index.md`.
- [ ] Code blocks and `=== "Tab"` blocks render cleanly at `http://127.0.0.1:8000`.
- [ ] `mkdocs build --strict` passes with no warnings about your new or edited files.

## Common MkDocs issues and quick fixes

### 1. Broken relative link warning

```text
WARNING - Doc file 'contributor-hub/my_guide.md' contains a link 'tutorial/easy_csv.md', but the target is not found among documentation files.
```

**Fix:** Links in Markdown are relative to the **current file's folder**, not the repository root.

- From `docs/contributor-hub/my_guide.md` to another Contributor Hub guide: use `docstring_template.md`.
- From `docs/contributor-hub/my_guide.md` to a tutorial: use `../tutorial/easy_csv.md`.
- From `docs/tutorial/my-project.md` to another tutorial: use `easy_csv.md`.

### 2. Tabbed code blocks (`=== "The Py_simple Way"`) render as plain text

`mkdocs.yml` enables `pymdownx.tabbed` with `alternate_style: true`. The code block inside each tab **must be indented by 4 spaces** relative to the `===` line:

````markdown
=== "The Py_simple Way"
    ```python
    from py_simple import flip_coin

    print(flip_coin())
    ```

=== "The Traditional Way"
    ```python
    import random

    print(random.choice(["Heads", "Tails"]))
    ```
````

If a docstring contains tabs, keep the 4-space indent relative to the `===` line inside the docstring's `Example:` section as well (see the [Docstring Template](docstring_template.md)).

### 3. New page does not show up in the sidebar

MkDocs only adds pages to the left sidebar when they are listed under `nav:` in `mkdocs.yml`.

- Module tutorials go under `Tutorial: > Module Tutorials:`
- Project-based tutorials go under `Tutorial: > Project-Based Tutorials:`
- Contributor Hub guides go under `Contributor Hub:`
- Reference pages go under `Reference:`

### 4. `mkdocstrings` fails to import your module

```text
ERROR - mkdocstrings: py_simple.easy_my_module could not be found
```

**Fix:** Check that your file lives inside `py_simple_package/src/py_simple/` (which `mkdocs.yml` adds via `paths: [py_simple_package/src]`) and that any optional third-party imports happen inside the function body rather than at module import time (see the [Optional Dependency Guide](optional_dependencies_template.md)).

## Related guides

- [Docstring Template](docstring_template.md) — formatting docstrings rendered by `mkdocstrings`
- [Tutorial Template](tutorial_template.md) — writing a single-module tutorial
- [Project-Based Tutorial Template](project_tutorial_template.md) — writing a multi-module project tutorial
- [Pull Request Workflow Guide](pr_workflow_template.md) — committing, pushing, and opening your PR
