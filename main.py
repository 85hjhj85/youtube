import streamlit as st
from googleapiclient.discovery import build
import pandas as pd
from datetime import datetime
import requests
import re

# --- 페이지 설정 ---
st.set_page_config(page_title="유튜브 데이터 마스터", page_icon="📺", layout="wide")

# --- 스타일링 ---
st.markdown("""
    <style>
    .main { background-color: #f9f9f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

# --- 유틸리티 함수 ---
def get_video_id(url):
    """유튜브 URL에서 Video ID 추출"""
    regex = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(regex, url)
    return match.group(1) if match else None

def get_video_details(youtube, video_id):
    """API를 호출하여 영상 정보 가져오기"""
    request = youtube.videos().list(
        part="snippet,statistics",
        id=video_id
    )
    response = request.execute()
    return response['items'][0] if response['items'] else None

# --- 사이드바: API 설정 ---
with st.sidebar:
    st.title("🔑 API 설정")
    api_key = st.text_input("YouTube API Key를 입력하세요", type="password")
    st.info("Google Cloud Console에서 발급받은 API Key가 필요합니다.")

# --- 메인 화면 ---
st.title("📺 YouTube 영상 분석 & 요약")
video_url = st.text_input("분석할 유튜브 영상 주소를 입력하세요", placeholder="https://www.youtube.com/watch?v=...")

if video_url and api_key:
    try:
        video_id = get_video_id(video_url)
        if not video_id:
            st.error("올바른 유튜브 URL이 아닙니다.")
        else:
            # API 빌드
            youtube = build("youtube", "v3", developerKey=api_key)
            data = get_video_details(youtube, video_id)

            if data:
                snippet = data['snippet']
                stats = data['statistics']
                
                # 데이터 정리
                title = snippet['title']
                published_at = datetime.strptime(snippet['publishedAt'], "%Y-%m-%dT%H:%M:%SZ")
                view_count = int(stats.get('viewCount', 0))
                comment_count = int(stats.get('commentCount', 0))
                like_count = int(stats.get('likeCount', 0))
                thumbnail_url = snippet['thumbnails']['high']['url']

                st.subheader(f"🎥 {title}")
                st.write(f"**채널명:** {snippet['channelTitle']}")
                
                # --- 1. 통계 요약 (조회수, 댓글수 등) ---
                st.divider()
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("👁️ 총 조회수", f"{view_count:,}회")
                with col2:
                    st.metric("💬 댓글 수", f"{comment_count:,}개")
                with col3:
                    st.metric("👍 좋아요 수", f"{like_count:,}개")

                # --- 2. 영상 정보 및 날짜 ---
                st.info(f"📅 **영상 게시일:** {published_at.strftime('%Y년 %m월 %d일 %H:%M')}")

                # --- 3. 썸네일 섹션 ---
                st.divider()
                t_col1, t_col2 = st.columns([1, 1])
                
                with t_col1:
                    st.image(thumbnail_url, caption="영상 썸네일 (High Quality)")
                
                with t_col2:
                    st.write("### 🖼️ 썸네일 다운로드")
                    # 이미지 다운로드 로직
                    img_data = requests.get(thumbnail_url).content
                    st.download_button(
                        label="썸네일 이미지 저장하기",
                        data=img_data,
                        file_name=f"thumbnail_{video_id}.jpg",
                        mime="image/jpeg"
                    )
                    st.caption("위 버튼을 누르면 고화질 썸네일이 즉시 다운로드됩니다.")

            else:
                st.error("영상 정보를 불러올 수 없습니다. API Key나 영상 ID를 확인하세요.")

    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}")

elif not api_key:
    st.warning("왼쪽 사이드바에 API Key를 먼저 입력해 주세요.")
