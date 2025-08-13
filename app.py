from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
import os
import yt_dlp
import threading
import time

app = Flask(__name__)
app.secret_key = 'your_secret_key'

DOWNLOAD_FOLDER = 'downloads'
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# A simple dictionary to store download status per session
download_status = {}

def download_video(url, path, session_id):
    download_status[session_id] = "Starting download..."
    ydl_opts = {
        'format': 'best[ext=mp4]',
        'outtmpl': os.path.join(path, '%(title)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'progress_hooks': [lambda d: progress_hook(d, session_id)],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        download_status[session_id] = "Download completed!"
    except Exception as e:
        download_status[session_id] = f"Error: {str(e)}"

def progress_hook(d, session_id):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '').strip()
        download_status[session_id] = f"Downloading... {percent}"
    elif d['status'] == 'finished':
        download_status[session_id] = "Processing finished, preparing file..."

@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')

@app.route('/start_download', methods=['POST'])
def start_download():
    url = request.json.get('url')
    if not url:
        return jsonify({'error': 'No URL provided'}), 400

    session_id = str(time.time())  # Unique ID based on current time
    threading.Thread(target=download_video, args=(url, DOWNLOAD_FOLDER, session_id)).start()

    return jsonify({'session_id': session_id})

@app.route('/status/<session_id>')
def status(session_id):
    status = download_status.get(session_id, "No download in progress.")
    return jsonify({'status': status})

@app.route('/get_file/<session_id>')
def get_file(session_id):
    # Find the downloaded file in DOWNLOAD_FOLDER
    for filename in os.listdir(DOWNLOAD_FOLDER):
        if filename.endswith('.mp4'):
            filepath = os.path.join(DOWNLOAD_FOLDER, filename)
            # Remove from status dict to clear
            download_status.pop(session_id, None)
            # Send file for browser download
            return send_file(filepath, as_attachment=True)
    return "File not found", 404

if __name__ == '__main__':
    app.run(debug=True)
