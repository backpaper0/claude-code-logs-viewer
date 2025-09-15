from datetime import datetime
from pathlib import Path
from typing import Dict
from messages import MessageManager
from pydantic import BaseModel
from zoneinfo import ZoneInfo


class SessionInfo(BaseModel):
    session_id: str
    project_name: str
    update_time: datetime
    session_file: Path

    def load_messages(self) -> MessageManager:
        return MessageManager.load_messages(self.session_file)


class SessionManager:
    def __init__(self, sessions: list[SessionInfo]) -> None:
        self.sessions = sessions

    @staticmethod
    def load_sessions(projects_dir: Path) -> "SessionManager":
        sessions: list[SessionInfo] = []
        for session_file in projects_dir.rglob("*.jsonl"):
            session_id = session_file.stem
            project_name = session_file.parent.name
            update_time = datetime.fromtimestamp(
                session_file.stat().st_mtime, ZoneInfo("Asia/Tokyo")
            )
            sessions.append(
                SessionInfo(
                    session_id=session_id,
                    project_name=project_name,
                    update_time=update_time,
                    session_file=session_file,
                )
            )
        sessions = sorted(sessions, key=lambda x: x.update_time, reverse=True)
        return SessionManager(sessions)

    def find_session(self, session_id: str) -> SessionInfo | None:
        for session in self.sessions:
            if session.session_id == session_id:
                return session
        return None

    def list_sessions_group_by_project(self) -> Dict[str, list[SessionInfo]]:
        projects: Dict[str, list[SessionInfo]] = {}
        for session in self.sessions:
            project_name = session.project_name
            if project_name not in projects:
                projects[project_name] = [session]
            else:
                projects[project_name].append(session)
        return projects
