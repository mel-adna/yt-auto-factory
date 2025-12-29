from dotenv import load_dotenv
import PIL.Image

# MONEKY PATCH: Fix for MoviePy 1.0.3 with Pillow 10+
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

from moviepy.editor import VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip, concatenate_videoclips, CompositeAudioClip
from moviepy.audio.fx.audio_loop import audio_loop
import whisper
import os
import random

class EditorEngine:
    def __init__(self):
        # Load small model for speed, 'base' or 'small' is good for English
        print("Loading Whisper model...")
        self.model = whisper.load_model("base")

    def create_video(self, audio_path: str, video_paths: list, output_path: str):
        """
        Stitches videos together, overlaps audio, and burns in word-level subtitles.
        """
        print("Transcribing audio for subtitles...")
        # Get word-level timestamps
        # Note: 'word_timestamps=True' requires openai-whisper
        # Force fp16=False to avoid NaN errors on some CPUs/GPUs
        transcription = self.model.transcribe(audio_path, word_timestamps=True, fp16=False)
        
        # 1. Setup Audio
        audio_clip = AudioFileClip(audio_path)
        duration = audio_clip.duration
        
        # 2. Setup Background Video
        clips = []
        current_duration = 0
        
        # Loop specific videos to fill time or cycle through them
        while current_duration < duration:
            for vid_path in video_paths:
                if current_duration >= duration:
                    break
                try:
                    clip = VideoFileClip(vid_path).resize(height=1920)
                    # Force 9:16 crop if needed
                    # clip = clip.crop(x1=..., width=1080) # Simplified: Assuming Pexels gave vertical or we center crop
                    # Center trim to 1080 width if it's wider (aspect ratio fix)
                    if clip.w > 1080:
                         clip = clip.crop(x_center=clip.w/2, width=1080)
                    
                    clip_duration = min(clip.duration, duration - current_duration)
                    sub_clip = clip.subclip(0, clip_duration)
                    clips.append(sub_clip)
                    current_duration += clip_duration
                except Exception as e:
                    print(f"Error loading clip {vid_path}: {e}")
        
        if not clips:
            raise ValueError("No valid video clips found to stitch.")
            
        final_video = concatenate_videoclips(clips, method="compose")
        final_video = concatenate_videoclips(clips, method="compose")
        
        # Mix Audio (Voiceover + Background Music)
        # Mix Audio (Voiceover + Background Music)
        bg_music_path = "assets/background.ogg"
        if os.path.exists(bg_music_path):
            print(f"Found background music: {bg_music_path}")
            bg_music = AudioFileClip(bg_music_path)
            # Loop music if shorter than video
            if bg_music.duration < final_video.duration:
                bg_music = audio_loop(bg_music, duration=final_video.duration)
            else:
                bg_music = bg_music.subclip(0, final_video.duration)
                
            # Lower volume of background music (e.g. 15%)
            bg_music = bg_music.volumex(0.10) # 10% volume specifically for rain texture
            
            # Combine
            final_audio = CompositeAudioClip([audio_clip, bg_music])
            final_video = final_video.set_audio(final_audio)
        else:
            print("No background music found (assets/background.ogg), using voiceover only.")
            final_video = final_video.set_audio(audio_clip)
        
        # 3. Generate Subtitles (Word-level)
        text_clips = []
        # Extracts words from segments
        words = []
        for segment in transcription['segments']:
            if 'words' in segment:
                words.extend(segment['words'])
            else:
                # Fallback if no word timestamps
                words.append({'word': segment['text'], 'start': segment['start'], 'end': segment['end']})

        # Create TextClip for each word
        # Style: Yellow, Big, Center, Stroke
        for word_data in words:
            word = word_data['word'].strip()
            start = word_data['start']
            end = word_data['end']
            
            # TextClip config
            # Ensure ImageMagick is installed for TextClip
            # TextClip config
            # Style: "Hormozi" style - High retention
            # Font: DejaVu-Sans-Bold is standard on Linux and very clean
            word = word.upper() # All caps for impact
            txt_clip = (TextClip(word, fontsize=100, color='white', font='DejaVu-Sans-Bold', stroke_color='black', stroke_width=5)
                        .set_position(('center', 'center'))
                        .set_start(start)
                        .set_duration(end - start))
            text_clips.append(txt_clip)
            
        # 4. Composite
        print("Compositing final video...")
        final = CompositeVideoClip([final_video] + text_clips)
        # Crop strictly to 1080x1920 to be safe
        final = final.crop(x_center=final.w/2, y_center=final.h/2, width=1080, height=1920)
        
        final.write_videofile(output_path, fps=24, codec='libx264', audio_codec='aac')
        return output_path

if __name__ == "__main__":
    # Test stub
    pass
