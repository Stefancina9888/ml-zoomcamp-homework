# %% [markdown]
# Getting the model and the sample image

# %%
import json
from math import isclose
from urllib.request import Request, urlopen

from PIL import Image

from download_assets import ROOT, check_assets


check_assets()
manifest = json.loads((ROOT / "asset_manifest.json").read_text(encoding="utf-8"))
sample_url = manifest["sample_image"]["url"]

from lambda_function import prepare_image, session


# %% [markdown]
# Q1. ONNX output node

# %%
inputs = session.get_inputs()
outputs = session.get_outputs()

for node in inputs:
    print("Input:", node.name, node.shape, node.type)
for node in outputs:
    print("Output:", node.name, node.shape, node.type)

input_name = inputs[0].name
output_name = outputs[0].name

# Answer: output

# %% [markdown]
# Q2. Target image size

# %%
with Image.open(ROOT / "sample.jpeg") as image:
    print("Original size:", image.size)
    tensor = prepare_image(image.convert("RGB"))

print("Model input shape:", tensor.shape)
print("Input dtype:", tensor.dtype)
height, width = tensor.shape[-2:]
print(f"Target size: {width}x{height}")

# Answer: 200x200

# %% [markdown]
# Q3. First normalized red value

# %%
red_value = float(tensor[0, 0, 0, 0])
print(f"First normalized red value: {red_value:.3f}")

# Answer: -1.056

# %% [markdown]
# Q4. Local ONNX prediction

# %%
prediction = session.run([output_name], {input_name: tensor})[0]
local_probability = float(prediction.item())
print(f"Straight probability: {local_probability:.3f}")

# The ONNX output is already a probability.
# Answer: 0.728

# %% [markdown]
# Q5. Lambda base image

# %%
dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
base_line = next(line for line in dockerfile.splitlines() if line.startswith("FROM "))
base_image = base_line.split()[1].split("@")[0]
print("Runtime base image:", base_image)

# Answer: public.ecr.aws/lambda/python:3.13

# %% [markdown]
# Q6. Prediction from the Lambda container
#
# Start the container using the commands in the README before running this cell.

# %%
invocation_url = "http://127.0.0.1:9000/2015-03-31/functions/function/invocations"
request = Request(
    invocation_url,
    data=json.dumps({"image_url": sample_url}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urlopen(request, timeout=60) as response:
    result = json.load(response)

if result.get("statusCode") != 200:
    raise RuntimeError(f"Lambda handler failed: {result}")

body = json.loads(result["body"])
container_probability = body["straight_probability"]
print("Lambda response:", body)
print(f"Straight probability from Docker: {container_probability:.3f}")

assert isinstance(body["straight"], bool)
assert isclose(local_probability, container_probability, rel_tol=0, abs_tol=1e-5)

# Answer: 0.728
