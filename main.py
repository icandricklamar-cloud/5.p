import streamlit as st
import pandas as pd
import plotly.express as px

# 페이지 기본 설정
st.set_page_config(
    page_title="영화 데이터 그래프 도감 1 - 시간",
    page_icon="🎬",
    layout="wide"
)

# 데이터 로드 함수 (캐싱 적용)
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/greatsong/modudata/main/data/kobis_daily.csv"
    df = pd.read_csv(url)
    
    # '날짜' 열을 문자열로 변환 후 datetime 객체로 변환 (YYYYMMDD 형식)
    df['날짜'] = pd.to_datetime(df['날짜'].astype(str), format='%Y%m%d')
    
    return df

# 앱 타이틀 및 설명
st.title("🎬 영화 데이터 그래프 도감 1 - 시간")
st.markdown("KOBIS 일별 박스오피스 데이터를 바탕으로 시간의 흐름에 따른 다양한 영화 지표 변화를 탐색합니다.")
st.markdown("---")

# 데이터 불러오기
try:
    df = load_data()
except Exception as e:
    st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")
    st.stop()

# ==============================================================================
# 섹션 1: 특정 영화의 날짜별 일관객 변화
# ==============================================================================
st.header("1. 영화별 일관객수 추이")

# 영화 목록 추출 (가나다 순)
movie_list = sorted(df['영화명'].unique())

# 영화 선택 드롭다운
selected_movie = st.selectbox(
    "조회할 영화를 선택하세요:",
    options=movie_list,
    index=0 if movie_list else None
)

if selected_movie:
    # 선택된 영화의 데이터 필터링 및 날짜순 정렬
    movie_df = df[df['영화명'] == selected_movie].sort_values('날짜')
    
    # Plotly 선 그래프 생성
    fig1 = px.line(
        movie_df,
        x='날짜',
        y='일관객',
        title=f"[{selected_movie}] 날짜별 일관객수 변화",
        labels={'날짜': '날짜', '일관객': '일일 관객 수(명)'},
        markers=True,
        hover_data={'날짜': '|%Y-%m-%d', '일관객': ':,d'}
    )
    
    # 그래프 레이아웃 커스텀
    fig1.update_traces(
        line_color='#E50914',
        hovertemplate="<b>날짜:</b> %{x|%Y-%m-%d}<br><b>관객수:</b> %{y:,}명<extra></extra>"
    )
    fig1.update_layout(
        xaxis_title="날짜",
        yaxis_title="일관객 수 (명)",
        hovermode="x unified",
        template="plotly_white"
    )
    
    # Plotly 차트 출력
    st.plotly_chart(fig1, use_container_width=True)

# 인사이트 기재란
st.info("💡 **이 그래프로 알 수 있는 것:** [여기에 직접 분석 내용을 작성하세요]")

st.markdown("---")

# ==============================================================================
# 섹션 2: 기간 내 누적 일관객 TOP 5 영화의 날짜별 일관객 비교
# ==============================================================================
st.header("2. 기간 내 일관객 합계 TOP 5 영화 추이 비교")

# 일관객 합계가 가장 큰 상위 5개 영화 선정
top5_movies = (
    df.groupby('영화명')['일관객']
    .sum()
    .nlargest(5)
    .index
    .tolist()
)

# 상위 5개 영화 데이터 필터링 및 정렬
top5_df = df[df['영화명'].isin(top5_movies)].sort_values('날짜')

# Plotly 선 그래프 생성 (영화명별 색상 구분)
fig2 = px.line(
    top5_df,
    x='날짜',
    y='일관객',
    color='영화명',
    title="기간 내 일관객 합계 TOP 5 영화의 날짜별 일관객 수 변화",
    labels={'날짜': '날짜', '일관객': '일일 관객 수(명)', '영화명': '영화 제목'},
    markers=True
)

# 그래프 레이아웃 커스텀 (범례 클릭을 통한 토글 기능 지원)
fig2.update_traces(
    hovertemplate="<b>%{fullData.name}</b><br><b>날짜:</b> %{x|%Y-%m-%d}<br><b>관객수:</b> %{y:,}명<extra></extra>"
)
fig2.update_layout(
    xaxis_title="날짜",
    yaxis_title="일관객 수 (명)",
    hovermode="x unified",
    template="plotly_white",
    legend=dict(
        title="영화 제목 (클릭하여 켜기/끄기)",
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )
)

# Plotly 차트 출력
st.plotly_chart(fig2, use_container_width=True)

# 인사이트 기재란
st.info("💡 **이 그래프로 알 수 있는 것:** [여기에 직접 분석 내용을 작성하세요]")

st.markdown("---")

# ==============================================================================
# 섹션 3: (추가 예정 구역)
# ==============================================================================
# st.header("3. 추가 그래프 제목")
# # 향후 그래프 코드를 여기에 작성하세요.
# st.info("💡 **이 그래프로 알 수 있는 것:** [여기에 직접 분석 내용을 작성하세요]")
