import socket  # noqa: F401


def main():
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    conn, addr = server_socket.accept()

    data = conn.recv(1024)
    line1 = data.split(b"\r\n")[1]
    path = line1.split(b" ")[1]
    
    if path == b'localhost:4221':
        response = b"HTTP/1.1 200 OK\r\n\r\n"
    else:
        response = b"HTTP/1.1 404 Not Found\r\n\r\n"

    server_socket.sendall(response)

if __name__ == "__main__":
    main()
