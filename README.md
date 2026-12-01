# AccuKnox DevOps Trainee Assessment

For this project, I containerized the Wisecow application, deployed it on Kubernetes, and added a GitHub Actions pipeline to build, push, and deploy updates. I also configured local HTTPS and wrote two Python health-checking scripts.

Original source: [nyrahul/wisecow](https://github.com/nyrahul/wisecow). I kept the original application source and license.

The repository is public as requested in the assessment.

## Tools used

Docker, Kubernetes, GitHub Actions, Docker Hub, Nginx, OpenSSL, and Python.

I tested the project using Ubuntu on WSL2 and Docker Desktop Kubernetes.

## Run using Docker

Run these commands from the project folder:

```bash
docker build -t wisecow:local .
docker run --rm -d --name wisecow -p 8080:4499 wisecow:local
```

Open http://localhost:8080.

## Deploy on Kubernetes

With Docker Desktop Kubernetes running:

```bash
kubectl --context docker-desktop apply -f k8s/namespace.yaml
kubectl --context docker-desktop apply -f k8s/deployment.yaml
kubectl --context docker-desktop apply -f k8s/service.yaml
kubectl --context docker-desktop -n wisecow rollout status deployment/wisecow --timeout=180s
```

To access the application:

```bash
kubectl --context docker-desktop -n wisecow port-forward service/wisecow 8081:80
```

Keep the terminal running and open http://localhost:8081.

The Deployment includes CPU and memory limits, along with TCP readiness and liveness probes.

## HTTPS setup

I used Nginx to handle HTTPS and forward requests to the Wisecow Service.

Create a local certificate outside the repository:

```bash
mkdir -p ~/wisecow-tls
openssl req -x509 -nodes -days 30 -newkey rsa:2048 -keyout ~/wisecow-tls/tls.key -out ~/wisecow-tls/tls.crt -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

Create the TLS Secret once and deploy Nginx:

```bash
kubectl --context docker-desktop -n wisecow create secret tls wisecow-tls --cert="$HOME/wisecow-tls/tls.crt" --key="$HOME/wisecow-tls/tls.key"
kubectl --context docker-desktop apply -f k8s/https.yaml
kubectl --context docker-desktop -n wisecow rollout status deployment/wisecow-https --timeout=180s
kubectl --context docker-desktop -n wisecow port-forward service/wisecow-https 8443:443
```

In another Ubuntu terminal, test HTTPS:

```bash
curl --fail --show-error --max-time 15 --cacert "$HOME/wisecow-tls/tls.crt" https://localhost:8443/
```

This uses a self-signed certificate valid for 30 days. The command verifies it explicitly; browsers will not trust it automatically. The private key is kept outside Git.

## GitHub Actions

The workflow is in `.github/workflows/docker.yml`.

It runs the Python tests, builds the image, and pushes it to Docker Hub. On pushes to `main`, it also deploys the exact image digest to Kubernetes and checks the rollout.

Pull requests only build and test on GitHub-hosted runners.

Required repository secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` with Read and Write permissions

### Deployment runner

I registered a Linux x64 self-hosted runner with the label `wisecow-deploy`.

After the initial Kubernetes setup, configure its deployment access:

```bash
kubectl --context docker-desktop apply -f k8s/deploy-access.yaml
python3 scripts/create_deploy_config.py
```

The script saves a limited deployment credential outside the repository. It requests a 24-hour token. Run the Python command again when the token expires.

Start the runner from its installation folder:

```bash
cd ~/actions-runner-wisecow
./run.sh
```

The laptop, Docker Desktop, and runner must stay running for automatic deployment. The pipeline updates the application image; other manifest changes are applied manually.

## Python scripts

Install the dependency:

```bash
sudo apt install -y python3-psutil
```

**System health monitoring:**

```bash
python3 scripts/system_health.py
```

Checks CPU, memory, disk usage, and process count. It prints alerts above 80% CPU, 80% memory, 85% disk usage, or 500 processes.

Exit code: `0` for healthy and `1` for an alert.

**Application health checking:**

```bash
python3 scripts/app_health.py http://localhost:8081
```

Reports UP for HTTP 200 and DOWN for other statuses or connection errors. It checks current availability.

Exit code: `0` for UP and `1` for DOWN.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

All seven automated tests passed. They cover system thresholds, HTTP success and error responses, connection failure, and timeout using simulated inputs.

I also verified the Docker container, Kubernetes Service, automatic deployment, and HTTPS response manually. The HTTPS check passed with certificate verification after automatic deployment.

## Limitations

The deployment was tested locally, not on the public internet. TLS ends at Nginx, so traffic from Nginx to Wisecow inside Kubernetes uses HTTP.

The local certificate expires after 30 days, and the deployment token needs renewal.
