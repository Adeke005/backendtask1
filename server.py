import os
import socket
from pathlib import Path
from threading import Thread



HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", 8080))
BUFFER_SIZE = 65536
DOCUMENT_ROOT = Path("./htdocs").resolve()



mime_types = {
    ".html": "text/html",
    ".htm": "text/html",
    ".css": "text/css",
    ".js": "application/javascript",
    ".json": "application/json",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".txt": "text/plain",
}


def get_mime_type(path: Path) -> str:
    return mime_types.get(path.suffix.lower(), "application/octet-stream")



def send_404(conn):
    custom_404 = DOCUMENT_ROOT / "404.html"

    if custom_404.exists():
        body = custom_404.read_bytes()
    else:
        body = b"<html><body><h1>404 - Page Not Found</h1></body></html>"

    conn.sendall(b"HTTP/1.1 404 Not Found\r\n")
    conn.sendall(b"Content-Type: text/html\r\n")
    conn.sendall(f"Content-Length: {len(body)}\r\n".encode())
    conn.sendall(b"\r\n")
    conn.sendall(body)


def handle_client(conn, addr):
    print("Client connected:", addr)

    try:
        
        while True:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break

            
            request = data.decode("iso-8859-1", errors="replace")
            lines = request.split("\r\n")

            try:
                method, request_path, http_version = lines[0].split(" ")
            except ValueError:
                break

            headers = {}
            i = 1
            while i < len(lines) and lines[i] != "":
                if ":" in lines[i]:
                    k, v = lines[i].split(":", 1)
                    headers[k.strip().lower()] = v.strip().lower()
                i += 1

            print(f"{addr} → {method} {request_path} ({http_version})")

            
            connection_header = headers.get("connection", "")
            ka = "keep-alive"

            keep_alive = (
                (http_version == "HTTP/1.1" and connection_header != "close")
                or (http_version == "HTTP/1.0" and connection_header == ka)
            )

            
            if method != "GET":
                conn.sendall(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")
                if not keep_alive:
                    break
                continue

            requested = request_path.lstrip("/") or "index.html"

            
            full_path = (DOCUMENT_ROOT / requested).resolve()

            if DOCUMENT_ROOT not in full_path.parents and full_path != DOCUMENT_ROOT:
                send_404(conn)
                if not keep_alive:
                    break
                continue

            
            if full_path.is_dir():
                full_path = (full_path / "index.html").resolve()
                if DOCUMENT_ROOT not in full_path.parents:
                    send_404(conn)
                    if not keep_alive:
                        break
                    continue

            
            if not full_path.exists() or not full_path.is_file():
                send_404(conn)
                if not keep_alive:
                    break
                continue

            body = full_path.read_bytes()
            content_type = get_mime_type(full_path)

           
            conn.sendall(b"HTTP/1.1 200 OK\r\n")
            conn.sendall(f"Content-Type: {content_type}\r\n".encode())
            conn.sendall(f"Content-Length: {len(body)}\r\n".encode())
            conn.sendall(
                f"Connection: {'keep-alive' if keep_alive else 'close'}\r\n".encode()
            )
            conn.sendall(b"\r\n")
            conn.sendall(body)

            if not keep_alive:
                break

    finally:
        conn.close()
        print("Client disconnected:", addr)



def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Server running on http://{HOST}:{PORT}")
    print(f"Document root: {DOCUMENT_ROOT}")

    while True:
        conn, addr = server.accept()
        Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
