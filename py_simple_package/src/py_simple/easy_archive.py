"""
easy_archive is meant to simplify zipping and unzipping files and folders.
"""

import os
import zipfile


class EasyArchiveError(Exception):
    """
    Raised when an archive operation cannot be completed.

    Args:
        message (str): Description of what went wrong.
    """

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


def _ensure_zip_extension(zip_name: str) -> str:
    """Raise EasyArchiveError unless zip_name ends in '.zip'."""
    if not zip_name.lower().endswith(".zip"):
        raise EasyArchiveError(
            f"\n'{zip_name}' does not end in '.zip'.\n"
            f"easy_archive only works with .zip files."
        )
    return zip_name


def zip_folder(folder_path: str, zip_name: str | None = None) -> str:
    """
    Zips an entire folder (including empty subfolders) into a single .zip file.

    Entries are relative to the source folder. An empty source folder
    produces an empty archive. The output archive is excluded from the
    source files, including symbolic and hard-link aliases to that output.
    Links to other files are still included.

    Args:
        folder_path (str): Path to the folder to zip.
        zip_name (str, optional): Name/path for the resulting zip file.
            Defaults to the folder's own name with '.zip' appended.

    Returns:
        str: Path to the created zip file.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import zip_folder

            zip_folder("my_project")  # -> 'my_project.zip'
            ```

        === "The Traditional Way"
            ```python
            import os
            import zipfile

            folder_path = "my_project"
            zip_name = "my_project.zip"
            with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, dirs, files in os.walk(folder_path):
                    files = [
                        name for name in files
                        if not os.path.samefile(os.path.join(root, name), zip_name)
                    ]
                    relative_root = os.path.relpath(root, folder_path)
                    if not dirs and not files and relative_root != ".":
                        zf.write(root, relative_root)
                    for file in files:
                        full_path = os.path.join(root, file)
                        arcname = os.path.relpath(full_path, folder_path)
                        zf.write(full_path, arcname)
            ```
    """
    if not os.path.isdir(folder_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: Folder '{folder_path}' does not exist."
        ) from None

    if zip_name is None:
        folder_name = os.path.basename(os.path.abspath(folder_path)) or "folder"
        zip_name = folder_name + ".zip"
    _ensure_zip_extension(zip_name)

    zip_abspath = os.path.abspath(zip_name)

    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(folder_path):
            files = [
                name
                for name in files
                if os.path.abspath(os.path.join(root, name)) != zip_abspath
                and not os.path.samefile(os.path.join(root, name), zip_name)
            ]
            relative_root = os.path.relpath(root, folder_path)
            if not dirs and not files and relative_root != ".":
                zf.write(root, relative_root)
            for file in files:
                full_path = os.path.join(root, file)
                arcname = os.path.relpath(full_path, folder_path)
                zf.write(full_path, arcname)

    return zip_name


def zip_files(file_paths: list, zip_name: str) -> str:
    """
    Zips a list of individual files into a single .zip archive.
    If two files share the same filename (e.g. from different
    folders), the later one is automatically renamed inside the
    archive instead of silently overwriting the first.

    Args:
        file_paths (list): Paths of the files to include.
        zip_name (str): Name/path for the resulting zip file.
            Must end in '.zip'.

    Returns:
        str: Path to the created zip file.

    Raises:
        EasyArchiveError: If an input is missing, no files are supplied,
            the output does not end in '.zip', or the output refers to
            an input file (including symbolic and hard links). Input/output
            overlap is rejected before opening the output for writing.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import zip_files

            zip_files(["notes.txt", "todo.md"], "backup.zip")
            ```

        === "The Traditional Way"
            ```python
            import os
            import zipfile

            file_paths = ["notes.txt", "todo.md"]
            with zipfile.ZipFile("backup.zip", "w", zipfile.ZIP_DEFLATED) as zf:
                for path in file_paths:
                    if os.path.isfile(path):
                        zf.write(path, os.path.basename(path))
            ```
    """
    _ensure_zip_extension(zip_name)

    existing = [p for p in file_paths if os.path.isfile(p)]
    missing = [p for p in file_paths if not os.path.isfile(p)]
    if missing:
        raise EasyArchiveError(f"\n\n\nERROR: File '{missing[0]}' does not exist.")

    if not existing:
        raise EasyArchiveError("\n\n\nERROR: No valid files to zip.") from None

    for path in existing:
        if os.path.realpath(path) == os.path.realpath(zip_name) or (
            os.path.exists(zip_name) and os.path.samefile(path, zip_name)
        ):
            raise EasyArchiveError(
                f"\n\n\nERROR: Output must not refer to an input file: '{path}'."
            )

    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
        used_names = set()
        for path in existing:
            arcname = os.path.basename(path)
            if arcname in used_names:
                stem, ext = os.path.splitext(arcname)
                parent = (
                    os.path.basename(os.path.dirname(os.path.abspath(path))) or "file"
                )
                candidate = f"{stem}_{parent}{ext}"
                counter = 2
                while candidate in used_names:
                    candidate = f"{stem}_{parent}_{counter}{ext}"
                    counter += 1
                print(
                    f"'{arcname}' already added from another folder — "
                    f"'{path}' will be stored as '{candidate}' instead."
                )
                arcname = candidate
            used_names.add(arcname)
            zf.write(path, arcname)

    return zip_name


def unzip_file(zip_path: str, destination: str = ".") -> str:
    """
    Extracts every file in a .zip archive into a destination folder.
    The destination folder is created automatically if it doesn't exist.

    Args:
        zip_path (str): Path to the .zip file to extract.
        destination (str): Folder to extract into. Defaults to the
            current working directory.

    Returns:
        str: The destination folder path.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import unzip_file

            unzip_file("backup.zip", "restored")
            ```

        === "The Traditional Way"
            ```python
            import os
            import zipfile

            zip_path, destination = "backup.zip", "restored"
            os.makedirs(destination, exist_ok=True)
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(destination)
            ```
    """
    if not os.path.isfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: Zip file '{zip_path}' does not exist."
        ) from None

    if not zipfile.is_zipfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: '{zip_path}' is not a valid zip file."
        ) from None

    if os.path.isfile(destination):
        raise EasyArchiveError(
            f"\n\n\nERROR: '{destination}' already exists as a file, not a folder."
        ) from None

    os.makedirs(destination, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(destination)

    return destination


def extract_file_from_zip(zip_path: str, filename: str, destination: str = ".") -> str:
    """
    Extracts a single file from a zip archive.

    Args:
        zip_path (str): Path to the zip file.
        filename (str): Name of the file inside the archive.
        destination (str): Folder to extract the file into.

    Returns:
        str: Actual path to the extracted file, including any member-name
            sanitization performed by zipfile.

    Raises:
        EasyArchiveError: If the zip file is missing or invalid, the
            destination is an existing file, or the requested file is not
            present in the archive.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import extract_file_from_zip

            extract_file_from_zip("backup.zip", "notes.txt", "restored")
            ```

        === "The Traditional Way"
            ```python
            import zipfile

            with zipfile.ZipFile("backup.zip") as zf:
                zf.extract("notes.txt", "restored")
            ```
    """
    if not os.path.isfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: Zip file '{zip_path}' does not exist."
        ) from None

    if not zipfile.is_zipfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: '{zip_path}' is not a valid zip file."
        ) from None

    if os.path.isfile(destination):
        raise EasyArchiveError(
            f"\n\n\nERROR: Destination '{destination}' is a file, not a folder."
        ) from None

    os.makedirs(destination, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        if filename not in zf.namelist():
            raise EasyArchiveError(
                f"\n\n\nERROR: File '{filename}' was not found in '{zip_path}'."
            ) from None
        return zf.extract(filename, destination)


def list_zip_contents(zip_path: str) -> list:
    """
    Lists the files inside a .zip archive without extracting them.

    Args:
        zip_path (str): Path to the .zip file to inspect.

    Returns:
        list: Filenames stored in the archive.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import list_zip_contents

            contents = list_zip_contents("backup.zip")
            ```

        === "The Traditional Way"
            ```python
            import zipfile

            with zipfile.ZipFile("backup.zip", "r") as zf:
                contents = zf.namelist()
            ```
    """
    if not os.path.isfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: Zip file '{zip_path}' does not exist."
        ) from None

    if not zipfile.is_zipfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: '{zip_path}' is not a valid zip file."
        ) from None

    with zipfile.ZipFile(zip_path, "r") as zf:
        return zf.namelist()


def zip_contains_file(zip_path: str, filename: str) -> bool:
    """
    Checks whether a zip archive contains a specific file.

    Args:
        zip_path (str): Path to the .zip file to inspect.
        filename (str): Name of the file to look for inside the archive.

    Returns:
        bool: True if the file is present, False otherwise.

    Raises:
        EasyArchiveError: If the zip file is missing or invalid.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import zip_contains_file

            has_notes = zip_contains_file("backup.zip", "notes.txt")
            ```

        === "The Traditional Way"
            ```python
            import zipfile

            with zipfile.ZipFile("backup.zip", "r") as zf:
                has_notes = "notes.txt" in zf.namelist()
            ```
    """
    if not os.path.isfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: Zip file '{zip_path}' does not exist."
        ) from None

    if not zipfile.is_zipfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: '{zip_path}' is not a valid zip file."
        ) from None

    with zipfile.ZipFile(zip_path, "r") as zf:
        return filename in zf.namelist()


def add_to_zip(zip_path: str, file_to_add: str) -> bool:
    """
    Adds a single file to an existing .zip archive.

    Rejects the archive itself, including symbolic and hard-link aliases,
    before opening it for writing.

    Args:
        zip_path (str): Path to the existing .zip file.
        file_to_add (str): Path of the file to add to the archive.

    Returns:
        bool: True if the file was added.

    Raises:
        EasyArchiveError: If either file is missing, the archive is invalid,
            or the source refers to the archive itself.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import add_to_zip

            add_to_zip("backup.zip", "extra_notes.txt")
            ```

        === "The Traditional Way"
            ```python
            import zipfile

            with zipfile.ZipFile("backup.zip", "a", zipfile.ZIP_DEFLATED) as zf:
                zf.write("extra_notes.txt")
            ```
    """
    if not os.path.isfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: Zip file '{zip_path}' does not exist."
        ) from None

    if not zipfile.is_zipfile(zip_path):
        raise EasyArchiveError(
            f"\n\n\nERROR: '{zip_path}' is not a valid zip file."
        ) from None

    if not os.path.isfile(file_to_add):
        raise EasyArchiveError(
            f"\n\n\nERROR: File '{file_to_add}' does not exist."
        ) from None

    if os.path.samefile(zip_path, file_to_add):
        raise EasyArchiveError(
            "\n\n\nERROR: Cannot add an archive to itself."
        ) from None

    with zipfile.ZipFile(zip_path, "a", zipfile.ZIP_DEFLATED) as zf:
        zf.write(file_to_add, os.path.basename(file_to_add))

    return True


def is_zip_file(path: str) -> bool:
    """
    Checks whether a given path is a valid zip archive.

    Args:
        path (str): Path to check.

    Returns:
        bool: True if path exists and is a valid zip file, False
            otherwise (including when the path doesn't exist).

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import is_zip_file

            is_zip_file("backup.zip")  # -> True
            ```

        === "The Traditional Way"
            ```python
            import zipfile

            zipfile.is_zipfile("backup.zip")
            ```
    """
    return zipfile.is_zipfile(path)


def get_zip_file_count(zip_path: str) -> int:
    """
    Returns the total number of files and directories stored in a .zip archive.

    Args:
        zip_path (str): Path to the .zip archive to inspect.

    Returns:
        int: Number of items contained in the archive.

    Raises:
        EasyArchiveError: If the file does not exist or is not a valid zip file.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_zip_file_count

            count = get_zip_file_count("backup.zip")  # -> 5
            ```

        === "The Traditional Way"
            ```python
            import zipfile

            with zipfile.ZipFile("backup.zip", "r") as zf:
                count = len(zf.namelist())
            ```
    """
    if not os.path.isfile(zip_path):
        raise EasyArchiveError(
            f"{os.linesep}{os.linesep}{os.linesep}ERROR: Zip file '{zip_path}' does not exist."
        ) from None

    if not zipfile.is_zipfile(zip_path):
        raise EasyArchiveError(
            f"{os.linesep}{os.linesep}{os.linesep}ERROR: '{zip_path}' is not a valid zip file."
        ) from None

    with zipfile.ZipFile(zip_path, "r") as zf:
        return len(zf.namelist())
