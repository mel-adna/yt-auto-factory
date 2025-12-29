import asyncio
import os
import argparse
from app.content_engine import ContentEngine
from app.voice_engine import VoiceEngine
from app.visual_engine import VisualEngine
from app.editor_engine import EditorEngine
from dotenv import load_dotenv
from rich.console import Console

console = Console()

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="YouTube Auto Factory")
    parser.add_argument("--topic", type=str, default="Stoic Psychology Facts", help="Topic for the video")
    args = parser.parse_args()
    
    try:
        # 1. Content Phase
        console.rule("[bold blue]Phase 1: Content Generation[/]")
        content_engine = ContentEngine()
        data = content_engine.generate_content(topic=args.topic)
        console.print(f"[green]Script Generated:[/]\n{data['script']}")
        console.print(f"[green]Keywords:[/]\n{data['visual_keywords']}")
        
        # 2. Voice Phase
        console.rule("[bold blue]Phase 2: Voice Generation[/]")
        voice_engine = VoiceEngine()
        audio_path = os.path.abspath("assets/voiceover.mp3")
        asyncio.run(voice_engine.generate_audio(data['script'], audio_path))
        console.print(f"[green]Audio Saved: {audio_path}[/]")
        
        # 3. Visual Phase
        console.rule("[bold blue]Phase 3: Visual Acquisition[/]")
        visual_engine = VisualEngine()
        video_paths = visual_engine.get_stock_footage(data['visual_keywords'], download_dir="assets")
        if not video_paths:
            console.print("[red]No videos found! Exiting.[/]")
            return
        console.print(f"[green]Videos Downloaded: {len(video_paths)}[/]")
        
        # 4. Editing Phase
        console.rule("[bold blue]Phase 4: Editing & Rendering[/]")
        editor_engine = EditorEngine()
        output_filename = f"output/{data['title'].replace(' ', '_')}.mp4"
        os.makedirs(os.path.dirname(output_filename), exist_ok=True)
        
        final_video = editor_engine.create_video(
            audio_path=audio_path,
            video_paths=video_paths,
            output_path=output_filename
        )
        console.print(f"[bold green]SUCCESS! Video saved to: {final_video}[/]")
        console.print(f"Title: {data['title']}")
        console.print(f"Description: {data['description']}")

    except Exception as e:
        console.print_exception()
        console.print(f"[bold red]Pipeline Failed: {e}[/]")

if __name__ == "__main__":
    main()
