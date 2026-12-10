"""
easy_config aims to simplify creating configuration files.

Writers leave existing destinations, including dangling symlinks, alone
unless overwrite is explicitly enabled. Exclusive creation also preserves
files created by another writer between the existence check and open.
"""

import os
import tomllib
from importlib.resources import files
from typing import TextIO

from .easy_dict import get_nested_value as _get_nested_value


class EasyConfigError(Exception):
    """
    Raised when a config file could not be written.
    This wraps the underlying error (missing template, permission
    denied, no git repository found) so callers only have to catch one
    exception type instead of several.
    Args:
        message (str): Description of what went wrong.
    """

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


def _open_config_output(path: str, overwrite: bool = False) -> TextIO | None:
    """Open an output, or return None if exclusive creation finds it exists."""
    try:
        return open(path, "w" if overwrite else "x", encoding="utf-8")
    except FileExistsError:
        if overwrite:
            raise
        return None


def gh_workflow_config(filename: str, at_root: bool = True) -> None:
    """
    Creates a starter GitHub Actions workflow file from a template.
    The workflow is written to '.github/workflows/<filename>.yml', with
    the placeholder '[NAME]' in the template replaced by filename. Any
    missing folders are created. If the file already exists it is left
    alone.
    Args:
        filename (str): Name for the workflow, without the '.yml'
            extension (e.g. 'issues' -> '.github/workflows/issues.yml').
        at_root (bool, optional): When True, the path is relative to the
            current working directory. When False, the git repository
            root is looked up and the workflow is placed there.
            Defaults to True.
    Returns:
        None
    Raises:
        EasyConfigError: If the template cannot be read, the git repository
            cannot be found, or the workflow file cannot be written.
    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import gh_workflow_config

            gh_workflow_config("issues")
            ```

        === "The Traditional Way"
            ```python
            import os

            os.makedirs(".github/workflows", exist_ok=True)
            with open(".github/workflows/issues.yml", "w",
                      encoding="utf-8") as f:
                f.write(
                    "name: issues\n"
                    "\n"
                    "on:\n"
                    "\n"
                    "jobs:\n"
                    "  build:\n"
                    "    runs-on: ubuntu-latest\n"
                    "\n"
                    "    steps:\n"
                    "      - uses: actions/checkout@v7\n"
                    "      - name:\n"
                    "        run:\n"
                )
            ```
    """
    try:
        if at_root:
            workflow_path = f".github/workflows/{filename}.yml"
        else:
            import git

            git_repo = git.Repo(os.getcwd(), search_parent_directories=True)
            git_root = git_repo.git.rev_parse("--show-toplevel")
            workflow_path = f"{git_root}/.github/workflows/{filename}.yml"
        if not os.path.lexists(workflow_path):
            template_path = (
                files("py_simple") / "config_templates" / "workflow-template.yml"
            )
            with template_path.open(encoding="utf-8") as f:
                template = f.readlines()
            os.makedirs(os.path.dirname(workflow_path), exist_ok=True)
            output = _open_config_output(workflow_path)
            if output is None:
                return
            with output as f:
                for line in template:
                    if "[NAME]" in line:
                        f.write(line.replace("[NAME]", filename))
                    else:
                        f.write(line)
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def create_env_file(
    variables: dict[str, str],
    file_path: str = ".env",
    overwrite: bool = False,
) -> None:
    """
    Creates a .env configuration file with the provided key-value pairs.

    Writes variables in 'KEY=VALUE' format. If the file already exists
    and overwrite is False, the file is left alone. Any missing parent
    directories are created automatically.

    Args:
        variables (dict[str, str]): Dictionary of configuration keys and
            their string values to store in the file.
        file_path (str, optional): Destination path for the .env file.
            Defaults to ".env".
        overwrite (bool, optional): Whether to overwrite an existing file.
            Defaults to False.

    Returns:
        None

    Raises:
        EasyConfigError: If the file or parent directory cannot be written.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import create_env_file

            config = {"PORT": "8000", "DEBUG": "True"}
            create_env_file(config)
            ```

        === "The Traditional Way"
            ```python
            import os

            config = {"PORT": "8000", "DEBUG": "True"}
            if not os.path.exists(".env"):
                parent_dir = os.path.dirname(".env")
                if parent_dir:
                    os.makedirs(parent_dir, exist_ok=True)
                with open(".env", "w", encoding="utf-8") as f:
                    for key, value in config.items():
                        f.write(f"{key}={value}{os.linesep}")
            ```
    """
    if os.path.lexists(file_path) and not overwrite:
        return

    try:
        parent_dir = os.path.dirname(file_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        output = _open_config_output(file_path, overwrite)
        if output is None:
            return
        with output as f:
            for key, value in variables.items():
                f.write(f"{key}={value}\n")
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def requirements_config(
    packages: list[str],
    file_path: str = "requirements.txt",
    overwrite: bool = False,
) -> None:
    """
    Creates a requirements.txt file with the provided package names.

    Writes one package name per line. If the file already exists
    and overwrite is False, the file is left alone. Any missing parent
    directories are created automatically.

    Args:
        packages (list[str]): List of package names to write to the file.
        file_path (str, optional): Destination path for the requirements
            file. Defaults to "requirements.txt".
        overwrite (bool, optional): Whether to overwrite an existing file.
            Defaults to False.

    Returns:
        None

    Raises:
        EasyConfigError: If the file or parent directory cannot be written.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import requirements_config

            requirements_config(["numpy", "pandas", "scikit-learn"])
            ```

        === "The Traditional Way"
            ```python
            packages = ["numpy", "pandas", "scikit-learn"]

            with open("requirements.txt", "w", encoding="utf-8") as f:
                for package in packages:
                    f.write(f"{package}\\n")
            ```
    """
    if os.path.lexists(file_path) and not overwrite:
        return

    try:
        parent_dir = os.path.dirname(file_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        output = _open_config_output(file_path, overwrite)
        if output is None:
            return
        with output as f:
            for package in packages:
                f.write(f"{package}\n")
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def read_env_file(file_path: str = ".env") -> dict[str, str]:
    """
    Reads a .env configuration file into a dictionary.

    Ignores blank lines and comments. Lines are split on the first '='
    so values may contain additional '=' characters.

    Args:
        file_path (str, optional): Path to the .env file to read.
            Defaults to ".env".

    Returns:
        dict[str, str]: Dictionary of configuration keys and values.

    Raises:
        EasyConfigError: If the file cannot be read.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import read_env_file

            config = read_env_file(".env")
            ```

        === "The Traditional Way"
            ```python
            config = {}
            with open(".env", encoding="utf-8") as f:
                for line in f:
                    if "=" in line and not line.startswith("#"):
                        key, value = line.strip().split("=", 1)
                        config[key] = value
            ```
    """
    try:
        variables = {}
        with open(file_path, encoding="utf-8") as f:
            for line in f:
                stripped_line = line.strip()
                if not stripped_line or stripped_line.startswith("#"):
                    continue
                if "=" not in stripped_line:
                    continue
                key, value = stripped_line.split("=", 1)
                key = key.strip()
                value = value.strip()
                variables[key] = value
        return variables
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def read_toml_file(file_path: str) -> dict[str, object]:
    """
    Reads a TOML configuration file into a dictionary.

    TOML tables become nested dictionaries, and arrays become lists. The
    standard-library TOML reader is used, so this works without an extra
    package on supported Python versions.

    Args:
        file_path (str): Path to the TOML file to read.

    Returns:
        dict[str, object]: The parsed TOML data. For example, a file with
            ``[server]`` and ``port = 8000`` returns
            ``{"server": {"port": 8000}}``.

    Raises:
        EasyConfigError: If the file cannot be read or contains invalid TOML.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple.easy_config import read_toml_file

            config = read_toml_file("settings.toml")
            port = config["server"]["port"]
            ```

        === "The Traditional Way"
            ```python
            import tomllib

            with open("settings.toml", "rb") as config_file:
                config = tomllib.load(config_file)
            port = config["server"]["port"]
            ```
    """
    try:
        with open(file_path, "rb") as config_file:
            return tomllib.load(config_file)
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def load_env_file(
    file_path: str = ".env",
    override: bool = False,
) -> dict[str, str]:
    """
    Loads variables from a .env file directly into os.environ.

    Reads key-value pairs from the specified file and sets them in the
    current process environment (`os.environ`). Ignores blank lines and
    comments. If override is False, variables that already exist in
    `os.environ` are not overwritten.

    Args:
        file_path (str, optional): Path to the .env file to load.
            Defaults to ".env".
        override (bool, optional): Whether to overwrite environment
            variables that are already present in `os.environ`.
            Defaults to False.

    Returns:
        dict[str, str]: Dictionary of parsed configuration keys and values
            from the file, including entries skipped from updating
            `os.environ` when override is False.

    Raises:
        EasyConfigError: If the file cannot be read.

    Example:
        === "The Py_simple Way"
            ```python
            import os
            from py_simple import load_env_file

            load_env_file(".env")
            port = os.getenv("PORT")
            ```

        === "The Traditional Way"
            ```python
            import os

            with open(".env", encoding="utf-8") as f:
                for line in f:
                    stripped = line.strip()
                    if (
                        stripped
                        and not stripped.startswith("#")
                        and "=" in stripped
                    ):
                        key, val = stripped.split("=", 1)
                        key = key.strip()
                        if key not in os.environ:
                            os.environ[key] = val.strip()
            ```
    """
    try:
        loaded = {}
        with open(file_path, encoding="utf-8") as f:
            for line in f:
                stripped_line = line.strip()
                if not stripped_line or stripped_line.startswith("#"):
                    continue
                if "=" not in stripped_line:
                    continue
                key, value = stripped_line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if override or key not in os.environ:
                    os.environ[key] = value
                loaded[key] = value
        return loaded
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def get_nested(
    config: dict,
    path: str,
    default: object = None,
) -> object:
    """
    Returns a value from a nested config dictionary using a dotted path.

    Walks one dictionary level per part of the path, so "server.host"
    reads config["server"]["host"]. Missing keys, empty path parts and
    non-dictionary intermediate values return the default instead of raising.
    The final value is returned unchanged, regardless of its type.

    Args:
        config (dict): Configuration dictionary to search in.
        path (str): Dot-separated keys, e.g. "server.host".
        default (object, optional): Value to return when the path is
            missing. Defaults to None.

    Returns:
        object: The value stored at the path, or default. For example,
            get_nested({"server": {"host": "localhost"}}, "server.host")
            returns 'localhost'.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_nested

            config = {"server": {"host": "localhost", "port": 8000}}
            host = get_nested(config, "server.host")
            workers = get_nested(config, "server.workers", default=4)
            ```

        === "The Traditional Way"
            ```python
            config = {"server": {"host": "localhost", "port": 8000}}

            server = config.get("server")
            if isinstance(server, dict):
                host = server.get("host")
                workers = server.get("workers", 4)
            else:
                host = None
                workers = 4
            ```
    """
    return _get_nested_value(config, path, default)


def create_env_example_file(
    file_path: str = ".env",
    example_path: str = ".env.example",
    overwrite: bool = False,
) -> None:
    """
    Creates a .env.example file from an existing .env file.

    Copies every key and drops the values, so the example documents
    which variables a project needs without leaking secrets. Comment
    lines and blank lines are kept as-is. If the example file already
    exists and overwrite is False, it is left alone.

    Args:
        file_path (str, optional): Path to the source .env file.
            Defaults to ".env".
        example_path (str, optional): Destination path for the example
            file. Defaults to ".env.example".
        overwrite (bool, optional): Whether to overwrite an existing
            example file. Defaults to False.

    Returns:
        None

    Raises:
        EasyConfigError: If the source file cannot be read or the
            example file cannot be written.
        EasyConfigError: If the source and destination paths point to
            the same file, including symbolic links and hard links.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import create_env_example_file

            create_env_example_file(".env")
            ```

        === "The Traditional Way"
            ```python
            with open(".env", encoding="utf-8") as source:
                lines = source.readlines()
            with open(".env.example", "w", encoding="utf-8") as target:
                for line in lines:
                    stripped = line.strip()
                    if not stripped or stripped.startswith("#"):
                        target.write(line)
                    elif "=" in stripped:
                        key = stripped.split("=", 1)[0].strip()
                        target.write(f"{key}=\\n")
            ```
    """
    if os.path.realpath(file_path) == os.path.realpath(example_path) or (
        os.path.exists(file_path)
        and os.path.exists(example_path)
        and os.path.samefile(file_path, example_path)
    ):
        raise EasyConfigError(
            "\n\n\nERROR: source and destination must be different files"
        )

    if os.path.lexists(example_path) and not overwrite:
        return

    try:
        parent_dir = os.path.dirname(example_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        with open(file_path, encoding="utf-8") as source:
            lines = source.readlines()
        output = _open_config_output(example_path, overwrite)
        if output is None:
            return
        with output as target:
            for line in lines:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    target.write(line)
                elif "=" in stripped:
                    key = stripped.split("=", 1)[0].strip()
                    target.write(f"{key}=\n")
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def dockerfile_config(at_root: bool = True) -> None:
    """
    Creates a starter Dockerfile for a Python project from a template.

    The generated Dockerfile is a starting point, not a finished build. The
    template assumes the project has a ``requirements.txt`` and a ``main.py``
    (``COPY requirements.txt .``, ``CMD ["python", "main.py"]``), so expect to
    adjust it for your own entry point, dependency manager, base image and
    ignore rules before shipping.

    The Dockerfile is written to 'Dockerfile'. If the file already exists,
    it is left alone. Any missing parent directories are created
    automatically.

    Args:
        at_root (bool, optional): When True, the path is relative to the
            current working directory. When False, the git repository
            root is looked up and the Dockerfile is placed there.
            Defaults to True.

    Returns:
        None

    Raises:
        EasyConfigError: If the template cannot be read, the git repository
            cannot be found, or the file cannot be written.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import dockerfile_config

            dockerfile_config()
            ```

        === "The Traditional Way"
            ```python
            template = \"\"\"FROM python:3.12-slim

            WORKDIR /app

            COPY requirements.txt .
            RUN pip install --no-cache-dir -r requirements.txt

            COPY . .

            CMD [\"python\", \"main.py\"]
            \"\"\"
            with open("Dockerfile", "w", encoding="utf-8") as f:
                f.write(template)
            ```
    """
    try:
        if at_root:
            dockerfile_path = "Dockerfile"
        else:
            import git

            git_repo = git.Repo(os.getcwd(), search_parent_directories=True)
            git_root = git_repo.git.rev_parse("--show-toplevel")
            dockerfile_path = f"{git_root}/Dockerfile"

        if not os.path.lexists(dockerfile_path):
            template_path = (
                files("py_simple") / "config_templates" / "dockerfile-template.txt"
            )
            with template_path.open(encoding="utf-8") as f:
                template = f.read()
            parent_dir = os.path.dirname(dockerfile_path)
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)
            output = _open_config_output(dockerfile_path)
            if output is None:
                return
            with output as f:
                f.write(template)
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None


def gitignore_config(at_root: bool = True) -> None:
    """
        Creates a starter .gitignore file for Python projects from a template.

        The .gitignore is written to '.gitignore'. If the file already exists,
        it is left alone. Any missing parent directories are created
        automatically.

        Args:
            at_root (bool, optional): When True, the path is relative to the
                current working directory. When False, the git repository
                root is looked up and the .gitignore is placed there.
                Defaults to True.

        Returns:
            None

        Raises:
            EasyConfigError: If the template cannot be read, the git repository
                cannot be found, or the file cannot be written.

        Example:
            === "The Py_simple Way"
                ```python
                from py_simple import gitignore_config

                gitignore_config()
                ```

            === "The Traditional Way"
                ```python
                template = \"\"\"# Byte-compiled / optimized / DLL files
    __pycache__/
    *.py[cod]

    # Virtual environments
    venv/
    .venv/

    # Environment variables
    .env
    \"\"\"
                with open(".gitignore", "w", encoding="utf-8") as f:
                    f.write(template)
                ```
    """
    try:
        if at_root:
            gitignore_path = ".gitignore"
        else:
            import git

            git_repo = git.Repo(os.getcwd(), search_parent_directories=True)
            git_root = git_repo.git.rev_parse("--show-toplevel")
            gitignore_path = f"{git_root}/.gitignore"

        if not os.path.lexists(gitignore_path):
            template_path = (
                files("py_simple") / "config_templates" / "gitignore-template.txt"
            )
            with template_path.open(encoding="utf-8") as f:
                template = f.read()
            parent_dir = os.path.dirname(gitignore_path)
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)
            output = _open_config_output(gitignore_path)
            if output is None:
                return
            with output as f:
                f.write(template)
    except Exception as e:
        raise EasyConfigError(f"\n\n\nERROR: {e}") from None
