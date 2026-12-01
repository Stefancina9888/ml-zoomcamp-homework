# ML Zoomcamp 2026 - Homework 9

Homework for Module 9 on serverless deep learning. The same ONNX hair classifier runs locally and inside an AWS Lambda container.

## Files

- `09-homework.ipynb` - answers with outputs for each question
- `09-homework.py` - the same steps as a Python script
- `lambda_function.py` and `smoke_test.py` - course handler and local inference check
- `Dockerfile` and `requirements-lambda.txt` - Lambda runtime and dependencies
- `requirements.txt` - local inference dependencies
- `download_assets.py` and `asset_manifest.json` - download and verify the reference model and sample image
- `learning_in_public.md` - draft for a short course update

## Requirements

Python 3.11.15 for local inference and Docker Desktop with Linux containers. The Lambda image uses Python 3.13.

```powershell
uv venv --python 3.11.15 .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt jupyterlab
.\.venv\Scripts\python.exe download_assets.py
.\.venv\Scripts\python.exe smoke_test.py
```

Run the commands from this folder. Keep the ONNX graph and its external weights file next to each other.

## Running the Lambda container

```powershell
docker build -t mlzoomcamp-2026-serverless .
docker run --rm -p 127.0.0.1:9000:8080 mlzoomcamp-2026-serverless
```

Leave the container running. In another terminal, run the Python script:

```powershell
.\.venv\Scripts\python.exe 09-homework.py
```

To run the notebook, start JupyterLab with `.\.venv\Scripts\python.exe -m jupyterlab` and open `09-homework.ipynb`. Select the Python kernel from this `.venv` and run all cells. The Q6 cell calls the Lambda endpoint on port 9000.

## Homework answers

| Question | Answer |
|---|---|
| Q1 - ONNX output node | `output` |
| Q2 - Target image size | `200x200` |
| Q3 - First normalized red value | `-1.056` |
| Q4 - Local ONNX straight probability | `0.728` |
| Q5 - Lambda runtime base image | `public.ecr.aws/lambda/python:3.13` |
| Q6 - Lambda container straight probability | `0.728` |

The local and container runs use the checksummed ONNX model, bilinear resizing, RGB normalization and ONNX Runtime's CPU provider.

[Homework 9 instructions](https://github.com/DataTalksClub/machine-learning-zoomcamp/blob/main/cohorts/2026/homework/09-serverless/homework.md) · [Course assets and Lambda handler](https://github.com/DataTalksClub/machine-learning-zoomcamp/tree/main/cohorts/2026/homework/09-serverless)
