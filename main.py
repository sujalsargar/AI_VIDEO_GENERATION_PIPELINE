import os
import asyncio
import requests
from dotenv import load_dotenv
from openai import OpenAI
import edge_tts
from moviepy import VideoFileClip, concatenate_videoclips, AudioFileClip

# ---------------- LOAD ENV ----------------

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")


# ---------------- SCRIPT GENERATION ----------------

def generate_script(topic):
    prompt = f"""
    Create an engaging YouTube video script about {topic}.
    350-450 words.
    Start with a strong hook.
    Keep it conversational and informative.
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    return response.choices[0].message.content


def save_script(script):
    os.makedirs("assets", exist_ok=True)
    with open("assets/script.txt", "w", encoding="utf-8") as f:
        f.write(script)


# ---------------- VOICE GENERATION ----------------

async def generate_voice(script_text):
    voice = "en-US-AriaNeural"
    communicate = edge_tts.Communicate(script_text, voice)
    await communicate.save("assets/voice.mp3")


# ---------------- FETCH VIDEOS ----------------

def fetch_videos(topic):
    os.makedirs("assets/videos", exist_ok=True)

    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {
        "query": topic,
        "per_page": 5,
        "orientation": "landscape"
    }

    response = requests.get(url, headers=headers, params=params)
    data = response.json()

    video_paths = []

    for i, video in enumerate(data.get("videos", [])):
        video_files = sorted(
            video["video_files"],
            key=lambda x: x.get("width", 0) * x.get("height", 0),
            reverse=True
        )

        video_url = video_files[0]["link"]
        video_path = f"assets/videos/video_{i}.mp4"

        video_data = requests.get(video_url).content
        with open(video_path, "wb") as f:
            f.write(video_data)

        video_paths.append(video_path)

    return video_paths


# ---------------- CREATE FINAL VIDEO ----------------

def create_final_video(video_paths):
    audio = AudioFileClip("assets/voice.mp3")
    audio_duration = audio.duration

    clips = []
    total_duration = 0

    for path in video_paths:
        clip = VideoFileClip(path).without_audio()
        clip = clip.resized(height=720)

        if total_duration + clip.duration > audio_duration:
            remaining = audio_duration - total_duration
            clip = clip.subclipped(0, remaining)

        clips.append(clip)
        total_duration += clip.duration

        if total_duration >= audio_duration:
            break

    # If still shorter, loop clips
    if total_duration < audio_duration:
        base_video = concatenate_videoclips(clips, method="compose")
        loops = int(audio_duration // base_video.duration) + 1
        final_video = concatenate_videoclips([base_video] * loops, method="compose")
        final_video = final_video.subclipped(0, audio_duration)
    else:
        final_video = concatenate_videoclips(clips, method="compose")

    final_video = final_video.with_audio(audio)

    os.makedirs("output", exist_ok=True)

    final_video.write_videofile(
        "output/final_video.mp4",
        fps=24,
        codec="libx264",
        audio_codec="aac"
    )


# ---------------- MAIN PIPELINE ----------------

def main():
    topic = input("Enter video topic: ")

    try:
        print("Generating script...")
        script = generate_script(topic)
        save_script(script)
        print("✅ Script generated!")

        print("Generating voice...")
        asyncio.run(generate_voice(script))
        print("✅ Voice generated!")

        print("Fetching videos from Pexels...")
        video_paths = fetch_videos(topic)
        print("✅ Videos downloaded!")

        print("Creating final video...")
        create_final_video(video_paths)
        print("🎉 Final video saved in output/final_video.mp4")

    except Exception as e:
        print("❌ Error:", e)


if __name__ == "__main__":
    main()
