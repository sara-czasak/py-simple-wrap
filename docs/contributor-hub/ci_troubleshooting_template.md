# Troubleshooting GitHub Actions Checks

When you open a pull request, GitHub runs checks to test the project. A red check means one step reported a problem; it does not tell you the cause by itself. This guide shows how to find the useful error, try the same check on your computer, and ask for help with the details a maintainer needs.

## Copy this checklist

    [ ] Open the pull request's Checks tab.
    [ ] Select the failed check and the job that failed.
    [ ] Note the Python version if the job lists one.
    [ ] Open the failed step and find the first useful error above the final exit-code message.
    [ ] Run the matching command locally, if the check has one.
    [ ] Fix the cause, push the change, and check the new run.
    [ ] If you are stuck, share the check link, failing step, and what you tried.

## Find the cause in GitHub

1. Open your pull request and select **Checks** (or select the failed check from the pull request summary).
2. Open the failed workflow run.
3. Select the failed job. If there are several jobs, choose the one marked failed.
4. If the job name includes a Python version, write it down. The test and Pylint workflows use Python 3.11, 3.12, 3.13, and 3.14.
5. Expand the failed step. Read upward from the final error line to find the first message that explains what went wrong.

The last line often says only that a command exited with an error. The helpful clue is usually earlier: a test assertion, an import or setup error, or a Pylint message. Start with the first failed step; later steps can fail because an earlier step did not finish.

A check marked **skipped** or **cancelled** did not pass or fail its command. Read the workflow summary to see why it did not run. For example, the documentation deployment workflow is not a normal pull request check.

A check marked **action_required** or a workflow marked **Awaiting approval** is also not a test failure. For pull requests from forks, GitHub may wait for a maintainer to approve running the workflow. Wait for that approval; do not change your code just to clear this status. If the workflow is still waiting, ask a repository maintainer to review or approve it. Once it runs, read the result as usual.

## Match the check to its local command

Run commands from the repository root. If you have not set up the project yet, follow the environment setup in [CONTRIBUTING.md](../how-to/contributing.md). The commands below use the project's recommended uv environment.

### Run Tests

The Run Tests workflow installs the project extras, installs pytest-cov, and runs the test suite with coverage. To reproduce the full test step:

    uv sync --all-extras
    uv pip install pytest-cov
    uv run pytest --cov=py_simple_package --cov-report=term-missing --cov-report=xml

If you know which test failed, you can first run just that test file. Replace `path/to/test_file.py` with the test file named in the log:

    uv run pytest path/to/test_file.py

A focused run is quicker, but it does not replace the full CI command before you consider the issue resolved. If a test passes locally but fails in CI, check the Python version shown in the failed job and compare the error messages.

### Pylint

The Pylint workflow checks the package source and requires a score of at least 8.5. To reproduce it:

    uv sync --all-extras
    uv pip install pylint
    uv run pylint py_simple_package/src/py_simple --fail-under=8.5

Read the first Pylint message for the file and line it names. Fix the reported issue, then rerun the command.

### CodeQL

CodeQL analyzes Python, GitHub Actions, and JavaScript/TypeScript for security issues. It runs on pull requests to main and also on a schedule. Open the failed analysis job and read the finding or step details. CodeQL findings may need someone familiar with the security context; if you are unsure whether a finding is real or how to fix it, share the alert link and ask before making a broad change.

### Codecov upload

The test workflow uploads a coverage report to Codecov from its Python 3.12 job. Check whether the Run Tests step passed before looking at the upload step. If only the upload step fails, that is a report-upload problem; it does not by itself mean a test failed. Share the failed step with the maintainer if the reason is unclear.

## If the failure is in documentation

The Pages workflow builds and deploys the docs after a version change on main, or when someone starts it manually. It is not a routine check on every documentation pull request.

You can build the docs locally from the repository root:

    uv sync --all-extras
    uv run mkdocs build -d site-build/docs

If the build reports a missing page or navigation entry, check the Markdown links and the site's nav in mkdocs.yml. For help previewing the site in a browser, see [CONTRIBUTING.md](../how-to/contributing.md).

## Decide what to try next

- **A test assertion failed:** Read the expected and actual values, then run that test locally.
- **A dependency or import failed:** Check the install step and the Python version before changing application code.
- **Pylint reported a line:** Fix the named source issue and rerun Pylint.
- **CodeQL reported an alert:** Read the alert details and ask for help if the security impact is unclear.
- **Only a report upload failed:** Check the earlier test step; report upload and test execution are separate steps.
- **The log shows a temporary runner or network problem:** After confirming the log points to infrastructure rather than your code, rerun the failed job once. If it happens again, share the run link with the maintainer.
- **You cannot tell what failed:** Do not guess or make unrelated changes. Share the failed run and ask for help.

## Ask for help with useful details

Copy this into your pull request comment and fill in the blanks:

    Check:
    Failed job (including Python version, if shown):
    Failed step:
    First useful error from the log:
    Command I tried locally:
    Local result:

Link to the failed workflow run. Do not paste credentials, access tokens, or other secrets from logs.

## Before you push a fix

- Rerun the command for the failed check.
- Run the relevant tests for your change.
- Review your diff so it contains only the intended fix.
- Push your commit to the same branch; GitHub will update the pull request checks.

See the [Pull Request Workflow Guide](pr_workflow_template.md) for the full review and submission steps, the [Pre-commit Guide](pre_commit_template.md) for local hooks, and the [Code Coverage Guide](coverage_template.md) for understanding the coverage report.
