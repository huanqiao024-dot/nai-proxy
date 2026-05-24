from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import requests
import random
import time
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

NAI_TOKEN = os.getenv("NAI_TOKEN")

@app.post("/generate")
async def generate(request: Request):
    data = await request.json()
    prompt = data.get("prompt")
    
    url = "https://image.novelai.net/ai/generate-image"
    
    payload = {
        "input": prompt,
        "model": data.get("model", "nai-diffusion-4-curated-preview"),
        "parameters": {
            "width": data.get("width", 832),
            "height": data.get("height", 1216),
            "steps": 28,
            "scale": 5,
            "seed": random.randint(0, 4294967295),
            "sampler": "k_euler_ancestral",
            "negative_prompt": "lowres, bad anatomy, bad hands, blurry",
            "noise_schedule": "native"
        }
    }
    
    headers = {
        "Authorization": f"Bearer {NAI_TOKEN}",
        "Content-Type": "application/json"
    }
    
    resp = requests.post(url, json=payload, headers=headers, timeout=90)
    
    if resp.status_code == 200:
        return {"success": True, "image_data": resp.content.hex()}
    elif resp.status_code == 429:
        return {"success": False, "error": "429"}
    else:
        return {"success": False, "error": resp.text}

# Zeabur 会自动启动
