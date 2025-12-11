# PDF → JPG 변환 웹 애플리케이션

Flask 기반의 PDF 파일을 JPG 이미지로 변환하는 웹 애플리케이션입니다.

## 기능

- PDF 파일을 JPG 이미지로 변환
- DPI 설정 (72~600)
- JPG 품질 조절 (1~100)
- 특정 페이지만 선택하여 변환 가능
- 변환된 이미지를 ZIP 파일로 다운로드

## 설치 및 실행 방법

### 1. 저장소 클론

```bash
git clone https://github.com/jinkimh/pdf2jpg_app.git
cd pdf2jpg_app
```

### 2. 가상환경 생성 및 활성화 (권장)

```bash
# Python 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 애플리케이션 실행

```bash
python app.py
```

서버가 실행되면 다음 주소로 접속할 수 있습니다:
- 로컬: `http://localhost:8888`
- 외부 접속: `http://[서버IP]:8888`

### 5. 브라우저에서 접속

웹 브라우저를 열고 `http://localhost:8888`로 접속하여 PDF 변환 서비스를 사용할 수 있습니다.

## 사용 방법

1. 웹 브라우저에서 애플리케이션에 접속
2. PDF 파일 선택
3. 옵션 설정:
   - **DPI**: 이미지 해상도 (기본값: 200)
   - **JPG 품질**: 1~100 사이 값 (기본값: 90)
   - **페이지 선택**: 변환할 페이지 지정 (예: `1,2,5-8`). 비우면 전체 페이지 변환
4. "변환 시작" 버튼 클릭
5. 변환 완료 후 ZIP 파일이 자동으로 다운로드됩니다

## 프로젝트 구조

```
pdf2jpg_app/
├── app.py              # Flask 애플리케이션 메인 파일
├── pdf_core.py         # PDF 변환 로직 (현재 비어있음)
├── requirements.txt    # Python 패키지 의존성
├── static/
│   └── style.css       # 스타일시트
└── templates/
    └── index.html      # 메인 HTML 템플릿
```

## 주의사항

- 업로드 가능한 파일 최대 크기: 50MB
- 포트 8888이 이미 사용 중인 경우, `app.py`의 마지막 줄에서 포트 번호를 변경할 수 있습니다
- SECRET_KEY는 프로덕션 환경에서 반드시 변경해야 합니다

## 문제 해결

### 포트가 이미 사용 중인 경우

다른 포트를 사용하려면 `app.py`의 마지막 줄을 수정하세요:

```python
app.run(host="0.0.0.0", port=8889, debug=True)  # 포트 번호 변경
```

### 의존성 설치 오류

Python 버전이 3.7 이상인지 확인하세요:

```bash
python --version
```

## 라이선스

이 프로젝트는 개인 사용 목적으로 제작되었습니다.

