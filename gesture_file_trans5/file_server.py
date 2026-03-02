from flask import Flask, send_file, render_template, url_for
import os
import socket
import mimetypes

app = Flask(__name__, template_folder="templates")

FILE_PATH = os.environ.get("SHARE_FILE_PATH", r"C:/gesture_file_trans/sample.pdf")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

@app.route('/')
def home():
    return render_template("mobile_view.html")

@app.route('/file')
def file_page():
    """Render preview page based on file type."""
    if not os.path.exists(FILE_PATH):
        return "File not found", 404

    mime_type, _ = mimetypes.guess_type(FILE_PATH)
    file_name = os.path.basename(FILE_PATH)

    # Detect type
    if mime_type:
        if mime_type.startswith("image"):
            file_type = "image"
        elif mime_type == "application/pdf":
            file_type = "pdf"
        elif mime_type.startswith("video"):
            file_type = "video"
        else:
            file_type = "other"
    else:
        file_type = "other"

    return render_template("file_view.html", file_type=file_type, file_name=file_name)

@app.route('/download')
def download_file():
    if not os.path.exists(FILE_PATH):
        return "File not found", 404
    return send_file(FILE_PATH)

if __name__ == '__main__':
    ip = get_local_ip()
    print(f"📡 File server running at: http://{ip}:5000")
    print(f"📂 Sharing: {FILE_PATH}")
    app.run(host='0.0.0.0', port=5000, debug=False)
