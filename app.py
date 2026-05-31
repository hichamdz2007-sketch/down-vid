from flask_cors import CORS
import yt_dlp
import re

app = Flask(__name__)
CORS(app)

# ─── تحديد نوع الرابط ───
def detect_platform(url):
    if re.search(r'(youtube\.com|youtu\.be)', url):
        return 'youtube'
    elif re.search(r'(instagram\.com)', url):
        return 'instagram'
    return None

# ─── الصفحة الرئيسية ───
@app.route('/')
def index():
    return render_template('index.html')

# ─── تحليل الرابط وإرجاع معلومات الفيديو ───
@app.route('/api/info', methods=['POST'])
def get_info():
    data = request.get_json()
    url = data.get('url', '').strip()

    if not url:
        return jsonify({'error': 'الرابط فارغ'}), 400

    platform = detect_platform(url)
    if not platform:
        return jsonify({'error': 'رابط غير مدعوم. استخدم يوتيوب أو إنستغرام فقط.'}), 400

    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        title     = info.get('title', 'بدون عنوان')
        thumbnail = info.get('thumbnail', '')
        duration  = info.get('duration', 0)
        uploader  = info.get('uploader', '')

        # بناء خيارات الجودة المتاحة
        formats = info.get('formats', [])
        qualities = []
        seen = set()

        # فيديو بجودات مختلفة
        for f in formats:
            height = f.get('height')
            vcodec = f.get('vcodec', 'none')
            acodec = f.get('acodec', 'none')
            fmt_id = f.get('format_id')

            if height and vcodec != 'none' and height not in seen:
                if height >= 1080:
                    label = 'Full HD 1080p'
                elif height >= 720:
                    label = 'HD 720p'
                elif height >= 480:
                    label = '480p'
                elif height >= 360:
                    label = '360p'
                else:
                    continue
                seen.add(height)
                qualities.append({
                    'format_id': fmt_id,
                    'label': label,
                    'height': height,
                    'type': 'video'
                })

        # MP3 صوت فقط
        qualities.append({
            'format_id': 'bestaudio/best',
            'label': '🎵 MP3 صوت فقط',
            'height': 0,
            'type': 'audio'
        })

        # ترتيب من الأعلى للأدنى
        qualities.sort(key=lambda x: x['height'], reverse=True)

        return jsonify({
            'title': title,
            'thumbnail': thumbnail,
            'duration': duration,
            'uploader': uploader,
            'platform': platform,
            'qualities': qualities,
            'original_url': url
        })

    except yt_dlp.utils.DownloadError as e:
        msg = str(e)
        if 'Private' in msg or 'private' in msg:
            return jsonify({'error': 'الفيديو خاص أو محمي.'}), 403
        if 'not available' in msg:
            return jsonify({'error': 'الفيديو غير متاح في منطقتك.'}), 403
        return jsonify({'error': f'تعذّر قراءة الفيديو: {msg[:120]}'}), 500
    except Exception as e:
        return jsonify({'error': f'خطأ غير متوقع: {str(e)[:120]}'}), 500


# ─── تحميل الفيديو (بث مباشر) ───
@app.route('/api/download', methods=['GET'])
def download_video():
    url      = request.args.get('url', '').strip()
    fmt_type = request.args.get('type', 'video')   # video | audio
    fmt_id   = request.args.get('format_id', 'best')

    if not url:
        return jsonify({'error': 'الرابط مفقود'}), 400

    if fmt_type == 'audio':
        format_str = 'bestaudio/best'
        postprocessors = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
        ext = 'mp3'
    else:
        # دمج أفضل فيديو مع أفضل صوت بالجودة المطلوبة
        format_str = f'{fmt_id}+bestaudio/best[height<={fmt_id}]/best'
        postprocessors = []
        ext = 'mp4'

    filename = f'videojet_download.{ext}'

    def generate():
        import tempfile, os
        with tempfile.TemporaryDirectory() as tmpdir:
            out_tmpl = os.path.join(tmpdir, f'out.%(ext)s')
            ydl_opts = {
                'format': format_str,
                'outtmpl': out_tmpl,
                'quiet': True,
                'no_warnings': True,
                'postprocessors': postprocessors,
                'merge_output_format': 'mp4' if fmt_type == 'video' else None,
            }
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                # إيجاد الملف الناتج
                files = os.listdir(tmpdir)
                if not files:
                    yield b''
                    return
                out_file = os.path.join(tmpdir, files[0])

                with open(out_file, 'rb') as f:
                    while True:
                        chunk = f.read(1024 * 256)  # 256KB chunks
                        if not chunk:
                            break
                        yield chunk
            except Exception as e:
                yield f'ERROR: {e}'.encode()

    mime = 'audio/mpeg' if fmt_type == 'audio' else 'video/mp4'
    headers = {
        'Content-Disposition': f'attachment; filename="{filename}"',
        'Content-Type': mime,
    }
    return Response(generate(), headers=headers, direct_passthrough=True)


if __name__ == '__main__':
    print("=" * 50)
    print("  🚀 VideoJet يعمل على: http://localhost:5000")
    print("=" * 50)
    app.run(debug=False, host='0.0.0.0', port=5000)
