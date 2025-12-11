import os
import tempfile
import shutil

import fitz  # PyMuPDF
from flask import (
    Flask,
    request,
    send_file,
    render_template,
    after_this_request,
    flash,
    redirect,
    url_for,
)

app = Flask(__name__)

# flash 메시지용
app.config["SECRET_KEY"] = "change-this-secret-key"  # 적당히 바꿔 주세요.
# 업로드 파일 최대 크기 (예: 50MB)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


# ====== 기존 CLI 로직에서 가져온 함수들 ======
def parse_pages(pages_str: str | None, total_pages: int) -> list[int] | None:
    """
    '1,2,5-8' 같은 문자열을 0-기반 인덱스 리스트로 변환.
    입력은 1-기반 페이지 번호로 받습니다.
    """
    if not pages_str:
        return None
    pages: set[int] = set()
    for part in pages_str.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            start = int(a)
            end = int(b)
            if start > end:
                start, end = end, start
            for p in range(start, end + 1):
                if 1 <= p <= total_pages:
                    pages.add(p - 1)  # 0-기반으로
        else:
            p = int(part)
            if 1 <= p <= total_pages:
                pages.add(p - 1)
    return sorted(pages)


def pdf_to_jpg(pdf_path, out_dir="output_jpg", dpi=200, quality=90, pages=None):
    """
    pdf_path: 입력 PDF 경로
    out_dir : 출력 폴더
    dpi     : 해상도(크게 할수록 선명, 파일 커짐)
    quality : JPG 품질(1~100)
    pages   : 0-기반 인덱스 리스트(예: [0,1,2]) 또는 None(전체)
    """
    os.makedirs(out_dir, exist_ok=True)
    doc = fitz.open(pdf_path)

    # DPI → 확대배율 계산 (기본 72dpi 기준)
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)

    to_convert = pages if pages is not None else range(len(doc))
    saved_files = []

    for i in to_convert:
        page = doc[i]
        pix = page.get_pixmap(matrix=mat, alpha=False)  # alpha=False → JPG에 적합
        out_path = os.path.join(out_dir, f"page_{i+1:03d}.jpg")
        pix.save(out_path, jpg_quality=quality)
        saved_files.append(out_path)

    doc.close()
    return saved_files


# ====== 라우트 ======
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        # templates/index.html 렌더링
        return render_template("index.html")

    # POST: 업로드 및 변환 처리
    pdf_file = request.files.get("pdf_file")
    if not pdf_file or pdf_file.filename == "":
        flash("PDF 파일을 선택해 주세요.")
        return redirect(url_for("index"))

    # 확장자 간단 체크
    if not pdf_file.filename.lower().endswith(".pdf"):
        flash("PDF 파일만 업로드할 수 있습니다.")
        return redirect(url_for("index"))

    # 폼 값 처리 (DPI, 품질, 페이지)
    try:
        dpi = int(request.form.get("dpi") or 200)
    except ValueError:
        dpi = 200
    try:
        quality = int(request.form.get("quality") or 90)
    except ValueError:
        quality = 90

    # 범위 제한
    dpi = max(72, min(dpi, 600))
    quality = max(1, min(quality, 100))

    pages_str = request.form.get("pages") or None

    # 임시 디렉터리 생성
    tmpdir = tempfile.mkdtemp(prefix="pdf2jpg_")
    pdf_path = os.path.join(tmpdir, "input.pdf")
    pdf_file.save(pdf_path)

    # 요청 처리 후 임시 디렉터리 정리
    @after_this_request
    def cleanup(response, tmpdir=tmpdir):
        shutil.rmtree(tmpdir, ignore_errors=True)
        return response

    # 총 페이지 수 확인
    try:
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        doc.close()
    except Exception as e:
        flash(f"PDF를 여는 중 오류가 발생했습니다: {e}")
        return redirect(url_for("index"))

    # 페이지 문자열 파싱
    try:
        pages_idx = parse_pages(pages_str, total_pages) if pages_str else None
    except ValueError:
        flash("페이지 입력 형식이 잘못되었습니다. 예: 1,2,5-8")
        return redirect(url_for("index"))

    # JPG 출력 폴더
    img_dir = os.path.join(tmpdir, "jpg")

    try:
        pdf_to_jpg(
            pdf_path=pdf_path,
            out_dir=img_dir,
            dpi=dpi,
            quality=quality,
            pages=pages_idx,
        )
    except Exception as e:
        flash(f"변환 중 오류가 발생했습니다: {e}")
        return redirect(url_for("index"))

    # JPG 폴더를 ZIP으로 묶기
    zip_base = os.path.join(tmpdir, "pdf_pages")
    zip_path = shutil.make_archive(zip_base, "zip", img_dir)

    # ZIP 다운로드
    return send_file(
        zip_path,
        as_attachment=True,
        download_name="pdf_pages.zip",
        mimetype="application/zip",
    )

if __name__ == "__main__":
    # 117.16.152.123:8888 으로 접속 가능하게 외부에서 열기
    app.run(host="0.0.0.0", port=8888, debug=True)
