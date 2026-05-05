import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    [data-testid="stSidebar"] {
        background-color: #1a1a2e;
    }
    [data-testid="stSidebar"] * {
        color: #e0e0e0 !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        font-size: 0.95rem;
        padding: 4px 0;
    }
    .tool-desc {
        background: linear-gradient(135deg, #667eea22, #764ba222);
        border-left: 4px solid #667eea;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
        color: #555;
    }
    .output-card {
        background: #f8f9fc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1.5rem;
        margin-top: 1rem;
    }
    .metric-row {
        display: flex;
        gap: 1rem;
        margin: 1rem 0;
    }
    h1 {
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
</style>
""", unsafe_allow_html=True)


# ── API キー設定 ──────────────────────────────────────────
def get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        key = st.session_state.get("api_key", "")
    return key


def get_model(api_key: str):
    if not api_key:
        return None
    try:
        genai.configure(api_key=api_key)
        model_name = st.session_state.get("model_name", "gemini-2.5-flash")
        return genai.GenerativeModel(model_name)
    except Exception as e:
        st.error(f"APIキーの設定に失敗しました: {e}")
        return None


def generate(model, prompt: str, temperature: float = 0.7) -> str:
    try:
        cfg = genai.GenerationConfig(temperature=temperature)
        response = model.generate_content(prompt, generation_config=cfg)
        return response.text
    except Exception as e:
        return f"**エラーが発生しました:** {e}"


# ── サイドバー ────────────────────────────────────────────
TOOLS = {
    "📝 ブログ記事執筆": "blog",
    "📧 メール返信文作成": "email",
    "📋 文章要約": "summary",
    "✏️ 文章校正・改善": "proofread",
    "📱 SNS投稿文作成": "sns",
    "🔄 トーン・文体変換": "tone",
    "💡 タイトル・見出し提案": "title",
    "🌐 翻訳ツール": "translate",
}

with st.sidebar:
    st.markdown("## ✍️ AI ライティング")
    st.markdown("---")

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        st.markdown("### ⚙️ API 設定")
        input_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=st.session_state.get("api_key", ""),
            placeholder="AIza...",
        )
        if input_key:
            st.session_state["api_key"] = input_key
            api_key = input_key

    st.markdown("### 🤖 モデル選択")
    model_choice = st.selectbox(
        "モデル",
        ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"],
        index=0,
        label_visibility="collapsed",
    )
    st.session_state["model_name"] = model_choice

    st.markdown("---")
    st.markdown("### 🛠️ ツール選択")
    selected_label = st.radio(
        "ツールを選んでください",
        list(TOOLS.keys()),
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.caption("Powered by Gemini API")

selected_tool = TOOLS[selected_label]

# ── API キー未設定の場合 ───────────────────────────────────
model = get_model(api_key)

if not api_key:
    st.title("✍️ AI ライティングツール")
    st.info("左サイドバーに **Gemini API Key** を入力してください。\n\n[Google AI Studio](https://aistudio.google.com/app/apikey) で無料取得できます。")
    st.stop()


# ── 各ツール ──────────────────────────────────────────────

def tool_blog():
    st.title("📝 ブログ記事執筆")
    st.markdown('<div class="tool-desc">トピック・キーワード・読者層を指定して、SEOを意識した質の高いブログ記事を生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_input("記事のトピック *", placeholder="例: Pythonプログラミング入門")
        keywords = st.text_input("キーワード（カンマ区切り）", placeholder="例: Python, 初心者, プログラミング")
        audience = st.selectbox("ターゲット読者", ["一般向け", "初心者向け", "中級者向け", "上級者向け", "専門家向け"])
    with col2:
        tone = st.selectbox("文体・トーン", ["フォーマル", "カジュアル", "親しみやすい", "専門的", "エンタメ"])
        length = st.selectbox("記事の長さ", ["短め（500字程度）", "普通（1000字程度）", "長め（2000字程度）", "詳細（3000字以上）"])
        structure = st.multiselect("含める要素", ["導入部", "見出しH2/H3", "箇条書き", "具体例", "まとめ", "CTA"], default=["導入部", "見出しH2/H3", "まとめ"])

    additional = st.text_area("追加の指示（任意）", placeholder="特定の観点、避けるべき内容、参考にする書き方など", height=80)

    if st.button("🖊️ ブログ記事を生成", use_container_width=True, type="primary"):
        if not topic:
            st.warning("トピックを入力してください。")
            return
        structure_str = "、".join(structure) if structure else "なし"
        prompt = f"""以下の条件でブログ記事を日本語で執筆してください。

トピック: {topic}
キーワード: {keywords or "特になし"}
ターゲット読者: {audience}
文体・トーン: {tone}
記事の長さ: {length}
含める要素: {structure_str}
追加の指示: {additional or "なし"}

SEOを意識した質の高い記事をマークダウン形式で作成してください。"""
        with st.spinner("記事を生成中..."):
            result = generate(model, prompt, temperature=0.8)
        st.markdown("### 生成された記事")
        st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        st.download_button("📥 記事をダウンロード (.md)", result, file_name="blog_article.md", mime="text/markdown")


def tool_email():
    st.title("📧 メール返信文作成")
    st.markdown('<div class="tool-desc">受信メールの内容と返信の意図を入力するだけで、状況に合った返信文を自動作成します。</div>', unsafe_allow_html=True)

    received = st.text_area("受信したメールの内容 *", height=160, placeholder="ここに受信メールの本文を貼り付けてください...")

    col1, col2 = st.columns(2)
    with col1:
        intent = st.text_area("返信の意図・ポイント", height=100, placeholder="例: 会議の日程をOKする、質問に回答する、丁重に断る")
        tone = st.selectbox("メールのトーン", ["ビジネス丁寧体", "フォーマル（硬め）", "カジュアル（社内向け）", "お客様向け（最丁寧）"])
    with col2:
        relation = st.selectbox("送信者との関係", ["取引先・クライアント", "上司・役員", "同僚・同期", "部下", "初対面"])
        elements = st.multiselect("含める要素", ["件名", "挨拶文", "本文", "署名"], default=["件名", "挨拶文", "本文"])

    extra = st.text_input("追加の要望（任意）", placeholder="例: 簡潔に、詳しく説明する、返信期限を明記")

    if st.button("📧 返信文を生成", use_container_width=True, type="primary"):
        if not received:
            st.warning("受信メールの内容を入力してください。")
            return
        elements_str = "、".join(elements) if elements else "なし"
        prompt = f"""以下の条件でメールの返信文を日本語で作成してください。

【受信メール】
{received}

【返信の意図・ポイント】
{intent or "適切に返信する"}

【条件】
- トーン: {tone}
- 送信者との関係: {relation}
- 含める要素: {elements_str}
- 追加要望: {extra or "なし"}

自然で適切なビジネスメールの返信文を作成してください。"""
        with st.spinner("返信文を生成中..."):
            result = generate(model, prompt, temperature=0.6)
        st.markdown("### 生成された返信文")
        st.code(result, language=None)
        st.download_button("📥 返信文をダウンロード", result, file_name="email_reply.txt", mime="text/plain")


def tool_summary():
    st.title("📋 文章要約")
    st.markdown('<div class="tool-desc">長い文章を指定したスタイル・長さで要約します。重点項目を選んで要約の精度を高められます。</div>', unsafe_allow_html=True)

    text = st.text_area("要約する文章 *", height=200, placeholder="要約したい文章をここに貼り付けてください...")

    col1, col2 = st.columns(2)
    with col1:
        length = st.selectbox("要約の長さ", ["1〜2文（超短縮）", "3〜5文（短め）", "10文程度（標準）", "20文程度（詳細）"])
        style = st.selectbox("要約スタイル", ["箇条書き", "文章形式", "箇条書き + 一文まとめ"])
    with col2:
        focus = st.multiselect("重点項目", ["主要なポイント", "数字・データ", "結論・まとめ", "行動項目", "重要なキーワード"], default=["主要なポイント", "結論・まとめ"])
        output_lang = st.selectbox("出力言語", ["日本語（そのまま）", "日本語（わかりやすく噛み砕く）", "英語"])

    if st.button("📋 要約する", use_container_width=True, type="primary"):
        if not text:
            st.warning("要約する文章を入力してください。")
            return
        focus_str = "、".join(focus) if focus else "全般"
        prompt = f"""以下の文章を要約してください。

【文章】
{text}

【要約条件】
- 要約の長さ: {length}
- スタイル: {style}
- 重点項目: {focus_str}
- 出力言語: {output_lang}

指定された条件に従って要約してください。"""
        with st.spinner("要約を生成中..."):
            result = generate(model, prompt, temperature=0.4)

        orig_len = len(text)
        sum_len = len(result)
        ratio = round((1 - sum_len / orig_len) * 100, 1) if orig_len > 0 else 0

        c1, c2, c3 = st.columns(3)
        c1.metric("元の文字数", f"{orig_len:,} 文字")
        c2.metric("要約後の文字数", f"{sum_len:,} 文字")
        c3.metric("圧縮率", f"{ratio} %")

        st.markdown("### 要約結果")
        st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        st.download_button("📥 要約をダウンロード", result, file_name="summary.txt", mime="text/plain")


def tool_proofread():
    st.title("✏️ 文章校正・改善")
    st.markdown('<div class="tool-desc">誤字脱字・文法・表現を校正し、読みやすく改善された文章を提案します。</div>', unsafe_allow_html=True)

    text = st.text_area("校正する文章 *", height=200, placeholder="校正したい文章をここに入力してください...")

    col1, col2 = st.columns(2)
    with col1:
        checks = st.multiselect(
            "チェック項目",
            ["誤字脱字", "文法・語法", "表現・言い回し", "文体の統一", "読みやすさ", "論理構成"],
            default=["誤字脱字", "文法・語法", "表現・言い回し"],
        )
        output_style = st.selectbox("出力形式", ["修正文のみ", "修正文 + 変更箇所の説明", "変更箇所のみリストアップ"])
    with col2:
        target_style = st.selectbox("目標文体", ["そのまま（変えない）", "フォーマル", "カジュアル", "わかりやすく（平易に）"])
        show_diff = st.checkbox("元の文章と並べて表示", value=True)

    if st.button("✏️ 校正する", use_container_width=True, type="primary"):
        if not text:
            st.warning("校正する文章を入力してください。")
            return
        checks_str = "、".join(checks) if checks else "全般"
        prompt = f"""以下の文章を校正・改善してください。

【文章】
{text}

【校正条件】
- チェック項目: {checks_str}
- 出力形式: {output_style}
- 目標文体: {target_style}

日本語として自然で正確な表現になるよう改善してください。"""
        with st.spinner("文章を校正中..."):
            result = generate(model, prompt, temperature=0.3)

        if show_diff:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("### 元の文章")
                st.text_area("", text, height=250, disabled=True, label_visibility="collapsed")
            with c2:
                st.markdown("### 校正後の文章")
                st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        else:
            st.markdown("### 校正後の文章")
            st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)

        st.download_button("📥 校正結果をダウンロード", result, file_name="proofread_result.txt", mime="text/plain")


def tool_sns():
    st.title("📱 SNS投稿文作成")
    st.markdown('<div class="tool-desc">各SNSプラットフォームの特性に合わせた投稿文を一括生成します。ハッシュタグ・絵文字も自動挿入。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_area("投稿したい内容・テーマ *", height=100, placeholder="例: 新しいカフェに行った感想、新製品のリリース告知、旅行の報告")
        platform = st.multiselect(
            "プラットフォーム *",
            ["Twitter / X", "Instagram", "LinkedIn", "Facebook", "Threads", "note"],
            default=["Twitter / X"],
        )
    with col2:
        tone = st.selectbox("投稿のトーン", ["カジュアル・親しみやすい", "プロフェッショナル", "エンタメ・面白い", "感情的・共感を呼ぶ", "情報・教育的"])
        use_hashtags = st.checkbox("ハッシュタグを含める", value=True)
        use_emoji = st.checkbox("絵文字を含める", value=True)

    extra = st.text_input("キャッチコピー・追加情報（任意）", placeholder="例: 期間限定セール中、初公開、など")

    if st.button("📱 投稿文を生成", use_container_width=True, type="primary"):
        if not topic or not platform:
            st.warning("内容とプラットフォームを選択してください。")
            return
        platform_str = "、".join(platform)
        prompt = f"""以下の条件でSNS投稿文を作成してください。

【投稿内容・テーマ】
{topic}

【条件】
- プラットフォーム: {platform_str}（各プラットフォームの文字数制限・特性に合わせて別々に作成）
- トーン: {tone}
- ハッシュタグ: {"含める" if use_hashtags else "含めない"}
- 絵文字: {"含める" if use_emoji else "含めない"}
- 追加情報: {extra or "なし"}

Twitter/Xは140字以内を目安にしてください。
各プラットフォーム名を見出しにして、それぞれの投稿文を出力してください。"""
        with st.spinner("投稿文を生成中..."):
            result = generate(model, prompt, temperature=0.9)
        st.markdown("### 生成された投稿文")
        st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        st.download_button("📥 投稿文をダウンロード", result, file_name="sns_posts.txt", mime="text/plain")


def tool_tone():
    st.title("🔄 トーン・文体変換")
    st.markdown('<div class="tool-desc">文章のトーンや文体を自由に変換します。ビジネス文→カジュアル、話し言葉→書き言葉など。</div>', unsafe_allow_html=True)

    text = st.text_area("変換する文章 *", height=160, placeholder="変換したい文章をここに入力してください...")

    col1, col2 = st.columns(2)
    with col1:
        to_tone = st.selectbox(
            "変換後の文体 *",
            ["フォーマル（ビジネス）", "カジュアル（友達向け）", "丁寧語・敬語", "話し言葉（口語）", "簡潔・箇条書き形式", "詳細・説明的", "ポジティブ・明るく"],
        )
        keep_meaning = st.checkbox("元の意味を厳密に保持する", value=True)
    with col2:
        show_diff = st.checkbox("変換前後を並べて表示", value=True)
        extra = st.text_input("追加の要望（任意）", placeholder="例: 短くする、ですます調で統一、など")

    if st.button("🔄 文体を変換", use_container_width=True, type="primary"):
        if not text:
            st.warning("変換する文章を入力してください。")
            return
        prompt = f"""以下の文章の文体を変換してください。

【元の文章】
{text}

【変換条件】
- 変換後の文体: {to_tone}
- 意味の保持: {"元の意味を厳密に保つ" if keep_meaning else "自然になるよう調整可"}
- 追加要望: {extra or "なし"}

変換後の文章のみを出力してください。"""
        with st.spinner("文体を変換中..."):
            result = generate(model, prompt, temperature=0.5)

        if show_diff:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("### 変換前")
                st.text_area("", text, height=200, disabled=True, label_visibility="collapsed")
            with c2:
                st.markdown("### 変換後")
                st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        else:
            st.markdown("### 変換後の文章")
            st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)

        st.download_button("📥 変換結果をダウンロード", result, file_name="tone_converted.txt", mime="text/plain")


def tool_title():
    st.title("💡 タイトル・見出し提案")
    st.markdown('<div class="tool-desc">コンテンツのテーマや内容から、クリックされやすい魅力的なタイトルを複数提案します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        content_type = st.selectbox("コンテンツの種類", ["ブログ記事", "YouTube動画", "SNS投稿", "プレゼン・資料", "レポート・論文", "メルマガ", "LP・広告文"])
        topic = st.text_area("テーマ・内容の概要 *", height=120, placeholder="例: Pythonで機械学習を始める方法について初心者向けに解説した記事")
    with col2:
        styles = st.multiselect(
            "タイトルのスタイル",
            ["数字を使う（例: 5つの方法）", "疑問形", "How-to形式", "インパクト重視", "SEOキーワード重視", "感情に訴える", "メリット訴求"],
            default=["数字を使う（例: 5つの方法）", "How-to形式", "SEOキーワード重視"],
        )
        count = st.slider("提案数", min_value=3, max_value=15, value=8)

    if st.button("💡 タイトルを提案", use_container_width=True, type="primary"):
        if not topic:
            st.warning("テーマ・内容を入力してください。")
            return
        styles_str = "、".join(styles) if styles else "バリエーション豊かに"
        prompt = f"""{content_type}のタイトルを{count}個提案してください。

【テーマ・内容】
{topic}

【スタイル条件】
{styles_str}

番号付きリストで出力してください。
クリックされやすく内容が伝わる、魅力的なタイトルを提案してください。"""
        with st.spinner("タイトルを生成中..."):
            result = generate(model, prompt, temperature=0.9)
        st.markdown("### 提案されたタイトル")
        st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        st.download_button("📥 タイトル一覧をダウンロード", result, file_name="titles.txt", mime="text/plain")


def tool_translate():
    st.title("🌐 翻訳ツール")
    st.markdown('<div class="tool-desc">文章を指定言語に翻訳します。直訳ではなく、自然な表現を心がけた翻訳を行います。</div>', unsafe_allow_html=True)

    text = st.text_area("翻訳する文章 *", height=160, placeholder="翻訳したい文章をここに入力してください...")

    col1, col2 = st.columns(2)
    with col1:
        from_lang = st.selectbox("翻訳元の言語", ["自動検出", "日本語", "英語", "中国語", "韓国語", "フランス語", "ドイツ語", "スペイン語"])
        to_lang = st.selectbox("翻訳先の言語 *", ["英語", "日本語", "中国語（簡体字）", "韓国語", "フランス語", "ドイツ語", "スペイン語", "ポルトガル語", "イタリア語"])
    with col2:
        style = st.selectbox("翻訳スタイル", ["自然な翻訳（意訳）", "直訳（逐語訳）", "フォーマル・ビジネス向け", "カジュアル・口語", "文学的"])
        show_original = st.checkbox("元の文章と並べて表示", value=True)

    if st.button("🌐 翻訳する", use_container_width=True, type="primary"):
        if not text:
            st.warning("翻訳する文章を入力してください。")
            return
        prompt = f"""以下の文章を翻訳してください。

翻訳元言語: {from_lang}
翻訳先言語: {to_lang}
翻訳スタイル: {style}

【文章】
{text}

翻訳後の文章のみを出力してください。"""
        with st.spinner("翻訳中..."):
            result = generate(model, prompt, temperature=0.3)

        if show_original:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("### 元の文章")
                st.text_area("", text, height=200, disabled=True, label_visibility="collapsed")
            with c2:
                st.markdown("### 翻訳結果")
                st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)
        else:
            st.markdown("### 翻訳結果")
            st.markdown(f'<div class="output-card">{result}</div>', unsafe_allow_html=True)

        st.download_button("📥 翻訳をダウンロード", result, file_name="translation.txt", mime="text/plain")


# ── ルーティング ──────────────────────────────────────────
TOOL_FUNCS = {
    "blog": tool_blog,
    "email": tool_email,
    "summary": tool_summary,
    "proofread": tool_proofread,
    "sns": tool_sns,
    "tone": tool_tone,
    "title": tool_title,
    "translate": tool_translate,
}

TOOL_FUNCS[selected_tool]()
