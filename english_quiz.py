
import json
import random

import streamlit as st
from google import genai
from google.genai import types


# =====================================
# 기본 설정
# =====================================

MODEL = "gemini-3.5-flash-lite"

st.title("📖 English Quiz")
st.caption("Gemini를 활용한 English 퀴즈 프로그램")


# =====================================
# Gemini AI 설정
# =====================================

SYSTEM_INSTRUCTION = """
당신은 초등 저학년 학생들을 위한 English 퀴즈 학습 도우미입니다.

1. 초등 저학년 학생이 이해할 수 있는 쉬운 한국어를 사용하세요.
2. 힌트에는 정답을 직접 알려주지 마세요.
3. 해설은 친절하고 간결하게 작성하세요.
4. 영어 단어의 뜻을 정확하게 설명하세요.
"""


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


# =====================================
# 주제별 단어 데이터베이스
# =====================================

WORD_BANK = {
    "과일": {
        "Apple": "사과",
        "Banana": "바나나",
        "Orange": "오렌지",
        "Grape": "포도",
        "Peach": "복숭아",
        "Strawberry": "딸기",
        "Watermelon": "수박",
        "Pineapple": "파인애플",
        "Cherry": "체리",
        "Mango": "망고",
        "Lemon": "레몬",
        "Pear": "배",
        "Kiwi": "키위",
        "Melon": "멜론"
    },

    "동물": {
        "Dog": "강아지",
        "Cat": "고양이",
        "Elephant": "코끼리",
        "Tiger": "호랑이",
        "Lion": "사자",
        "Rabbit": "토끼",
        "Monkey": "원숭이",
        "Giraffe": "기린",
        "Panda": "판다",
        "Bear": "곰",
        "Zebra": "얼룩말",
        "Fox": "여우",
        "Dolphin": "돌고래",
        "Penguin": "펭귄",
        "Horse": "말"
    },

    "색깔": {
        "Red": "빨간색",
        "Blue": "파란색",
        "Yellow": "노란색",
        "Green": "초록색",
        "Black": "검은색",
        "White": "흰색",
        "Pink": "분홍색",
        "Purple": "보라색",
        "Orange": "주황색",
        "Brown": "갈색",
        "Gray": "회색",
        "Gold": "금색",
        "Silver": "은색"
    },

    "숫자": {
        "One": "하나",
        "Two": "둘",
        "Three": "셋",
        "Four": "넷",
        "Five": "다섯",
        "Six": "여섯",
        "Seven": "일곱",
        "Eight": "여덟",
        "Nine": "아홉",
        "Ten": "열",
        "Eleven": "열하나",
        "Twelve": "열둘",
        "Twenty": "스물",
        "Thirty": "서른"
    },

    "음식": {
        "Pizza": "피자",
        "Hamburger": "햄버거",
        "Sandwich": "샌드위치",
        "Bread": "빵",
        "Rice": "밥",
        "Noodles": "국수",
        "Salad": "샐러드",
        "Soup": "수프",
        "Cake": "케이크",
        "Cookie": "쿠키",
        "Cheese": "치즈",
        "Egg": "달걀",
        "Chicken": "닭고기",
        "Pasta": "파스타"
    },

    "가족": {
        "Father": "아버지",
        "Mother": "어머니",
        "Brother": "형제",
        "Sister": "자매",
        "Grandfather": "할아버지",
        "Grandmother": "할머니",
        "Uncle": "삼촌",
        "Aunt": "이모",
        "Cousin": "사촌",
        "Son": "아들",
        "Daughter": "딸",
        "Baby": "아기"
    }
}


# =====================================
# 세션 상태 초기화
# =====================================

if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "quiz_id" not in st.session_state:
    st.session_state.quiz_id = 0

if "quiz_topic" not in st.session_state:
    st.session_state.quiz_topic = None

if "show_hint" not in st.session_state:
    st.session_state.show_hint = False

if "show_answer" not in st.session_state:
    st.session_state.show_answer = False

if "used_questions" not in st.session_state:
    st.session_state.used_questions = {
        topic_name: []
        for topic_name in WORD_BANK
    }


# =====================================
# 학습 주제 선택
# =====================================

topic = st.selectbox(
    "학습할 주제를 선택하세요.",
    list(WORD_BANK.keys())
)


# =====================================
# 새로운 문제 생성
# =====================================

if st.button("새 문제 생성", type="primary"):

    with st.spinner("새로운 문제를 생성하고 있습니다..."):

        try:

            word_dict = WORD_BANK[topic]

            # 이전 출제 기록
            previous_questions = st.session_state.used_questions[topic]

            # 이미 사용한 정답 단어
            used_answers = {
                q["answer"].strip().lower()
                for q in previous_questions
            }

            # 사용하지 않은 단어만 추출
            available_words = [
                word
                for word in word_dict
                if word.strip().lower() not in used_answers
            ]

            # 모든 단어를 사용한 경우
            if len(available_words) == 0:

                st.warning(
                    "이 주제의 모든 단어를 출제했습니다. "
                    "다른 주제를 선택해 주세요."
                )

                st.stop()

            # 새로운 정답 선택
            target_word = random.choice(available_words)

            target_meaning = word_dict[target_word]

            # 오답 후보 선택
            wrong_words = [
                word
                for word in word_dict
                if word != target_word
            ]

            # 오답 3개 선택
            wrong_options = random.sample(
                wrong_words,
                3
            )

            # 정답과 오답 합치기
            options = wrong_options + [target_word]

            # 보기 순서 무작위 변경
            random.shuffle(options)

            # 정답 번호 확인
            correct_index = options.index(target_word)

            # =====================================
            # 문제 유형 선택
            # =====================================

            question_templates = [
                f"'{target_meaning}'에 해당하는 영어 단어는 무엇일까요?",
                f"'{target_word}'의 뜻은 무엇일까요?",
                f"다음 중 '{target_meaning}'을 영어로 표현한 것은 무엇일까요?",
                f"'{target_meaning}'을 나타내는 영어 단어를 찾아보세요."
            ]

            # 이전 문제에서 사용한 질문 유형 확인
            previous_types = {
                q["question_type"]
                for q in previous_questions
            }

            available_templates = [
                template
                for template in question_templates
                if template not in previous_types
            ]

            if not available_templates:
                available_templates = question_templates

            question = random.choice(available_templates)

            # =====================================
            # Gemini 힌트 및 해설 생성
            # =====================================

            response = client.models.generate_content(
                model=MODEL,

                contents=(
                    f"영어 단어: {target_word}\n"
                    f"한국어 뜻: {target_meaning}\n\n"

                    "초등 저학년 영어 학습자를 위한 "
                    "힌트와 해설을 작성하세요.\n\n"

                    "조건:\n"
                    "1. 힌트는 정답을 직접 알려주지 마세요.\n"
                    "2. 해설은 한국어로 작성하세요.\n"
                    "3. 쉽고 친절하게 설명하세요.\n"
                    "4. 영어 단어의 뜻을 정확하게 설명하세요.\n"
                ),

                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    temperature=1.0
                )
            )

            explanation_data = json.loads(response.text)

            # =====================================
            # 최종 문제 구성
            # =====================================

            quiz = {
                "question": question,
                "options": options,
                "correct_index": correct_index,
                "hint": explanation_data["hint"],
                "explanation": explanation_data["explanation"]
            }

            # =====================================
            # 출제 기록 저장
            # =====================================

            st.session_state.used_questions[topic].append({

                "question": question,

                "answer": target_word,

                "options": options,

                "question_type": question

            })

            # =====================================
            # 현재 문제 저장
            # =====================================

            st.session_state.quiz = quiz

            st.session_state.quiz_topic = topic

            st.session_state.quiz_id += 1

            st.session_state.show_hint = False

            st.session_state.show_answer = False

        except Exception as e:

            st.error(
                f"문제 생성 오류: {type(e).__name__}: {e}"
            )


# =====================================
# 문제 출력
# =====================================

quiz = st.session_state.quiz

if quiz is not None and st.session_state.quiz_topic == topic:

    st.divider()

    st.subheader("📝 연습문제")

    st.write(quiz["question"])

    # 객관식 보기
    choice = st.radio(
        "정답을 선택하세요.",

        options=range(4),

        format_func=lambda i: (
            f"{i + 1}. {quiz['options'][i]}"
        ),

        index=None,

        key=f"answer_{st.session_state.quiz_id}"
    )

    # =====================================
    # 힌트 보기
    # =====================================

    if st.button("힌트 보기"):

        st.session_state.show_hint = True

    if st.session_state.show_hint:

        st.info(quiz["hint"])

    # =====================================
    # 정답 확인
    # =====================================

    if st.button("정답 확인"):

        if choice is None:

            st.warning("정답을 먼저 선택하세요.")

        else:

            st.session_state.show_answer = True

    # =====================================
    # 자동 채점
    # =====================================

    if st.session_state.show_answer:

        correct = quiz["correct_index"]

        if choice == correct:

            st.success("🎉 정답입니다!")

        else:

            st.error("❌ 오답입니다.")

        st.write(
            "정답:",
            f"{correct + 1}. {quiz['options'][correct]}"
        )

        st.write(
            "해설:",
            quiz["explanation"]
        )


elif quiz is None:

    st.info(
        "학습 주제를 선택하고 새 문제 생성을 눌러 주세요."
    )


else:

    st.info(
        "변경한 주제의 새 문제를 생성해 주세요."
    )
