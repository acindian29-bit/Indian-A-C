import os
import sys
import json

FUNCTION_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(FUNCTION_DIR))
sys.path.insert(0, PROJECT_ROOT)

from server import app

try:
    import serverless_wsgi
    def handler(event, context):
        return serverless_wsgi.handle_request(app, event, context)
except ImportError:
    from werkzeug.wrappers import Request
    from io import BytesIO

    def handler(event, context):
        method = event.get('httpMethod', 'GET')
        path = event.get('path', '/')
        query = event.get('queryStringParameters') or {}
        headers = event.get('headers') or {}
        body = event.get('body', '') or ''

        query_string = '&'.join(f'{k}={v}' for k, v in query.items()) if query else ''

        environ = {
            'REQUEST_METHOD': method,
            'PATH_INFO': path,
            'QUERY_STRING': query_string,
            'SERVER_NAME': 'netlify',
            'SERVER_PORT': '443',
            'SERVER_PROTOCOL': 'HTTPS/1.1',
            'HTTPS': 'on',
            'wsgi.input': BytesIO(body.encode('utf-8') if isinstance(body, str) else body),
            'wsgi.errors': sys.stderr,
            'wsgi.url_scheme': 'https',
        }

        for k, v in headers.items():
            key = 'HTTP_' + k.upper().replace('-', '_')
            environ[key] = v
        if 'CONTENT_TYPE' in headers:
            environ['CONTENT_TYPE'] = headers['CONTENT_TYPE']
        if 'CONTENT_LENGTH' in headers:
            environ['CONTENT_LENGTH'] = headers['CONTENT_LENGTH']

        response_started = []
        response_headers = []

        def start_response(status, resp_headers, exc_info=None):
            response_started.append(status)
            response_headers.clear()
            response_headers.extend(resp_headers)

        result_iter = app(environ, start_response)
        body_parts = []
        for part in result_iter:
            if isinstance(part, str):
                body_parts.append(part.encode('utf-8'))
            else:
                body_parts.append(part)
        body_bytes = b''.join(body_parts)

        status_code = int(response_started[0].split(' ')[0]) if response_started else 500
        out_headers = {}
        for k, v in response_headers:
            out_headers[k] = v

        try:
            body_str = body_bytes.decode('utf-8')
        except Exception:
            body_str = body_bytes.decode('latin-1')

        return {
            'statusCode': status_code,
            'headers': out_headers,
            'body': body_str,
            'isBase64Encoded': False,
        }
