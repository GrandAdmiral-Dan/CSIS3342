#!/usr/bin/env python3
from http.server import SimpleHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import time

PIXEL_PATH = "/tracking_pixel.png"

class CustomRequestHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # Standard prefix (client, time, message)
        message = "%s - - [%s] %s" % (
            self.client_address[0],
            self.log_date_time_string(),
            format % args,
        )
        # Append User-Agent if present
        user_agent = self.headers.get("User-Agent")
        if user_agent:
            message += f" | User-Agent: {user_agent}"
        # Append requested path & any query params
        parsed = urlparse(self.path)
        if parsed.query:
            message += f" | Query: {parsed.query}"
        print(message)

    def do_GET(self):
        # Serve the 1x1 pixel for /tracking_pixel.png, otherwise fall back to default handler
        parsed = urlparse(self.path)
        if parsed.path == PIXEL_PATH:
            # Avoid noisy directory listings
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.end_headers()
            with open("tracking_pixel.png", "rb") as f:
                self.wfile.write(f.read())
            # Log a concise line specifically for pixel hits
            ua = self.headers.get("User-Agent", "unknown")
            print(f"PIXEL HIT {time.strftime('%Y-%m-%d %H:%M:%S')} from {self.client_address[0]} | UA={ua}")
        else:
            # Serve files from current directory (e.g., index.html) if needed
            super().do_GET()

if __name__ == "__main__":
    server_address = ("", 8000)  # Use 8000 to avoid root privileges (port <1024)
    httpd = HTTPServer(server_address, CustomRequestHandler)
    print(f"Starting server on http://0.0.0.0:{server_address[1]} ... Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        httpd.server_close()
