<div align="center" markdown="1">

⚡[Quickstart](https://github.com/sara-czasak/py-simple-wrap/blob/main/QUICKSTART.md) · 📦[Modules](https://github.com/sara-czasak/py-simple-wrap/blob/main/MODULES.md) · 🆘[Support](https://github.com/sara-czasak/py-simple-wrap/blob/main/SUPPORT.md) · 🚀[Contributing](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTING.md) · 🌟[Contributors](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTORS.md) · 📜[Changelog](https://github.com/sara-czasak/py-simple-wrap/blob/main/CHANGELOG.md) · 🔒[Security](https://github.com/sara-czasak/py-simple-wrap/blob/main/SECURITY.md) · 🌱[Code of Conduct](https://github.com/sara-czasak/py-simple-wrap/blob/main/CODE_OF_CONDUCT.md) · ⚖️[License](https://github.com/sara-czasak/py-simple-wrap/blob/main/LICENSE.md)

</div>
<br>

<!-- docs-site-start -->

<div align="center" markdown="1">
<img src="https://raw.githubusercontent.com/sara-czasak/py-simple-wrap/main/docs/assets/logo.jpg" alt="py-simple-wrap logo" width="150" height="150" style="border-radius: 50%; object-fit: cover;">

<h1 id="py-simple-wrap" style="margin-top: 0;">py-simple-wrap</h1>

**Making Python feel like plain English.**

[![PyPI](https://img.shields.io/pypi/v/py-simple-wrap?style=flat-square&logo=pypi&logoColor=white&color=3775A9)](https://pypi.org/project/py-simple-wrap/)
[![Tests](https://img.shields.io/github/actions/workflow/status/sara-czasak/py-simple-wrap/tests.yml?style=flat-square&logo=github&label=tests)](https://github.com/sara-czasak/py-simple-wrap/actions/workflows/tests.yml)
[![Security: SkillsLLM](https://skillsllm.com/security-check/badge.svg?owner=sara-czasak&repo=py-simple-wrap)](https://skillsllm.com/security-check/ClrqG49aEoiZ)
[![Contributors](https://img.shields.io/badge/contributors-111-green?style=flat-square)](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTORS.md)
<!-- [![PyPI Downloads](https://static.pepy.tech/personalized-badge/py-simple-wrap?period=total&units=NONE&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/py-simple-wrap) -->
[![License](https://img.shields.io/badge/license-MIT-yellow?style=flat-square)](https://github.com/sara-czasak/py-simple-wrap/blob/main/LICENSE.md)
[![Discord](https://img.shields.io/discord/1533803449895092245?style=flat-square&logo=discord&logoColor=white&label=discord&color=5865F2)](https://discord.gg/rSgYhafcc)

</div>

py-simple-wrap gives everyday Python tasks names that read like what you want to do. Read a CSV, clean up text, validate input, or work with files without writing the same setup code every time.

**[Quickstart](https://github.com/sara-czasak/py-simple-wrap/blob/main/QUICKSTART.md) · [Docs](https://sara-czasak.github.io/py-simple-wrap/docs/) · [Module Book](https://sara-czasak.github.io/py-simple-wrap/modules/) · [Contribute](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTING.md)**

## ⚡ Try it

**Requires Python 3.11.5 or newer as of v0.10.0.** The core installs without third-party dependencies.

```bash
pip install py-simple-wrap
```

The package is called `py-simple-wrap` on PyPI. In Python, import it as `py_simple`.

**Merge two monthly CSV exports into one file.** For example, put `january.csv` and `february.csv` in the same folder, both with a `Name,Hours` header and a few data rows.

**With py-simple-wrap:**

```python
from py_simple import merge_csv_files

merge_csv_files(["january.csv", "february.csv"], "combined.csv")
```

**With Python's standard library** (for these inputs and a fresh output file):

```python
import csv

with open("combined.csv", "x", newline="", encoding="utf-8") as output:
    writer = csv.writer(output)
    header = None
    for filename in ("january.csv", "february.csv"):
        with open(filename, newline="", encoding="utf-8-sig") as source:
            reader = csv.reader(source, strict=True)
            columns = next(reader, None)
            if not columns:
                raise ValueError(f"No header: {filename}")
            if header is None:
                header = columns
                writer.writerow(header)
            elif columns != header:
                raise ValueError(f"Headers don't match: {filename}")
            writer.writerows(reader)
```

Both versions write the header once and keep the rows in file order. The helper also stages the merge in a temporary file, so it only replaces `combined.csv` once all inputs have been read successfully.

Some features, including web tools, image tools, and terminal formatting, need optional extras. For example, install the web tools with `pip install "py-simple-wrap[web]"`. See the [installation guide](https://github.com/sara-czasak/py-simple-wrap/blob/main/QUICKSTART.md#installation) for more examples or the [package metadata](https://github.com/sara-czasak/py-simple-wrap/blob/main/pyproject.toml) for the full list.

## 🧩 Pick something to build

- **New to Python?** Build a [number guessing game](https://sara-czasak.github.io/py-simple-wrap/docs/tutorial/easy_random_game_project/) you can run and change.
- **Teaching Python?** Try the [Homework Log](https://sara-czasak.github.io/py-simple-wrap/docs/tutorial/homework-log-project/), a short exercise that combines dates and file logging.
- **Automating real work?** Follow the [SQLite-to-CSV exporter](https://sara-czasak.github.io/py-simple-wrap/docs/tutorial/sqlite-csv-exporter-project/) to turn a database query into a shareable report.

## 🛠️ Module Menu

Browse by task below, explore the [Big Book of Modules](https://sara-czasak.github.io/py-simple-wrap/modules/), or open the [full module index](https://github.com/sara-czasak/py-simple-wrap/blob/main/MODULES.md) for docs and tutorials.

- **Files and data:** [Files](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_file_manager/), [CSV](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_csv/), [JSON](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_json/), [SQL](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_sql/), [Dict](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_dict/), [Config](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_config/), [Archive](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_archive/), [Bytes](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_bytes/), [Base64](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_base64/)
- **Text and validation:** [Strings](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_strings/), [Text](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_text/), [Lists](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_lists/), [Regex](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_regex/), [Validator](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_validator/), [Hash](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_hash/)
- **Numbers and math:** [Numbers](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_numbers/), [Math](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_math/), [Stats](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_stats/), [Converter](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_converter/), [Money](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_money/)
- **Time and control flow:** [Dates](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_date_formatter/), [Flow](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_flow/), [Async](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_async/), [Logging](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_logging/)
- **Web and visuals:** [Web](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_web/), [URL](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_url/), [Images](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_images/), [Colors](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_colors/), [Data viz](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_data_visualization/), [Terminal](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_terminal/)
- **Games and generators:** [Game](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_game/), [Random](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_random/), [Generator](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_generator/)
- **AI:** [AI](https://sara-czasak.github.io/py-simple-wrap/docs/reference/easy_ai/)

## 🤝 Make your first contribution

A first PR can be a clearer example, a regression test, or a small helper. You don’t have to know the whole codebase to get started.

- **[Contributor Hub](https://sara-czasak.github.io/py-simple-wrap/docs/contributor-hub/):** Walkthroughs and templates for docstrings, tutorials, tests, and PRs.
- **[Open issues](https://github.com/sara-czasak/py-simple-wrap/issues):** Find a task you’d like to try. Start with the [contributing guide](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTING.md) to see how the project works.
- **[Contributors Quest](https://sara-czasak.github.io/py-simple-wrap/quest/):** Explore quests, achievements, and guilds.

<div align="center" markdown="1">

## py-simple-wrap *collaborators*

<table>
  <tr>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/atiqur-rahman-pro">
        <img src="https://github.com/atiqur-rahman-pro.png" width="100px;" alt="atiqur rahman"/><br />
        <sub><b>atiqur rahman</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/Cid-oe">
        <img src="https://github.com/Cid-oe.png" width="100px;" alt="Cid-oe"/><br />
        <sub><b>Cid-oe</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/SemTiOne">
        <img src="https://github.com/SemTiOne.png" width="100px;" alt="Dane Parin"/><br />
        <sub><b>Dane Parin</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/dave123981">
        <img src="https://github.com/dave123981.png" width="100px;" alt="David King"/><br />
        <sub><b>David King</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/gaoharimran29-glitch">
        <img src="https://github.com/gaoharimran29-glitch.png" width="100px;" alt="Gaohar Imran"/><br />
        <sub><b>Gaohar Imran</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/ghostfix-pm">
        <img src="https://github.com/ghostfix-pm.png" width="100px;" alt="ghostfix-pm"/><br />
        <sub><b>ghostfix-pm</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/jagjitkaur0000">
        <img src="https://github.com/jagjitkaur0000.png" width="100px;" alt="jagjitkaur0000"/><br />
        <sub><b>jagjitkaur0000</b></sub>
      </a>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/sara-czasak">
        <img src="https://github.com/sara-czasak.png" width="100px;" alt="Sara Czasak"/><br />
        <sub><b>Sara Czasak</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="8.6%">
      <a href="https://github.com/Pratham2511">
        <img src="https://github.com/Pratham2511.png" width="100px;" alt="Pratham Pansare"/><br />
        <sub><b>Pratham Pansare</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="8.6%">
      <a href="https://github.com/Utkarsh3725">
        <img src="https://github.com/Utkarsh3725.png" width="100px;" alt="Utkarsh Arya"/><br />
        <sub><b>Utkarsh Arya</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/VidyavathiGK">
        <img src="https://github.com/VidyavathiGK.png" width="100px;" alt="Vidyavathi GK"/><br />
        <sub><b>Vidyavathi GK</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/Onion0121">
        <img src="https://github.com/Onion0121.png" width="100px;" alt="Yassin Azzouzi"/><br />
        <sub><b>Yassin Azzouzi</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="14.28%">
      <a href="https://github.com/Ymax27">
        <img src="https://github.com/Ymax27.png" width="100px;" alt="Ymax27"/><br />
        <sub><b>Ymax27</b></sub>
      </a>
    </td>
    <td align="center" valign="top" width="8.6%">
      <a href="https://github.com/anisayakmitra-in">
        <img src="https://github.com/anisayakmitra-in.png" width="100px;" alt="Sayak Mitra"/><br />
        <sub><b>ANISAYAK MITRA</b></sub>
      </a>
    </td>
  </tr>
</table>

</div>

See the [full contributor roster](https://github.com/sara-czasak/py-simple-wrap/blob/main/CONTRIBUTORS.md) for the people behind the code, docs, tests, and tooling.

## 💬 Get help or share what you build

Need a hand? Start with [Support](https://github.com/sara-czasak/py-simple-wrap/blob/main/SUPPORT.md). If you’ve built something with py-simple-wrap, share it with **#py-simple-wrap**. And if one of the helpers saved you time, a GitHub star helps others find the project.

Have an idea for what would make the project more useful? [Take the two-minute survey](https://docs.google.com/forms/d/e/1FAIpQLSd3P4QCW9s-4izQlklN6q7kDGMlrgYe1I19ae6lAee5Mjbs5A/viewform?usp=header).

[Changelog](https://github.com/sara-czasak/py-simple-wrap/blob/main/CHANGELOG.md) · [Security](https://github.com/sara-czasak/py-simple-wrap/blob/main/SECURITY.md) · [Code of Conduct](https://github.com/sara-czasak/py-simple-wrap/blob/main/CODE_OF_CONDUCT.md) · [MIT License](https://github.com/sara-czasak/py-simple-wrap/blob/main/LICENSE.md)

<sub>Built for beginners, grown by 110+ contributors ✨</sub>
