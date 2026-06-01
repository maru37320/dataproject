# 🇰🇷 대한민국 광복 전후 기온 변화 분석

서울 관측소(지점 108)의 1907년~현재까지의 일별 기온 데이터를 바탕으로,  
**1945년 8월 15일 광복**을 기준으로 전후 기온 변화를 시각화하는 Streamlit 웹앱입니다.

## 📊 주요 기능

| 탭 | 내용 |
|---|---|
| 📈 연도별 추이 | 연평균 기온 + 5년 이동평균 + 광복 전후 선형 추세 비교 |
| 📅 월별 비교 | 월별 평균 기온 꺾은선 + 차이 영역 + 수치 테이블 |
| 📊 분포 비교 | 히스토그램 & 박스플롯 오버레이, 기술통계 |
| 🗓️ 10년 단위 | 10년대별 월별 추이 + 연평균 막대 차트 |

사이드바에서 **분석 기간**, **기온 항목(평균/최저/최고)**, **광복년(1945) 제외 여부**를 조절할 수 있습니다.

## 🚀 실행 방법

### 1. 저장소 클론

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### 2. 가상환경 생성 및 패키지 설치

```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 데이터 파일 준비

기상청 기상자료개방포털에서 서울 관측소(지점 108) 일 기온 CSV를 다운로드한 뒤,  
프로젝트 루트에 위치시키거나 앱 실행 후 사이드바에서 직접 업로드하세요.

> 📥 [기상자료개방포털](https://data.kma.go.kr) → 기후통계분석 → 기온 → 일별 자료

CSV 컬럼 형식:
```
날짜, 지점, 평균기온(℃), 최저기온(℃), 최고기온(℃)
```

### 4. 앱 실행

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 로 접속하세요.

## 📁 프로젝트 구조

```
.
├── app.py              # Streamlit 메인 앱
├── requirements.txt    # Python 의존성
├── .gitignore
└── README.md
```

## 🛠 기술 스택

- [Streamlit](https://streamlit.io/) — 웹앱 프레임워크
- [Pandas](https://pandas.pydata.org/) — 데이터 처리
- [Plotly](https://plotly.com/python/) — 인터랙티브 시각화
- [NumPy](https://numpy.org/) — 수치 연산

## 📄 데이터 출처

기상청 기상자료개방포털 · 서울 관측소(지점 108) · 1907년 이후 일 기온 관측 기록
