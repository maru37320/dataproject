import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

# ── 페이지 설정 ──────────────────────────────────────────────
st.set_page_config(
    page_title="광복 전후 기온 변화 분석",
    page_icon="🌡️",
    layout="wide",
)

LIBERATION_YEAR = 1945
LIBERATION_DATE = "1945-08-15"

# ── CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem; font-weight: 800;
        text-align: center; padding: 1rem 0 0.3rem;
    }
    .sub-title {
        font-size: 1rem; color: #888; text-align: center; margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 12px; padding: 1.2rem 1rem;
        text-align: center; border: 1px solid #0f3460;
    }
    .metric-label { font-size: 0.85rem; color: #aaa; margin-bottom: 4px; }
    .metric-value { font-size: 1.8rem; font-weight: 700; }
    .metric-delta { font-size: 0.9rem; margin-top: 4px; }
    .era-badge {
        display: inline-block; padding: 3px 12px;
        border-radius: 20px; font-size: 0.8rem; font-weight: 600;
    }
    .before { background: #1a3a5c; color: #5bc0de; }
    .after  { background: #3a1a1a; color: #e88; }
</style>
""", unsafe_allow_html=True)

# ── 데이터 로드 ──────────────────────────────────────────────
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["날짜"] = pd.to_datetime(df["날짜"].str.strip())
    df["연도"] = df["날짜"].dt.year
    df["월"] = df["날짜"].dt.month
    df["월명"] = df["날짜"].dt.strftime("%b")
    df["시대"] = df["연도"].apply(
        lambda y: f"광복 전 ({y})" if y < LIBERATION_YEAR
        else ("광복년 (1945)" if y == LIBERATION_YEAR else f"광복 후 ({y})")
    )
    df["시대_구분"] = df["연도"].apply(
        lambda y: "광복 전" if y < LIBERATION_YEAR else "광복 후"
    )
    return df

# 사이드바에서 파일 경로 입력 또는 기본값 사용
with st.sidebar:
    st.markdown("## ⚙️ 설정")
    uploaded = st.file_uploader("CSV 파일 업로드", type="csv")
    default_path = "ta_20260601093156.csv"

if uploaded:
    df = load_data(uploaded)
else:
    try:
        df = load_data(default_path)
    except FileNotFoundError:
        st.error("CSV 파일을 찾을 수 없습니다. 사이드바에서 파일을 업로드해 주세요.")
        st.stop()

# 광복년(1945) 제외 여부 옵션
with st.sidebar:
    exclude_1945 = st.checkbox("광복년(1945) 제외", value=True,
                               help="1945년은 일부 기간만 데이터가 있어 비교에서 제외하면 더 정확합니다.")
    
    st.markdown("---")
    st.markdown("### 📅 분석 기간 설정")
    year_min = int(df["연도"].min())
    year_max = int(df["연도"].max())

    before_range = st.slider(
        "광복 전 기간",
        min_value=year_min, max_value=LIBERATION_YEAR - 1,
        value=(year_min, LIBERATION_YEAR - 1),
    )
    after_range = st.slider(
        "광복 후 기간",
        min_value=LIBERATION_YEAR + 1, max_value=year_max,
        value=(LIBERATION_YEAR + 1, year_max),
    )

    st.markdown("---")
    st.markdown("### 🌡️ 기온 항목 선택")
    temp_col = st.radio(
        "분석 기온",
        options=["평균기온(℃)", "최저기온(℃)", "최고기온(℃)"],
        index=0,
    )

# ── 데이터 필터링 ────────────────────────────────────────────
before_df = df[
    (df["연도"] >= before_range[0]) & (df["연도"] <= before_range[1])
].copy()
after_df = df[
    (df["연도"] >= after_range[0]) & (df["연도"] <= after_range[1])
].copy()
combined = pd.concat([before_df, after_df])

# ── 제목 ─────────────────────────────────────────────────────
st.markdown('<div class="main-title">🇰🇷 대한민국 광복 전후 기온 변화 분석</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="sub-title">서울 관측소 (지점 108) · {year_min}년 ~ {year_max}년 · 광복일: 1945년 8월 15일</div>',
    unsafe_allow_html=True,
)

# ── 핵심 지표 카드 ──────────────────────────────────────────
st.markdown("---")
mu_before = before_df[temp_col].mean()
mu_after  = after_df[temp_col].mean()
delta     = mu_after - mu_before
delta_str = f"{'▲' if delta > 0 else '▼'} {abs(delta):.2f}℃"
delta_color = "#e88" if delta > 0 else "#5bc0de"

c1, c2, c3, c4 = st.columns(4)
cards = [
    ("광복 전 연평균", f"{mu_before:.2f}℃", f"{before_range[0]}~{before_range[1]}년", "#5bc0de"),
    ("광복 후 연평균", f"{mu_after:.2f}℃",  f"{after_range[0]}~{after_range[1]}년",  "#e88"),
    ("기온 변화",     delta_str,            "광복 후 − 광복 전",                     delta_color),
    ("분석 데이터",   f"{len(combined):,}일", f"결측 제외",                           "#aaa"),
]
for col, (label, val, sub, color) in zip([c1, c2, c3, c4], cards):
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="color:{color}">{val}</div>
        <div class="metric-delta" style="color:#888">{sub}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── 탭 구성 ──────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 연도별 추이", "📅 월별 비교", "📊 분포 비교", "🗓️ 10년 단위 분석"]
)

# ── TAB 1: 연도별 추이 ───────────────────────────────────────
with tab1:
    yearly = (
        df[df["연도"].between(before_range[0], after_range[1])]
        .groupby("연도")[temp_col]
        .mean()
        .reset_index()
    )
    # 5년 이동평균
    yearly["이동평균"] = yearly[temp_col].rolling(window=5, center=True).mean()

    fig = go.Figure()
    # 광복 전/후 배경
    fig.add_vrect(x0=before_range[0], x1=LIBERATION_YEAR,
                  fillcolor="rgba(91,192,222,0.06)", line_width=0,
                  annotation_text="광복 전", annotation_position="top left",
                  annotation_font_color="#5bc0de")
    fig.add_vrect(x0=LIBERATION_YEAR, x1=after_range[1],
                  fillcolor="rgba(238,136,136,0.06)", line_width=0,
                  annotation_text="광복 후", annotation_position="top right",
                  annotation_font_color="#e88")
    # 광복선
    fig.add_vline(x=LIBERATION_YEAR, line_dash="dash", line_color="#ffd700",
                  line_width=2, annotation_text="광복 (1945)", annotation_font_color="#ffd700")

    fig.add_trace(go.Scatter(
        x=yearly["연도"], y=yearly[temp_col],
        mode="lines", name="연평균 기온",
        line=dict(color="rgba(150,150,180,0.5)", width=1),
        hovertemplate="%{x}년: %{y:.2f}℃<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=yearly["연도"], y=yearly["이동평균"],
        mode="lines", name="5년 이동평균",
        line=dict(color="#ffa552", width=2.5),
        hovertemplate="%{x}년 (이동평균): %{y:.2f}℃<extra></extra>",
    ))

    fig.update_layout(
        title=f"연도별 {temp_col} 추이",
        xaxis_title="연도", yaxis_title=temp_col,
        hovermode="x unified", height=430,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        margin=dict(t=60),
    )
    st.plotly_chart(fig, use_container_width=True)

    # 추세선(선형 회귀) 요약
    from numpy.polynomial import polynomial as P
    if len(yearly.dropna()) > 5:
        coef_b = np.polyfit(before_df.groupby("연도")[temp_col].mean().index,
                            before_df.groupby("연도")[temp_col].mean().values, 1)
        coef_a = np.polyfit(after_df.groupby("연도")[temp_col].mean().index,
                            after_df.groupby("연도")[temp_col].mean().values, 1)
        col1, col2 = st.columns(2)
        col1.info(f"📉 **광복 전 추세**: 10년당 **{coef_b[0]*10:+.3f}℃** 변화")
        col2.info(f"📈 **광복 후 추세**: 10년당 **{coef_a[0]*10:+.3f}℃** 변화")

# ── TAB 2: 월별 비교 ─────────────────────────────────────────
with tab2:
    monthly_before = before_df.groupby("월")[temp_col].mean().reset_index()
    monthly_after  = after_df.groupby("월")[temp_col].mean().reset_index()
    month_labels = ["1월","2월","3월","4월","5월","6월","7월","8월","9월","10월","11월","12월"]

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=monthly_before["월"], y=monthly_before[temp_col],
        mode="lines+markers", name=f"광복 전 ({before_range[0]}~{before_range[1]})",
        line=dict(color="#5bc0de", width=2.5),
        marker=dict(size=7),
        hovertemplate="월: %{x}<br>기온: %{y:.2f}℃<extra>광복 전</extra>",
    ))
    fig2.add_trace(go.Scatter(
        x=monthly_after["월"], y=monthly_after[temp_col],
        mode="lines+markers", name=f"광복 후 ({after_range[0]}~{after_range[1]})",
        line=dict(color="#e88", width=2.5),
        marker=dict(size=7),
        hovertemplate="월: %{x}<br>기온: %{y:.2f}℃<extra>광복 후</extra>",
    ))
    # 차이 채우기
    fig2.add_trace(go.Scatter(
        x=pd.concat([monthly_before["월"], monthly_before["월"][::-1]]),
        y=pd.concat([monthly_after[temp_col], monthly_before[temp_col][::-1]]),
        fill="toself", fillcolor="rgba(255,165,82,0.15)",
        line=dict(color="rgba(255,0,0,0)"),
        showlegend=True, name="차이 영역",
        hoverinfo="skip",
    ))

    fig2.update_layout(
        title=f"월별 {temp_col} 비교",
        xaxis=dict(tickmode="array", tickvals=list(range(1,13)), ticktext=month_labels),
        yaxis_title=temp_col, height=420,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig2, use_container_width=True)

    # 월별 차이 테이블
    diff_df = monthly_before.copy().rename(columns={temp_col: "광복 전"})
    diff_df["광복 후"] = monthly_after[temp_col].values
    diff_df["차이(후−전)"] = diff_df["광복 후"] - diff_df["광복 전"]
    diff_df["월"] = month_labels
    diff_df = diff_df.set_index("월")
    diff_df = diff_df.round(2)

    def color_diff(val):
        color = "#c0392b" if val > 0 else "#2980b9"
        return f"color: {color}; font-weight: bold"

    styled = diff_df.style.applymap(color_diff, subset=["차이(후−전)"])
    st.dataframe(styled, use_container_width=True)

# ── TAB 3: 분포 비교 ─────────────────────────────────────────
with tab3:
    fig3 = make_subplots(rows=1, cols=2,
                         subplot_titles=("히스토그램 비교", "박스플롯 비교"))
    # 히스토그램
    fig3.add_trace(go.Histogram(
        x=before_df[temp_col].dropna(), name="광복 전",
        marker_color="#5bc0de", opacity=0.65, nbinsx=60,
        hovertemplate="기온: %{x}℃<br>빈도: %{y}<extra>광복 전</extra>",
    ), row=1, col=1)
    fig3.add_trace(go.Histogram(
        x=after_df[temp_col].dropna(), name="광복 후",
        marker_color="#e88", opacity=0.65, nbinsx=60,
        hovertemplate="기온: %{x}℃<br>빈도: %{y}<extra>광복 후</extra>",
    ), row=1, col=1)
    # 박스플롯
    fig3.add_trace(go.Box(
        y=before_df[temp_col].dropna(), name="광복 전",
        marker_color="#5bc0de", boxmean="sd",
        hovertemplate="기온: %{y:.2f}℃<extra>광복 전</extra>",
    ), row=1, col=2)
    fig3.add_trace(go.Box(
        y=after_df[temp_col].dropna(), name="광복 후",
        marker_color="#e88", boxmean="sd",
        hovertemplate="기온: %{y:.2f}℃<extra>광복 후</extra>",
    ), row=1, col=2)

    fig3.update_layout(
        height=440, barmode="overlay",
        legend=dict(orientation="h", yanchor="bottom", y=1.05),
    )
    st.plotly_chart(fig3, use_container_width=True)

    # 통계 요약
    col1, col2 = st.columns(2)
    stats_before = before_df[temp_col].describe()
    stats_after  = after_df[temp_col].describe()
    col1.markdown("#### 📘 광복 전 통계")
    col1.dataframe(stats_before.rename("값").to_frame().round(2))
    col2.markdown("#### 📕 광복 후 통계")
    col2.dataframe(stats_after.rename("값").to_frame().round(2))

# ── TAB 4: 10년 단위 분석 ────────────────────────────────────
with tab4:
    df_decade = df[
        (df["연도"].between(before_range[0], after_range[1])) &
        (~df["연도"].eq(LIBERATION_YEAR) if exclude_1945 else pd.Series(True, index=df.index))
    ].copy()
    df_decade["10년대"] = (df_decade["연도"] // 10 * 10).astype(str) + "s"
    dec_monthly = (
        df_decade.groupby(["10년대", "월"])[temp_col].mean().reset_index()
    )

    decades = sorted(df_decade["10년대"].unique())
    color_scale = px.colors.sample_colorscale("RdBu_r", [i/(len(decades)-1) for i in range(len(decades))])

    fig4 = go.Figure()
    for decade, color in zip(decades, color_scale):
        sub = dec_monthly[dec_monthly["10년대"] == decade]
        is_after = int(decade[:4]) >= LIBERATION_YEAR
        fig4.add_trace(go.Scatter(
            x=sub["월"], y=sub[temp_col],
            mode="lines+markers", name=decade,
            line=dict(color=color, width=2, dash="dash" if not is_after else "solid"),
            marker=dict(size=5),
            hovertemplate=f"[{decade}] 월: %{{x}}<br>기온: %{{y:.2f}}℃<extra></extra>",
        ))

    fig4.update_layout(
        title=f"10년 단위 월별 {temp_col} 변화",
        xaxis=dict(tickmode="array", tickvals=list(range(1,13)),
                   ticktext=["1월","2월","3월","4월","5월","6월","7월","8월","9월","10월","11월","12월"]),
        yaxis_title=temp_col, height=460,
        hovermode="x unified",
        legend=dict(orientation="v", x=1.01),
    )
    st.plotly_chart(fig4, use_container_width=True)

    # 10년 단위 연평균 막대 차트
    dec_annual = df_decade.groupby("10년대")[temp_col].mean().reset_index()
    dec_annual["색"] = dec_annual["10년대"].apply(
        lambda d: "#e88" if int(d[:4]) >= LIBERATION_YEAR else "#5bc0de"
    )
    fig5 = go.Figure(go.Bar(
        x=dec_annual["10년대"], y=dec_annual[temp_col],
        marker_color=dec_annual["색"],
        text=dec_annual[temp_col].round(2),
        textposition="outside",
        hovertemplate="%{x}: %{y:.2f}℃<extra></extra>",
    ))
    fig5.add_vline(x=4.5, line_dash="dash", line_color="#ffd700",
                   annotation_text="광복 (1945)", annotation_font_color="#ffd700")
    fig5.update_layout(
        title=f"10년 단위 {temp_col} 평균",
        yaxis_title=temp_col, height=380,
        margin=dict(t=50),
    )
    st.plotly_chart(fig5, use_container_width=True)

# ── 푸터 ─────────────────────────────────────────────────────
st.markdown("---")
st.caption("데이터 출처: 기상청 기상자료개방포털 | 서울 관측소(지점 108) | 1907년 이후 일 기온 기록")
