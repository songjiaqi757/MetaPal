"""Range-capable media serving for local development.

Django's ``static()`` helper uses ``FileResponse`` without HTTP Range support.
Desktop Chrome can usually play a small MP3 without ranges, but Safari/iOS
commonly issues ``Range: bytes=0-1`` and needs a ``206`` response before it
will play ``<audio>``/``<video>`` reliably.  These views add single-range
support while keeping the same DEBUG-only behaviour as ``static()``.
"""

import mimetypes
import os
import re

from django.conf import settings
from django.http import (
    FileResponse,
    Http404,
    HttpResponse,
    StreamingHttpResponse,
)
from django.utils.http import http_date
from django.views.static import safe_join

_RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$", re.IGNORECASE)
_CHUNK_SIZE = 64 * 1024


def _resolve(document_root, path):
    try:
        full_path = safe_join(str(document_root), path)
    except Exception as exc:  # SuspiciousFileOperation and friends
        raise Http404("File not found") from exc
    if not full_path or not os.path.isfile(full_path):
        raise Http404("File not found")
    return full_path


def _parse_range(header, size):
    """Return an inclusive ``(start, end)`` tuple, ``None``, or raise ValueError."""
    if not header:
        return None
    match = _RANGE_RE.match(header.strip())
    if not match:
        return None

    start_text, end_text = match.groups()
    if not start_text and not end_text:
        return None

    if not start_text:
        suffix = int(end_text)
        if suffix <= 0:
            raise ValueError("invalid suffix range")
        return max(size - suffix, 0), size - 1

    start = int(start_text)
    end = int(end_text) if end_text else size - 1
    if start >= size or end < start:
        raise ValueError("range outside file")
    return start, min(end, size - 1)


def _iter_file(full_path, start, length):
    with open(full_path, "rb") as handle:
        handle.seek(start)
        remaining = length
        while remaining > 0:
            chunk = handle.read(min(_CHUNK_SIZE, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
            yield chunk


def _set_cache_headers(response, full_path, content_length):
    response["Accept-Ranges"] = "bytes"
    response["Content-Length"] = str(content_length)
    response["Last-Modified"] = http_date(os.path.getmtime(full_path))
    response["Cache-Control"] = "public, max-age=86400"
    return response


def _serve(request, document_root, path):
    if not settings.DEBUG:
        raise Http404("File not found")
    full_path = _resolve(document_root, path)
    size = os.path.getsize(full_path)
    content_type = mimetypes.guess_type(full_path)[0] or "application/octet-stream"

    try:
        byte_range = _parse_range(request.headers.get("Range"), size)
    except ValueError:
        response = HttpResponse(status=416)
        response["Content-Range"] = f"bytes */{size}"
        response["Accept-Ranges"] = "bytes"
        return response

    if byte_range is None:
        if request.method == "HEAD":
            response = HttpResponse(content_type=content_type)
            return _set_cache_headers(response, full_path, size)
        response = FileResponse(open(full_path, "rb"), content_type=content_type)
        return _set_cache_headers(response, full_path, size)

    start, end = byte_range
    length = end - start + 1

    if request.method == "HEAD":
        response = HttpResponse(status=206, content_type=content_type)
    else:
        response = StreamingHttpResponse(
            _iter_file(full_path, start, length),
            status=206,
            content_type=content_type,
        )

    response["Content-Range"] = f"bytes {start}-{end}/{size}"
    return _set_cache_headers(response, full_path, length)


def serve_media(request, path):
    return _serve(request, settings.MEDIA_ROOT, path)


def serve_emotion_assets(request, path):
    return _serve(request, settings.BASE_DIR / "emotion_assets", path)
