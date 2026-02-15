import os
import asyncio
import requests
import textwrap
from dotenv import load_dotenv
from openai import OpenAI
import edge_tts
from moviepy import VideoFileClip, concatenate_videoclips, AudioFileClip
from PIL import Image, ImageDraw, ImageFont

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

# ---------------- YOUTUBE METADATA GENERATION ----------------

def generate_metadata(topic, script):
    prompt = f"""
    Based on the following script, generate:
    1. A highly clickable YouTube title (under 60 characters).
    2. A SEO optimized YouTube description (2 short paragraphs).
    3. 5 relevant hashtags.

    Script:
    {script}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    metadata = response.choices[0].message.content

    os.makedirs("output", exist_ok=True)
    with open("output/metadata.txt", "w", encoding="utf-8") as f:
        f.write(metadata)

    return metadata

# ---------------- VOICE GENERATION ----------------

async def generate_voice(script_text):
    voice = "en-US-AriaNeural"
    communicate = edge_tts.Communicate(script_text, voice)
    await communicate.save("assets/voice.mp3")

# ---------------- SUBTITLE GENERATION ----------------

def format_time(seconds):
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hrs:02}:{mins:02}:{secs:02},{millis:03}"


def generate_srt(script, audio_path):
    audio = AudioFileClip(audio_path)
    duration = audio.duration
    audio.close()

    sentences = script.split(". ")
    total_sentences = len(sentences)
    segment_duration = duration / max(total_sentences, 1)

    os.makedirs("output", exist_ok=True)

    with open("output/subtitles.srt", "w", encoding="utf-8") as f:
        for i, sentence in enumerate(sentences):
            start_time = i * segment_duration
            end_time = start_time + segment_duration

            f.write(f"{i+1}\n")
            f.write(f"{format_time(start_time)} --> {format_time(end_time)}\n")
            f.write(sentence.strip() + "\n\n")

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

    if response.status_code != 200:
        raise Exception("Pexels API failed")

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

    if total_duration < audio_duration:
        base_video = concatenate_videoclips(clips, method="compose")
        loops = int(audio_duration // base_video.duration) + 1
        final_video = concatenate_videoclips([base_video] * loops, method="compose")
        final_video = final_video.subclipped(0, audio_duration)
    else:
        final_video = concatenate_videoclips(clips, method="compose")

    final_video = final_video.with_audio(audio)

    os.makedirs("output", exist_ok=True)

    output_path = "output/final_video.mp4"

    final_video.write_videofile(
        output_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast"
    )

    audio.close()
    final_video.close()

    return output_path

# ---------------- GENERATE THUMBNAIL ----------------

def generate_thumbnail(video_path, title_text):
    os.makedirs("output", exist_ok=True)

    clip = VideoFileClip(video_path)
    frame = clip.get_frame(3)
    clip.close()

    image = Image.fromarray(frame).convert("RGBA")
    width, height = image.size

    overlay_height = int(height * 0.3)

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rectangle(
        [(0, height - overlay_height), (width, height)],
        fill=(0, 0, 0, 180)
    )

    image = Image.alpha_composite(image, overlay)
    draw = ImageDraw.Draw(image)

    wrapped_text = textwrap.fill(title_text.upper(), width=30)

    try:
        font = ImageFont.truetype("arial.ttf", 60)
    except:
        font = ImageFont.load_default()

    bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (width - text_width) / 2
    y = height - overlay_height + (overlay_height - text_height) / 2

    draw.multiline_text(
        (x, y),
        wrapped_text,
        font=font,
        fill=(255, 255, 255),
        align="center"
    )

    image = image.convert("RGB")
    image.save("output/thumbnail.jpg")

# ---------------- MAIN PIPELINE ----------------

def main():
    topic = input("Enter video topic: ")

    try:
        print("Generating script...")
        script = generate_script(topic)
        save_script(script)
        print("✅ Script generated!")

        print("Generating YouTube metadata...")
        generate_metadata(topic, script)
        print("✅ Metadata saved in output/metadata.txt")

        print("Generating voice...")
        asyncio.run(generate_voice(script))
        print("✅ Voice generated!")

        print("Generating subtitles...")
        generate_srt(script, "assets/voice.mp3")
        print("✅ Subtitles saved in output/subtitles.srt")

        print("Fetching videos from Pexels...")
        video_paths = fetch_videos(topic)
        print("✅ Videos downloaded!")

        print("Creating final video...")
        video_path = create_final_video(video_paths)
        print("🎉 Final video saved in output/final_video.mp4")

        print("Generating thumbnail...")
        generate_thumbnail(video_path, topic)
        print("✅ Thumbnail saved in output/thumbnail.jpg")

    except Exception as e:
        print("❌ Error:", e)

if __name__ == "__main__":
    main()
