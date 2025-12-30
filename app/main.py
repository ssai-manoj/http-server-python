import socket


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    client, client_address = server_socket.accept()
    data = client.recv(1024).decode().split("\r\n")
    request_line = data[0]
    path = request_line.split(" ")[1]
    if path == "/":
        client.sendall(b"HTTP/1.1 200 OK\r\n\r\n")
    elif path.startswith("/echo/"):
        body = path[6:]
        client.sendall(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(body)}\r\n\r\n{body}".encode())
    elif path.startswith("/user-agent"):
        headers = {}
        for line in data[1:]:
            if line == "":
                break
            key, value = line.split(": ", 1)
            headers[key] = value

        user_agent = headers.get("User-Agent")
        client.sendall(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(user_agent)}\r\n\r\n{user_agent}")
    else:
        client.sendall(b"HTTP/1.1 404 Not Found\r\n\r\n")


if __name__ == "__main__":
    main()
