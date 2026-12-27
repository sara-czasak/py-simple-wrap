# PR Checklist Template

> **Quick start:** Copy the checklist below into your pull request description, replace the placeholders, and check off each item before clicking **Create pull request**.

## Copy-paste template

```markdown
## What changed
- [One-line summary of what you added or fixed]
- [Any other file you updated, if applicable]

Fixes #<issue-number>

## Before submitting
- [ ] I read `CONTRIBUTING.md` and followed the repo guidelines.
- [ ] My change is focused on one issue (no unrelated edits).
- [ ] All filenames, links, and headings match existing repo style.
- [ ] If I added code, I included or updated tests and docstrings.
- [ ] If I added a Contributor Hub guide, I linked it in `docs/contributor-hub/index.md` and `mkdocs.yml`.
- [ ] I checked my diff on GitHub (**Files changed**) for typos or formatting issues.
```

## Optional: Why each item matters

- **`Fixes #<issue-number>`** automatically links your PR to the issue and closes it once merged.
- **Focused changes** make it much faster for maintainers to review and merge your work.
- **Checking the diff** catches accidental blank lines, typos, or wrong indentation before review.
- **Updating `index.md` and `mkdocs.yml`** ensures new docs pages actually show up in the site navigation.
