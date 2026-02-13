Raw Socket HTTP Server
=====================

Description
-----------
This project is a simple production-ready static HTTP server built from scratch
using raw TCP sockets. No web frameworks (Flask, Express, etc.) are used.

The goal of the project is to demonstrate how HTTP/1.1 works on top of TCP
and how a browser communicates with a server at a low level.

---

How to Run
----------
Requirements:
- Python 3.9 or higher

Steps:
1. Open PowerShell or Terminal
2. Go to the project directory:
   cd Desktop\backend
3. Start the server:
   python server.py

The server will start on:
http://127.0.0.1:8080

You can change the port using an environment variable:
PORT=80 python server.py

---

Project Structure
-----------------
server.py        - Main server file (single entry point)
htdocs/          - Document root for static files
  index.html     - Default page for GET /
  style.css      - CSS file
  app.js         - JavaScript file
  404.html       - Custom 404 error page

---

Supported Features
------------------
- HTTP/1.1 over TCP sockets
- Static file serving from htdocs/
- Default index.html for root path
- Correct MIME types for HTML, CSS, and JavaScript
- Multiple concurrent connections using threading
- Proper HTTP status codes:
  - 200 OK
  - 404 Not Found
  - 405 Method Not Allowed
- Directory traversal protection (../)
- Basic keep-alive support

---

Security
--------
The server prevents directory traversal attacks by normalizing file paths
and ensuring all requests stay inside the document root directory.

Only GET requests are allowed. Other HTTP methods return 405.

---

Testing
-------
Open in browser:
http://127.0.0.1:8080/

Test missing file:
http://127.0.0.1:8080/not-exist

Optional load test:
ab -n 100 -c 10 http://127.0.0.1:8080/

---

Design Decisions
----------------
- TCP sockets are used because HTTP works on top of TCP.
- Thread-per-connection model is used for simplicity.
- HTTP requests are parsed as plain text.
- MIME types are detected using Python's mimetypes module.
