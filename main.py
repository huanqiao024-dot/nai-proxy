from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import requests
import random
import time
import os

app = FastAPI(title="乔的 NovelAI 中转服务")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

NAI_TOKEN = os.getenv("NAI_TOKEN")

@app.post("/generate")
async def generate(request: Request):
    data = await request.json()
    
    url = "https://image.novelai.net/ai/generate-image"
    
    payload = {
        "input": data.get("prompt"),
        "model": data.get("model", "nai-diffusion-4-curated-preview"),
        "parameters": {
            "width": data.get("width", 832),
            "height": data.get("height", 1216),
            "steps": data.get("steps", 28),
            "scale": data.get("scale", 5),
            "seed": random.randint(0, 4294967295),
            "sampler": "k_euler_ancestral",
            "negative_prompt": data.get("negative_prompt", "lowres, bad anatomy, bad hands, blurry"),
            "noise_schedule": "native",
            "params_version": 3
        }
    }
    
    headers = {
        "Authorization": f"Bearer {NAI_TOKEN}",
        "Content-Type": "application/json"
    }
    
    for attempt in range(4):
        resp = requests.post(url, json=payload, headers=headers, timeout=90)
        if resp.status_code == 200:
            return {"success": True, "image_data": resp.content.hex()}
        elif resp.status_code == 429:
            time.sleep(40)
        else:
            time.sleep(3)
    
    return {"success": False, "error": "生成失败"}

# 适配 Zeabur 的启动方式
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
