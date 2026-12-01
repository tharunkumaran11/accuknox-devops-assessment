# Wisecow DevOps Assessment

This project is my solution to the AccuKnox DevOps Trainee assessment. It includes Docker packaging, Kubernetes deployment, automated image builds, local HTTPS, and two Python monitoring scripts.

The original application comes from [nyrahul/wisecow](https://github.com/nyrahul/wisecow). Its source and license are retained.

The repository is public, following the assessment’s explicit access-control requirement.

## Tools used

- Docker
- Kubernetes through Docker Desktop
- GitHub Actions
- Docker Hub
- Nginx and OpenSSL
- Python 3 and psutil

Commands below run in Ubuntu or Ubuntu on WSL2.

## Run with Docker

From the project folder:

```bash
docker build -t wisecow:local .
docker run --rm -d --name wisecow -p 8080:4499 wisecow:local
```

Open http://localhost:8080.

To stop it:

```bash
docker stop wisecow
```

## Deploy on Kubernetes

With Docker Desktop Kubernetes running:

```bash
kubectl --context docker-desktop apply -f k8s/namespace.yaml
kubectl --context docker-desktop apply -f k8s/deployment.yaml
kubectl --context docker-desktop apply -f k8s/service.yaml
kubectl --context docker-desktop -n wisecow rollout status deployment/wisecow --timeout=180s
```

Access the application:

```bash
kubectl --context docker-desktop -n wisecow port-forward service/wisecow 8081:80
```

Keep that terminal running and open http://localhost:8081.

## GitHub Actions

The workflow in `.github/workflows/docker.yml` runs the Python tests and builds the Docker image.

On pushes, it also uploads the image to `tharunm11/wisecow` on Docker Hub, using the commit SHA as the image tag. Pull requests build and test without publishing.

It needs two GitHub repository secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` with Docker Hub Read and Write permissions

Deployment to Kubernetes is manual.

## Set up local HTTPS

Nginx handles HTTPS and forwards requests to Wisecow over HTTP inside the cluster.

Create a localhost certificate outside the repository:

```bash
mkdir -p ~/wisecow-tls
openssl req -x509 -nodes -days 30 -newkey rsa:2048 -keyout ~/wisecow-tls/tls.key -out ~/wisecow-tls/tls.crt -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

Create the TLS Secret once, then deploy Nginx:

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

This verifies the connection using the local certificate. The certificate is self-signed, expires after 30 days, and is not automatically trusted by browsers. Keep the private key outside Git.

## Monitoring scripts

Install the dependency:

```bash
sudo apt install -y python3-psutil
```

### System health

```bash
python3 scripts/system_health.py
```

Prints CPU, memory, disk usage, and process count. It alerts when CPU or memory exceeds 80%, disk exceeds 85%, or process count exceeds 500.

Exit code: `0` for healthy, `1` for an alert.

### Application health

With the HTTP port-forward running:

```bash
python3 scripts/app_health.py http://localhost:8081
```

Reports UP for HTTP 200 and DOWN for other statuses or connection errors. It follows redirects and checks current availability rather than historical uptime.

Exit code: `0` for UP, `1` for DOWN.

## Tests

Run from the project folder:

```bash
python3 -m unittest discover -s tests -v
```

Seven automated tests cover system thresholds, successful HTTP responses, HTTP errors, connection failure, and timeout. These tests use simulated inputs.

## What I verified

- Wisecow runs in Docker and Kubernetes.
- The Kubernetes Service provides access through port-forwarding.
- GitHub Actions passes tests and publishes images.
- An image built by GitHub Actions runs in Kubernetes.
- All seven automated tests pass locally.
- Monitoring scripts report healthy, alert, UP, and DOWN results.
- Local HTTPS returns Wisecow output with certificate verification enabled.

## Current limitations

This was tested locally on Docker Desktop Kubernetes. Public internet access and automatic deployment are not implemented. HTTPS uses a self-signed test certificate, and traffic inside the cluster remains HTTP.
