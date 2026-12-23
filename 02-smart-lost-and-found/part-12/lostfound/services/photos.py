"""Checks an uploaded photo and makes a small, clean copy of it."""
from io import BytesIO
from uuid import uuid4

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

FORMATS = ["JPEG", "PNG", "WEBP"]
MAX_SIZE = 4 * 1024 * 1024  # 4 MB
MAX_PIXELS = 25_000_000
MAX_SIDE = 1200


class PhotoError(Exception):
    """A problem we can explain to the user."""


def open_photo(uploaded_file):
    if uploaded_file.size > MAX_SIZE:
        raise PhotoError("The photo is bigger than 4 MB.")
    try:
        uploaded_file.seek(0)
        photo = Image.open(uploaded_file, formats=FORMATS)
        if photo.width * photo.height > MAX_PIXELS:
            raise PhotoError("The photo has too many pixels. Please use a smaller one.")
        # Turn the photo the right way up. Reading all pixels also finds damaged files.
        return ImageOps.exif_transpose(photo).convert("RGB")
    except PhotoError:
        raise
    except Exception as error:
        raise PhotoError("Please upload a JPG, PNG or WEBP photo.") from error


def make_copy(photo):
    """A new JPEG has no hidden data, such as the place where the photo was taken."""
    small = photo.copy()
    small.thumbnail((MAX_SIDE, MAX_SIDE))
    buffer = BytesIO()
    small.save(buffer, "JPEG", quality=85)
    return ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.jpg")


def fingerprint(photo):
    """Average hash: 64 bright-or-dark answers, saved as 16 letters."""
    small = photo.convert("L").resize((8, 8))
    pixels = list(small.tobytes())  # 64 numbers, 0 is black and 255 is white
    average = sum(pixels) / 64
    bits = "".join("1" if pixel > average else "0" for pixel in pixels)
    return f"{int(bits, 2):016x}"
