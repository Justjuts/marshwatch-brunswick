# Local TLS Certificates (Development Only)

Private keys (*.key, *.pem) and local certificates (*.crt) are excluded from version control.

Generate a local self-signed certificate for development:

    openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout ssl/server.key -out ssl/server.crt -subj "/CN=localhost"
