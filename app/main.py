import socket  # noqa: F401
import threading
import sys
import os
import gzip

def handle_client(conn, base_dir):
    try:
        while True:
            data = conn.recv(1024)

            if not data:
                break
            
            print(data)

            method = data.split(b" ")[0]
            request_line = data.split(b"\r\n", 1)[0]
            path = request_line.split(b" ")[1]

            headers = parse_headers(data)
            
            if path == b'/':
                response = b"HTTP/1.1 200 OK\r\n\r\n"

            elif path.startswith(b'/echo'):
                content = path[6:]  # Skip '/echo/'

                if headers.get(b'Accept-Encoding', b'') != b'':
                    encodings = [enc.strip() for enc in headers[b'Accept-Encoding'].split(b',')]

                    if b'gzip' in encodings:
                        body = gzip.compress(content)
                        response = (
                            b"HTTP/1.1 200 OK\r\n"
                            b"Content-Type: text/plain\r\n"
                            b"Content-Encoding: gzip\r\n"
                            b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n"
                            + body
                        )
                    else:
                        response = (
                            b"HTTP/1.1 200 OK\r\n"
                            b"Content-Type: text/plain\r\n"
                            b"\r\n"
                        )

                else:
                    response = (
                        b"HTTP/1.1 200 OK\r\n"
                        b"Content-Type: text/plain\r\n"
                        b"Content-Length: " + str(len(content)).encode() + b"\r\n\r\n"
                        + content
                    )

            elif path == b'/user-agent':
                user_agent = headers.get(b"User-Agent", b"")
                response = (
                    b"HTTP/1.1 200 OK\r\n"
                    b"Content-Type: text/plain\r\n"
                    b"Content-Length: " + str(len(user_agent)).encode() + b"\r\n\r\n"
                    + user_agent
                )

            elif base_dir is not None and path.startswith(b'/files/'):
                filename = path[7:].decode()  # Skip '/files/'
                file_path = os.path.join(base_dir, filename)

                if method == b'GET':
                    try:
                        with open(file_path, 'rb') as f:
                            file_content = f.read()

                        response = (
                            b"HTTP/1.1 200 OK\r\n"
                            b"Content-Type: application/octet-stream\r\n"
                            b"Content-Length: " + str(len(file_content)).encode() + b"\r\n\r\n"
                            + file_content
                        )
                    except FileNotFoundError:
                        response = b"HTTP/1.1 404 Not Found\r\n\r\n"

                elif method == b'POST':
                    with open(file_path, 'wb') as f:
                        body = data.split(b"\r\n\r\n", 1)[1]
                        f.write(body)
                    
                    response = b'HTTP/1.1 201 Created\r\n\r\n'

                else:
                    response = b"HTTP/1.1 405 Method Not Allowed\r\n\r\n"

            else:
                response = b"HTTP/1.1 404 Not Found\r\n\r\n"

            if headers.get(b'Connection', b'') == b'close':
                response = response.split(b"\r\n\r\n", 1)[0] + b"\r\nConnection: close\r\n\r\n" + response.split(b"\r\n\r\n", 1)[1]
                conn.sendall(response)
                break

            conn.sendall(response)


    finally:
        conn.close()


def parse_headers(data):
    headers = {}
    lines = data.split(b"\r\n")[1:]

    for line in lines:
        if b": " in line:
            key, value = line.split(b": ", 1)
            headers[key] = value

    return headers


def main():
    base_dir = None
    if len(sys.argv) == 3 and sys.argv[1] == "--directory":
        base_dir = sys.argv[2]

    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)


    while True:
        conn, _ = server_socket.accept()
        thread = threading.Thread(
            target=handle_client,
            args=(conn, base_dir),
            daemon=True,
        )
        thread.start()


if __name__ == "__main__":
    main()
