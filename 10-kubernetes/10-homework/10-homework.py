# %% [markdown]
# Setup
#
# Build the image and create the kind cluster using the README before running these cells.

# %%
import ast
import json
import socket
import subprocess
import sys
import time
from math import isclose
from pathlib import Path
from urllib.request import urlopen


homework_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
repo_homework = homework_dir / "10-kubernetes" / "10-homework"
if (repo_homework / "deployment.yaml").is_file():
    homework_dir = repo_homework

hw5_dir = homework_dir.parents[1] / "05-deployment" / "05-homework"
client = hw5_dir / "q6_test.py"
metadata = json.loads((hw5_dir / "model_metadata.json").read_text(encoding="utf-8"))

image = "zoomcamp-model:2026-hw10"
cluster = "mlzoomcamp-2026"
kubeconfig = homework_dir / ".kubeconfig"
local_kind = homework_dir / ".tools" / "kind.exe"
kind = str(local_kind) if local_kind.is_file() else "kind"
kubectl = ["kubectl", "--kubeconfig", str(kubeconfig), "--context", f"kind-{cluster}"]
base_url = "http://127.0.0.1:9696"


def command(*args):
    return subprocess.check_output(args, text=True, encoding="utf-8").strip()


def test_api():
    for _ in range(40):
        try:
            with urlopen(f"{base_url}/health", timeout=2) as response:
                health = json.load(response)
        except OSError:
            time.sleep(0.5)
        else:
            break
    else:
        raise RuntimeError("The API did not become ready on port 9696.")

    assert health["status"] == "ok"
    for key in ("model_sha256", "feature_defaults_sha256"):
        assert health[key] == metadata[key], f"Unexpected API {key}"
    result = ast.literal_eval(command(sys.executable, str(client), f"{base_url}/predict"))
    print(result)
    return result["conversion_probability"]


# %% [markdown]
# Q1. Local container prediction

# %%
container_id = command(
    "docker", "run", "--rm", "-d", "-p", "127.0.0.1:9696:9696", image
)
try:
    local_probability = test_api()
finally:
    command("docker", "stop", container_id)

print(f"Local conversion probability: {local_probability:.3f}")

# Answer: 0.770

# %% [markdown]
# Q2. Environment check

# %%
print(command(kind, "--version"))
print(command("kubectl", "version", "--client"))

# The client versions are setup notes for this question.

# %% [markdown]
# Q3. Smallest deployable unit
#
# A Pod runs one or more containers that are scheduled together.
# [Kubernetes Pods](https://kubernetes.io/docs/concepts/workloads/pods/)

# %%
print("Answer: Pod")

# %% [markdown]
# Q4. Default Kubernetes service type

# %%
if not kubeconfig.is_file():
    raise FileNotFoundError("Create the kind cluster as shown in README.md.")

print(command(*kubectl, "get", "services"))
default_service = json.loads(command(*kubectl, "get", "service", "kubernetes", "-o", "json"))
print("Default service type:", default_service["spec"]["type"])

# Answer: ClusterIP

# %% [markdown]
# Q5. Load the local Docker image

# %%
load_image = [kind, "load", "docker-image", image, "--name", cluster]
print(f"kind load docker-image {image} --name {cluster}")
subprocess.run(load_image, check=True)

# Answer: kind load docker-image

# %% [markdown]
# Q6. API deployment

# %%
print(command(*kubectl, "apply", "-f", str(homework_dir / "deployment.yaml")))
print(command(*kubectl, "rollout", "status", "deployment/subscription", "--timeout=120s"))
print(command(*kubectl, "get", "pods", "-l", "app=subscription"))

deployment = json.loads(
    command(*kubectl, "get", "deployment", "subscription", "-o", "json")
)
container = deployment["spec"]["template"]["spec"]["containers"][0]
print("Container port:", container["ports"][0]["containerPort"])

# Answer: 9696

# %% [markdown]
# Q7. Service selector and forwarded prediction

# %%
print(command(*kubectl, "apply", "-f", str(homework_dir / "service.yaml")))
print(command(*kubectl, "get", "service", "subscription"))
service = json.loads(command(*kubectl, "get", "service", "subscription", "-o", "json"))
print(f"Service selector: app: {service['spec']['selector']['app']}")

# Check that port 9696 is free before starting the forwarding process.
with socket.socket() as listener:
    listener.bind(("127.0.0.1", 9696))

forward = subprocess.Popen(
    [*kubectl, "port-forward", "--address", "127.0.0.1", "service/subscription", "9696:80"]
)
try:
    cluster_probability = test_api()
finally:
    forward.terminate()
    forward.wait(timeout=10)

print(f"Kubernetes conversion probability: {cluster_probability:.3f}")
assert isclose(local_probability, cluster_probability, abs_tol=0.005)

# Answer: app: subscription

# %% [markdown]
# Q8. HPA maximum replicas

# %%
print(command(*kubectl, "apply", "-f", str(homework_dir / "hpa.yaml")))
print(command(*kubectl, "get", "hpa", "subscription-hpa"))
hpa = json.loads(command(*kubectl, "get", "hpa", "subscription-hpa", "-o", "json"))
print("Minimum replicas:", hpa["spec"]["minReplicas"])
print("Maximum replicas:", hpa["spec"]["maxReplicas"])

# Answer: 3
