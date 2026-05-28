import yt_dlp                                     #YouTube se videos/audio download karne ke liye.
from pydub import AudioSegment                    #Audio manipulate karne ke liye (pydub library).
import os                                         #File paths aur folders handle karne ke liye.
import warnings

# Suppress FFmpeg not found warning since we're setting the path explicitly
warnings.filterwarnings("ignore", message="Couldn't find ffmpeg")

# Set FFmpeg path for pydub
AudioSegment.converter = r"f:\Ai video Asistent\ffmpeg\ffmpeg.exe"
AudioSegment.ffprobe = r"f:\Ai video Asistent\ffmpeg\ffprobe.exe"

DOWNLOAD_DIR = 'downloades'                       ##Ye "downloades" naam ka folder create karta hai.
os.makedirs(DOWNLOAD_DIR,exist_ok = True)         #Agar folder already exist karta hai toh error nahi aayega.
 
def download_youtube_audio(url :str) ->str:        # youtube audio download function
    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
    ffmpeg_path = r"f:\Ai video Asistent\ffmpeg\ffmpeg.exe"
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "ffmpeg_location": ffmpeg_path,
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        },
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav")
    return filename



def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz
    audio.export(output_path, format="wav")
    return output_path



def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000 

    chunks = []

    for i, start in enumerate(range(0,len(audio),chunk_ms)):
        chunk = audio[start : start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path , format = "wav")

        chunks.append(chunk_path)
    
    return chunks

def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks