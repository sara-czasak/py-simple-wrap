"""
easy_terminal is meant to make it easy to get styled output in the terminal.
Built on top of the rich library — no more memorizing markup strings.
"""

from __future__ import annotations


class EasyTerminal:
    """
    Builds styled terminal text by chaining style methods, then prints it.

    Nothing is printed until show() is called, so you can chain as many
    styles as you like first. Every set_* method returns the object itself,
    which is what makes the chaining work.

    Args:
        text (str): The text to print.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import EasyTerminal

            EasyTerminal("Hello World").set_color("red").set_bold().show()
            ```

        === "The Traditional Way"
            ```python
            from rich.console import Console

            console = Console()
            console.print("Hello World", style="bold red")
            ```
    """

    def __init__(self, text: str) -> None:
        self.text = text
        self.color = "#ffffff"
        self.bg_color = None
        self.color_scheme = None
        self.weight = None
        self.styles = {}
        self.style_chain = None

    def set_color(self, color: str) -> EasyTerminal:
        """
        Sets the text color and returns the object so you can keep chaining.

        Args:
            color (str): A color name ("red"), a hex code ("#ff0000"),
                or an rgb string ("rgb(255,0,0)").

        Returns:
            EasyTerminal: The same object, ready for the next call.

        Example:
            === "The Py_simple Way"
                ```python
                from py_simple import EasyTerminal

                EasyTerminal("Hello").set_color("#ff0000").show()
                ```

            === "The Traditional Way"
                ```python
                from rich.console import Console

                console = Console()
                console.print("Hello", style="#ff0000")
                ```
        """
        self.color = color
        return self

    def set_bg_color(self, color: str) -> EasyTerminal:
        """
        Sets the background color and returns the object for chaining.

        Args:
            color (str): A color name ("blue"), a hex code ("#0000ff"),
                or an rgb string ("rgb(0,0,255)").

        Returns:
            EasyTerminal: The same object, ready for the next call.

        Example:
            === "The Py_simple Way"
                ```python
                from py_simple import EasyTerminal

                EasyTerminal("Hello").set_color("white").set_bg_color("blue").show()
                ```

            === "The Traditional Way"
                ```python
                from rich.console import Console

                console = Console()
                console.print("Hello", style="white on blue")
                ```
        """
        self.bg_color = color
        return self

    def set_bold(self) -> EasyTerminal:
        """
        Makes the text bold and returns the object for chaining.

        Replaces any weight set earlier, so calling set_bold() after
        set_light_weight() leaves the text bold, not both.

        Returns:
            EasyTerminal: The same object, ready for the next call.

        Example:
            === "The Py_simple Way"
                ```python
                from py_simple import EasyTerminal

                EasyTerminal("Hello").set_bold().show()
                ```

            === "The Traditional Way"
                ```python
                from rich.console import Console

                console = Console()
                console.print("Hello", style="bold")
                ```
        """
        self.weight = "bold"
        self.styles["weight"] = self.weight
        return self

    def set_light_weight(self) -> EasyTerminal:
        """
        Makes the text dim (lighter than normal) and returns the object.

        Terminals only have bold, normal and dim, so this is the lightest
        weight available. It replaces any weight set earlier.

        Returns:
            EasyTerminal: The same object, ready for the next call.

        Example:
            === "The Py_simple Way"
                ```python
                from py_simple import EasyTerminal

                EasyTerminal("Hello").set_light_weight().show()
                ```

            === "The Traditional Way"
                ```python
                from rich.console import Console

                console = Console()
                console.print("Hello", style="dim")
                ```
        """
        self.weight = "dim"
        self.styles["weight"] = self.weight
        return self

    def _check_color_scheme(self) -> EasyTerminal:
        """Combines the text and background colors into one rich style."""
        if self.bg_color is not None:
            self.color_scheme = f"{self.color} on {self.bg_color}"
        else:
            self.color_scheme = self.color
        self.styles["color_scheme"] = self.color_scheme
        return self

    def _chain_styles(self) -> EasyTerminal:
        """Joins all chosen styles into a single space-separated string."""
        self._check_color_scheme()
        style_list = list(self.styles.values())
        style_list = [i for i in style_list if i is not None]
        self.style_chain = " ".join(style_list)
        return self

    def show(self) -> None:
        """
        Prints the text to the terminal with all the chosen styles.

        Call this last. Anything you didn't set falls back to the terminal's
        normal look (the text color defaults to white).

        Example:
            === "The Py_simple Way"
                ```python
                from py_simple import EasyTerminal

                EasyTerminal("Hello World").set_color("red").set_bg_color("white").set_bold().show()
                ```

            === "The Traditional Way"
                ```python
                from rich.console import Console

                console = Console()
                console.print("Hello World", style="bold red on white")
                ```
        """
        from rich.console import Console

        self._chain_styles()

        c = Console()
        c.print(self.text, style=self.style_chain)


def print_styled(
    text: str,
    color: str = "#ffffff",
    bg_color: str | None = None,
    bold: bool = False,
    dim: bool = False,
) -> None:
    """
    Prints styled text to the terminal in a single function call.

    Args:
        text (str): The text to print.
        color (str, optional): Text color name ("red"), hex code ("#ff0000"),
            or rgb string ("rgb(255,0,0)"). Defaults to `"#ffffff"`.
        bg_color (str, optional): Background color name ("blue"), hex code
            ("#0000ff"), or rgb string. Defaults to `None`.
        bold (bool, optional): Whether to make the text bold. Defaults to `False`.
            If both `bold` and `dim` are True, `bold` takes precedence.
        dim (bool, optional): Whether to make the text dim (light weight).
            Defaults to `False`. Ignored if `bold` is also True.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import print_styled

            print_styled("Hello World", color="red", bg_color="white", bold=True)
            ```

        === "The Traditional Way"
            ```python
            from rich.console import Console

            console = Console()
            console.print("Hello World", style="bold red on white")
            ```
    """
    terminal = EasyTerminal(str(text)).set_color(color)
    if bg_color is not None:
        terminal.set_bg_color(bg_color)
    if bold:
        terminal.set_bold()
    elif dim:
        terminal.set_light_weight()
    terminal.show()


def print_centered(text: str, width: int | None = None) -> None:
    """
    Prints text centered across the terminal width.

    A one-line way to center a heading or message without working out
    the padding yourself. When no width is given, the current terminal
    width is used.

    Args:
        text (str): The text to print.
        width (int, optional): Width to center within. Defaults to the
            current terminal width.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import print_centered

            print_centered("Hello World")
            ```

        === "The Traditional Way"
            ```python
            from rich.align import Align
            from rich.console import Console

            Console().print(Align.center("Hello World"))
            ```
    """
    import shutil

    from rich.align import Align
    from rich.console import Console

    if width is None:
        width = shutil.get_terminal_size().columns
    Console(width=width).print(Align.center(str(text)))


def print_rule(title: str = "") -> None:
    """
    Print a horizontal divider with an optional centered heading.

    Uses the current console width. Rich fits or shortens the heading
    when the console is narrow; the exact divider depends on the console.

    Args:
        title (str, optional): Heading to show as literal text, without
            interpreting Rich markup. Defaults to an empty string for
            a plain divider. Values are converted to strings, as with
            `print_centered()`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import print_rule

            print_rule("Results")
            ```

        === "The Traditional Way"
            ```python
            from rich.console import Console
            from rich.text import Text

            Console().rule(Text("Results"))
            ```
    """
    from rich.console import Console
    from rich.text import Text

    Console().rule(Text(str(title)))


RICH_STYLES: set[str] = {
    # Standard colors
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
    # Bright colors
    "bright_black",
    "bright_red",
    "bright_green",
    "bright_yellow",
    "bright_blue",
    "bright_magenta",
    "bright_cyan",
    "bright_white",
    # Text modifiers
    "bold",
    "dim",
    "italic",
    "underline",
    "strike",
    "reverse",
    "blink",
    "conceal",
}


def print_table(items: dict[str, list], style: str = "white") -> None:
    """
    Prints a formatted table to the terminal from a dictionary of columns.

    Each key in the dictionary becomes a column header, and the corresponding
    list provides the row values for that column.

    Args:
        items (dict[str, list]): A dictionary where keys are column headers
            and values are lists of row data.
        style (str, optional): The Rich style to apply to the table columns
            and rows. Defaults to `"white"`. If an invalid style name is given,
            it falls back to `"white"`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import print_table

            data = {
                "Name": ["Mario", "Luigi"],
                "Role": ["Admin", "Developer"]
            }
            print_table(data, style="cyan")
            ```

        === "The Traditional Way"
            ```python
            from rich.console import Console
            from rich.table import Table

            console = Console()
            table = Table()
            table.add_column("Name", style="cyan")
            table.add_column("Role", style="cyan")
            table.add_row("Mario", "Admin", style="cyan")
            table.add_row("Luigi", "Developer", style="cyan")
            console.print(table)
            ```
    """
    from itertools import zip_longest
    from rich.console import Console
    from rich.table import Table

    if style not in RICH_STYLES:
        style = "white"

    table = Table()

    for column_name in items.keys():
        table.add_column(str(column_name), style=style)

    for data in zip_longest(*items.values(), fillvalue=""):
        table.add_row(*[str(data_item) for data_item in data], style=style)

    Console().print(table)


def print_panel(
    text: str,
    title: str = "",
    style: str = "white",
    subtitle: str = "",
) -> None:
    """
    Prints text inside a bordered decorative box (panel) in the terminal.

    A clean, one-line way to highlight notices, welcome banners, alerts,
    or important messages without dealing with manual box-drawing characters.

    Args:
        text (str): The content to display inside the panel.
        title (str, optional): A heading displayed on the top border.
            Defaults to `""`.
        style (str, optional): Border and text color style (e.g. `"green"`,
            `"cyan"`, `"red"`). Defaults to `"white"`. If an unrecognized
            style name is provided, it falls back to `"white"`.
        subtitle (str, optional): An optional label displayed on the bottom
            border. Defaults to `""`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import print_panel

            print_panel("System operational", title="Status", style="green")
            ```

        === "The Traditional Way"
            ```python
            from rich.console import Console
            from rich.panel import Panel

            console = Console()
            console.print(Panel("System operational", title="Status", style="green"))
            ```
    """
    from rich.console import Console
    from rich.panel import Panel

    if style not in RICH_STYLES:
        style = "white"

    kwargs = {"style": style}
    if title:
        kwargs["title"] = str(title)
    if subtitle:
        kwargs["subtitle"] = str(subtitle)

    Console().print(Panel(str(text), **kwargs))


def prompt_choice(question: str, choices: list[str]) -> str:
    """
    Displays numbered choices and returns the option selected by the user.

    The function repeats the prompt when the answer is blank or is not a
    number in the displayed range. At least one choice must be provided.

    Args:
        question (str): The question to display above the choices.
        choices (list[str]): The options to display, in their numbered order.

    Returns:
        str: The text of the selected option.

    Raises:
        ValueError: If `choices` is empty.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import prompt_choice

            color = prompt_choice("Choose a color:", ["Red", "Blue"])
            print(color)
            ```

        === "The Traditional Way"
            ```python
            choices = ["Red", "Blue"]
            if not choices:
                raise ValueError("choices must contain at least one option")

            for number, choice in enumerate(choices, start=1):
                print(f"{number}. {choice}")

            while True:
                answer = input("Enter choice: ").strip()
                if answer.isdecimal():
                    selected_number = int(answer)
                    if 1 <= selected_number <= len(choices):
                        color = choices[selected_number - 1]
                        break
                print(f"Please enter a number between 1 and {len(choices)}.")

            print(color)
            ```
    """
    if not choices:
        raise ValueError("choices must contain at least one option")

    print(question)
    for number, choice in enumerate(choices, start=1):
        print(f"{number}. {choice}")

    while True:
        answer = input("Enter choice: ").strip()
        if answer.isdecimal():
            selected_number = int(answer)
            if 1 <= selected_number <= len(choices):
                return choices[selected_number - 1]
        print(f"Please enter a number between 1 and {len(choices)}.")


ask_choice = prompt_choice


def prompt_int(question: str) -> int:
    """
    Asks for a whole number and repeats the question until the input is valid.

    Args:
        question (str): The question to display in the terminal.

    Returns:
        int: The number entered by the user, such as -3, 0, or 12.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple.easy_terminal import prompt_int

            temperature = prompt_int("Temperature in degrees")
            ```

        === "The Traditional Way"
            ```python
            while True:
                try:
                    temperature = int(input("Temperature in degrees: "))
                    break
                except ValueError:
                    print("Please enter a whole number.")
            ```
    """
    from rich.prompt import IntPrompt

    return IntPrompt.ask(question)


def prompt_password(prompt: str = "Password: ") -> str:
    """
    Prompts for a password without displaying the characters being typed.

    Useful for small command-line scripts that need a secret entered
    interactively instead of echoed to the terminal.

    Args:
        prompt (str, optional): The message displayed before input.
            Defaults to `"Password: "`.

    Returns:
        str: The password entered by the user.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple.easy_terminal import prompt_password

            password = prompt_password()
            ```

        === "The Traditional Way"
            ```python
            import getpass

            password = getpass.getpass("Password: ")
            ```
    """
    import getpass

    return getpass.getpass(prompt)


def prompt_yes_no(question: str, default: bool | None = None) -> bool:
    """
    Prompts the user with a yes/no question and returns their answer as a boolean.

    Accepts `"y"`, `"yes"`, `"n"`, and `"no"` (case-insensitive) and repeats
    the prompt until a valid response is entered. When `default` is set to
    `True` or `False`, pressing Enter with no input returns that default value.

    Args:
        question (str): The question to display to the user.
        default (bool | None, optional): Value returned when the user presses
            Enter without typing anything. Displays `[Y/n]` when `True`,
            `[y/N]` when `False`, and `[y/n]` when `None`. Defaults to `None`.

    Returns:
        bool: `True` if the user answered yes, `False` if the user answered no.

    Raises:
        TypeError: If `default` is not `True`, `False`, or `None`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple.easy_terminal import prompt_yes_no

            if prompt_yes_no("Continue?", default=True):
                print("Continuing...")
            ```

        === "The Traditional Way"
            ```python
            while True:
                answer = input("Continue? [Y/n]: ").strip().lower()
                if answer == "":
                    confirmed = True
                    break
                if answer in ("y", "yes"):
                    confirmed = True
                    break
                if answer in ("n", "no"):
                    confirmed = False
                    break
                print("Please enter 'y' or 'n'.")

            if confirmed:
                print("Continuing...")
            ```
    """
    if default is not None and not isinstance(default, bool):
        raise TypeError("default must be True, False, or None")

    if default is True:
        hint = "[Y/n]"
    elif default is False:
        hint = "[y/N]"
    else:
        hint = "[y/n]"

    prompt = f"{str(question).rstrip()} {hint}: "

    while True:
        answer = input(prompt).strip().lower()
        if answer == "" and default is not None:
            return default
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")



def print_progress_bar(
    current: int | float,
    total: int | float,
    width: int = 40,
    label: str = "",
) -> None:
    """
    Prints a formatted ASCII progress bar for a completed fraction of work.

    Values of `current` greater than `total` are clamped to 100% so the bar
    never overflows the configured width.

    Args:
        current (int | float): Completed amount of work (must be >= 0).
        total (int | float): Total amount of work (must be > 0).
        width (int, optional): Number of characters inside the progress bar.
            Defaults to `40`.
        label (str, optional): Optional prefix label printed before the bar.
            Defaults to `""`.

    Returns:
        None: Prints the progress bar to standard output.

    Raises:
        TypeError: If `current` or `total` is not a number, or `width` is not an int.
        ValueError: If `total <= 0`, `current < 0`, or `width <= 0`.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import print_progress_bar

            print_progress_bar(3, 10, width=20, label="Downloading")
            ```

        === "The Traditional Way"
            ```python
            current, total, width = 3, 10, 20
            ratio = 1.0 if current >= total else current / total
            filled = round(width * ratio)
            bar = "#" * filled + "-" * (width - filled)
            print(f"Downloading: [{bar}] {round(ratio * 100)}%")
            ```
    """
    if isinstance(current, bool) or not isinstance(current, (int, float)):
        raise TypeError("current must be an int or float")
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        raise TypeError("total must be an int or float")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width must be an int")

    import math

    if (isinstance(current, float) and not math.isfinite(current)) or (
        isinstance(total, float) and not math.isfinite(total)
    ):
        raise ValueError("current and total must be finite numbers")
    if total <= 0:
        raise ValueError("total must be greater than 0")
    if current < 0:
        raise ValueError("current must be non-negative")
    if width <= 0:
        raise ValueError("width must be greater than 0")

    ratio = 1.0 if current >= total else current / total
    filled = round(width * ratio)
    bar = "#" * filled + "-" * (width - filled)
    percent = round(ratio * 100)
    prefix = f"{label}: " if label else ""
    print(f"{prefix}[{bar}] {percent}%")
