import pandas as pd
import plotly.express as px
import streamlit as st

DATA_URL = "https://raw.githubusercontent.com/greatsong/modudata/main/data/kobis_daily.csv"

st.set_page_config(page_title="영화 데이터 그래프 도감 1 - 시간", layout="wide")
st.title("영화 데이터 그래프 도감 1 - 시간")


@st.cache_data
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)

    # 날짜(YYYYMMDD)를 진짜 datetime 날짜로 변환
    df["날짜"] = pd.to_datetime(df["날짜"].astype(str), format="%Y%m%d")

    # 숫자형 열 정리 (콤마가 포함된 문자열 대비)
    numeric_cols = ["순위", "일관객", "누적관객", "스크린수", "상영횟수"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", "", regex=False),
                errors="coerce",
            )

    df["영화명"] = df["영화명"].astype(str).str.strip()
    return df.sort_values(["날짜", "순위"]).reset_index(drop=True)


df = load_data(DATA_URL)

st.divider()

# =====================================================================
# 그래프 1: 영화별 날짜에 따른 일관객 추이
# =====================================================================
st.header("1. 영화별 날짜에 따른 일관객 추이")

movie_list = sorted(df["영화명"].dropna().unique().tolist())
selected_movie = st.selectbox("영화를 선택하세요", options=movie_list)

movie_df = (
    df[df["영화명"] == selected_movie]
    .sort_values("날짜")
    .reset_index(drop=True)
)

fig_1 = px.line(
    movie_df,
    x="날짜",
    y="일관객",
    markers=True,
    title=f"[{selected_movie}] 일별 관객수 변화",
    labels={"날짜": "날짜", "일관객": "일관객 (명)"},
)
fig_1.update_traces(
    hovertemplate="<b>날짜</b>: %{x|%Y-%m-%d}<br><b>일관객</b>: %{y:,}명<extra></extra>"
)
fig_1.update_layout(xaxis_tickformat="%Y-%m-%d", hovermode="x unified")

st.plotly_chart(fig_1, use_container_width=True)

# 이 그래프로 알 수 있는 것 (직접 작성할 자리)
st.markdown("**이 그래프로 알 수 있는 것**")
insight_1 = ""  # 여기에 한 문장을 직접 적어 넣으세요.
if insight_1:
    st.write(insight_1)
else:
    st.caption("여기에 이 그래프로 알 수 있는 한 문장을 작성하세요.")

st.divider()

# =====================================================================
# 그래프 2: 기간 내 일관객 합계 TOP 5 영화의 날짜별 일관객 비교
# =====================================================================
st.header("2. 기간 내 일관객 합계 TOP 5 영화의 날짜별 일관객 비교")

# 일관객 합계가 가장 큰 5편 추출 (동명 영화/재개봉 합산 방지를 위해 영화코드·영화명 기준 집계)
top5_movies = (
    df.groupby(["영화코드", "영화명"], as_index=False)["일관객"]
    .sum()
    .sort_values("일관객", ascending=False)
    .head(5)
)
top5_codes = top5_movies["영화코드"].tolist()
top5_order = top5_movies["영화명"].tolist()

top5_df = (
    df[df["영화코드"].isin(top5_codes)]
    .sort_values("날짜")
    .reset_index(drop=True)
)

fig_2 = px.line(
    top5_df,
    x="날짜",
    y="일관객",
    color="영화명",
    markers=True,
    category_orders={"영화명": top5_order},
    title="일관객 합계 TOP 5 영화 일별 관객수 추이 (범례 클릭으로 표시 전환)",
    labels={"날짜": "날짜", "일관객": "일관객 (명)", "영화명": "영화명"},
)
fig_2.update_traces(
    hovertemplate="<b>%{fullData.name}</b><br>날짜: %{x|%Y-%m-%d}<br>일관객: %{y:,}명<extra></extra>"
)
fig_2.update_layout(
    xaxis_tickformat="%Y-%m-%d",
    legend=dict(
        title_text="영화명 (클릭하여 켜기/끄기)",
        itemclick="toggle",
        itemdoubleclick="toggleothers",
    ),
)

st.plotly_chart(fig_2, use_container_width=True)

# 이 그래프로 알 수 있는 것 (직접 작성할 자리)
st.markdown("**이 그래프로 알 수 있는 것**")
insight_2 = ""  # 여기에 한 문장을 직접 적어 넣으세요.
if insight_2:
    st.write(insight_2)
else:
    st.caption("여기에 이 그래프로 알 수 있는 한 문장을 작성하세요.")

st.divider()

# =====================================================================
# 그래프 3: 날짜별 10위권 일관객 합계 영역 그래프 (상위 3일 표시)
# =====================================================================
st.header("3. 날짜별 10위권 일관객 합계 추이")

daily_top10_df = (
    df[df["순위"] <= 10]
    .groupby("날짜", as_index=False)["일관객"]
    .sum()
    .rename(columns={"일관객": "일관객_합계"})
    .sort_values("날짜")
    .reset_index(drop=True)
)

top3_days = daily_top10_df.sort_values("일관객_합계", ascending=False).head(3)

fig_3 = px.area(
    daily_top10_df,
    x="날짜",
    y="일관객_합계",
    title="날짜별 박스오피스 10위권 일관객 합계 (최고치 상위 3일 표시)",
    labels={"날짜": "날짜", "일관객_합계": "10위권 일관객 합계 (명)"},
)
fig_3.update_traces(
    hovertemplate="<b>날짜</b>: %{x|%Y-%m-%d}<br><b>10위권 합계</b>: %{y:,}명<extra></extra>"
)

# 합계가 가장 컸던 날 3일을 마커와 날짜 텍스트로 표시
fig_3.add_scatter(
    x=top3_days["날짜"],
    y=top3_days["일관객_합계"],
    mode="markers+text",
    name="관객 합계 TOP 3일",
    text=top3_days["날짜"].dt.strftime("%Y-%m-%d"),
    textposition="top center",
    marker=dict(size=10, color="crimson", symbol="circle"),
    textfont=dict(size=12, color="crimson"),
    hovertemplate="<b>TOP 3일</b>: %{x|%Y-%m-%d}<br><b>합계</b>: %{y:,}명<extra></extra>",
)

fig_3.update_layout(
    xaxis_tickformat="%Y-%m-%d",
    hovermode="x unified",
)

st.plotly_chart(fig_3, use_container_width=True)

# 이 그래프로 알 수 있는 것 (직접 작성할 자리)
st.markdown("**이 그래프로 알 수 있는 것**")
insight_3 = ""  # 여기에 한 문장을 직접 적어 넣으세요.
if insight_3:
    st.write(insight_3)
else:
    st.caption("여기에 이 그래프로 알 수 있는 한 문장을 작성하세요.")

st.divider()

# =====================================================================
# 그래프 4: 기간 내 일관객 합계 TOP 10 가로 막대그래프
# =====================================================================
st.header("4. 기간 내 일관객 합계 TOP 10 영화")

# 영화별 일관객 합계 및 10위권 진입 일수 계산
movie_summary = (
    df[df["순위"] <= 10]
    .groupby(["영화코드", "영화명"], as_index=False)
    .agg(
        일관객_합계=("일관객", "sum"),
        십위권_일수=("날짜", "nunique"),
    )
    .sort_values("일관객_합계", ascending=False)
    .head(10)
)

fig_4 = px.bar(
    movie_summary,
    x="일관객_합계",
    y="영화명",
    orientation="h",
    custom_data=["십위권_일수"],
    title="기간 내 일관객 합계 TOP 10 영화",
    labels={"일관객_합계": "기간 내 일관객 합계 (명)", "영화명": "영화명"},
)
fig_4.update_traces(
    hovertemplate=(
        "<b>%{y}</b><br>"
        "기간 내 일관객 합계: %{x:,}명<br>"
        "10위권 진입 일수: %{customdata[0]}일<extra></extra>"
    )
)
# 관객이 많은 영화가 맨 위에 오도록 Y축 역순 정렬
fig_4.update_layout(yaxis={"categoryorder": "total ascending"})

st.plotly_chart(fig_4, use_container_width=True)

# 이 그래프로 알 수 있는 것 (직접 작성할 자리)
st.markdown("**이 그래프로 알 수 있는 것**")
insight_4 = ""  # 여기에 한 문장을 직접 적어 넣으세요.
if insight_4:
    st.write(insight_4)
else:
    st.caption("여기에 이 그래프로 알 수 있는 한 문장을 작성하세요.")

st.divider()

# =====================================================================
# 그래프 5: 월 × 요일별 일관객 합계 히트맵
# =====================================================================
st.header("5. 월 × 요일별 일관객 합계 히트맵")

weekday_order = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]
weekday_map = dict(enumerate(weekday_order))

heatmap_df = df.copy()
heatmap_df["월"] = heatmap_df["날짜"].dt.month
heatmap_df["요일"] = heatmap_df["날짜"].dt.weekday.map(weekday_map)

months_present = sorted(heatmap_df["월"].dropna().unique().tolist())
month_labels = [f"{m}월" for m in months_present]

pivot_audience = (
    heatmap_df.groupby(["요일", "월"], as_index=False)["일관객"]
    .sum()
    .pivot(index="요일", columns="월", values="일관객")
    .reindex(index=weekday_order, columns=months_present, fill_value=0)
)

# X축을 '1월', '2월' 형태로 표시
pivot_audience.columns = month_labels

fig_5 = px.imshow(
    pivot_audience,
    x=month_labels,
    y=weekday_order,
    color_continuous_scale="Blues",
    aspect="auto",
    title="월 × 요일별 일관객 합계 히트맵 (진할수록 관객 많음)",
    labels={"x": "월", "y": "요일", "color": "일관객 합계 (명)"},
)
fig_5.update_traces(
    hovertemplate=(
        "<b>%{y} · %{x}</b><br>"
        "일관객 합계: %{z:,}명<extra></extra>"
    )
)

st.plotly_chart(fig_5, use_container_width=True)

# 이 그래프로 알 수 있는 것 (직접 작성할 자리)
st.markdown("**이 그래프로 알 수 있는 것**")
insight_5 = ""  # 여기에 한 문장을 직접 적어 넣으세요.
if insight_5:
    st.write(insight_5)
else:
    st.caption("여기에 이 그래프로 알 수 있는 한 문장을 작성하세요.")

st.divider()

# =====================================================================
# 그래프 6: (추가 예정 구역)
# =====================================================================
# st.header("6. 추가할 그래프 제목")
# ...
# st.markdown("**이 그래프로 알 수 있는 것**")
# insight_6 = ""
# ...
# st.divider()
