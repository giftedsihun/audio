
import streamlit as st
from pydub import AudioSegment
import os
import tempfile

def get_audio_info(audio_file):
    """오디오 파일의 정보를 가져옵니다."""
    try:
        audio = AudioSegment.from_file(audio_file)
        duration = len(audio) / 1000  # 초 단위
        channels = audio.channels
        frame_rate = audio.frame_rate
        return {
            "duration": duration,
            "channels": channels,
            "frame_rate": frame_rate,
            "format": audio_file.name.split('.')[-1].upper()
        }
    except Exception as e:
        return None

def convert_audio(audio_file, target_format, quality=None):
    """오디오 파일을 변환합니다."""
    try:
        # 임시 파일로 저장
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{audio_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(audio_file.read())
            tmp_file_path = tmp_file.name
        
        # 오디오 로드
        audio = AudioSegment.from_file(tmp_file_path)
        
        # 출력 파일 경로
        output_path = f"output.{target_format}"
        
        # 품질 설정
        export_params = {"format": target_format}
        if target_format == "mp3" and quality:
            export_params["bitrate"] = quality
        elif target_format == "ogg" and quality:
            export_params["bitrate"] = quality
        
        # 변환 및 저장
        audio.export(output_path, **export_params)
        
        # 임시 파일 삭제
        os.unlink(tmp_file_path)
        
        return output_path
    except Exception as e:
        st.error(f"오디오 변환 중 오류 발생: {e}")
        return None

# 페이지 설정
st.set_page_config(
    page_title="음성 파일 변환기",
    page_icon="🎵",
    layout="wide"
)

# 제목과 설명
st.title("🎵 음성 파일 변환기")
st.markdown("---")
st.write("다양한 형식의 음성 파일을 원하는 형식으로 쉽게 변환하세요!")

# 사이드바에 지원 형식 정보
with st.sidebar:
    st.header("📋 지원 형식")
    st.write("**입력 형식:**")
    st.write("• MP3, WAV, OGG, FLAC, M4A")
    st.write("**출력 형식:**")
    st.write("• MP3, WAV, OGG, FLAC")
    
    st.markdown("---")
    st.write("**사용법:**")
    st.write("1. 음성 파일 업로드")
    st.write("2. 변환할 형식 선택")
    st.write("3. 품질 설정 (선택사항)")
    st.write("4. 변환 시작")

# 메인 컨텐츠
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📁 파일 업로드")
    uploaded_file = st.file_uploader(
        "음성 파일을 선택하세요",
        type=["mp3", "wav", "ogg", "flac", "m4a"],
        help="지원 형식: MP3, WAV, OGG, FLAC, M4A"
    )

with col2:
    if uploaded_file is not None:
        st.subheader("📊 파일 정보")
        audio_info = get_audio_info(uploaded_file)
        if audio_info:
            st.write(f"**형식:** {audio_info['format']}")
            st.write(f"**길이:** {audio_info['duration']:.2f}초")
            st.write(f"**채널:** {audio_info['channels']}")
            st.write(f"**샘플링 레이트:** {audio_info['frame_rate']} Hz")

if uploaded_file is not None:
    st.markdown("---")
    st.subheader("🎧 미리듣기")
    st.audio(uploaded_file)
    
    st.markdown("---")
    st.subheader("⚙️ 변환 설정")
    
    col1, col2 = st.columns(2)
    
    with col1:
        target_format = st.selectbox(
            "변환할 형식 선택",
            ("mp3", "wav", "ogg", "flac"),
            index=0,
            help="원하는 출력 형식을 선택하세요"
        )
    
    with col2:
        quality = None
        if target_format in ["mp3", "ogg"]:
            quality_options = {
                "높음 (320kbps)": "320k",
                "보통 (192kbps)": "192k",
                "낮음 (128kbps)": "128k"
            }
            quality_label = st.selectbox(
                "품질 선택",
                list(quality_options.keys()),
                index=1,
                help="압축 형식의 경우 품질을 선택할 수 있습니다"
            )
            quality = quality_options[quality_label]
    
    st.markdown("---")
    
    if st.button("🚀 변환 시작", type="primary", use_container_width=True):
        with st.spinner("변환 중... 잠시만 기다려주세요."):
            # 파일 포인터를 처음으로 되돌림
            uploaded_file.seek(0)
            output_file_path = convert_audio(uploaded_file, target_format, quality)
            
            if output_file_path:
                st.success("✅ 변환 완료!")
                
                # 변환된 파일 정보
                converted_audio = AudioSegment.from_file(output_file_path)
                st.write(f"**변환된 형식:** {target_format.upper()}")
                st.write(f"**파일 크기:** {os.path.getsize(output_file_path) / 1024 / 1024:.2f} MB")
                
                # 다운로드 버튼
                with open(output_file_path, "rb") as f:
                    st.download_button(
                        label="📥 변환된 파일 다운로드",
                        data=f.read(),
                        file_name=f"converted_audio.{target_format}",
                        mime=f"audio/{target_format}",
                        type="primary",
                        use_container_width=True
                    )
                
                # 변환된 파일 삭제
                os.remove(output_file_path)
            else:
                st.error("❌ 파일 변환에 실패했습니다.")

# 푸터
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "음성 파일 변환기 | 빠르고 간편한 오디오 형식 변환"
    "</div>",
    unsafe_allow_html=True
)



