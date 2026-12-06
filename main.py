import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 0. 페이지 기본 설정 및 제목
# ==========================================
st.set_page_config(
    page_title="영화 데이터 그래프 도감 1 - 시간",
    layout="wide",
)

st.title("영화 데이터 그래프 도감 1 - 시간")
st.caption("일별 박스오피스 데이터를 바탕으로 시간 흐름에 따른 영화 흥행 변화를 살펴보는 도감입니다.")

DATA_URL = "https://raw.githubusercontent.com/greatsong/modudata/main/data/kobis_daily.csv"


# ==========================================
# 1. 데이터 로드 및 전처리
# ==========================================
def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """다양한 열 이름 표기를 표준 이름으로 맞춥니다."""
    col_map = {}
    for c in df.columns:
        key = str(c).strip().lower().replace(" ", "")
        if key in {"날짜", "date", "dt", "상영일"}:
            col_map[c] = "날짜"
        elif key in {"순위", "rank", "rnum"}:
            col_map[c] = "순위"
        elif key in {"영화코드", "moviecd", "코드"}:
            col_map[c] = "영화코드"
        elif key in {"영화명", "movienm", "제목", "영화제목"}:
            col_map[c] = "영화명"
        elif key in {"일관객", "일별관객", "일별관객수", "관객수", "audicnt"}:
            col_map[c] = "일관객"
        elif key in {"누적관객", "누적관객수", "audiacc"}:
            col_map[c] = "누적관객"
        elif key in {"스크린수", "screncnt"}:
            col_map[c] = "스크린수"
        elif key in {"상영횟수", "showcnt"}:
            col_map[c] = "상영횟수"
    return df.rename(columns=col_map)


@st.cache_data(show_spinner="데이터를 불러오는 중입니다...")
def load_data(url: str) -> pd.DataFrame:
    raw_df = pd.read_csv(url, dtype=str)
    df = normalize_columns(raw_df)

    # 날짜 열을 진짜 날짜(datetime64)로 변환 (예: 20250101 -> 2025-01-01)
    if "날짜" in df.columns:
        date_str = df["날짜"].astype(str).str.strip().str.replace("-", "", regex=False)
        df["날짜"] = pd.to_datetime(date_str, format="%Y%m%d", errors="coerce")
        df = df.dropna(subset=["날짜"])

    # 숫자형 열 변환
    numeric_cols = ["순위", "일관객", "누적관객", "스크린수", "상영횟수"]
    for col in numeric_cols:
        if col in df.columns:
            cleaned = (
                df[col]
                .astype(str)
                .str.replace(",", "", regex=False)
                .str.strip()
            )
            df[col] = pd.to_numeric(cleaned, errors="coerce")

    if "영화명" in df.columns:
        df["영화명"] = df["영화명"].astype(str).str.strip()

    if "날짜" in df.columns:
        df = df.sort_values("날짜").reset_index(drop=True)

    return df


try:
    df = load_data(DATA_URL)
except Exception as e:
    st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")
    st.stop()

if df.empty or "영화명" not in df.columns or "날짜" not in df.columns or "일관객" not in df.columns:
    st.error("필수 열(날짜, 영화명, 일관객)을 확인해 주세요.")
    st.stop()


# ==========================================
# 2. 구역 1: 영화별 날짜별 일관객 변화
# ==========================================
st.divider()
st.header("구역 1. 영화별 날짜별 일관객 변화")

movie_list = sorted(df["영화명"].dropna().unique().tolist())

if not movie_list:
    st.warning("선택할 수 있는 영화가 없습니다.")
else:
    selected_movie = st.selectbox(
        "영화를 선택하세요",
        options=movie_list,
        index=0,
        key="sec1_movie_select",
    )

    movie_df = (
        df[df["영화명"] == selected_movie]
        .sort_values("날짜")
        .copy()
    )

    # 같은 날짜에 중복 행이 있을 경우 일관객 합산
    daily_df = (
        movie_df.groupby("날짜", as_index=False)["일관객"]
        .sum()
        .sort_values("날짜")
    )
    daily_df["날짜_표시"] = daily_df["날짜"].dt.strftime("%Y-%m-%d")

    fig1 = px.line(
        daily_df,
        x="날짜",
        y="일관객",
        markers=True,
        title=f"[{selected_movie}] 날짜별 일관객 변화",
        labels={
            "날짜": "날짜",
            "일관객": "일관객 수(명)",
        },
        custom_data=["날짜_표시", "일관객"],
    )

    fig1.update_traces(
        hovertemplate="<b>날짜</b>: %{customdata[0]}<br><b>일관객</b>: %{customdata[1]:,}명<extra></extra>"
    )
    fig1.update_layout(
        xaxis_title="날짜",
        yaxis_title="일관객 수(명)",
        hovermode="closest",
    )

    st.plotly_chart(fig1, use_container_width=True)

    # 이 그래프로 알 수 있는 것 (작성란)
    insight_1 = ""  # 여기에 한 문장을 직접 작성하세요.
    st.markdown(f"**이 그래프로 알 수 있는 것:** {insight_1}")


# ==========================================
# 3. 구역 2: 일관객 합계 TOP 5 영화의 날짜별 일관객 비교
# ==========================================
st.divider()
st.header("구역 2. 일관객 합계 TOP 5 영화의 날짜별 일관객 비교")

# 전체 기간 동안 일관객 합계가 가장 큰 상위 5편 추출
top5_movies = (
    df.groupby("영화명", as_index=False)["일관객"]
    .sum()
    .sort_values("일관객", ascending=False)
    .head(5)["영화명"]
    .tolist()
)

top5_df = (
    df[df["영화명"].isin(top5_movies)]
    .groupby(["날짜", "영화명"], as_index=False)["일관객"]
    .sum()
    .sort_values(["영화명", "날짜"])
)
top5_df["날짜_표시"] = top5_df["날짜"].dt.strftime("%Y-%m-%d")

fig2 = px.line(
    top5_df,
    x="날짜",
    y="일관객",
    color="영화명",
    markers=True,
    category_orders={"영화명": top5_movies},
    title="기간 내 일관객 합계 TOP 5 영화의 날짜별 일관객 변화",
    labels={
        "날짜": "날짜",
        "일관객": "일관객 수(명)",
        "영화명": "영화명 (클릭하여 켜기/끄기)",
    },
    custom_data=["영화명", "날짜_표시", "일관객"],
)

fig2.update_traces(
    hovertemplate="<b>영화명</b>: %{customdata[0]}<br><b>날짜</b>: %{customdata[1]}<br><b>일관객</b>: %{customdata[2]:,}명<extra></extra>"
)
fig2.update_layout(
    xaxis_title="날짜",
    yaxis_title="일관객 수(명)",
    hovermode="closest",
    legend=dict(
        itemclick="toggle",        # 한 번 클릭: 해당 영화 켜기/끄기
        itemdoubleclick="toggleothers",  # 더블 클릭: 해당 영화만 남기고 나머지 끄기
    ),
)

st.plotly_chart(fig2, use_container_width=True)

# 이 그래프로 알 수 있는 것 (작성란)
insight_2 = ""  # 여기에 한 문장을 직접 작성하세요.
st.markdown(f"**이 그래프로 알 수 있는 것:** {insight_2}")


# ==========================================
# 4. 구역 3: (추가 예정 그래프 구역)
# ==========================================
# st.divider()
# st.header("구역 3. (새 그래프 제목)")
# insight_3 = ""  # 여기에 한 문장을 직접 작성하세요.
# st.markdown(f"**이 그래프로 알 수 있는 것:** {insight_3}")


# ==========================================
# 5. 구역 4: 일관객 합계 TOP 10 영화 가로 막대그래프
# ==========================================
st.divider()
st.header("구역 4. 일관객 합계 TOP 10 영화")

# 순위 열이 있으면 10위권(1~10위) 기준 일수를 집계하고, 없으면 전체 기록 날짜 수로 집계
if "순위" in df.columns:
    top10_days_df = df[df["순위"].between(1, 10, inclusive="both")]
else:
    top10_days_df = df

top10_days_map = (
    top10_days_df.groupby("영화명")["날짜"]
    .nunique()
    .to_dict()
)

top10_df = (
    df.groupby("영화명", as_index=False)["일관객"]
    .sum()
    .sort_values("일관객", ascending=False)
    .head(10)
    .copy()
)

top10_df["10위권_일수"] = top10_df["영화명"].map(top10_days_map).fillna(0).astype(int)

# 가로 막대그래프에서 관객이 많은 영화가 맨 위에 오도록 순서 지정
top10_order = top10_df["영화명"].tolist()

fig4 = px.bar(
    top10_df,
    x="일관객",
    y="영화명",
    orientation="h",
    title="기간 내 일관객 합계 TOP 10",
    labels={
        "일관객": "일관객 합계(명)",
        "영화명": "영화명",
    },
    custom_data=["영화명", "일관객", "10위권_일수"],
)

fig4.update_traces(
    hovertemplate=(
        "<b>영화명</b>: %{customdata[0]}<br>"
        "<b>일관객 합계</b>: %{customdata[1]:,}명<br>"
        "<b>10위권 진입 일수</b>: %{customdata[2]}일"
        "<extra></extra>"
    )
)
fig4.update_layout(
    xaxis_title="일관객 합계(명)",
    yaxis_title="영화명",
    yaxis=dict(
        categoryorder="array",
        categoryarray=top10_order[::-1],  # Plotly 가로축은 아래->위 순서이므로 역순으로 넣어 1위가 맨 위에 오게 함
    ),
)

st.plotly_chart(fig4, use_container_width=True)

# 이 그래프로 알 수 있는 것 (작성란)
insight_4 = ""  # 여기에 한 문장을 직접 작성하세요.
st.markdown(f"**이 그래프로 알 수 있는 것:** {insight_4}")


# ==========================================
# 6. 구역 5: 월 × 요일별 일관객 합계 히트맵
# ==========================================
st.divider()
st.header("구역 5. 월 × 요일별 일관객 합계 히트맵")

weekday_order = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]
weekday_kor_map = {
    0: "월요일",
    1: "화요일",
    2: "수요일",
    3: "목요일",
    4: "금요일",
    5: "토요일",
    6: "일요일",
}

heatmap_src = df.copy()
heatmap_src["월_숫자"] = heatmap_src["날짜"].dt.month
heatmap_src["월"] = heatmap_src["월_숫자"].astype(str) + "월"
heatmap_src["요일"] = heatmap_src["날짜"].dt.dayofweek.map(weekday_kor_map)

month_order = [
    f"{m}월"
    for m in sorted(heatmap_src["월_숫자"].dropna().unique().tolist())
]

grouped_mw = (
    heatmap_src.groupby(["월_숫자", "월", "요일"], as_index=False)["일관객"]
    .sum()
)

# 모든 월 × 요일 조합에 대해 빈 칸이 없도록 0으로 채운 행렬 구성
pivot_df = (
    grouped_mw.pivot(index="요일", columns="월", values="일관객")
    .reindex(index=weekday_order, columns=month_order)
    .fillna(0)
)

fig5 = px.imshow(
    pivot_df,
    x=pivot_df.columns,
    y=pivot_df.index,
    color_continuous_scale="Blues",
    aspect="auto",
    title="월 × 요일별 일관객 합계 히트맵",
    labels={
        "x": "월",
        "y": "요일",
        "color": "일관객 합계(명)",
    },
)

fig5.update_traces(
    hovertemplate=(
        "<b>월</b>: %{x}<br>"
        "<b>요일</b>: %{y}<br>"
        "<b>일관객 합계</b>: %{z:,.0f}명"
        "<extra></extra>"
    )
)
fig5.update_layout(
    xaxis_title="월",
    yaxis_title="요일",
)

st.plotly_chart(fig5, use_container_width=True)

# 이 그래프로 알 수 있는 것 (작성란)
insight_5 = ""  # 여기에 한 문장을 직접 작성하세요.
st.markdown(f"**이 그래프로 알 수 있는 것:** {insight_5}")
