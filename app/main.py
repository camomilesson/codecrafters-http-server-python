import socket  # noqa: F401


def main():
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    conn, _ = server_socket.accept()
    data = conn.recv(1024)
    print(data)

    path = data.split(b'\r\n')[0].split(b' ')[1]

    if path.split(b'/')[1] == b'echo':
        string = data.split(b'\r\n')[0].split(b' ')[1].split(b'/')[-1]
        response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(string)).encode() + b"\r\n\r\n" + string
    elif path == b'/':
        response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 0\r\n\r\n"
    else:
        response = b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n"

    conn.sendall(response)

if __name__ == "__main__":
    main()
