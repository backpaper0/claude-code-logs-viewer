import html
import streamlit as st
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, cast

# ページ設定
st.set_page_config(
    page_title="Claude Code Logs Viewer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# カスタムCSS - ターコイズブルーベースのかわいいデザイン
st.markdown(
    """
<style>
    /* メインテーマ */
    .main > div {
        padding-top: 2rem;
    }
    
    /* サイドバー */
    .css-1d391kg {
        background: linear-gradient(135deg, #E0F8FF 0%, #B8E6FF 100%);
    }
    
    /* メッセージコンテナ */
    .user-message {
        background: linear-gradient(135deg, #FFF0F7 0%, #FFE8F2 100%);
        padding: 15px;
        border-radius: 15px;
        margin: 10px 0;
        margin-left: 20%;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        border: 2px solid #FFD1E8;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #F0FBFF 0%, #E8F7FF 100%);
        padding: 15px;
        border-radius: 15px;
        margin: 10px 0;
        margin-right: 20%;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        border: 2px solid #B8E6FF;
    }
    
    .system-message {
        background: linear-gradient(135deg, #FFF9C4 0%, #FFE0B3 50%);
        padding: 12px;
        border-radius: 12px;
        margin: 8px auto;
        text-align: center;
        max-width: 80%;
        box-shadow: 0 3px 6px rgba(0,0,0,0.1);
        border: 2px solid #FDD835;
    }
    
    /* タイムスタンプ */
    .timestamp {
        font-size: 0.8em;
        color: #666;
        margin-top: 5px;
        font-style: italic;
    }
    
    /* セッション情報 */
    .session-info {
        background: linear-gradient(135deg, #E0F8FF 0%, #F0FBFF 100%);
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 3px 6px rgba(0,0,0,0.1);
        border: 2px solid #40E0D0;
        color: #333;
        font-weight: bold;
    }
    
    /* ヘッダー */
    h1 {
        color: #00B4D8;
        text-align: center;
        font-family: 'Comic Sans MS', cursive;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    /* 選択ボックスとボタン */
    .stSelectbox > div > div {
        border-radius: 10px;
        border: 2px solid #40E0D0;
    }
    
    .stButton > button {
        border-radius: 20px;
        border: 2px solid #40E0D0;
        background: linear-gradient(135deg, #40E0D0 0%, #48CAE4 100%);
        color: white;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 10px rgba(0,0,0,0.2);
    }
</style>
""",
    unsafe_allow_html=True,
)


class LogsViewer:
    def __init__(self, projects_dir: str | None = None):
        if projects_dir:
            self.projects_dir = Path(projects_dir)
        else:
            self.projects_dir = Path.home() / ".claude" / "projects"

    def load_sessions(self) -> List[Dict[str, Any]]:
        """JSONL ファイルからセッション一覧を読み込み"""
        sessions = []

        if not self.projects_dir.exists():
            st.error(f"Projects directory not found: {self.projects_dir}")
            return sessions

        # JSONLファイルを再帰的に検索
        for jsonl_file in self.projects_dir.rglob("*.jsonl"):
            try:
                # プロジェクト名を取得（ディレクトリ名から）
                project_name = jsonl_file.parent.name
                session_id = jsonl_file.stem

                # ファイルの更新時間を取得
                mtime = datetime.fromtimestamp(jsonl_file.stat().st_mtime)

                # ファイルサイズとメッセージ数を取得
                file_size = jsonl_file.stat().st_size

                # 最初のメッセージと最後のメッセージの時刻を取得
                first_timestamp = None
                last_timestamp = None
                message_count = 0

                with open(jsonl_file, "r", encoding="utf-8") as f:
                    for line_num, line in enumerate(f, 1):
                        try:
                            message = json.loads(line.strip())
                            if "timestamp" in message:
                                timestamp = datetime.fromisoformat(
                                    message["timestamp"].replace("Z", "+00:00")
                                )
                                if first_timestamp is None:
                                    first_timestamp = timestamp
                                last_timestamp = timestamp
                            message_count += 1
                        except json.JSONDecodeError:
                            continue

                sessions.append(
                    {
                        "project_name": project_name,
                        "session_id": session_id,
                        "file_path": str(jsonl_file),
                        "display_name": f"{project_name} | {session_id[:8]}...",
                        "update_time": mtime,
                        "first_timestamp": first_timestamp,
                        "last_timestamp": last_timestamp,
                        "message_count": message_count,
                        "file_size": file_size,
                    }
                )

            except Exception as e:
                st.warning(f"Failed to process {jsonl_file}: {e}")
                continue

        # 更新日時の降順でソート
        sessions.sort(key=lambda x: x["update_time"], reverse=True)
        return sessions

    def load_messages(self, file_path: str) -> List[Dict[str, Any]]:
        """指定されたJSONLファイルからメッセージを読み込み"""
        messages = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line_num, line in enumerate(f, 1):
                    try:
                        message = json.loads(line.strip())
                        messages.append(message)
                    except json.JSONDecodeError as e:
                        st.warning(f"JSON decode error at line {line_num}: {e}")
                        continue
        except Exception as e:
            st.error(f"Failed to load messages from {file_path}: {e}")

        return messages

    def format_timestamp(self, timestamp_str: str) -> str:
        """タイムスタンプをフォーマット"""
        try:
            dt = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return timestamp_str

    def extract_message_content(self, message: Dict[str, Any]) -> str:
        """メッセージから表示用コンテンツを抽出"""
        if "message" in message and isinstance(message["message"], dict):
            content = message["message"].get("content", "")

            # コンテンツが配列の場合
            if isinstance(content, list):
                text_parts = []
                for item in content:
                    # div要素の開始タグとの間に空行がないとマークダウンとして認識されない。
                    text_parts.append("")
                    text_parts.append("")
                    if isinstance(item, dict):
                        if item.get("type") == "text":
                            text_parts.append(item.get("text", ""))
                        elif item.get("type") == "tool_use":
                            tool_name = item.get("name", "Unknown Tool")
                            text_parts.append(f"🔧 **{tool_name}** を使用")
                            if tool_name == "TodoWrite":
                                todos = item.get("input", {}).get("todos", [])
                                text_parts.append("")
                                for todo in todos:
                                    status = (
                                        "✅"
                                        if todo.get("status", "in_progress")
                                        == "completed"
                                        else "⏳"
                                    )
                                    text_parts.append(
                                        f"- {status} {todo.get('content', '...')}"
                                    )
                            elif tool_name in ("Edit", "Read"):
                                file_path = item.get("input", {}).get(
                                    "file_path", "..."
                                )
                                text_parts.append("")
                                text_parts.append(f"- `{file_path}`")
                            elif tool_name == "Bash":
                                input = cast(dict, item.get("input", {}))
                                command = input.get("command", "...")
                                description = input.get("description", "...")
                                text_parts.append(description)
                                text_parts.append("")
                                text_parts.append("```")
                                text_parts.append(command)
                                text_parts.append("```")
                                text_parts.append("")
                        elif item.get("type") == "tool_result":
                            text_parts.append("🔧 ツール実行結果")
                            text_parts.append("")
                            text_parts.append(str(item.get("content")))
                return "\n".join(text_parts)

            # コンテンツが文字列の場合
            elif isinstance(content, str):
                return content

        # messageフィールドがない場合（systemメッセージなど）
        elif "content" in message:
            return str(message["content"])

        # typeがsummaryの場合
        elif "summary" in message:
            return str(message["summary"])

        return "内容を表示できません"

    def render_message(self, message: Dict[str, Any]):
        """メッセージを表示"""
        msg_type = message.get("type", "unknown")
        timestamp = message.get("timestamp", "")
        content = self.extract_message_content(message)
        if content.startswith("<"):
            content = html.escape(content)

        # メッセージタイプに応じてスタイルを変更
        if msg_type == "user":
            st.markdown(
                f"""
            <div class="user-message">
                <div>{content}</div>
                <div class="timestamp">👤 ユーザー | {self.format_timestamp(timestamp)}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        elif msg_type in ["assistant", "message"]:
            st.markdown(
                f"""
            <div class="assistant-message">
                <div>{content}</div>
                <div class="timestamp">🤖 Claude | {self.format_timestamp(timestamp)}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        elif msg_type == "system":
            st.markdown(
                f"""
            <div class="system-message">
                <div>⚠️ {content}</div>
                <div class="timestamp">システム | {self.format_timestamp(timestamp)}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        else:
            st.markdown(
                f"""
            <div class="system-message">
                <div>📝 [{msg_type}] {content}</div>
                <div class="timestamp">{self.format_timestamp(timestamp)}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )


def main():
    st.title("💬 Claude Code Logs Viewer")

    # サイドバー：設定
    with st.sidebar:
        st.header("⚙️ 設定")

        # デフォルトパスを表示
        default_path = str(Path.home() / ".claude" / "projects")

        # カスタムパス入力
        custom_path = st.text_input(
            "プロジェクトディレクトリパス",
            value="",
            placeholder=f"デフォルト: {default_path}",
            help="空欄の場合はデフォルトパスを使用します",
        )

        # パスが指定されている場合はそれを使用、そうでなければNone（デフォルト使用）
        projects_dir = custom_path.strip() if custom_path.strip() else None

        st.markdown("---")

    viewer = LogsViewer(projects_dir)

    # セッション一覧を読み込み
    sessions = viewer.load_sessions()

    if not sessions:
        st.error(
            "セッションが見つかりませんでした。指定されたディレクトリにJSONLファイルがあることを確認してください。"
        )
        return

    # サイドバー：セッション選択
    with st.sidebar:
        st.header("📋 セッション選択")
        st.markdown("*最新順に表示されています*")

        # プロジェクトごとにセッションをグループ化
        projects = {}
        for session in sessions:
            project_name = session["project_name"]
            if project_name not in projects:
                projects[project_name] = []
            projects[project_name].append(session)

        # プロジェクトを最新セッションの更新日時順でソート（降順）
        sorted_projects = sorted(
            projects.items(),
            key=lambda x: max(session["update_time"] for session in x[1]),
            reverse=True,
        )

        selected_session = None

        # プロジェクトごとにExpander（折りたたみ）で表示
        for project_name, project_sessions in sorted_projects:
            # プロジェクト内のセッション数を表示
            session_count = len(project_sessions)

            with st.expander(f"📁 {project_name} ({session_count}件)", expanded=True):
                # プロジェクト内のセッションを表示（最新順）
                project_sessions.sort(key=lambda x: x["update_time"], reverse=True)

                for i, session in enumerate(project_sessions):
                    # セッション表示用の短縮形式
                    short_id = session["session_id"][:8]
                    update_time = session["update_time"].strftime("%m/%d %H:%M")
                    msg_count = session["message_count"]

                    # ボタンでセッション選択
                    button_label = f"🔍 {short_id}... ({msg_count}件) - {update_time}"

                    if st.button(
                        button_label,
                        key=f"session_{session['session_id']}",
                        use_container_width=True,
                    ):
                        st.session_state.selected_session_id = session["session_id"]

                    # 現在選択されているセッションを特定
                    if (
                        hasattr(st.session_state, "selected_session_id")
                        and st.session_state.selected_session_id
                        == session["session_id"]
                    ):
                        selected_session = session

        # セッションが選択されていない場合は最初のセッションを選択
        if selected_session is None and sessions:
            selected_session = sessions[0]
            st.session_state.selected_session_id = selected_session["session_id"]

        if selected_session:
            # セッション情報表示
            st.markdown("### 📊 セッション情報")
            st.markdown(f"""
            **プロジェクト:** {selected_session["project_name"]}  
            **セッションID:** `{selected_session["session_id"][:16]}...`  
            **更新日時:** {selected_session["update_time"].strftime("%Y-%m-%d %H:%M:%S")}  
            **メッセージ数:** {selected_session["message_count"]}件  
            **ファイルサイズ:** {selected_session["file_size"]:,} bytes
            """)

            if (
                selected_session["first_timestamp"]
                and selected_session["last_timestamp"]
            ):
                duration = (
                    selected_session["last_timestamp"]
                    - selected_session["first_timestamp"]
                )
                st.markdown(f"**会話時間:** {duration}")

    # メインエリア：チャット表示
    if "selected_session" in locals() and selected_session:
        # セッション情報ヘッダー
        st.markdown(
            f"""
        <div class="session-info">
            <h3>💬 {selected_session["project_name"]} の会話ログ</h3>
            <p><strong>セッション:</strong> {selected_session["session_id"]}</p>
            <p><strong>メッセージ数:</strong> {selected_session["message_count"]}件 | 
               <strong>最終更新:</strong> {selected_session["update_time"].strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

        # メッセージを読み込んで表示
        messages = viewer.load_messages(selected_session["file_path"])

        if messages:
            st.markdown("### 💭 会話履歴")

            # メッセージを順番に表示
            for message in messages:
                viewer.render_message(message)
        else:
            st.warning("メッセージが見つかりませんでした。")

    else:
        # 初期表示
        st.markdown("""
        ## 👋 ようこそ！
        
        左のサイドバーからセッションを選択して、Claude Codeとの会話ログを表示できます。
        
        ### 🌟 機能
        - **セッション一覧**: 最新順に表示
        - **チャット表示**: かわいいターコイズブルーデザイン
        - **メッセージタイプ**: ユーザー、Claude、システムメッセージを色分け
        - **タイムスタンプ**: 各メッセージの時刻を表示
        """)


if __name__ == "__main__":
    main()
