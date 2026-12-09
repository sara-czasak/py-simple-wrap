"""
easy_images is meant to simplify common image processing tasks
(resizing, converting, rotating, and inspecting images) using Pillow.
"""

from __future__ import annotations
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import Image


class ImageProcessingError(Exception):
    """
    Raised when a py_simple image function fails to complete.

    This covers a missing input file, an unsupported/corrupt image
    format, or any other error that prevents a function from returning
    a real result.

    Args:
        message (str): Description of what went wrong.
    """

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


def _open_image(input_path: str) -> Image.Image:
    """Open an image file, raising ImageProcessingError with a clear
    message instead of letting Pillow's own exceptions leak through."""
    from PIL import Image, UnidentifiedImageError

    if not os.path.isfile(input_path):
        raise ImageProcessingError(f"\nFile '{input_path}' not found.")
    try:
        return Image.open(input_path)
    except UnidentifiedImageError as error:
        raise ImageProcessingError(
            f"\n'{input_path}' is not a valid or supported image file."
        ) from error


def resize_image(input_path: str, output_path: str, width: int, height: int):
    """
    Resize an image to the given dimensions and save it.

    Args:
        input_path (str): Path of the image to resize.
        output_path (str): Path to save the resized image to.
        width (int): Target width in pixels.
        height (int): Target height in pixels.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import resize_image

            resize_image("photo.jpg", "photo_small.jpg", 320, 240)
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                img.resize((320, 240)).save("photo_small.jpg")
            ```
    """
    with _open_image(input_path) as img:
        img.resize((width, height)).save(output_path)


def create_thumbnail(
    input_path: str, output_path: str, max_width: int, max_height: int
):
    """
    Create a thumbnail that fits within the given dimensions.

    The image keeps its original aspect ratio and is never enlarged.

    Args:
        input_path (str): Path of the source image.
        output_path (str): Path to save the thumbnail to.
        max_width (int): Maximum thumbnail width in pixels.
        max_height (int): Maximum thumbnail height in pixels.

    Raises:
        ValueError: If either maximum dimension is not a positive integer.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import create_thumbnail

            create_thumbnail("photo.jpg", "thumbnail.jpg", 320, 320)
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                img.thumbnail((320, 320))
                img.save("thumbnail.jpg")
            ```
    """
    dimensions = (max_width, max_height)
    if any(
        not isinstance(value, int) or isinstance(value, bool) or value < 1
        for value in dimensions
    ):
        raise ValueError("Maximum width and height must be positive integers.")

    with _open_image(input_path) as img:
        img.thumbnail((max_width, max_height))
        img.save(output_path)


def convert_image(input_path: str, output_path: str):
    """
    Convert an image to a different format based on the output file's
    extension (e.g. PNG to JPG).

    JPEG output drops transparency without blending a background. Color,
    palette, and grayscale images with alpha are converted to RGB first.

    Args:
        input_path (str): Path of the image to convert.
        output_path (str): Path to save the converted image to. The
            new format is inferred from this path's extension.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import convert_image

            convert_image("photo.png", "photo.jpg")
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.png") as img:
                img.convert("RGB").save("photo.jpg")
            ```
    """
    with _open_image(input_path) as img:
        # JPEG has no alpha channel; converting to RGB first avoids Pillow
        # raising on images that have one (e.g. a PNG with transparency).
        if img.mode in ("RGBA", "P", "LA") and output_path.lower().endswith(
            (".jpg", ".jpeg")
        ):
            img = img.convert("RGB")
        img.save(output_path)


def rotate_image(input_path: str, output_path: str, angle: float):
    """
    Rotate an image by the given angle (counter-clockwise) and save it.

    Args:
        input_path (str): Path of the image to rotate.
        output_path (str): Path to save the rotated image to.
        angle (float): Degrees to rotate counter-clockwise, e.g. 90.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import rotate_image

            rotate_image("photo.jpg", "photo_rotated.jpg", 90)
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                img.rotate(90, expand=True).save("photo_rotated.jpg")
            ```
    """
    with _open_image(input_path) as img:
        img.rotate(angle, expand=True).save(output_path)


def convert_to_greyscale(
    input_path: str | os.PathLike[str], output_path: str | os.PathLike[str]
) -> None:
    """
    Convert an image to grayscale and save it.

    Each pixel becomes a brightness value from 0 (black) to 255 (white),
    giving 256 possible shades of gray. Pillow calls this 8-bit
    grayscale. Mode `L` stores the gray value; mode `LA` also stores
    opacity. Outputs ending in .jpg, .jpeg or .bmp use `L` because
    Pillow's JPEG/BMP encoders cannot save `LA` and would raise
    OSError. Other extensions use `LA`.
    The original dimensions are kept.

    PNG, TIFF and WebP output retain transparency. JPEG, BMP and GIF
    output discard it without blending a background. Only the first
    frame of animated or multi-frame images is converted.

    Args:
        input_path (str | os.PathLike[str]): Path of the source image.
        output_path (str | os.PathLike[str]): Path to save the grayscale image to. The
            file extension determines the output format.

    Raises:
        ImageProcessingError: If the input file is missing or its
            image format is not recognized.
        OSError: If the image cannot be read or written.
        ValueError: If the output file extension is not recognized.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import convert_to_greyscale

            convert_to_greyscale("photo.jpg", "photo_gray.png")
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                img.convert("LA").save("photo_gray.png")
            ```
    """
    output_path = os.fspath(output_path)
    with _open_image(os.fspath(input_path)) as img:
        mode = "L" if output_path.lower().endswith((".jpg", ".jpeg", ".bmp")) else "LA"
        img.convert(mode).save(output_path)


def get_image_info(input_path: str) -> dict:
    """
    Get basic information about an image.

    Args:
        input_path (str): Path of the image to inspect.

    Returns:
        dict: With keys "width", "height", "format", and "mode".

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_image_info

            info = get_image_info("photo.jpg")
            # {"width": 1920, "height": 1080, "format": "JPEG", "mode": "RGB"}
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                info = {
                    "width": img.width,
                    "height": img.height,
                    "format": img.format,
                    "mode": img.mode,
                }
            ```
    """
    with _open_image(input_path) as img:
        return {
            "width": img.width,
            "height": img.height,
            "format": img.format,
            "mode": img.mode,
        }


def flip_image(input_path: str, output_path: str, direction: str = "horizontal"):
    """
    Flip an image horizontally or vertically and save the result.

    Args:
        input_path (str): Path of the image to flip.
        output_path (str): Path to save the flipped image to.
        direction (str): Either "horizontal" (left-right) or "vertical"
            (top-bottom). Defaults to "horizontal".

    Raises:
        ValueError: If `direction` is not "horizontal" or "vertical".
        ImageProcessingError: If the input file is missing or not a
            supported image.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import flip_image

            flip_image("photo.jpg", "photo_flipped.jpg", "horizontal")
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                img.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(
                    "photo_flipped.jpg"
                )
            ```
    """
    from PIL import Image

    flips = {
        "horizontal": Image.Transpose.FLIP_LEFT_RIGHT,
        "vertical": Image.Transpose.FLIP_TOP_BOTTOM,
    }
    if direction not in flips:
        raise ValueError('direction must be "horizontal" or "vertical".')

    with _open_image(input_path) as img:
        img.transpose(flips[direction]).save(output_path)


def adjust_brightness(input_path: str, output_path: str, value: float):
    """
    Adjusts the brightness of an image by darkening or brightening it.

    Args:
        input_path (str): Path of the image to adjust.
        output_path (str): Path to save the adjusted image to.
        value (float): A value of 0 gives a completely black image, 1 leaves
            it untouched, and anything above 1 brightens it.

    Raises:
        ValueError: If ``value`` is not a finite number (``bool`` is also
            rejected) or is less than 0.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import adjust_brightness

            adjust_brightness("photo.jpg", "photo_bright.jpg", 1.5)
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image, ImageEnhance

            with Image.open("photo.jpg") as img:
                ImageEnhance.Brightness(img).enhance(1.5).save("photo_bright.jpg")
            ```
    """
    from PIL import ImageEnhance
    import math

    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError("value must be a finite number that is 0 or greater.")

    with _open_image(input_path) as img:
        if img.mode == "P":
            img = img.convert("RGBA" if "transparency" in img.info else "RGB")
        if img.mode == "RGBA" and output_path.lower().endswith((".jpg", ".jpeg")):
            img = img.convert("RGB")
        adj_img = ImageEnhance.Brightness(img).enhance(value)
        adj_img.save(output_path)


def crop_image(
    input_path: str,
    output_path: str,
    left: int,
    top: int,
    right: int,
    bottom: int,
):
    """
    Crop an image to a bounding box and save the result.

    Args:
        input_path (str): Path of the image to crop.
        output_path (str): Path to save the cropped image to.
        left (int): Left pixel coordinate.
        top (int): Top pixel coordinate.
        right (int): Right pixel coordinate.
        bottom (int): Bottom pixel coordinate.

    Raises:
        ValueError: If coordinates are not non-negative integers, if
            `left >= right` or `top >= bottom`, or if boundaries exceed
            image dimensions.
        ImageProcessingError: If the input file is missing or not a
            supported image.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import crop_image

            crop_image("photo.jpg", "cropped.jpg", 10, 10, 100, 100)
            ```

        === "The Traditional Way"
            ```python
            from PIL import Image

            with Image.open("photo.jpg") as img:
                img.crop((10, 10, 100, 100)).save("cropped.jpg")
            ```
    """
    coords = (left, top, right, bottom)
    if any(
        not isinstance(val, int) or isinstance(val, bool) or val < 0 for val in coords
    ):
        raise ValueError("Crop coordinates must be non-negative integers.")

    if left >= right:
        raise ValueError(
            f"left coordinate ({left}) must be less than right coordinate ({right})."
        )
    if top >= bottom:
        raise ValueError(
            f"top coordinate ({top}) must be less than bottom coordinate ({bottom})."
        )

    with _open_image(input_path) as img:
        if right > img.width or bottom > img.height:
            raise ValueError(
                f"Crop boundaries ({right}, {bottom}) exceed image dimensions ({img.width}, {img.height})."
            )
        if img.mode in ("RGBA", "P") and output_path.lower().endswith(
            (".jpg", ".jpeg")
        ):
            img = img.convert("RGB")
        cropped = img.crop((left, top, right, bottom))
        cropped.save(output_path)
