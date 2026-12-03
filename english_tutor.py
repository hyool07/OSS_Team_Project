
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"

st.title("🎓 English AI Tutor")
st.caption("초등 저학년을 위한 영단어 학습을 도와주는 AI 챗봇")


# AI의 역할과 답변 규칙
SYSTEM_INSTRUCTION = """
당신은 초등 저학년 학생들을 위한
English 단어 전문 학습 도우미입니다.

다음 규칙에 따라 답변하세요.

1. 초등 저학년을 위한 영단어 관련 질문을 중심으로 답변하세요.

2. 학생들이 이해하기 쉽도록
   한국어로 설명하고 간단한 예시를 제공하세요.

3. 어려운 전문 용어는 쉽게 풀어서 설명하세요.

4. 학생이 연습문제를 요청하면
   해당 주제에 관한 문제를 출제하세요.

5. 학생이 힌트를 요청하면
   정답을 바로 알려주지 말고 힌트를 제공하세요.

6. 학생이 정답을 제출하면
   정답 여부를 확인하고 이유를 설명하세요.

7. 정확히 알지 못하는 내용은
   추측하지 말고 불확실하다고 설명하세요.
"""


# Gemini API 연결
@st.cache_resource
def get_client():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"],
        http_options=types.HttpOptions(
            timeout=30000,
            retry_options=types.HttpRetryOptions(
                attempts=2
            )
        )
    )


client = get_client()


# 영단어 학습 도우미 채팅 세션 생성
def create_chat():
    return client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION
        )
    )


if "eng_chat" not in st.session_state:
    st.session_state.eng_chat = create_chat()


# 채팅 기록 초기화
if "eng_messages" not in st.session_state:
    st.session_state.eng_messages = []


# 대화 초기화 버튼
if st.sidebar.button("대화 초기화"):
    st.session_state.eng_messages = []
    st.session_state.eng_chat = create_chat()
    st.rerun()


# 이전 채팅 기록 출력
for message in st.session_state.eng_messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# 사용자 메시지 입력
if prompt := st.chat_input("궁금한 영단어에 대해 질문해 보세요."):

    # 사용자 메시지 출력
    with st.chat_message("user"):
        st.write(prompt)

    # Gemini API 호출
    with st.chat_message("assistant"):
        try:
            with st.spinner("영단어 학습 도우미가 답변 중입니다..."):
                response = (
                    st.session_state.eng_chat.send_message(
                        prompt
                    )
                )

                answer = response.text or (
                    "응답이 생성되지 않았습니다."
                )

        except Exception as e:
            if "503" in str(e):
                st.error(
                    "Gemini 서버가 혼잡합니다. "
                    "다시 질문해 주세요."
                )
            else:
                st.error(
                    f"API 호출 오류: {type(e).__name__}: {e}"
                )
            st.stop()

        # AI 답변 출력
        st.write(answer)

    # 정상적인 대화 기록 저장
    st.session_state.eng_messages.append({
        "role": "user",
        "content": prompt
    })

    st.session_state.eng_messages.append({
        "role": "assistant",
        "content": answer
    })
