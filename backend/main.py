import requests
import json
import time
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
COMFY_URL = "http://127.0.0.1:8188"

with open('workflow_api.json') as f:
    BASE_WORKFLOW = json.load(f)

class ChatRequest(BaseModel):
    prompt: str

def is_image_request(prompt: str) -> bool:
    trigger = ["generate", "draw", "create", "make a picture", "image"]
    return any(trigger_phrase in prompt.lower() for trigger_phrase in trigger)

def call_ollama(prompt: str) -> str:
    response = requests.post(OLLAMA_URL, json = {
        "model": "llama3.1", 
        "prompt": prompt,
        "stream": False
    })
    return response.json()["response"]

def call_comfyui(prompt: str) -> str:
    workflow = json.loads(json.dumps(BASE_WORKFLOW))
    workflow["6"]["inputs"]["text"] = prompt
    resp = requests.post(f"{COMFY_URL}/prompt", json = {"prompt": workflow})
    prompt_id = resp.json()["prompt_id"]

    while True:
        history = requests.get(f"{COMFY_URL}/history/{prompt_id}").json()
        if prompt_id in history:
            outputs = history[prompt_id]["outputs"]
            for node_id, output in outputs.items():
                if "images" in output:
                    img = output["images"][0]
                    return f"{COMFY_URL}/view?filename={img['filename']}&subfolder={img['subfolder']}&type={img['type']}"
        time.sleep(2)

@app.post("/chat")
def chat(req: ChatRequest):
    if is_image_request(req.prompt):
        image_url = call_comfyui(req.prompt)
        return {"type": "image", "content": image_url}
    else:
        text = call_ollama(req.prompt)
        return {"type": "text", "content": text}