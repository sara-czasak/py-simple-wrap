# Contributor Hub

New here, or making your first contribution to an open-source project ever? You're in the right place. Nobody expects you to already know how this project formats things — that's what this page is for.

Pick whatever's stressing you out below, and go straight to it. You don't need to read all of it, and you don't need to read it in order.

## What do you need help with?

**📝 "I need to write a docstring and I don't know what that even means."**
The [Docstring Template](docstring_template.md) has a copy-paste block — just fill in the blanks. It also explains *why* the format looks the way it does, in case you're curious, but you don't have to read that part to use it.

**📖 "I added a new module and need to write a tutorial page, but I've never written docs before."**
The [Tutorial Template](tutorial_template.md) walks through the exact structure every tutorial page in this project uses, with a real example to copy from. You're not writing from a blank page.

**🧩 "The issue asks for a project that uses two modules, not one module page."**
The [Project-Based Tutorial Template](project_tutorial_template.md) is the fill-in-the-blanks page for that build, plus where it goes in `mkdocs.yml`.

**🚨 "My function needs to raise an error, and I don't know how this project wants errors to look."**
The [Custom Exception Template](error_template.md) has a fill-in-the-blanks class definition, plus a worked example showing both raising and catching it. Errors sound intimidating, but the pattern here is always the same one — once you've seen it once, you'll recognize it everywhere in this codebase.

**🏗️ "I want to add a brand-new module from scratch, from file creation to tests."**
The [Adding a New Module Guide](new_module_template.md) walks through the complete checklist, file locations, docstring requirements, and testing steps.

**✏️ "The issue asks me to add one function to a module that already exists."**
The [Adding a Function to an Existing Module](expand_module_template.md) guide lists the files to touch, where the tests go, and how to export the helper without creating a new module.

**🪢 "Rebase stopped on `__init__.py` or `mkdocs.yml`. What do I keep?"**
The [Rebase Conflicts on Shared Files](rebase_conflicts_template.md) guide shows how to keep main's new lines and your addition, then continue the rebase.

**🏷️ "I don't know how to add type hints to my function parameters and return value."**
The [Type Hints Template](type_hints_template.md) provides a cheat-sheet and copy-paste examples for modern Python typing (`list[str]`, `str | None`, `str | Path`, etc.) so editor autocomplete and type checkers work smoothly.

**📦 "My helper works in its module, but I cannot import it from py_simple."**
The [Public API Export Template](public_api_template.md) shows where to expose a helper, how to check both import paths, and how to avoid name collisions.

**🌐 "My test calls a website. How do I test it without going online?"**
The [Network Test Template](network_tests_template.md) gives you a working example with fake responses and request failures, then shows which parts to change for your own helper.

**🕰️ "My helper calls datetime.now() or date.today(). How do I test it without depending on the real clock?"**
The [Testing Time-Dependent Helpers](time_tests_template.md) guide shows how to freeze the clock with pytest's `monkeypatch`, patch the reference used by the module under test, and cover midnight, month-end, leap-day and timezone boundaries.

**🧪 "My test changes files, environment variables or the working directory. How do I keep the next test safe?"**
The [Keeping Tests Isolated](test_isolation_template.md) guide starts with runnable `tmp_path` and `monkeypatch` examples, then shows what gets restored and what stays on disk.

**💥 "My function is supposed to raise an error when given bad input. How do I test that with pytest?"**
The [Testing Exceptions and Error Handling Guide](testing_exceptions_template.md) shows how to assert on custom exception types, match error messages, inspect exception details, and test boundary conditions with parametrization.

**🔢 "My test gets `0.15000000000000002` when I expected `0.15`. What should I assert?"**
The [Testing Numeric Results Guide](numeric_tests_template.md) shows how to compare floating-point results with `pytest.approx` and check money amounts down to the cent with `Decimal`.

**🧹 "A pre-commit check failed, or changed my files. What do I do next?"**
The [Pre-commit Guide](pre_commit_template.md) shows how to run the repository's hooks, review their fixes, and stage and check your files again.

**🔀 "I wrote my changes, but what are the exact steps to test, commit, and open a PR?"**
The [Pull Request Workflow Guide](pr_workflow_template.md) breaks down the complete lifecycle: branch naming, running local pytest and ruff checks, formatting commit messages, opening the pull request, and addressing review feedback.

**❌ "A GitHub Actions check failed on my PR. How do I figure out why?"**
The [Troubleshooting GitHub Actions Checks Guide](ci_troubleshooting_template.md) shows how to find the failed step, match it to this project's test, Pylint, or CodeQL workflow, and share useful details when you need help.

**🎲 "My helper uses randomness. How can its tests pass reliably?"**
The [Testing Random Helpers](random_tests_template.md) guide shows controlled draws, boundary cases, and shuffle checks that accept every valid ordering.

**🔁 "I have multiple inputs and edge cases to test and don't want to copy-paste test functions."**
The [Parametrized Tests Guide](parametrize_tests_template.md) shows how to test tables of inputs, custom test IDs, and expected exceptions cleanly with `@pytest.mark.parametrize`.

**🧩 "My module needs an external third-party package like pygame or matplotlib. How do I handle and test it gracefully?"**
The [Optional Dependency Guide](optional_dependencies_template.md) shows how to safely import optional dependencies, raise friendly custom errors, and test missing package branches with `monkeypatch`.

**📊 "Codecov says my PR dropped coverage, or I want to know which lines my tests missed."**
The [Code Coverage Guide](coverage_template.md) shows how to run `pytest-cov` locally, read the `Missing` lines report, and write tests to hit uncovered branches before you push.

**⏳ "My helper is async. How do I await it in a test without slowing the suite down?"**
The [Testing Async Helpers](async_tests_template.md) guide starts with runnable result and error tests, then explains fake waits and event-loop cleanup.

**🗺️ "I opened the repo and have no idea where anything is."**
The [Understanding the Codebase Layout](codebase_layout_template.md) guide maps every folder — where the code, tests, and docs live, and how the pieces connect.

**🎭 "My helper calls another library, class, or service. How do I mock it in tests?"**
The [Mocking Functions and Services Guide](mocking_services_template.md) shows when to use `unittest.mock.patch` vs `monkeypatch`, explains the "patch where used" rule, and provides copy-paste templates for mocking returns, errors, and clients.

**🖥️ "My function prints output to the terminal or prompts for input. How do I test it without hanging the test runner?"**
The [Terminal & CLI Testing Template](terminal_tests_template.md) shows how to capture standard output and standard error with pytest's `capsys` fixture and simulate interactive user input with `monkeypatch`.

**👀 "I edited a tutorial, guide, or docstring. How do I preview the docs site and check for broken links before pushing?"**
The [Previewing and Checking Docs Locally](docs_preview_template.md) guide gives copy-paste `mkdocs serve` and `mkdocs build --strict` commands, a pre-PR checklist, and quick fixes for common MkDocs warnings.

**🪵 "My helper writes log files or changes log levels. How do I test it without leaking loggers across tests?"**
The [Testing Logging Helpers](logging_tests_template.md) guide gives copy-paste `tmp_path`, `caplog`, and isolated `uuid4()` logger fixtures that close handlers cleanly on every platform.

**💾 "My helper saves or updates a file. How do I check its contents and protect existing data when input is invalid?"**
The [Testing File Formats and Failed Writes](file_format_tests_template.md) guide shows how to check JSON and CSV output with independent readers, compare original bytes after a rejected update, and test a retry.

**🗄️ "My helper uses SQLite. How do I test real database rows without touching my own database?"**
The [Testing SQLite Helpers](sqlite_tests_template.md) guide gives runnable examples for fresh in-memory databases, verifying committed rows through a separate connection, and closing connections safely.
**🧪 "I'm writing a new helper and need a clean starting point for unit tests."**
The [Unit Test Template](unit-test-template.md) gives a copy-paste `pytest` structure covering normal behavior, edge cases, and expected exceptions.

**✅ "I'm about to open a pull request — what should I double-check first?"**
The [PR Checklist Template](pr-checklist-template.md) gives a copy-paste checklist covering linked issues, doc updates, and quick diff checks before you submit.

That's okay too. Open an issue, or mention it in your pull request, and it'll get sorted out together — see [CONTRIBUTING.md](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTING.md) for how to reach out. Nobody's expected to figure this out alone.
