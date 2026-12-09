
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

1. 선택한 주제에 관한 영단어 객관식 문제를 1개 출제하세요.
2. 보기 4개 중 정답은 반드시 하나여야 합니다.
3. 문제와 해설은 한국어로 작성하세요.
4. 초등 저학년의 초보 학생이 이해할 수 있는 난이도로 출제하세요.
5. 힌트에는 정답 번호를 직접 알려주지 마세요.
6. 학습 내용에 관한 사실관계를 정확하게 확인하세요.
7. 매번 새로운 정답 단어를 사용하세요.
8. 이전 문제와 질문 내용 및 문장 구성이 겹치지 않도록 하세요.
9. 보기 4개도 이전 문제와 최대한 다르게 구성하세요.
10. 같은 주제라도 다양한 단어와 상황을 활용하세요.
11. 이전 문제를 단순히 표현만 바꾸어 재출제하지 마세요.
12. 반드시 선택한 주제에 해당하는 단어를 출제하세요.
13. 새 문제 생성 시 다른 정답이 나오도록 문제를 겹치지 않게 다시 출제하시오.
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
