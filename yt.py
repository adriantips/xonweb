import os
import yt_dlp

def download_best_mp4(url, path='Downloads'):
    os.makedirs(path, exist_ok=True)
    ydl_opts = {
        'format': 'best[ext=mp4]',
        'outtmpl': os.path.join(path, '%(title)s.%(ext)s'),
        'noplaylist': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

if __name__ == "__main__":
    link = input("Enter YouTube video link: ")
    download_best_mp4(link)
    print("Download completed.")
