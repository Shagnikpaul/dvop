
import re
from pathlib import Path

from yt_dlp import YoutubeDL
from faster_whisper import WhisperModel


# ==========================================
# CONFIGURATION
# ==========================================

PLAYLIST_URL = (
    "https://youtube.com/playlist?list="
    "PLG49S3nxzAnl_tQe3kvnmeMid0mjF8Le8"
)

# Enter playlist video numbers here.
# These are the actual positions in the playlist, starting from 1.
VIDEO_NUMBERS = [
    # Phase 1 — Must watch now
    2, 3, 4, 5, 6, 7, 8, 9, 10, 19,
    21, 23, 24, 32, 33, 35, 54, 57, 58, 60,
    76, 81, 82, 84, 85,

    # Phase 2 — Useful after the basics
    27, 28, 29, 30, 34, 36, 46, 48, 49, 50,
    53, 61, 62, 63, 64, 66, 74, 75, 80, 87
]

# Whisper model:
# large-v3-turbo = good accuracy and faster processing
# large-v3      = maximum accuracy, slower
# medium        = lower resource requirements

MODEL_SIZE = "base.en"

OUTPUT_DIR = Path("output")
AUDIO_DIR = OUTPUT_DIR / "audio"
TRANSCRIPT_DIR = OUTPUT_DIR / "transcripts"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def create_folders():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)


def clean_filename(title):
    """Remove characters that are invalid in filenames."""

    title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", title)
    title = title.strip().rstrip(".")

    # Avoid Windows reserved filenames.
    if title.upper() in {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10))
    }:
        title = "_" + title

    return title[:180]


# ==========================================
# GET PLAYLIST INFORMATION
# ==========================================

def get_playlist_videos():

    print("\nFetching playlist information...")

    options = {
        "extract_flat": True,
        "quiet": True,
        "ignoreerrors": True,
        "skip_download": True,
    }

    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(
            PLAYLIST_URL,
            download=False
        )

    entries = info.get("entries") or []

    selected = []

    for number in VIDEO_NUMBERS:

        if number < 1 or number > len(entries):
            print(f"Invalid playlist number: {number}")
            continue

        video = entries[number - 1]

        if not video or not video.get("id"):
            print(f"Video {number} unavailable. Skipping.")
            continue

        selected.append({
            "number": number,
            "id": video["id"],
            "title": video.get("title") or f"Video {number}",
        })

    return selected


# ==========================================
# DOWNLOAD MP3
# ==========================================

def download_audio(video):

    video_id = video["id"]
    title = clean_filename(video["title"])

    audio_path = AUDIO_DIR / f"{title}.mp3"

    if audio_path.exists():
        print(f"MP3 already exists: {title}")
        return audio_path

    print(f"\nDownloading MP3: {title}")

    options = {
        "format": "bestaudio/best",
        "outtmpl": str(AUDIO_DIR / f"{video_id}.%(ext)s"),
        "quiet": False,
        "noplaylist": True,
        "ignoreerrors": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    url = f"https://www.youtube.com/watch?v={video_id}"

    with YoutubeDL(options) as ydl:
        ydl.download([url])

    downloaded_mp3 = AUDIO_DIR / f"{video_id}.mp3"

    if not downloaded_mp3.exists():
        raise FileNotFoundError(
            f"MP3 extraction failed for: {title}"
        )

    downloaded_mp3.rename(audio_path)

    return audio_path


# ==========================================
# TRANSCRIBE AUDIO
# ==========================================

def transcribe_audio(order, model, audio_path, title):

    transcript_path = TRANSCRIPT_DIR / f"{order} - {title}.txt"

    if transcript_path.exists():
        print(f"Transcript already exists: {order} - {title}")
        return

    print(f"\nTranscribing: {title}")

    segments, info = model.transcribe(
        str(audio_path),
        language="en",
        beam_size=5,
        vad_filter=True,
        condition_on_previous_text=False,
    )

    # Collect transcript segments.
    transcript_parts = []

    for segment in segments:
        text = segment.text.strip()

        if text:
            transcript_parts.append(text)

    transcript = " ".join(transcript_parts)

    if not transcript:
        raise ValueError("No transcript was generated.")

    # Save UTF-8 text file.
    with open(
        transcript_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(transcript)

    print(f"Saved transcript: {transcript_path}")


# ==========================================
# MAIN
# ==========================================

def main():

    create_folders()

    if not VIDEO_NUMBERS:
        print("Please add video numbers to VIDEO_NUMBERS.")
        return

    videos = get_playlist_videos()

    if not videos:
        print("No valid videos found.")
        return

    print(f"\nSelected {len(videos)} videos.")

    # Load Whisper only once.
    print(f"\nLoading Whisper model: {MODEL_SIZE}")
    print("First run may download the model. Please wait...")

    model = WhisperModel(
        MODEL_SIZE,
        device="cpu",
        compute_type="int8"
    )

    successful = 0
    failed = 0
    order = 1
    for video in videos:
        number = video["number"]
        title = clean_filename(video["title"])

        print("\n" + "=" * 60)
        print(f"VIDEO {number}: {title}")
        print("=" * 60)

        try:

            audio_path = download_audio(video)

            transcribe_audio(
                order,
                model,
                audio_path,
                title
            )

            successful += 1

        except Exception as error:

            failed += 1

            print(f"\nERROR processing video {number}:")
            print(error)
        order+=1

    print("\n" + "=" * 60)
    print("PROCESSING COMPLETED")
    print("=" * 60)

    print(f"Successful: {successful}")
    print(f"Failed:     {failed}")

    print(f"\nMP3 files: {AUDIO_DIR.resolve()}")
    print(f"TXT files: {TRANSCRIPT_DIR.resolve()}")


if __name__ == "__main__":
    main()
