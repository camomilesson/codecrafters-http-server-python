import socket  # noqa: F401
import threading

def handle_client(conn):
    try:
        data = conn.recv(1024)
        print(data)

        path = data.split(b'\r\n')[0].split(b' ')[1]

        if path.startswith(b'/files/'):
            filename = path[7:]  # Skip '/files/'
            try:
                with open(filename.decode(), 'rb') as f:
                    file_content = f.read()
                response = b"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: " + str(len(file_content)).encode() + b"\r\n\r\n" + file_content
            except FileNotFoundError:
                response = b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n"
        elif path == b'/user-agent':
            user_agent = data.split(b'\r\n')[2].split(b': ')[1]
            response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(user_agent)).encode() + b"\r\n\r\n" + user_agent
        elif path.startswith(b'/echo'):
            content = path[6:]  # Skip '/echo/'
            response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(content)).encode() + b"\r\n\r\n" + content
        elif path == b'/':
            response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 0\r\n\r\n"
        else:
            response = b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n"

        conn.sendall(response)
    finally:
        conn.close()


def main():
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    
    while True:
        conn, _ = server_socket.accept()
        thread = threading.Thread(target=handle_client, args=(conn,))
        thread.start()


if __name__ == "__main__":
    main()
