import pytest

from py_simple_package.src.py_simple import (
    print_centered as public_print_centered,
    print_styled as public_print_styled,
)
from py_simple_package.src.py_simple.easy_terminal import (
    EasyTerminal,
    prompt_choice,
    prompt_int,
    prompt_password,
    prompt_yes_no,
    print_centered,
    print_panel,
    print_rule,
    print_styled,
    print_table,
)


def test_init_default_color():
    terminal = EasyTerminal("Hello")
    assert terminal.color == "#ffffff"


def test_init_defaults():
    terminal = EasyTerminal("Hello")
    assert terminal.bg_color is None
    assert terminal.color_scheme is None
    assert terminal.weight is None
    assert terminal.styles == {}
    assert terminal.style_chain is None


def test_set_color():
    terminal = EasyTerminal("Hello")
    colors = [
        "red",
        "blue",
        "green",
        "yellow",
        "#bee6c9",
        "#99238d",
        "#1c0219",
        "#454138",
    ]
    for color in colors:
        result = terminal.set_color(color)
        assert terminal.color == color
        assert result is terminal


def test_set_bg_color():
    terminal = EasyTerminal("Hello")
    colors = [
        "red",
        "blue",
        "green",
        "yellow",
        "#bee6c9",
        "#99238d",
        "#1c0219",
        "#454138",
    ]
    for color in colors:
        result = terminal.set_bg_color(color)
        assert terminal.bg_color == color
        assert result is terminal


def test_set_bold():
    terminal = EasyTerminal("Hello")
    result = terminal.set_bold()
    assert terminal.weight == "bold"
    assert terminal.styles["weight"] == "bold"
    assert result is terminal


def test_set_light_weight():
    terminal = EasyTerminal("Hello")
    result = terminal.set_light_weight()
    assert terminal.weight == "dim"
    assert terminal.styles["weight"] == "dim"
    assert result is terminal


def test_weight_replaces_previous():
    terminal = EasyTerminal("Hello")
    terminal.set_bold()
    terminal.set_light_weight()
    assert terminal.weight == "dim"
    assert terminal.styles["weight"] == "dim"


def test_check_color_scheme_without_bg():
    terminal = EasyTerminal("Hello")
    terminal.set_color("red")
    terminal._check_color_scheme()
    assert terminal.color_scheme == "red"


def test_check_color_scheme_with_bg():
    terminal = EasyTerminal("Hello")
    terminal.set_color("red")
    terminal.set_bg_color("blue")
    terminal._check_color_scheme()
    assert terminal.color_scheme == "red on blue"


def test_chain_styles_combines_everything():
    terminal = EasyTerminal("Hello")
    terminal.set_color("red")
    terminal.set_bg_color("blue")
    terminal.set_bold()
    terminal._chain_styles()
    assert terminal.style_chain == "bold red on blue"


def test_show_prints_text(capsys):
    terminal = EasyTerminal("Hello World")
    terminal.show()
    captured = capsys.readouterr()
    assert captured.out == "Hello World\n"


def test_show_with_styles_still_prints_text(capsys):
    terminal = (
        EasyTerminal("Hello World").set_color("red").set_bg_color("blue").set_bold()
    )
    terminal.show()
    captured = capsys.readouterr()
    assert captured.out == "Hello World\n"


def test_show_applies_final_style_only_when_called(monkeypatch):
    from unittest.mock import Mock

    console = Mock()
    monkeypatch.setattr("rich.console.Console", lambda: console)

    terminal = EasyTerminal("Hello").set_color("red").set_bg_color("blue")
    terminal.set_light_weight().set_bold()
    console.print.assert_not_called()

    terminal.show()

    console.print.assert_called_once_with("Hello", style="bold red on blue")


def test_print_styled_prints_text(capsys):
    print_styled("Simple text")
    captured = capsys.readouterr()
    assert captured.out == "Simple text\n"


def test_print_styled_with_styles(capsys):
    print_styled("Styled", color="green", bg_color="yellow", bold=True)
    captured = capsys.readouterr()
    assert captured.out == "Styled\n"


def test_print_styled_with_dim(capsys):
    print_styled("Dimmed text", color="cyan", dim=True)
    captured = capsys.readouterr()
    assert captured.out == "Dimmed text\n"


def test_print_styled_delegates_to_easy_terminal(monkeypatch):
    calls = []

    class DummyTerminal:
        def __init__(self, text):
            calls.append(("init", text))

        def set_color(self, color):
            calls.append(("set_color", color))
            return self

        def set_bg_color(self, bg_color):
            calls.append(("set_bg_color", bg_color))
            return self

        def set_bold(self):
            calls.append(("set_bold",))
            return self

        def set_light_weight(self):
            calls.append(("set_light_weight",))
            return self

        def show(self):
            calls.append(("show",))

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_terminal.EasyTerminal",
        DummyTerminal,
    )

    print_styled("Test message", color="red", bg_color="blue", bold=True)
    assert calls == [
        ("init", "Test message"),
        ("set_color", "red"),
        ("set_bg_color", "blue"),
        ("set_bold",),
        ("show",),
    ]

    calls.clear()
    print_styled("Test 2", color="green", dim=True)
    assert calls == [
        ("init", "Test 2"),
        ("set_color", "green"),
        ("set_light_weight",),
        ("show",),
    ]

    calls.clear()
    print_styled("Both weights", bold=True, dim=True)
    assert calls == [
        ("init", "Both weights"),
        ("set_color", "#ffffff"),
        ("set_bold",),
        ("show",),
    ]
    assert ("set_light_weight",) not in calls


def test_print_styled_both_bold_and_dim_output(capsys):
    print_styled("Both bold and dim", bold=True, dim=True)
    captured = capsys.readouterr()
    assert captured.out == "Both bold and dim\n"


def test_print_styled_public_import():
    assert public_print_styled is print_styled


def test_print_centered_with_explicit_width(capsys):
    print_centered("Hi", width=10)
    assert capsys.readouterr().out == "    Hi    \n"


def test_print_centered_uses_terminal_width(monkeypatch, capsys):
    import os
    import shutil

    monkeypatch.setattr(
        shutil,
        "get_terminal_size",
        lambda *args, fallback=None, **kwargs: os.terminal_size((10, 24)),
    )
    print_centered("Hi")
    assert capsys.readouterr().out == "    Hi    \n"


def test_print_centered_long_text_does_not_crash(capsys):
    print_centered("toolongtext", width=5)
    out = capsys.readouterr().out.replace("\n", "").replace(" ", "")
    assert out == "toolongtext"


def test_print_centered_public_import():
    assert public_print_centered is print_centered


def test_print_rule_default_heading(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "20")
    assert print_rule() is None
    captured = capsys.readouterr()
    assert captured.out == "─" * 20 + "\n"
    assert captured.err == ""


@pytest.mark.parametrize(
    "title,expected",
    [
        ("", "─" * 20 + "\n"),
        ("Hi", "──────── Hi ────────\n"),
        ("雪", "──────── 雪 ────────\n"),
        ("café", "─────── café ───────\n"),
        ("[red]", "────── [red] ───────\n"),
        (42, "──────── 42 ────────\n"),
    ],
)
def test_print_rule_heading_output(title, expected, monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "20")
    assert print_rule(title) is None
    captured = capsys.readouterr()
    assert captured.out == expected
    assert captured.err == ""


@pytest.mark.parametrize("width", [1, 3, 8, 20])
@pytest.mark.parametrize(
    "title", ["", "A very long heading", "雪と月", "[bold]literal[/bold]"]
)
def test_print_rule_fits_narrow_console(width, title, monkeypatch, capsys):
    from rich.cells import cell_len

    monkeypatch.setenv("COLUMNS", str(width))
    print_rule(title)
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert len(lines) == 1
    assert 0 < cell_len(lines[0]) <= width
    assert "\x1b[" not in captured.out
    assert captured.err == ""


def test_print_rule_output_is_late_bound_to_stdout(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "20")
    print_rule("First")
    first = capsys.readouterr()
    print_rule("Second")
    second = capsys.readouterr()
    assert "First" in first.out and "Second" not in first.out
    assert "Second" in second.out and "First" not in second.out


def test_print_rule_public_imports(monkeypatch, capsys):
    from py_simple import print_rule as public_print
    from py_simple.easy_terminal import print_rule as module_print

    monkeypatch.setenv("COLUMNS", "20")
    assert public_print is module_print
    public_print(title="Hi")
    assert capsys.readouterr().out == "──────── Hi ────────\n"


def test_print_table_basic_output(capsys):
    data = {"Col1": ["A", "B"], "Col2": ["C", "D"]}

    print_table(data, style="cyan")
    captured = capsys.readouterr()

    assert "Col1" in captured.out
    assert "Col2" in captured.out
    assert "A" in captured.out
    assert "D" in captured.out


def test_print_table_invalid_style_falls_back_to_white(monkeypatch):
    calls = []

    class DummyTable:
        def add_column(self, name, style):
            calls.append(("add_column", name, style))

        def add_row(self, *args, style):
            calls.append(("add_row", args, style))

    class DummyConsole:
        def print(self, table):
            calls.append(("print",))

    monkeypatch.setattr("rich.table.Table", DummyTable)
    monkeypatch.setattr("rich.console.Console", lambda: DummyConsole())

    data = {"Test": ["Value"]}

    print_table(data, style="not_valid")

    assert ("add_column", "Test", "white") in calls
    assert ("add_row", ("Value",), "white") in calls


def test_print_table_unequal_column_lengths(capsys):
    data = {"Col1": ["A", "B", "C"], "Col2": ["X"]}
    print_table(data, style="green")
    captured = capsys.readouterr()
    assert "Col1" in captured.out
    assert "Col2" in captured.out
    assert "A" in captured.out
    assert "C" in captured.out


def test_print_table_preserves_blank_cells_and_column_order(monkeypatch):
    from unittest.mock import Mock

    console = Mock()
    monkeypatch.setattr("rich.console.Console", lambda: console)

    print_table({"Name": ["Ada", "Grace"], "Score": [10], "Notes": []}, style="cyan")

    console.print.assert_called_once()
    table = console.print.call_args.args[0]
    assert [column.header for column in table.columns] == ["Name", "Score", "Notes"]
    assert [list(column.cells) for column in table.columns] == [
        ["Ada", "Grace"],
        ["10", ""],
        ["", ""],
    ]
    assert all(column.style == "cyan" for column in table.columns)
    assert all(row.style == "cyan" for row in table.rows)


def test_print_table_non_string_values(capsys):
    data = {
        "ID": [1, 2, 3],
        "Active": [True, False, True],
        "Score": [95.5, 82.0, 88.5],
    }
    print_table(data, style="blue")
    captured = capsys.readouterr()

    assert "ID" in captured.out
    assert "Active" in captured.out
    assert "Score" in captured.out
    assert "1" in captured.out
    assert "True" in captured.out
    assert "95.5" in captured.out


def test_print_panel_basic_output(capsys):
    print_panel("Important notice", style="green")
    captured = capsys.readouterr()
    assert "Important notice" in captured.out


def test_print_panel_with_title_and_subtitle(capsys):
    print_panel("System ready", title="Status", subtitle="v1.0", style="cyan")
    captured = capsys.readouterr()
    assert "System ready" in captured.out
    assert "Status" in captured.out
    assert "v1.0" in captured.out


def test_print_panel_invalid_style_falls_back_to_white(monkeypatch):
    calls = []

    class DummyPanel:
        def __init__(self, text, **kwargs):
            calls.append((text, kwargs))

    class DummyConsole:
        def print(self, panel):
            calls.append(("print",))

    monkeypatch.setattr("rich.panel.Panel", DummyPanel)
    monkeypatch.setattr("rich.console.Console", lambda: DummyConsole())

    print_panel("Testing fallback", style="invalid_style_xyz")

    assert ("Testing fallback", {"style": "white"}) in calls


def test_print_panel_converts_non_string(capsys):
    print_panel(12345, title=999, subtitle=True)
    captured = capsys.readouterr()
    assert "12345" in captured.out
    assert "999" in captured.out
    assert "True" in captured.out


def test_print_panel_is_public():
    from py_simple import print_panel as public_print_panel
    from py_simple.easy_terminal import print_panel as module_print_panel

    assert public_print_panel is module_print_panel


def test_prompt_choice_returns_selected_option(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda prompt: "2")

    result = prompt_choice("Choose a color:", ["Red", "Blue"])

    assert result == "Blue"
    assert capsys.readouterr().out == "Choose a color:\n1. Red\n2. Blue\n"


@pytest.mark.parametrize("answer", ["", "0", "3", "not a number"])
def test_prompt_choice_reprompts_for_invalid_input(answer, monkeypatch, capsys):
    answers = iter([answer, "1"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    result = prompt_choice("Choose:", ["One", "Two"])

    assert result == "One"
    assert capsys.readouterr().out == (
        "Choose:\n1. One\n2. Two\nPlease enter a number between 1 and 2.\n"
    )


def test_prompt_choice_accepts_whitespace_and_single_choice(monkeypatch, capsys):
    prompts = []
    monkeypatch.setattr(
        "builtins.input", lambda prompt: prompts.append(prompt) or "  1  "
    )

    assert prompt_choice("Choose:", ["Only option"]) == "Only option"
    assert prompts == ["Enter choice: "]
    assert capsys.readouterr().out == "Choose:\n1. Only option\n"


def test_prompt_choice_rejects_empty_choices():
    with pytest.raises(ValueError, match="at least one option"):
        prompt_choice("Choose:", [])


def test_ask_choice_alias(monkeypatch, capsys):
    from py_simple import ask_choice, prompt_choice
    from py_simple.easy_terminal import ask_choice as module_ask_choice

    assert ask_choice is module_ask_choice is prompt_choice
    answers = iter(["", "two", "0", "3", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    assert ask_choice("Difficulty", ["easy", "hard"]) == "hard"
    output = capsys.readouterr().out
    assert "Difficulty\n1. easy\n2. hard" in output
    assert output.count("Please enter a number between 1 and 2.") == 4


def test_prompt_choice_public_import():
    from py_simple import prompt_choice as public_prompt_choice
    from py_simple.easy_terminal import prompt_choice as module_prompt_choice

    assert public_prompt_choice is module_prompt_choice


@pytest.mark.parametrize("answer", ["42", "-7", "0"])
def test_prompt_int_returns_integer(monkeypatch, answer):
    monkeypatch.setattr("builtins.input", lambda *args: answer)

    result = prompt_int("Temperature in degrees")

    assert isinstance(result, int)
    assert result == int(answer)


def test_prompt_int_retries_invalid_input(monkeypatch, capsys):
    answers = iter(["abc", "1.5", "", "8"])
    monkeypatch.setattr("builtins.input", lambda *args: next(answers))

    assert prompt_int("Enter a number") == 8
    assert capsys.readouterr().out.count("Enter a number") == 4


def test_prompt_int_public_import():
    from py_simple import prompt_int as public_prompt_int
    from py_simple.easy_terminal import prompt_int as module_prompt_int

    assert public_prompt_int is module_prompt_int


def test_prompt_password_hides_input_and_returns_value(monkeypatch):
    import getpass

    calls = []
    monkeypatch.setattr(
        getpass,
        "getpass",
        lambda prompt: calls.append(prompt) or "secret-value",
    )

    result = prompt_password("API token: ")

    assert result == "secret-value"
    assert calls == ["API token: "]


def test_prompt_password_uses_default_prompt(monkeypatch):
    import getpass

    calls = []
    monkeypatch.setattr(
        getpass,
        "getpass",
        lambda prompt: calls.append(prompt) or "secret-value",
    )

    assert prompt_password() == "secret-value"
    assert calls == ["Password: "]


def test_prompt_password_public_import():
    from py_simple import prompt_password as public_prompt_password
    from py_simple.easy_terminal import prompt_password as module_prompt_password

    assert public_prompt_password is module_prompt_password


@pytest.mark.parametrize("answer", ["y", "Y", "yes", "YES", "  Yes  "])
def test_prompt_yes_no_returns_true_for_yes(answer, monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or answer)

    assert prompt_yes_no("Continue?") is True
    assert prompts == ["Continue? [y/n]: "]


@pytest.mark.parametrize("answer", ["n", "N", "no", "NO", "  No  "])
def test_prompt_yes_no_returns_false_for_no(answer, monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or answer)

    assert prompt_yes_no("Delete file?") is False
    assert prompts == ["Delete file? [y/n]: "]


@pytest.mark.parametrize(
    "default,answer,expected,hint",
    [(True, "no", False, "[Y/n]"), (False, "yes", True, "[y/N]")],
)
def test_prompt_yes_no_explicit_answer_overrides_default(
    default, answer, expected, hint, monkeypatch
):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or answer)

    assert prompt_yes_no("Continue?", default=default) is expected
    assert prompts == [f"Continue? {hint}: "]


def test_prompt_yes_no_uses_default_true_on_empty_input(monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or "")

    assert prompt_yes_no("Proceed?", default=True) is True
    assert prompts == ["Proceed? [Y/n]: "]


def test_prompt_yes_no_uses_default_false_on_empty_input(monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or "   ")

    assert prompt_yes_no("Overwrite?  ", default=False) is False
    assert prompts == ["Overwrite? [y/N]: "]


@pytest.mark.parametrize("invalid", ["", "maybe", "1", "yeah"])
def test_prompt_yes_no_reprompts_on_invalid_input(invalid, monkeypatch, capsys):
    answers = iter([invalid, "y"])
    monkeypatch.setattr("builtins.input", lambda p: next(answers))

    assert prompt_yes_no("Continue?") is True
    assert capsys.readouterr().out == "Please enter 'y' or 'n'.\n"


@pytest.mark.parametrize("bad_default", [1, 0, "yes", []])
def test_prompt_yes_no_rejects_non_bool_default(bad_default):
    with pytest.raises(TypeError, match="True, False, or None"):
        prompt_yes_no("Continue?", default=bad_default)


def test_prompt_yes_no_public_import():
    from py_simple import prompt_yes_no as public_prompt_yes_no
    from py_simple.easy_terminal import prompt_yes_no as module_prompt_yes_no

    assert public_prompt_yes_no is module_prompt_yes_no


def test_print_progress_bar_basic(capsys):
    from py_simple.easy_terminal import print_progress_bar

    print_progress_bar(5, 10, width=10)
    assert capsys.readouterr().out == "[#####-----] 50%\n"


def test_print_progress_bar_with_label_and_clamping(capsys):
    from py_simple.easy_terminal import print_progress_bar

    print_progress_bar(0, 4, width=8, label="Build")
    assert capsys.readouterr().out == "Build: [--------] 0%\n"

    print_progress_bar(15, 10, width=8, label="Build")
    assert capsys.readouterr().out == "Build: [########] 100%\n"


@pytest.mark.parametrize(
    "current,total,width,exc",
    [
        (-1, 10, 10, ValueError),
        (5, 0, 10, ValueError),
        (5, -5, 10, ValueError),
        (5, 10, 0, ValueError),
        (True, 10, 10, TypeError),
        (5, False, 10, TypeError),
        (5, 10, 10.5, TypeError),
        (float("nan"), 10, 10, ValueError),
        (float("inf"), 10, 10, ValueError),
        (float("-inf"), 10, 10, ValueError),
        (5, float("nan"), 10, ValueError),
        (5, float("inf"), 10, ValueError),
        (5, float("-inf"), 10, ValueError),
    ],
)
def test_print_progress_bar_validation(current, total, width, exc):
    from py_simple.easy_terminal import print_progress_bar

    with pytest.raises(exc):
        print_progress_bar(current, total, width=width)


@pytest.mark.parametrize(
    "current,total,width,expected",
    [
        (0.25, 1.0, 8, "[##------] 25%\n"),
        (2.0, 3.0, 5, "[###--] 67%\n"),
        (1.0, 1.0, 1, "[#] 100%\n"),
    ],
)
def test_print_progress_bar_fractional_values(current, total, width, expected, capsys):
    from py_simple.easy_terminal import print_progress_bar

    assert print_progress_bar(current, total, width=width) is None
    assert capsys.readouterr().out == expected


def test_print_progress_bar_default_width(capsys):
    from py_simple.easy_terminal import print_progress_bar

    print_progress_bar(1, 4)
    assert capsys.readouterr().out == "[" + "#" * 10 + "-" * 30 + "] 25%\n"


@pytest.mark.parametrize(
    "current,total,width,message",
    [
        ("5", 10, 10, "current must be an int or float"),
        (5, "10", 10, "total must be an int or float"),
        (5, 10, True, "width must be an int"),
    ],
)
def test_print_progress_bar_rejects_wrong_types(current, total, width, message, capsys):
    from py_simple.easy_terminal import print_progress_bar

    with pytest.raises(TypeError, match=message):
        print_progress_bar(current, total, width=width)
    assert capsys.readouterr().out == ""


def test_print_progress_bar_large_integers(capsys):
    from py_simple.easy_terminal import print_progress_bar

    print_progress_bar(10**400, 10**400, width=10)
    assert capsys.readouterr().out == "[##########] 100%\n"

    print_progress_bar(10**400, 1, width=10)
    assert capsys.readouterr().out == "[##########] 100%\n"


def test_print_progress_bar_public_import():
    from py_simple import print_progress_bar as public_fn
    from py_simple.easy_terminal import print_progress_bar as module_fn

    assert public_fn is module_fn


def test_easy_terminal_last_color_and_bg_win():
    terminal = EasyTerminal("Hello")
    terminal.set_color("red").set_color("green")
    terminal.set_bg_color("blue").set_bg_color("yellow")
    terminal._chain_styles()
    assert terminal.style_chain == "green on yellow"


def test_easy_terminal_chain_without_weight():
    terminal = EasyTerminal("Hello").set_color("cyan")
    terminal._chain_styles()
    assert terminal.style_chain == "cyan"


def test_easy_terminal_show_empty_text(capsys):
    EasyTerminal("").show()
    assert capsys.readouterr().out == "\n"


def test_print_styled_converts_non_string_text(capsys):
    print_styled(12345)
    assert capsys.readouterr().out == "12345\n"


def test_print_centered_converts_non_string_text(capsys):
    print_centered(42, width=6)
    assert capsys.readouterr().out == "  42  \n"


def test_print_table_empty_dict_does_not_crash(capsys):
    print_table({})
    assert capsys.readouterr().err == ""


def test_print_table_all_empty_columns(capsys):
    print_table({"A": [], "B": []})
    out = capsys.readouterr().out
    assert "A" in out
    assert "B" in out


def test_print_panel_valid_style_and_no_title_kwargs(monkeypatch):
    calls = []

    class DummyPanel:
        def __init__(self, text, **kwargs):
            calls.append((text, kwargs))

    class DummyConsole:
        def print(self, panel):
            calls.append(("print",))

    monkeypatch.setattr("rich.panel.Panel", DummyPanel)
    monkeypatch.setattr("rich.console.Console", lambda: DummyConsole())

    print_panel("Ready", style="green")

    assert calls == [("Ready", {"style": "green"}), ("print",)]


def test_prompt_choice_reprompts_for_non_decimal_digit(monkeypatch, capsys):
    answers = iter(["²", "1"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    assert prompt_choice("Choose:", ["One"]) == "One"
    assert "Please enter a number between 1 and 1." in capsys.readouterr().out


def test_prompt_yes_no_converts_non_string_question(monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda p: prompts.append(p) or "y")

    assert prompt_yes_no(42) is True
    assert prompts == ["42 [y/n]: "]
