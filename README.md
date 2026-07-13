# Multi-Model AI Assistant

A local, fully offline AI assistant that routes between multiple models - a local LLM (Ollama running Llama 3.1) for text, and Stable Diffusion 1.5 (via ComfyUI) for image generation — through a single FastAPI orchestrator, with a Tkinter frontend.

The orchestrator inspects the incoming prompt and decides whether to route it to the LLM or the image generation pipeline, then returns the result to the frontend.

## Version: v1

This is an early, working version. Known limitations right now:

- **No image preview in the frontend yet.** Image generations are saved locally by ComfyUI in its `output/` folder, and the app currently just returns a link/filename in the response box rather than rendering the image inline. This is the immediate next planned update.
- **No conversation memory.** Every text prompt is treated as a fresh, standalone request - the LLM has no awareness of previous messages in the session.
- Routing between text and image is currently basic keyword matching (e.g. "generate an image", "draw"), not model-based intent detection.

## Architecture

```
Tkinter Frontend (app.py)
        |
        v
FastAPI Orchestrator (main.py) --- decides text vs image
        |
        +--> Ollama (Llama 3.1)        [text requests]
        |
        +--> ComfyUI (Stable Diffusion 1.5)  [image requests]
```

## Prerequisites

### 1. Python
Python 3.12 or 3.13 recommended. Avoid 3.14 for now - some ComfyUI dependencies (and PyTorch CUDA wheels) don't reliably support it yet.

### 2. Ollama
Download and install from [ollama.com](https://ollama.com).

Pull the Llama 3.1 model:
```bash
ollama pull llama3.1
```

### 3. ComfyUI (installed from source, not the Desktop app)
```bash
git clone https://github.com/Comfy-Org/ComfyUI.git
cd ComfyUI
python -m venv venv
source venv/Scripts/activate      # Git Bash on Windows
pip install -r requirements.txt
```

Install the CUDA-enabled build of PyTorch **after** the line above (this order matters - running `pip install -r requirements.txt` again later will silently overwrite a CUDA build with a CPU-only one, so always re-run the line below if that happens):
```bash
pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130
```

Adjust `cu130` to match what your GPU driver supports — check with `nvidia-smi` or NVIDIA Control Panel → Help → System Information.

### 4. Stable Diffusion 1.5 checkpoint
Download `v1-5-pruned-emaonly.safetensors` from Hugging Face (search `stable-diffusion-v1-5/stable-diffusion-v1-5` or a mirror), and place it in:
```
ComfyUI/models/checkpoints/
```

### 5. This project's dependencies
From this project's folder:
```bash
pip install -r requirements.txt
```

### 6. Export your ComfyUI workflow
In the ComfyUI browser UI, build a basic txt2img graph (Checkpoint Loader → CLIP Text Encode ×2 → KSampler → VAE Decode → Save Image), then use the menu option **"Save (API Format)"** to export it as `workflow_api.json` into this project's folder. `main.py` expects this file to exist alongside it.

## Running everything (in order)

Each of these runs in its own terminal window and needs to stay open.

**1. Start Ollama:**
```bash
ollama serve
```

**2. Confirm Llama 3.1 is available** (only needed once, already done in prerequisites):
```bash
ollama run llama3.1
```
You can exit this after confirming it loads — `ollama serve` keeps the model servable in the background.

**3. Start ComfyUI (via Git Bash):**
```bash
cd ComfyUI
source venv/Scripts/activate
python main.py --lowvram --preview-method auto
```
Wait until it prints the local address (`http://127.0.0.1:8188`) before continuing.

**4. Start the backend orchestrator (via uvicorn):**
```bash
uvicorn main:app --reload --port 8000
```

**5. Start the frontend:**
```bash
python app.py
```

## Usage

Type a normal question to route to the LLM, e.g.:
```
What is the capital of France?
```

Type a prompt containing an image trigger phrase ("generate an image", "draw", "create a picture", etc.) to route to Stable Diffusion, e.g.:
```
Generate an image of a mountain at sunset
```

Image generation takes roughly 2–4 minutes on constrained hardware (tested on a GTX 1650, 4GB VRAM) and the frontend will appear to freeze during this time — this is expected, not a crash, since the request blocks until ComfyUI finishes.

## Roadmap

- [ ] Render generated images directly in the frontend instead of returning a link
- [ ] Add conversation memory for text requests
- [ ] Replace keyword-based routing with LLM-based intent classification or function calling
- [ ] Make image generation non-blocking in the frontend (async/threading)
