import os
import requests
import random
from typing import List
from dotenv import load_dotenv

load_dotenv()

class VisualEngine:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("PEXELS_API_KEY")
        if not self.api_key:
            raise ValueError("PEXELS_API_KEY not found variables.")
        self.base_url = "https://api.pexels.com/videos/search"
        self.headers = {"Authorization": self.api_key}

    def search_videos(self, query: str, per_page: int = 5) -> List[str]:
        """
        Searches Pexels for videos and returns a list of direct video file URLs.
        Filters for Portrait/Vertical orientation.
        """
        params = {
            "query": query,
            "per_page": per_page,
            "orientation": "portrait",
            "size": "medium" # 'medium' is usually sufficient for shorts, or 'large' for HD
        }
        
        try:
            response = requests.get(self.base_url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            video_urls = []
            for video in data.get("videos", []):
                # Get the highest quality video file link
                video_files = video.get("video_files", [])
                # Sort by quality/width to get a decent one, preferably 1080x1920 or 720x1280
                # We want close to 1080p, but Pexels varied. Let's pick the largest 'hd' or 'sd' that is huge.
                # Actually, simply taking the first one in the list is usually creating issues.
                # Let's try to find specific file with width/height closest to 1080x1920
                best_file = None
                max_width = 0
                for vf in video_files:
                    if vf['width'] > max_width and vf['link'].endswith('.mp4'):
                        max_width = vf['width']
                        best_file = vf['link']
                
                if best_file:
                    video_urls.append(best_file)
            
            return video_urls
        except Exception as e:
            print(f"Error searching Pexels for '{query}': {e}")
            return []

    def download_video(self, url: str, output_path: str):
        """Downloads a video from a URL to a local file."""
        try:
            with requests.get(url, stream=True, timeout=20) as r:
                r.raise_for_status()
                with open(output_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            return output_path
        except Exception as e:
            print(f"Error downloading video {url}: {e}")
            return None

    def get_stock_footage(self, keywords: List[str], download_dir: str = "assets") -> List[str]:
        """
        Orchestrates search and download for a list of keywords.
        Returns list of local file paths.
        """
        local_files = []
        os.makedirs(download_dir, exist_ok=True)
        
        # Limit to 1 video per keyword to avoid clutter, max 3-4 total keywords usually
        for keyword in keywords:
            urls = self.search_videos(keyword, per_page=3)
            if urls:
                # Pick a random one from the top results to vary content
                selected_url = random.choice(urls)
                filename = f"{keyword.replace(' ', '_')}_{random.randint(1000,9999)}.mp4"
                path = os.path.join(download_dir, filename)
                if self.download_video(selected_url, path):
                    local_files.append(path)
        
        return local_files

if __name__ == "__main__":
    # Test
    try:
        engine = VisualEngine()
        files = engine.get_stock_footage(["storm", "ocean"], "test_assets")
        print("Downloaded:", files)
    except Exception as e:
        print(f"Skipping test: {e}")
