import re

from django.http import HttpResponse
from django.views.static import serve


def serve_media(request, path, document_root):
    response = serve(request, path, document_root=document_root)
    if response.status_code != 200 or not response['Content-Type'].startswith('video/'):
        return response

    response['Accept-Ranges'] = 'bytes'
    header = request.headers.get('Range', '')
    match = re.fullmatch(r'bytes=([0-9]{0,20})-([0-9]{0,20})', header)
    if request.method != 'GET' or not match or not any(match.groups()):
        return response
    if request.headers.get('If-Range', response.get('Last-Modified')) != response.get('Last-Modified'):
        return response

    size = int(response['Content-Length'])
    first, last = match.groups()
    start = int(first) if first else max(0, size - int(last))
    end = min(int(last), size - 1) if first and last else size - 1
    if start > end:
        response.close()
        return HttpResponse(status=416, headers={'Content-Range': f'bytes */{size}'})

    stream = response.file_to_stream
    stream.seek(start)
    length = end - start + 1
    # Keep FileResponse's file closer, but limit the iterator to this range.
    response.streaming_content = read_range(stream, length)
    response.status_code = 206
    response['Content-Length'] = length
    response['Content-Range'] = f'bytes {start}-{end}/{size}'
    return response


def read_range(stream, remaining):
    while remaining:
        chunk = stream.read(min(remaining, 65536))
        if not chunk:
            break
        yield chunk
        remaining -= len(chunk)
