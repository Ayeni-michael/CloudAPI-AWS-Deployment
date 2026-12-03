# CloudAPI — Flask REST API Deployed on AWS EC2

A beginner-friendly cloud deployment project demonstrating how to build, test, deploy, and serve a Python Flask REST API on an AWS EC2 Ubuntu server using Gunicorn, Nginx, and systemd.

## Project overview

CloudAPI is a small JSON REST API with three GET endpoints. It was developed and tested locally, transferred to an AWS EC2 instance, and made accessible through Nginx.

### Features

- Flask REST API returning JSON responses
- Three GET endpoints: `/`, `/api/status`, and `/api/info`
- Automated endpoint tests using Pytest
- Ubuntu Server 24.04 LTS on Amazon EC2
- Gunicorn as the production WSGI application server
- Nginx as a reverse proxy on HTTP port 80
- systemd service for background execution and automatic startup
- Python virtual environments and dependency management

## Architecture

![CloudAPI architecture](cloudapi_architecture.png)

Request flow:

`Browser → EC2 Security Group → Nginx (:80) → Gunicorn (127.0.0.1:8000) → Flask`

systemd manages the Gunicorn service and starts it when the server boots.

## Technology stack

| Technology | Purpose |
|---|---|
| Python 3 | Application language |
| Flask | REST API framework |
| Pytest | Automated testing |
| AWS EC2 | Cloud virtual machine |
| Ubuntu Server 24.04 LTS | Server operating system |
| Gunicorn | WSGI application server |
| Nginx | HTTP reverse proxy |
| systemd | Linux service management |
| SSH / SCP | Secure server access and file transfer |

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome message and application status |
| GET | `/api/status` | Health/status response |
| GET | `/api/info` | Application name, description, version, and developer label |

Example response from `/`:

```json
{
  "message": "Welcome to CloudAPI!",
  "status": "success"
}
```

## Repository structure

```text
CloudAPI/
├── app.py
├── test_app.py
├── requirements.txt
└── README.md
```

The local `venv/`, `__pycache__/`, and `.pytest_cache/` directories are generated locally and should not be committed.

## Run locally

1. Install Python 3.
2. Clone or download this repository.
3. Create and activate a virtual environment.

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run tests:

```bash
pytest -v
```

6. Start the development server:

```bash
python app.py
```

Open `http://127.0.0.1:5000/` in a browser.

## Deployment summary

1. Launch an Ubuntu Server 24.04 LTS EC2 instance and create a key pair.
2. Configure the security group to allow SSH (TCP 22) from the administrator's IP and HTTP (TCP 80) from the internet.
3. Connect using SSH.
4. Update Ubuntu and install Python, venv support, Nginx, and related tools.
5. Transfer `app.py`, `test_app.py`, and `requirements.txt` with SCP. Do not copy the Windows virtual environment.
6. Create a Linux virtual environment on EC2 and install the dependencies.
7. Test the API locally on the server.
8. Run the application using Gunicorn bound to `127.0.0.1:8000`.
9. Configure Nginx to proxy HTTP requests to Gunicorn.
10. Create and enable a systemd service named `cloudapi`.

Detailed commands and explanations are in [`PROJECT_DOCUMENTATION.md`](PROJECT_DOCUMENTATION.md).

## Security notes

- Restrict SSH (port 22) to a trusted source IP rather than exposing it to everyone.
- Keep Gunicorn bound to `127.0.0.1:8000`; do not open port 8000 to the public internet.
- Do not expose Flask's development port 5000 publicly.
- Never upload `.pem` private keys, credentials, or secrets to GitHub.
- This learning deployment uses HTTP. For a real production service, configure HTTPS/TLS, domain name, secure headers, logging, monitoring, backups, and an appropriate secrets-management approach.
- The EC2 public IPv4 address may change after a stop/start unless an Elastic IP is associated.

## Validation performed

- Three API endpoints were tested locally.
- Three Pytest tests passed locally.
- The API was tested on EC2 using `curl`.
- Gunicorn was tested on the EC2 host.
- Nginx configuration passed `nginx -t`.
- Nginx forwarded requests to Gunicorn successfully.
- All three endpoints were opened successfully through the EC2 public IP in a browser.
- The `cloudapi` systemd service was started and reported as running; it was enabled for boot-time startup.

## Future improvements

- Add HTTPS using a domain name and TLS certificate.
- Add a `/health` endpoint and structured application logging.
- Add CI with GitHub Actions to run Pytest on every push.
- Use an Elastic IP or DNS name.
- Add deployment automation and environment-specific configuration.
- Add monitoring, alerting, and log rotation.
