from flask import Flask, render_template_string, send_from_directory, url_for
from docx import Document
import os

app = Flask(__name__)

# 📂 Thư mục dữ liệu trong chính repo
BASE_DIR = os.path.join(os.path.dirname(__file__), "HSG_web_luu_tru")

# 🔒 Ẩn file/thư mục không cần hiển thị
HIDDEN_ITEMS = {"app_render.py", "static", "templates", "Static", "Templates"}

@app.route('/')
def index():
    folders = sorted([
        f for f in os.listdir(BASE_DIR)
        if os.path.isdir(os.path.join(BASE_DIR, f)) and f not in HIDDEN_ITEMS
    ])
    return render_template_string("""
    <html>
    <head>
      <meta charset="utf-8">
      <title>Kho lưu trữ HSG</title>
      <style>
        body { font-family: Arial; margin: 40px; background: #fafafa; text-align: center; }

        .title {
          display: flex; align-items: center; justify-content: center;
          gap: 15px; font-size: 2rem; font-weight: 800; text-transform: uppercase;
          background: linear-gradient(90deg, #00c6ff, #0072ff, #8e2de2, #ff6ec4);
          -webkit-background-clip: text; -webkit-text-fill-color: transparent;
          animation: fadeIn 2s ease forwards; transition: transform 0.3s ease;
          margin-top: 20px;
        }
        .title:hover { transform: scale(1.05); }

        .logo { width: 90px; height: 100px; transition: transform 0.8s ease; }
        .logo:hover { transform: rotate(360deg); }

        @keyframes fadeIn { 0% {opacity:0; transform:translateY(-20px);} 100% {opacity:1; transform:translateY(0);} }

        .title span {
          background: linear-gradient(90deg, #00c6ff, #fff, #ff6ec4);
          background-size: 200%; -webkit-background-clip: text;
          -webkit-text-fill-color: transparent; animation: shine 3s infinite linear;
        }
        @keyframes shine { 0% {background-position:200% 0;} 100% {background-position:0 0;} }

        ul { list-style:none; padding:0; line-height:2; text-align:left; display:inline-block; }
        a { text-decoration:none; color:#0044cc; }
        a:hover { text-decoration:underline; }

        .teacher { text-align:center; font-size:1.3rem; color:#333; margin-top:10px; font-style:italic; }
        .container { max-width:800px; margin:auto; }
      </style>
    </head>
    <body>
      <div class="container">
        <h1 class="title">
          <img src="{{ url_for('static', filename='logo.png') }}" alt="THPT Thanh Miện III" class="logo">
          <span>🚀 CÙNG NHAU NÂNG TẦM TIN HỌC!</span>
        </h1>
        <h2 class="teacher">👩‍🏫 Giáo viên: ThS. Nguyễn Thanh Bình</h2>
        <ul>
          {% for f in folders %}
            <li><a href="/view/{{f}}">{{f}}</a></li>
          {% endfor %}
        </ul>
      </div>
    </body>
    </html>
    """, folders=folders)

@app.route('/view/<path:subpath>')
def view(subpath):
    full_path = os.path.join(BASE_DIR, subpath)

    # Nếu là thư mục
    if os.path.isdir(full_path):
        items = sorted([i for i in os.listdir(full_path) if i not in HIDDEN_ITEMS])
        return render_template_string("""
        <html><head><meta charset="utf-8"><title>{{subpath}}</title></head>
        <body style="font-family:Arial;margin:40px;background:#f0f8ff;text-align:center;">
        <h2>📂 {{subpath}}</h2>
        <ul style="list-style:none;padding:0;line-height:2;text-align:left;display:inline-block;">
        {% for item in items %}<li><a href="/view/{{subpath}}/{{item}}">{{item}}</a></li>{% endfor %}
        </ul><br><button onclick="window.history.back()">⬅️ Quay lại</button></body></html>
        """, subpath=subpath, items=items)

    # Nếu là file
    ext = os.path.splitext(full_path)[1].lower()
    filename = os.path.basename(full_path)
    directory = os.path.dirname(full_path)
    content = header = tests = ""

    if ext == ".py":
        with open(full_path, "r", encoding="utf-8") as f: content = f.read()
        header = f"<h2 style='color:#0066cc;'>💡 ĐÁP ÁN: {filename}</h2>"
        content = f"<pre style='text-align:left;background:#eef;padding:15px;border-radius:10px;'>{content}</pre>"
    elif ext == ".docx":
        doc = Document(full_path)
        content = "<br>".join(p.text for p in doc.paragraphs)
        header = f"<h2>📝 ĐỀ BÀI: {filename}</h2>"
    elif ext == ".pdf":
        pdf_url = f"/download/{subpath}"
        header = f"<h2>📘 XEM FILE PDF: {filename}</h2>"
        content = f"<iframe src='{pdf_url}' width='90%' height='700px' style='border:1px solid #ccc;border-radius:10px;'></iframe>"
    else:
        content = f"<a href='/download/{subpath}'>📥 Tải xuống tệp này</a>"

    return render_template_string("""
    <html><head><meta charset="utf-8"><title>{{filename}}</title></head>
    <body style="font-family:Arial;margin:40px;background:#fff;text-align:center;">
    {{header|safe}}<div style="max-width:900px;margin:auto;text-align:center;">{{content|safe}}</div>
    <br><button onclick="window.history.back()">⬅️ Quay lại</button>
    </body></html>
    """, subpath=subpath, content=content, header=header, filename=filename)

@app.route('/download/<path:subpath>')
def download(subpath):
    full_path = os.path.join(BASE_DIR, subpath)
    directory = os.path.dirname(full_path)
    filename = os.path.basename(full_path)
    return send_from_directory(directory, filename, as_attachment=False)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
