from io import BytesIO

from PIL import Image


def readable_photo(data):
    """Decode the pixels too, since a truncated file can still have a valid header."""
    try:
        with Image.open(BytesIO(data), formats=("JPEG", "PNG")) as photo:
            photo.load()
        return True
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return False
