import json
import os
import subprocess
from pathlib import Path


def kubectl(*arguments):
    return subprocess.check_output(
        ["kubectl", "--context", "docker-desktop", *arguments],
        text=True
    )


# Read the cluster address and certificate.
config = json.loads(kubectl(
    "config", "view", "--minify", "--flatten", "--raw", "-o", "json"
))

# Request a temporary token for our limited deployment identity.
token = kubectl(
    "-n", "wisecow", "create", "token",
    "wisecow-deployer", "--duration=24h"
).strip()

# Replace administrator credentials with the limited token.
config["users"] = [{
    "name": "wisecow-deployer",
    "user": {"token": token}
}]

config["contexts"][0]["context"]["user"] = "wisecow-deployer"
config["contexts"][0]["context"]["namespace"] = "wisecow"

folder = Path.home() / ".config" / "wisecow"
folder.mkdir(parents=True, exist_ok=True)
os.chmod(folder, 0o700)

path = folder / "deploy-config.json"
descriptor = os.open(
    path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600
)
with os.fdopen(descriptor, "w") as file:
    json.dump(config, file)

print("Deployment connection file saved outside the repository.")
