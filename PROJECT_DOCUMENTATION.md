# CloudAPI — Project Documentation

## 1. Project purpose

The goal was to take a Python Flask REST API from a Windows development computer and deploy it to an AWS virtual server so that it could be reached over the internet.

The project demonstrates a basic cloud application deployment workflow:

1. Build a small API.
2. Test it locally.
3. Prepare an Ubuntu EC2 server.
4. Transfer the application files securely.
5. Run the application with Gunicorn.
6. Put Nginx in front of Gunicorn as a reverse proxy.
7. Use systemd to manage the application as a Linux service.
8. Verify the application from a web browser.

## 2. What was built

The application is named **CloudAPI**. It returns JSON data from three GET endpoints.

- `/` — returns a welcome message and success status.
- `/api/status` — returns the API's current status.
- `/api/info` — returns basic application information.

The Flask application object is named `app` in `app.py`. This is why the Gunicorn target is written as `app:app`: the first `app` is the Python module/file, and the second is the Flask application variable.

## 3. Local development on Windows

### 3.1 Project files

The local project folder was:

`C:\\Users\\User\\Desktop\\CloudAPI`

The important files were:

- `app.py` — Flask application and API routes.
- `test_app.py` — automated tests.
- `requirements.txt` — Python package dependencies.

Other generated/local directories included:

- `venv/` — Windows virtual environment.
- `__pycache__/` — Python bytecode cache.
- `.pytest_cache/` — Pytest cache.

The generated directories were not transferred to Ubuntu. A Windows virtual environment should not be copied to Linux because it contains operating-system-specific executables and paths. A fresh virtual environment was created on EC2 instead.

### 3.2 Dependencies

The requirements file was populated with:

```text
Flask
gunicorn
pytest
```

These packages serve different purposes:

- Flask runs the API.
- Gunicorn serves the Flask application in the deployed environment.
- Pytest runs automated tests.

### 3.3 Local testing

The application was run locally and the following URLs were checked:

- `http://127.0.0.1:5000/`
- `http://127.0.0.1:5000/api/status`
- `http://127.0.0.1:5000/api/info`

The automated test suite was run with:

```bash
pytest -v
```

All three tests passed. The tests checked HTTP status code `200` and expected JSON values for the three routes.

## 4. Creating the AWS EC2 server

An EC2 virtual machine was launched using **Ubuntu Server 24.04 LTS (64-bit x86)**.

A key pair was created and its private `.pem` key was downloaded. The private key must be kept secure and must never be shared or committed to a public source-code repository.

### 4.1 Security group rules

The deployment used these inbound access rules:

| Type | Port | Source | Reason |
|---|---:|---|---|
| SSH | 22 | My IP / trusted administrator IP | Secure server administration |
| HTTP | 80 | 0.0.0.0/0 | Allow public website/API traffic |

Port 5000 (Flask development server) and port 8000 (Gunicorn) were not opened publicly. Nginx accepts public HTTP traffic and forwards it internally to Gunicorn.

### 4.2 SSH connection

From Windows PowerShell, the connection command follows this pattern:

```powershell
ssh -i "C:\\path\\to\\your-key.pem" ubuntu@<EC2_PUBLIC_IP>
```

Replace the placeholder with the actual path to the private key and the current EC2 public IP. Do not paste the contents of the key into a terminal command or send it to anyone.

Two SSH terminal windows were used for convenience: one could keep the application process visible while the other was used to run commands and tests. Both connections reached the same EC2 instance; no second EC2 virtual machine was created.

## 5. Preparing Ubuntu

The server package list was updated and packages were installed:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-pip python3-venv nginx git -y
```

Nginx was started and enabled:

```bash
sudo systemctl start nginx
sudo systemctl enable nginx
sudo systemctl status nginx
```

The status check confirmed that Nginx was active.

## 6. Transferring the application

The destination folder was created on EC2:

```bash
mkdir ~/CloudAPI
```

From the **local Windows PowerShell terminal**, the three required files were copied with SCP:

```powershell
scp -i "C:\\path\\to\\your-key.pem" app.py test_app.py requirements.txt ubuntu@<EC2_PUBLIC_IP>:~/CloudAPI/
```

The transfer was verified in the **EC2 SSH terminal**:

```bash
cd ~/CloudAPI
ls -l
```

The three files `app.py`, `test_app.py`, and `requirements.txt` were present.

Important distinction:

- `scp` was run from the local Windows terminal.
- `ls`, `python`, `pip`, `curl`, and Linux service commands were run on the EC2 Ubuntu server unless otherwise stated.

## 7. Creating the Linux Python environment

Inside the EC2 SSH terminal:

```bash
cd ~/CloudAPI
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

This created a Linux virtual environment and installed the project packages. The prompt displayed `(venv)` while the environment was active.

The virtual environment does not need to be activated to run `curl`. It is needed when using the Python environment's installed tools and packages.

## 8. Testing Flask on EC2

The first server-side test used Flask's development server:

```bash
python app.py
```

With the app running, a second SSH connection to the same EC2 instance was used to test the routes:

```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/api/status
curl http://127.0.0.1:5000/api/info
```

All three returned the expected JSON. The address `127.0.0.1` means the local machine from the perspective of the terminal where the command is run. When used in an EC2 SSH terminal, it refers to the EC2 server. When used in Windows PowerShell, it refers to the Windows computer.

The Flask development server was stopped with `Ctrl+C` before moving to Gunicorn.

## 9. Running the app with Gunicorn

Gunicorn is a WSGI server that runs the Flask application. It was started on EC2 with:

```bash
gunicorn --workers 3 --bind 127.0.0.1:8000 app:app
```

Meaning:

- `--workers 3` starts three worker processes.
- `--bind 127.0.0.1:8000` listens on the EC2 machine's loopback interface, port 8000.
- `app:app` means module `app.py`, Flask object `app`.

The second SSH terminal tested it:

```bash
curl http://127.0.0.1:8000/
```

The expected JSON response confirmed Gunicorn could serve the application.

## 10. Configuring Nginx as a reverse proxy

Nginx was configured to listen on port 80 and forward requests to Gunicorn on `127.0.0.1:8000`.

The configuration file was created:

```bash
sudo nano /etc/nginx/sites-available/cloudapi
```

The following configuration was added:

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

The site was enabled and the default site link removed:

```bash
sudo ln -s /etc/nginx/sites-available/cloudapi /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
```

The configuration was validated:

```bash
sudo nginx -t
```

The validation returned:

```text
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

Nginx was then reloaded:

```bash
sudo systemctl reload nginx
```

The Nginx service status was checked:

```bash
sudo systemctl status nginx
```

Finally, the API was tested through Nginx on the EC2 server:

```bash
curl http://127.0.0.1/
curl http://127.0.0.1/api/status
curl http://127.0.0.1/api/info
```

All three endpoints returned the expected JSON.

## 11. Making Gunicorn persistent with systemd

Running Gunicorn directly in a terminal is useful for testing, but the process stops if that terminal process is interrupted. systemd was used to manage Gunicorn as a background Linux service.

The manual Gunicorn process was stopped with `Ctrl+C`.

A service file was created:

```bash
sudo nano /etc/systemd/system/cloudapi.service
```

Its contents:

```ini
[Unit]
Description=Gunicorn service for CloudAPI
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/CloudAPI
ExecStart=/home/ubuntu/CloudAPI/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

systemd was reloaded, the service enabled, and the service started:

```bash
sudo systemctl daemon-reload
sudo systemctl enable cloudapi
sudo systemctl start cloudapi
sudo systemctl status cloudapi
```

The service status showed `active (running)`. The enable command configured it to start automatically at boot.

The enablement can be checked with:

```bash
sudo systemctl is-enabled cloudapi
```

Expected output:

```text
enabled
```

## 12. Final end-to-end validation

The public EC2 address was opened in a browser and all three routes worked:

- `http://<EC2_PUBLIC_IP>/`
- `http://<EC2_PUBLIC_IP>/api/status`
- `http://<EC2_PUBLIC_IP>/api/info`

The final request path is:

`Browser → AWS EC2 public interface → Nginx :80 → Gunicorn 127.0.0.1:8000 → Flask route → JSON response`

The public IP is intentionally represented as a placeholder in this document because it can change if the EC2 instance is stopped and started without an Elastic IP.

## 13. Common issues and what they mean

### `curl: Unable to connect to the remote server` in Windows PowerShell

If `curl http://127.0.0.1:5000/` is run in Windows PowerShell, it checks the Windows computer, not EC2. Run the command in an SSH terminal to test the EC2 loopback address.

### `requirements.txt` is empty

Add the required packages to the file, save it, and transfer the updated file to EC2. The project used Flask, Gunicorn, and Pytest.

### SSH or SCP cannot find the key file

Check the full path and filename of the `.pem` file. Use the real local path in the command. Never share the key contents.

### Nginx configuration test fails

Run `sudo nginx -t` and read the file and line number in the error. Reopen `/etc/nginx/sites-available/cloudapi`, correct the configuration, save, and test again. Reload Nginx only after the test succeeds.

### Public browser cannot reach the app

Check that Nginx is active, the `cloudapi` service is active, the EC2 security group allows inbound HTTP on port 80, and the instance has a reachable public IPv4 address.

### Check service logs

```bash
sudo journalctl -u cloudapi -n 50 --no-pager
```

Follow live service logs:

```bash
sudo journalctl -u cloudapi -f
```

## 14. Security, cost, and production-readiness notes

This was a successful learning deployment, but it is not yet a fully hardened production service.

Recommended next improvements:

1. Configure a domain name and HTTPS/TLS.
2. Keep SSH limited to a trusted IP address.
3. Do not expose ports 5000 or 8000 to the internet.
4. Add application logging, monitoring, and alerting.
5. Add a health-check endpoint and more test cases.
6. Add CI/CD (for example, GitHub Actions).
7. Use a secure approach for secrets and environment configuration.
8. Consider an Elastic IP if a stable public IPv4 address is required.
9. Review AWS billing and stop or terminate resources when no longer needed. Stopping an instance can preserve its EBS volume but may not preserve its public IPv4 address; terminating can delete resources depending on volume settings.

## 15. Skills demonstrated

- Python application development
- Flask REST API development
- Automated testing with Pytest
- Linux command-line administration
- Ubuntu package and service management
- SSH and SCP
- AWS EC2 provisioning and security groups
- Python virtual environments and dependency installation
- Gunicorn deployment
- Nginx reverse-proxy configuration
- systemd service creation and management
- Troubleshooting using command-line tools and service status checks
