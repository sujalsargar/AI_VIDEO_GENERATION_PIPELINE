# 🎬 AI Video Generation Pipeline

This project is a fully automated AI-powered video generation pipeline built using Python.

It takes a single **TOPIC** as input and generates a complete YouTube-ready MP4 video.

---

## 🚀 How It Works

Input → Script → Voice → Stock Videos → Final Video

### Pipeline Steps

1. Generate script using Groq (LLaMA 3.1 model)
2. Convert script to AI voice using Edge TTS
3. Fetch relevant stock videos using Pexels API
4. Synchronize video duration with voice
5. Export final MP4 using MoviePy + FFmpeg

Everything runs automatically from one command.

---

## 🛠 Tech Stack

- Python 3.11
- Groq API (LLaMA 3.1)
- Edge TTS
- Pexels API
- MoviePy
- FFmpeg

---

## 📦 Project Structure

```
ai-video-generation-pipeline/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/        (generated files)
├── output/        (final video output)
└── venv/          (virtual environment)
```

---

## ⚙️ Setup Instructions (Step-by-Step)

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/sujalsargar/ai-video-generation-pipeline.git
cd ai-video-generation-pipeline
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
```

Activate:

**Windows**
```bash
venv\Scripts\activate
```

**Mac/Linux**
```bash
source venv/bin/activate
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Install FFmpeg

Download and install FFmpeg:

https://ffmpeg.org/download.html

Verify installation:

```bash
ffmpeg -version
```

---

### 5️⃣ Add Environment Variables

Create a `.env` file in the project root.

Add:

```
GROQ_API_KEY=your_groq_api_key
PEXELS_API_KEY=your_pexels_api_key
```

⚠ Do NOT commit this file to GitHub.

---

## ▶️ Run the Pipeline

```bash
python main.py
```

Enter a topic when prompted:

```
Enter video topic: AI in Healthcare
```

After processing, the final video will be saved in:

```
output/final_video.mp4
```

---

## 🎯 Features

- Fully automated
- One trigger → one video
- AI script generation
- AI voiceover
- Automatic stock video retrieval
- Audio-video synchronization
- YouTube-ready export format
- Uses only free tools

---

## 🧠 Challenges Solved

- Model deprecations handled
- Audio-video duration synchronization
- Cross-platform encoding compatibility
- Automated end-to-end execution

---

## 🔮 Future Improvements

- Automatic subtitles (SRT generation)
- Background music mixing
- Auto thumbnail generation
- Direct YouTube upload via API
- SEO title & description generation

---

## 📌 Notes

This project was built as part of an AI Video Automation assignment.

The pipeline focuses on full automation rather than manual editing.

---

## 👨‍💻 Author

Sujal Sargar
