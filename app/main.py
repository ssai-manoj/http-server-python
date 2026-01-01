import socket
import threading
import sys


def handle_client(client, directory):
    data = client.recv(1024).decode().split("\r\n")
    request_line = data[0]
    path = request_line.split(" ")[1]
    headers = {}
    for line in data[1:]:
        if line == "":
            break
        key, value = line.split(": ", 1)
        headers[key] = value
    if path == "/":
        client.sendall(b"HTTP/1.1 200 OK\r\n\r\n")
    elif path.startswith("/echo/"):
        body = path[6:]
        client.sendall(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(body)}\r\n\r\n{body}".encode())
    elif path.startswith("/user-agent"):
        user_agent = headers.get("User-Agent")
        client.sendall(f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(user_agent)}\r\n\r\n{user_agent}".encode())
    elif path.startswith("/files/"):
        filename = path[7:]
        filepath = directory + filename
        try:
            with open(filepath, "rb") as f:
                content = f.read()
            client.sendall(f"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {len(content)}\r\n\r\n".encode() + content)
        except FileNotFoundError:
            client.sendall(b"HTTP/1.1 404 Not Found\r\n\r\n")
    else:
        client.sendall(b"HTTP/1.1 404 Not Found\r\n\r\n")
    client.close()


def main():
    print("Logs from your program will appear here!")
    directory = sys.argv[2] if len(sys.argv) > 2 else ""
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    while True:
        client, _ = server_socket.accept()
        threading.Thread(target=handle_client, args=(client, directory)).start()


if __name__ == "__main__":
    main()
