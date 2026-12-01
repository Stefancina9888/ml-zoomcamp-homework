# ML Zoomcamp 2026 - Homework 10

Homework for Module 10 on Kubernetes and model serving. The lead-scoring API from Homework 5 runs first as a Docker container and then in a local kind cluster.

## Files

- `10-homework.ipynb` - solutions with command output for each question
- `10-homework.py` - the same steps as a Python script
- `deployment.yaml`, `service.yaml` and `hpa.yaml` - the course Kubernetes manifests


## Requirements

Docker Desktop with Linux containers, `kind`, `kubectl`, and Python 3.11.15. The local run used kind 0.33.0 and kubectl v1.36.1. [kind installation](https://kind.sigs.k8s.io/docs/user/quick-start/#installing-from-release-binaries) · [kubectl installation](https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/)

If kind is missing, download the Windows AMD64 release into the homework folder:

```powershell
New-Item -ItemType Directory -Path .tools -Force | Out-Null
curl.exe -fsSL "https://kind.sigs.k8s.io/dl/v0.33.0/kind-windows-amd64" -o .tools/kind.exe
```

## Build the image and create the cluster

Run these commands from this folder with Docker Desktop running. The build uses the model, Dockerfile and lockfile in `05-deployment/05-homework`.

```powershell
uv venv --python 3.11.15 .venv
uv pip install --python .venv/Scripts/python.exe jupyterlab
docker build -t zoomcamp-model:2026-hw10 ..\..\05-deployment\05-homework
.\.tools\kind.exe create cluster --name mlzoomcamp-2026 --kubeconfig .kubeconfig --wait 180s
kubectl --kubeconfig .kubeconfig --context kind-mlzoomcamp-2026 cluster-info
```

Use `kind` in place of `.\.tools\kind.exe` if it is already on PATH. The homework scripts use the local kubeconfig so every command targets the named cluster.

## Running the homework

Keep port 9696 free. Run the Python script, or start JupyterLab and open `10-homework.ipynb` with the `.venv` kernel.

```powershell
.\.venv\Scripts\python.exe 10-homework.py
.\.venv\Scripts\python.exe -m jupyterlab
```

The script and notebook run the same HW5 client against Docker and against the Kubernetes Service. They stop the temporary Docker container before forwarding the Service on port 9696, and close the port forward after the request.

The HPA sets a CPU target of 20% and a range of 1 to 3 replicas. The CPU reading is unknown until the cluster has a metrics provider.

## Homework answers

| Question | Answer |
|---|---|
| Q1 - Local container probability | `0.770` |
| Q2 - Environment check | kind `0.33.0`, kubectl `v1.36.1` (setup only) |
| Q3 - Smallest deployable unit | `Pod` |
| Q4 - Default service type | `ClusterIP` |
| Q5 - Load the local image | `kind load docker-image` |
| Q6 - Container port | `9696` |
| Q7 - Service selector | `app: subscription` |
| Q8 - HPA maxReplicas | `3` |

The Service is a ClusterIP on port 80. It sends requests to port 9696 on Pods labeled `app: subscription`. Port forwarding returned the same conversion probability of `0.770` as the local container.

## Clean up

```powershell
.\.tools\kind.exe delete cluster --name mlzoomcamp-2026 --kubeconfig .kubeconfig
```

[Homework 10 instructions](https://github.com/DataTalksClub/machine-learning-zoomcamp/blob/main/cohorts/2026/homework/10-kubernetes/homework.md) · [Course manifests](https://github.com/DataTalksClub/machine-learning-zoomcamp/tree/main/cohorts/2026/homework/10-kubernetes)
