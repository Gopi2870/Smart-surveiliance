"""MJPEG multipart frame formatting utilities."""


def format_mjpeg_frame(jpeg_bytes: bytes, boundary: str = "frame") -> bytes:
    """Wrap JPEG bytes in an HTTP multipart/x-mixed-replace frame."""
    header = (
        f"--{boundary}\r\n"
        "Content-Type: image/jpeg\r\n"
        f"Content-Length: {len(jpeg_bytes)}\r\n\r\n"
    ).encode("ascii")
    return header + jpeg_bytes + b"\r\n"
