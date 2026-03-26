# ✨ AI YouTube Summarizer 2.0

A premium, production-ready Chrome Extension that injects a seamless Glassmorphic AI summarization UI natively into your YouTube viewing experience. Powered by a highly-scalable Flask & PyTorch backend using the `t5-small` model.

## 🌟 Features

* **Native Injection:** Bye-bye popup menus. The smart UI injects seamlessly directly below the YouTube video player.
* **Glassmorphic Design:** Premium aesthetics using backdrop blur, transparent layers, CSS animations, and vibrant typography gradients.
* **Smart Context Switching:** Fully supports YouTube's Single Page Application (SPA) navigation. When you change videos, the extension smartly resets.
* **Automatic Translation:** Video in Spanish? No problem. The backend intelligently intercepts foreign transcripts and automatically translates them to English before running inference.
* **Intelligent Chunking:** Transcripts are dynamically tokenized and chunked to handle extremely long videos and podcasts safely without crashing the model.
* **O(1) Memory Cache:** Instant loading for previously summarized videos via a global Python dictionary cache.

---

## 🚀 Installation & Setup

### 1. Backend Server Setup

The Chrome extension communicates locally with a Flask Python backend (configurable for external deploy with Gunicorn).

1. Clone or open the repository.
2. Initialize your virtual environment:
   ```bash
   python3 -m venv env
   source env/bin/activate  # On Windows: env\\Scripts\\activate
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the summarizer API:
   ```bash
   python app.py
   ```
   *The server will boot up on `http://127.0.0.1:5000/`. The first execution will take a moment as it safely downloads the HuggingFace `t5-small` model into memory.*

### 2. Chrome Extension Setup

1. Open a new tab in Chrome and navigate to `chrome://extensions/`.
2. Toggle **Developer mode** ON (in the top right corner).
3. Click the **Load unpacked** button (top left).
4. Select the `extension/` folder located inside this project directory.
5. You're done! 

Open any YouTube video and look just below the player or in the sidebar to test out your new AI capabilities!

---

## 🛠 Tech Stack

* **Backend:** Python, Flask, HuggingFace Transformers (`t5-small`), PyTorch, Gunicorn
* **Frontend:** Vanilla JavaScript, CSS3 (Glassmorphism & Gradients), HTML5
* **APIs:** `youtube-transcript-api`
