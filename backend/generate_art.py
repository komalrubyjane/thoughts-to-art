import torch
from diffusers import StableDiffusionPipeline

MODEL_ID = "runwayml/stable-diffusion-v1-5"

# ✅ SAFE DEVICE + DTYPE SELECTION
if torch.backends.mps.is_available():
    device = "mps"
    dtype = torch.float16
else:
    device = "cpu"
    dtype = torch.float32   # CPU MUST USE float32

pipe = StableDiffusionPipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=dtype,
    safety_checker=None
)

pipe.to(device)

# CPU optimizations
if device == "cpu":
    pipe.enable_attention_slicing()

def generate_art(thought, quality, progress_callback):
    # ⚡ FAST but GOOD QUALITY
    total_steps = {1: 15, 2: 25, 3: 35}[quality]

    prompt = (
        "cinematic lighting, ultra detailed, high quality, "
        "professional photography, dramatic composition, "
        + thought
    )

    step_counter = {"value": 0}

    def callback(step, timestep, latents):
        step_counter["value"] += 1
        progress_callback(step_counter["value"], total_steps)

    result = pipe(
        prompt=prompt,
        num_inference_steps=total_steps,
        guidance_scale=7.5,
        height=512,
        width=512,
        callback=callback,
        callback_steps=1
    )

    return result.images[0]
