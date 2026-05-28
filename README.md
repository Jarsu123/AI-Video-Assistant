# AI Video Assistant 🎥🤖

AI Video Assistant is an AI-powered application that processes YouTube videos and local media files to generate transcriptions, summaries, action items, key decisions, and contextual question-answering using RAG pipelines.

Built using **Python, Whisper, LangChain, Streamlit, FastAPI, and Sarvam AI**.

---

# Features 🚀

* 🎥 Process YouTube videos and local media files
* 📝 Speech-to-text transcription using Whisper
* 🧠 AI-generated summaries and insights
* ✅ Extract action items and key decisions
* ❓ Ask contextual questions from video content
* 🔍 RAG-based conversational querying
* ⚡ Interactive Streamlit UI
* 🌐 Supports multilingual processing using Sarvam AI

---

# Tech Stack 🛠️

## Backend

* Python
* FastAPI
* LangChain
* RAG Pipelines

## AI/LLM

* Whisper
* Sarvam AI
* OpenAI / Gemini API

## Frontend

* Streamlit

## Database / Vector Store

* FAISS

---

# Project Structure 📂

```bash id="6yol1t"
AI-Video-Assistant/
│
├── core/
│   ├── transcriber.py
│   ├── summarizer.py
│   ├── extractor.py
│   ├── rag_engine.py
│   └── translator.py
│
├── utils/
│   └── audio_processor.py
│
├── downloads/
│
├── app.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

---

# Installation ⚙️

## 1. Clone Repository

```bash id="3u5iw0"
git clone https://github.com/Jarsu123/AI-Video-Assistant.git
cd AI-Video-Assistant
```

---

## 2. Create Virtual Environment

### Windows

```bash id="s8blxg"
python -m venv myenv
myenv\Scripts\activate
```

### Linux / Mac

```bash id="6q58g5"
python3 -m venv myenv
source myenv/bin/activate
```

---

## 3. Install Dependencies

```bash id="59dy8y"
pip install -r requirements.txt
```

---

# Environment Variables 🔑

Create a `.env` file in the root directory.

```env id="l5t1nn"
OPENAI_API_KEY=your_api_key
GOOGLE_API_KEY=your_api_key
SARVAM_API_KEY=your_api_key
```

---

# Run Streamlit App ▶️

```bash id="uyktjv"
streamlit run app.py
```

---

# How It Works ⚡

1. User uploads a video or provides a YouTube URL
2. Audio is extracted from the video
3. Whisper converts speech into text
4. Sarvam AI enables multilingual processing and translation
5. Text chunks are embedded into vector storage
6. RAG pipeline retrieves contextual information
7. LLM generates:

   * summaries
   * action items
   * key decisions
   * contextual answers

---

# Example Use Cases 💡

* Meeting analysis
* Lecture summarization
* YouTube video understanding
* Podcast Q&A
* AI research assistant
* Multilingual content analysis

---

# Future Improvements 📈

* Real-time transcription
* Speaker diarization
* Video timestamp navigation
* Authentication system
* PDF export support
* Cloud deployment

---

# Screenshots 📸

Add project screenshots here.

```bash id="mkt3gk"
assets/home.png
assets/chat.png
```

---

# Demo Video 🎬

Add Loom or demo video link here.

---

# Contributing 🤝

Contributions are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Open a pull request

---

# License 📄

This project is licensed under the MIT License.

---

# Author 👨‍💻

## Suraj Dhakad

* GitHub: https://github.com/Jarsu123
* LinkedIn: https://www.linkedin.com/in/suraj-dhakad-574a273ba
* Portfolio: https://me-green-zeta.vercel.app
