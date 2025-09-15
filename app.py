from typing import Any, Dict, cast
import streamlit as st
from messages import (
    AssistantContent,
    AssistantMessage,
    Message,
    MessageManager,
    SummaryMessage,
    SystemMessage,
    ToolResult,
    UserMessage,
)
from sessions import SessionManager
from settings import settings

st.set_page_config(
    page_title="Claude Code Logs Viewer",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.set_option("client.toolbarMode", "minimal")


def render_assistant_message(
    message_manager: MessageManager, message: AssistantMessage, expanded: bool
) -> None:
    for content in message.contents:
        match content.content_type:
            case "text":
                st.markdown(content.text)
            case "thinking":
                st.markdown(content.thinking)
            case "tool_use":
                tool_result = message_manager.find_tool_result(content.tool_use_id)
                st.text(f"🔧 {content.name}の使用")
                render_tool_use(content, tool_result, expanded)
        st.caption(
            f"{message.timestamp.isoformat(timespec='seconds')} `{message.uuid}`"
        )


def render_message(
    message_manager: MessageManager, message: Message, expanded: bool
) -> None:
    match message.message_type:
        case "assistant":
            with st.container(border=True):
                with st.chat_message(name="assistant"):
                    message = cast(AssistantMessage, message)
                    render_assistant_message(message_manager, message, expanded)
        case "summary":
            with st.chat_message(name="summary"):
                message = cast(SummaryMessage, message)
                st.markdown(message.summary)
        case "system":
            with st.chat_message(name="system"):
                message = cast(SystemMessage, message)
                st.markdown(message.content)
                st.caption(
                    f"{message.timestamp.isoformat(timespec='seconds')} `{message.uuid}`"
                )
        case "user":
            with st.chat_message(name="user"):
                message = cast(UserMessage, message)
                st.markdown(message.content)
                st.caption(
                    f"{message.timestamp.isoformat(timespec='seconds')} `{message.uuid}`"
                )


def render_tool_use(
    content: AssistantContent, tool_result: ToolResult | None, expanded: bool
) -> None:
    match content.name:
        case "Bash":
            st.code(
                content.input["command"],
                language="bash",
            )
        case "BashOutput":
            pass  # TODO
        case "Edit":
            with st.expander(f"`{content.input['file_path']}`", expanded=expanded):
                st.markdown("**old_string**")
                st.code(content.input["old_string"])
                st.markdown("**new_string**")
                st.code(content.input["new_string"])
        case "Glob":
            pass
        case "Grep":
            pass
        case "LS":
            pass
        case "MultiEdit":
            with st.expander(f"`{content.input['file_path']}`", expanded=expanded):
                for edit in cast(list[Dict[str, Any]], content.input["edits"]):
                    with st.container(border=True):
                        st.markdown("**old_string**")
                        st.code(edit["old_string"])
                        st.markdown("**new_string**")
                        st.code(edit["new_string"])
        case "Read":
            pass
        case "Task":
            st.markdown(content.input["prompt"])
        case "Write":
            with st.expander(f"`{content.input['file_path']}`", expanded=expanded):
                st.code(f"`{content.input['content']}`")
        case "TodoWrite":
            todos = []
            for todo in cast(list[Dict[str, Any]], content.input["todos"]):
                match todo["status"]:
                    case "completed":
                        status = "✅"
                    case "in_progress":
                        status = "🔄"
                    case "pending":
                        status = "📝"
                    case _:
                        status = "❓"
                todos.append(f"- {status} {todo['content']}")
            st.markdown("\n".join(todos))
        case "WebFetch":
            st.markdown(f"`{content.input['url']}`")
            st.markdown(content.input["prompt"])
        case _:
            st.json(content.input)
    if tool_result:
        match content.name:
            case "Bash":
                with st.expander("実行結果", expanded=expanded):
                    st.code(
                        tool_result.content,
                        language="bash",
                    )
            case "BashOutput":
                pass  # TODO
            case "Edit":
                pass
            case "Glob":
                with st.expander(f"`{content.input['pattern']}`", expanded=expanded):
                    st.code(tool_result.content)
            case "Grep":
                with st.expander(f"`{content.input['pattern']}`", expanded=expanded):
                    st.code(tool_result.content)
            case "LS":
                with st.expander(f"`{content.input['path']}`", expanded=expanded):
                    st.code(tool_result.content)
            case "MultiEdit":
                pass
            case "Read":
                with st.expander(f"`{content.input['file_path']}`", expanded=expanded):
                    st.code(tool_result.content)
            case "Task":
                with st.expander("実行結果", expanded=expanded):
                    for c in cast(list[Dict[str, Any]], tool_result.content):
                        match c["type"]:
                            case "text":
                                st.markdown(c["text"])
                            case _:
                                st.json(c)
            case "TodoWrite":
                pass
            case "Write":
                pass
            case "WebFetch":
                with st.expander("実行結果", expanded=expanded):
                    st.markdown(tool_result.content)
            case _:
                with st.container(border=True):
                    st.json(tool_result)


def main() -> None:
    session_manager = SessionManager.load_sessions(settings.projects_dir)

    selected_session_id = st.query_params.get("session_id", "").strip()
    selected_session = None
    if selected_session_id:
        selected_session = session_manager.find_session(selected_session_id)
        if not selected_session:
            st.warning(f"{selected_session_id} は存在しません。")
            selected_session_id = ""
    else:
        st.header("Claude Code Logs Viewer")
        st.markdown(
            "\n".join(
                [f"- **セッションログの格納ディレクトリ:** `{settings.projects_dir}`"]
            )
        )

    with st.sidebar:
        if (
            st.button("Claude Code Logs Viewer", type="tertiary")
            and "session_id" in st.query_params
        ):
            del st.query_params["session_id"]
            st.rerun()
            return

        projects = session_manager.list_sessions_group_by_project()
        for index, (project_name, sessions) in enumerate(projects.items()):
            if selected_session_id:
                expanded = any(
                    [
                        session
                        for session in sessions
                        if session.session_id == selected_session_id
                    ]
                )
            else:
                expanded = index == 0
            with st.expander(f"`{project_name}`", expanded=expanded):
                for session in sessions:
                    if st.button(
                        label=f"`{session.session_id}` ({session.update_time.strftime('%m/%d %H:%M')})",
                        key=session.session_id,
                        disabled=session.session_id == selected_session_id,
                    ):
                        st.query_params["session_id"] = session.session_id
                        st.rerun()
                        return

    if selected_session:
        message_manager = selected_session.load_messages()
        st.markdown(
            "\n".join(
                [
                    f"- **プロジェクト:** `{selected_session.project_name}`",
                    f"- **セッション:** `{selected_session.session_id}`",
                    f"- **更新日時:** {selected_session.update_time.isoformat(timespec='seconds')}",
                    f"- **メッセージ数:** {message_manager.count()}",
                ]
            )
        )
        expanded = True
        _, col1, col2 = st.columns([14, 1, 1])
        with col1:
            if st.button("", icon="➕", help="すべて開く", width="stretch"):
                expanded = True
        with col2:
            if st.button("", icon="➖", help="すべて閉じる", width="stretch"):
                expanded = False
        for message in message_manager.messages:
            render_message(message_manager, message, expanded)


if __name__ == "__main__":
    main()
