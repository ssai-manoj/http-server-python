import socket
import threading
import sys
import gzip


def parse_request(raw_data):
    """Parse HTTP request into method, path, headers, and body."""
    lines = raw_data.split("\r\n")
    request_line = lines[0]
    method, path, _ = request_line.split(" ")
    
    headers = {}
    body_index = 0
    for i, line in enumerate(lines[1:], 1):
        if line == "":
            body_index = i + 1
            break
        key, value = line.split(": ", 1)
        headers[key] = value
    
    body = lines[body_index] if body_index < len(lines) else ""
    return method, path, headers, body


def build_response(status, headers=None, body=b""):
    """Build HTTP response bytes."""
    response = f"HTTP/1.1 {status}\r\n"
    if headers:
        for key, value in headers.items():
            response += f"{key}: {value}\r\n"
    response += "\r\n"
    return response.encode() + (body if isinstance(body, bytes) else body.encode())


def handle_request(method, path, headers, body, directory):
    """Route request and return response."""
    if path == "/":
        return build_response("200 OK")
    
    elif path.startswith("/echo/"):
        content = path[6:]
        encoding_header = headers.get("Accept-Encoding", "")
        encodings = [e.strip() for e in encoding_header.split(',')]
        if 'gzip' in encodings:
            compressed = gzip.compress(content.encode())
            return build_response("200 OK", {
                "Content-Type": "text/plain",
                "Content-Encoding": "gzip",
                "Content-Length": len(compressed)
            }, compressed)

        return build_response("200 OK", {
            "Content-Type": "text/plain",
            "Content-Length": len(content)
        }, content)
    
    elif path == "/user-agent":
        user_agent = headers.get("User-Agent", "")
        return build_response("200 OK", {
            "Content-Type": "text/plain",
            "Content-Length": len(user_agent)
        }, user_agent)
    
    elif path.startswith("/files/"):
        filename = path[7:]
        filepath = directory + filename
        
        if method == "GET":
            try:
                with open(filepath, "rb") as f:
                    content = f.read()
                return build_response("200 OK", {
                    "Content-Type": "application/octet-stream",
                    "Content-Length": len(content)
                }, content)
            except FileNotFoundError:
                return build_response("404 Not Found")
        
        elif method == "POST":
            with open(filepath, "w") as f:
                f.write(body)
            return build_response("201 Created")
    
    return build_response("404 Not Found")


def handle_client(client, directory):
    """Handle a single client connection."""
    client.settimeout(30)
    try:
        while True:
            raw_data = client.recv(1024).decode()
            if raw_data == "":
                break
            method, path, headers, body = parse_request(raw_data)
            response = handle_request(method, path, headers, body, directory)
            if headers.get("Connection", "") == "close":
                # Insert Connection: close header before the \r\n\r\n
                response = response.replace(b"\r\n\r\n", b"\r\nConnection: close\r\n\r\n", 1)
                client.sendall(response)
                break
            client.sendall(response)
    except socket.timeout:
        pass
    finally:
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
