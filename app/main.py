import socket  # noqa: F401
import threading
import sys
import os

def handle_client(conn, base_dir):
    try:
        data = conn.recv(1024)
        if not data:
            return
        print(data)

        request_line = data.split(b"\r\n", 1)[0]
        path = request_line.split(b" ")[1]
        
        if path == b'/':
            response = b"HTTP/1.1 200 OK\r\n\r\n"

        elif path.startswith(b'/echo'):
            content = path[6:]  # Skip '/echo/'
            response = (
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Type: text/plain\r\n"
                b"Content-Length: " + str(len(content)).encode() + b"\r\n\r\n"
                + content
            )

        elif path == b'/user-agent':
            user_agent = b""
            for line in data.split(b"\r\n"):
                if line.startswith(b"User-Agent:"):
                    user_agent = line.split(b": ", 1)[1]
                    break

            response = (
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Type: text/plain\r\n"
                b"Content-Length: " + str(len(user_agent)).encode() + b"\r\n\r\n"
                + user_agent
            )

        elif base_dir is not None and path.startswith(b'/files/'):
            filename = path[7:].decode()  # Skip '/files/'
            file_path = os.path.join(base_dir, filename)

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

        else:
            response = b"HTTP/1.1 404 Not Found\r\n\r\n"

        conn.sendall(response)
        
    finally:
        conn.close()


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
