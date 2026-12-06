import os
import builtins
from functools import partial
import git
import pytest

from py_simple import (
    get_nested as top_level_get_nested,
    gitignore_config as top_level_gitignore_config,
    load_env_file as top_level_load_env_file,
)
from py_simple_package.src.py_simple.easy_config import (
    EasyConfigError,
    gh_workflow_config,
    create_env_file,
    create_env_example_file,
    read_env_file,
    read_toml_file,
    load_env_file,
    dockerfile_config,
    get_nested,
    gitignore_config,
    requirements_config,
)


@pytest.fixture(
    params=["env", "requirements", "example", "workflow", "dockerfile", "gitignore"]
)
def config_writer(request, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    if request.param == "env":
        target = tmp_path / ".env"
        write = partial(create_env_file, {"PORT": "8000"}, str(target))
    elif request.param == "requirements":
        target = tmp_path / "requirements.txt"
        write = partial(requirements_config, ["pytest"], str(target))
    elif request.param == "example":
        source = tmp_path / ".env"
        source.write_text("PORT=8000\n", encoding="utf-8")
        target = tmp_path / ".env.example"
        write = partial(create_env_example_file, str(source), str(target))
    elif request.param == "workflow":
        target = tmp_path / ".github" / "workflows" / "ci.yml"
        write = partial(gh_workflow_config, "ci")
    elif request.param == "dockerfile":
        target = tmp_path / "Dockerfile"
        write = dockerfile_config
    else:
        target = tmp_path / ".gitignore"
        write = gitignore_config
    return target, write


def test_config_writer_preserves_file_created_before_open(config_writer, monkeypatch):
    target, write = config_writer
    real_open = builtins.open
    raced = False

    def concurrent_open(path, mode="r", *args, **kwargs):
        nonlocal raced
        if os.path.abspath(path) == str(target) and any(c in mode for c in "wx"):
            if not raced:
                raced = True
                with real_open(target, "w", encoding="utf-8") as other:
                    other.write("created by another writer\n")
        return real_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", concurrent_open)
    write()

    assert raced
    assert target.read_text(encoding="utf-8") == "created by another writer\n"


def test_config_writer_leaves_dangling_link_alone(config_writer, tmp_path):
    target, write = config_writer
    target.parent.mkdir(parents=True, exist_ok=True)
    missing = tmp_path / "missing-target"
    try:
        target.symlink_to(missing)
    except OSError as error:
        if getattr(error, "winerror", None) == 1314:
            pytest.skip("Creating symlinks requires privileges on Windows")
        raise

    write()

    assert target.is_symlink()
    assert not missing.exists()


def test_gh_workflow_config_writes_template_at_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    gh_workflow_config("issues")

    workflow = tmp_path / ".github" / "workflows" / "issues.yml"
    assert workflow.exists()
    content = workflow.read_text(encoding="utf-8")
    assert "name: issues" in content
    assert "[NAME]" not in content


def test_gh_workflow_config_does_not_overwrite_existing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    workflow = tmp_path / ".github" / "workflows" / "issues.yml"
    workflow.parent.mkdir(parents=True)
    workflow.write_text("custom workflow\n", encoding="utf-8")

    gh_workflow_config("issues")

    assert workflow.read_text(encoding="utf-8") == "custom workflow\n"


def test_gh_workflow_config_can_target_repository_root(tmp_path, monkeypatch):
    git.Repo.init(tmp_path)
    nested = tmp_path / "nested"
    nested.mkdir()
    monkeypatch.chdir(nested)

    gh_workflow_config("release", at_root=False)

    workflow = tmp_path / ".github" / "workflows" / "release.yml"
    assert workflow.exists()
    assert "name: release" in workflow.read_text(encoding="utf-8")


def test_gh_workflow_config_wraps_template_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def missing_template(_package):
        raise FileNotFoundError("template missing")

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_config.files", missing_template
    )

    with pytest.raises(EasyConfigError, match="template missing"):
        gh_workflow_config("broken")


def test_create_env_file_creates_file_with_variables(tmp_path):
    env_file = tmp_path / ".env"
    create_env_file({"PORT": "8000", "DEBUG": "True"}, file_path=str(env_file))

    assert env_file.exists()
    content = env_file.read_text(encoding="utf-8")
    assert content == "PORT=8000\nDEBUG=True\n"


def test_create_env_file_does_not_overwrite_by_default(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("INITIAL=1\n", encoding="utf-8")

    create_env_file({"PORT": "8000"}, file_path=str(env_file))

    assert env_file.read_text(encoding="utf-8") == "INITIAL=1\n"


def test_create_env_file_overwrites_when_flag_is_true(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("INITIAL=1\n", encoding="utf-8")

    create_env_file({"PORT": "8000"}, file_path=str(env_file), overwrite=True)

    assert env_file.read_text(encoding="utf-8") == "PORT=8000\n"


def test_create_env_file_creates_parent_directories(tmp_path):
    nested_env = tmp_path / "sub" / "config" / ".env"
    create_env_file({"API_KEY": "secret"}, file_path=str(nested_env))

    assert nested_env.exists()
    assert nested_env.read_text(encoding="utf-8") == "API_KEY=secret\n"


def test_create_env_file_wraps_errors(tmp_path, monkeypatch):
    def mock_open(*args, **kwargs):
        raise PermissionError("Permission denied")

    monkeypatch.setattr("builtins.open", mock_open)

    with pytest.raises(EasyConfigError, match="Permission denied"):
        create_env_file({"KEY": "VALUE"}, file_path=str(tmp_path / ".env"))


def test_read_env_file_reads_key_value_pairs(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=8000\nDEBUG=True\n", encoding="utf-8")

    assert read_env_file(str(env_file)) == {
        "PORT": "8000",
        "DEBUG": "True",
    }


def test_read_env_file_ignores_blank_lines_and_comments(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# local config\n\nPORT=8000\nINVALID_LINE\n# ignored\nDEBUG=True\n",
        encoding="utf-8",
    )

    assert read_env_file(str(env_file)) == {
        "PORT": "8000",
        "DEBUG": "True",
    }


def test_read_env_file_strips_key_value_whitespace(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(" PORT = 8000 \n DEBUG = True \n", encoding="utf-8")

    assert read_env_file(str(env_file)) == {
        "PORT": "8000",
        "DEBUG": "True",
    }


def test_read_env_file_keeps_equals_signs_in_values(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("DATABASE_URL=postgres://user:p=a@s/db\n", encoding="utf-8")

    assert read_env_file(str(env_file)) == {
        "DATABASE_URL": "postgres://user:p=a@s/db",
    }


def test_read_env_file_wraps_missing_file_error(tmp_path):
    with pytest.raises(EasyConfigError, match="does_not_exist"):
        read_env_file(str(tmp_path / "does_not_exist.env"))


def test_read_toml_file_reads_nested_configuration(tmp_path):
    toml_file = tmp_path / "settings.toml"
    toml_file.write_text(
        '[server]\nhost = "localhost"\nport = 8000\n', encoding="utf-8"
    )

    assert read_toml_file(str(toml_file)) == {
        "server": {"host": "localhost", "port": 8000}
    }


def test_read_toml_file_wraps_invalid_toml_error(tmp_path):
    toml_file = tmp_path / "invalid.toml"
    toml_file.write_text("port =\n", encoding="utf-8")

    with pytest.raises(EasyConfigError):
        read_toml_file(str(toml_file))


def test_read_toml_file_wraps_missing_file_error(tmp_path):
    with pytest.raises(EasyConfigError, match="missing.toml"):
        read_toml_file(str(tmp_path / "missing.toml"))


def test_read_toml_file_imported_from_easy_config_module():
    from py_simple.easy_config import read_toml_file as module_read_toml_file

    assert callable(module_read_toml_file)


def test_read_toml_file_imported_from_package_root(tmp_path):
    toml_file = tmp_path / "settings.toml"
    toml_file.write_text("[server]\nport = 8000\n", encoding="utf-8")
    from py_simple import read_toml_file as package_read_toml_file

    assert package_read_toml_file(str(toml_file)) == {"server": {"port": 8000}}


@pytest.fixture(autouse=True)
def clean_env():
    """Snapshot and restore os.environ so all modifications are reverted."""
    original = os.environ.copy()
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(original)


def test_load_env_file_loads_into_os_environ(tmp_path, monkeypatch):
    monkeypatch.delenv("PORT", raising=False)
    monkeypatch.delenv("DEBUG", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=9000\nDEBUG=False\n", encoding="utf-8")

    result = load_env_file(str(env_file))
    assert result == {"PORT": "9000", "DEBUG": "False"}
    assert os.environ["PORT"] == "9000"
    assert os.environ["DEBUG"] == "False"


def test_load_env_file_respects_override_false(tmp_path, monkeypatch):
    monkeypatch.setenv("PORT", "3000")
    monkeypatch.delenv("DEBUG", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=9000\nDEBUG=True\n", encoding="utf-8")

    result = load_env_file(str(env_file), override=False)
    assert result == {"PORT": "9000", "DEBUG": "True"}
    assert os.environ["PORT"] == "3000"
    assert os.environ["DEBUG"] == "True"


def test_load_env_file_respects_override_true(tmp_path, monkeypatch):
    monkeypatch.setenv("PORT", "3000")
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=9000\n", encoding="utf-8")

    result = load_env_file(str(env_file), override=True)
    assert result == {"PORT": "9000"}
    assert os.environ["PORT"] == "9000"


def test_load_env_file_duplicate_keys_and_skipped_override(tmp_path, monkeypatch):
    monkeypatch.setenv("PORT", "3000")
    monkeypatch.delenv("DEBUG", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=9000\nDEBUG=False\nDEBUG=True\n", encoding="utf-8")

    result = load_env_file(str(env_file), override=False)
    assert result == {"PORT": "9000", "DEBUG": "True"}
    assert os.environ["PORT"] == "3000"
    assert os.environ["DEBUG"] == "False"


def test_load_env_file_ignores_comments_and_blank_lines(tmp_path, monkeypatch):
    monkeypatch.delenv("APP_NAME", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# Comment line\n\nAPP_NAME = pulsefit\nINVALID_LINE_NO_EQUALS\n",
        encoding="utf-8",
    )

    result = load_env_file(str(env_file))
    assert result == {"APP_NAME": "pulsefit"}
    assert os.environ["APP_NAME"] == "pulsefit"


def test_load_env_file_wraps_missing_file_error(tmp_path):
    with pytest.raises(EasyConfigError, match="missing_file"):
        load_env_file(str(tmp_path / "missing_file.env"))


def test_load_env_file_restores_environment_after_cleanup(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("ISOLATED_TEST_VAR=isolated_123\n", encoding="utf-8")
    assert "ISOLATED_TEST_VAR" not in os.environ

    original = os.environ.copy()
    try:
        load_env_file(str(env_file))
        assert os.environ["ISOLATED_TEST_VAR"] == "isolated_123"
    finally:
        os.environ.clear()
        os.environ.update(original)

    assert "ISOLATED_TEST_VAR" not in os.environ


def test_top_level_import_load_env_file():
    assert callable(top_level_load_env_file)


def test_create_env_example_file_blanks_values_but_keeps_keys(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("# local config\n\nPORT=8000\nDEBUG=True\n", encoding="utf-8")
    example_file = tmp_path / ".env.example"

    create_env_example_file(str(env_file), str(example_file))

    assert example_file.read_text(encoding="utf-8") == (
        "# local config\n\nPORT=\nDEBUG=\n"
    )


def test_create_env_example_file_does_not_overwrite_by_default(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=8000\n", encoding="utf-8")
    example_file = tmp_path / ".env.example"
    example_file.write_text("PORT=\n", encoding="utf-8")

    create_env_example_file(str(env_file), str(example_file))

    assert example_file.read_text(encoding="utf-8") == "PORT=\n"


def test_create_env_example_file_overwrites_when_flag_is_true(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=8000\n", encoding="utf-8")
    example_file = tmp_path / ".env.example"
    example_file.write_text("OLD=kept\n", encoding="utf-8")

    create_env_example_file(str(env_file), str(example_file), overwrite=True)

    assert example_file.read_text(encoding="utf-8") == "PORT=\n"


def test_create_env_example_file_rejects_same_source_and_destination(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("PORT=8000\n", encoding="utf-8")

    with pytest.raises(EasyConfigError, match="must be different"):
        create_env_example_file(str(env_file), str(env_file), overwrite=True)

    with pytest.raises(EasyConfigError, match="must be different"):
        create_env_example_file(str(env_file), str(tmp_path / "./.env"), overwrite=True)

    assert env_file.read_text(encoding="utf-8") == "PORT=8000\n"


def test_create_env_example_file_wraps_missing_source_error(tmp_path):
    with pytest.raises(EasyConfigError, match="does_not_exist"):
        create_env_example_file(
            str(tmp_path / "does_not_exist.env"),
            str(tmp_path / ".env.example"),
        )


def test_create_env_example_file_imported_from_py_simple():
    from py_simple import create_env_example_file as top_level

    assert callable(top_level)


def test_gitignore_config_creates_file_at_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    gitignore_config()

    gitignore_file = tmp_path / ".gitignore"
    assert gitignore_file.exists()
    content = gitignore_file.read_text(encoding="utf-8")
    assert "__pycache__/" in content
    assert "*.py[cod]" in content
    assert ".venv/" in content
    assert ".env" in content


def test_gitignore_config_does_not_overwrite_existing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    gitignore_file = tmp_path / ".gitignore"
    gitignore_file.write_text("custom gitignore\n", encoding="utf-8")

    gitignore_config()

    assert gitignore_file.read_text(encoding="utf-8") == "custom gitignore\n"


def test_gitignore_config_can_target_repository_root(tmp_path, monkeypatch):
    git.Repo.init(tmp_path)
    nested = tmp_path / "nested"
    nested.mkdir()
    monkeypatch.chdir(nested)

    gitignore_config(at_root=False)

    gitignore_file = tmp_path / ".gitignore"
    assert gitignore_file.exists()
    content = gitignore_file.read_text(encoding="utf-8")
    assert "__pycache__/" in content
    assert not (nested / ".gitignore").exists()


def test_gitignore_config_wraps_template_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def missing_template(_package):
        raise FileNotFoundError("template missing")

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_config.files", missing_template
    )

    with pytest.raises(EasyConfigError, match="template missing"):
        gitignore_config()


def test_gitignore_config_wraps_git_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(EasyConfigError):
        gitignore_config(at_root=False)


def test_gitignore_config_wraps_permission_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def mock_open(*args, **kwargs):
        raise PermissionError("Permission denied")

    monkeypatch.setattr("builtins.open", mock_open)

    with pytest.raises(EasyConfigError, match="Permission denied"):
        gitignore_config()


def test_gitignore_config_imported_from_py_simple():
    assert callable(top_level_gitignore_config)


def test_dockerfile_config_creates_file_at_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    dockerfile_config()

    dockerfile = tmp_path / "Dockerfile"
    assert dockerfile.exists()
    content = dockerfile.read_text(encoding="utf-8")
    assert "FROM python:3.12-slim" in content
    assert 'CMD ["python", "main.py"]' in content


def test_dockerfile_config_does_not_overwrite_existing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.write_text("FROM scratch\n", encoding="utf-8")

    dockerfile_config()

    assert dockerfile.read_text(encoding="utf-8") == "FROM scratch\n"


def test_dockerfile_config_can_target_repository_root(tmp_path, monkeypatch):
    git.Repo.init(tmp_path)
    nested = tmp_path / "nested"
    nested.mkdir()
    monkeypatch.chdir(nested)

    dockerfile_config(at_root=False)

    dockerfile = tmp_path / "Dockerfile"
    assert dockerfile.exists()
    assert "FROM python:3.12-slim" in dockerfile.read_text(encoding="utf-8")
    assert not (nested / "Dockerfile").exists()


def test_dockerfile_config_wraps_template_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def missing_template(_package):
        raise FileNotFoundError("template missing")

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_config.files", missing_template
    )

    with pytest.raises(EasyConfigError, match="template missing"):
        dockerfile_config()


def test_dockerfile_config_wraps_git_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(EasyConfigError):
        dockerfile_config(at_root=False)


def test_dockerfile_config_wraps_permission_errors(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def mock_open(*args, **kwargs):
        raise PermissionError("Permission denied")

    monkeypatch.setattr("builtins.open", mock_open)

    with pytest.raises(EasyConfigError, match="Permission denied"):
        dockerfile_config()


def test_dockerfile_config_imported_from_py_simple():
    from py_simple import dockerfile_config as imported_function

    assert callable(imported_function)


def test_requirements_config_creates_file(tmp_path):
    requirements_file = tmp_path / "requirements.txt"

    requirements_config(
        ["numpy", "pandas", "scikit-learn"],
        file_path=str(requirements_file),
    )

    assert requirements_file.exists()
    assert requirements_file.read_text(encoding="utf-8") == (
        "numpy\n" "pandas\n" "scikit-learn\n"
    )


def test_requirements_config_does_not_overwrite_by_default(tmp_path):
    requirements_file = tmp_path / "requirements.txt"
    requirements_file.write_text("old-package\n", encoding="utf-8")

    requirements_config(
        ["numpy", "pandas"],
        file_path=str(requirements_file),
    )

    assert requirements_file.read_text(encoding="utf-8") == "old-package\n"


def test_requirements_config_overwrites_when_flag_is_true(tmp_path):
    requirements_file = tmp_path / "requirements.txt"
    requirements_file.write_text("old-package\n", encoding="utf-8")

    requirements_config(
        ["numpy", "pandas"],
        file_path=str(requirements_file),
        overwrite=True,
    )

    assert requirements_file.read_text(encoding="utf-8") == ("numpy\n" "pandas\n")


def test_requirements_config_creates_parent_directories(tmp_path):
    requirements_file = tmp_path / "config" / "requirements.txt"

    requirements_config(
        ["numpy", "pandas"],
        file_path=str(requirements_file),
    )

    assert requirements_file.exists()
    assert requirements_file.read_text(encoding="utf-8") == ("numpy\n" "pandas\n")


def test_requirements_config_wraps_errors(tmp_path, monkeypatch):
    requirements_file = tmp_path / "requirements.txt"

    def mock_open(*args, **kwargs):
        raise PermissionError("Permission denied")

    monkeypatch.setattr("builtins.open", mock_open)

    with pytest.raises(EasyConfigError):
        requirements_config(
            ["numpy"],
            file_path=str(requirements_file),
        )


def test_requirements_config_imported_from_py_simple():
    from py_simple import requirements_config as imported_function

    assert callable(imported_function)


@pytest.mark.parametrize("error_kind", ["missing_repo", "git_command"])
def test_gh_workflow_config_wraps_repository_lookup_errors(
    tmp_path, monkeypatch, error_kind
):
    monkeypatch.chdir(tmp_path)
    if error_kind == "missing_repo":
        error = git.InvalidGitRepositoryError("not a repository")
    else:
        error = git.GitCommandError(
            "git rev-parse", 128, stderr="repository lookup failed"
        )

    def failing_repo(*args, **kwargs):
        raise error

    monkeypatch.setattr(git, "Repo", failing_repo)

    with pytest.raises(
        EasyConfigError, match="not a repository|repository lookup failed"
    ):
        gh_workflow_config("release", at_root=False)
    assert not (tmp_path / ".github").exists()


@pytest.mark.parametrize("overwrite", [False, True])
def test_env_example_rejects_hardlinked_source(tmp_path, overwrite):
    source = tmp_path / ".env"
    target = tmp_path / ".env.example"
    original = b"TOKEN=keep-this-value\nPORT=8000\n"
    source.write_bytes(original)
    try:
        os.link(source, target)
    except (OSError, NotImplementedError):
        pytest.skip("Hard links are unavailable")
    with pytest.raises(EasyConfigError, match="different files"):
        create_env_example_file(str(source), str(target), overwrite=overwrite)
    assert source.read_bytes() == original
    assert target.read_bytes() == original


def test_get_nested_reads_deep_dotted_path():
    config = {"server": {"tls": {"certificate": "/etc/ssl/server.pem"}}}

    assert get_nested(config, "server.tls.certificate") == "/etc/ssl/server.pem"


def test_get_nested_reads_shallow_key():
    config = {"debug": True, "port": 8000}

    assert get_nested(config, "debug") is True
    assert get_nested(config, "port") == 8000


def test_get_nested_keeps_falsy_values():
    config = {"workers": 0, "feature": {"enabled": False}, "name": ""}

    assert get_nested(config, "workers") == 0
    assert get_nested(config, "feature.enabled") is False
    assert get_nested(config, "name") == ""


def test_get_nested_returns_default_for_missing_key():
    config = {"server": {"host": "localhost"}}

    assert get_nested(config, "server.port", default=8000) == 8000
    assert get_nested(config, "database.host", default="localhost") == "localhost"


def test_get_nested_returns_none_for_missing_key_without_default():
    config = {"server": {"host": "localhost"}}

    assert get_nested(config, "server.port") is None


def test_get_nested_returns_default_when_intermediate_value_is_not_dict():
    config = {"server": {"host": "localhost", "tags": ["web", "prod"]}}

    assert get_nested(config, "server.host.name", default="missing") == "missing"
    assert get_nested(config, "server.tags.0", default="missing") == "missing"


@pytest.mark.parametrize("config", [None, [], ["server"], "server.host", 42])
def test_get_nested_returns_default_for_non_dict_config(config):
    assert get_nested(config, "server.host", default="missing") == "missing"


@pytest.mark.parametrize("path", ["", ".", "server..host", "server."])
def test_get_nested_returns_default_for_empty_path_parts(path):
    config = {"server": {"host": "localhost"}}

    assert get_nested(config, path, default="missing") == "missing"


def test_get_nested_imported_from_py_simple():
    assert callable(top_level_get_nested)
    assert top_level_get_nested({"a": {"b": 1}}, "a.b") == 1
