from dotenv import load_dotenv
import os

# .env を読み込む
load_dotenv()

# app.py（手順④：A/Bの専門家切り替え＋関数化）
import os
import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage

# --- 設定 ---
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

st.set_page_config(page_title="LangChain × Streamlit デモ", page_icon="🤖")
st.title("🤖 LangChain × Streamlit デモ")
st.caption(
    "このアプリは、入力フォームで受け取ったテキストを LangChain で LLM に送り、回答を表示します。\n"
    "ラジオボタンで LLM の“専門家ロール”を切り替えられます。"
)

# A/B：専門家ロールのラジオ
expert_choice = st.radio(
    "LLMに振る舞わせる専門家を選んでください",
    options=["医療コンサルタント（患者QOL・適正使用）", "戦略コンサルタント（事業・収益性）"],
    horizontal=True,
)

# ラジオに応じた SystemMessage のテンプレート
SYSTEM_PROMPTS = {
    "医療コンサルタント（患者QOL・適正使用）":
        "You are a medical consultant. Focus on patient QOL, appropriate use, patient education, and practical advice. "
        "Answer in clear Japanese for non-experts.",
    "戦略コンサルタント（事業・収益性）":
        "You are a strategy consultant. Structure your answer with market, competition, value proposition, "
        "profitability, and execution plan. Answer concisely in Japanese."
}

def ask_llm(user_text: str, expert_label: str) -> str:
    """
    入力テキストとラジオ選択（専門家ロール）を受け取り、
    Lesson8スタイル（System/Human）で LangChain 経由で LLM に投げ、回答テキストを返す。
    """
    if not OPENAI_API_KEY:
        return "⚠️ OpenAI APIキーが見つかりません。.env に OPENAI_API_KEY を設定してください。"

    system_prompt = SYSTEM_PROMPTS.get(expert_label, SYSTEM_PROMPTS["医療コンサルタント（患者QOL・適正使用）"])

    llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0, api_key=OPENAI_API_KEY)
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_text),
    ]
    result = llm(messages)
    return result.content

# 入力フォーム（1つ）
with st.form("ask_form"):
    user_text = st.text_area("質問/相談を入力してください", height=160, placeholder="例：アトピー外用の患者教育を改善したい / 新製品の立ち上げを成功させたい など")
    submitted = st.form_submit_button("送信")

# 実行
if submitted:
    if not user_text.strip():
        st.warning("入力が空です。テキストを入力してください。")
    else:
        with st.spinner("LLMが回答を作成中..."):
            answer = ask_llm(user_text=user_text, expert_label=expert_choice)
        st.markdown("### 📝 回答")
        st.write(answer)