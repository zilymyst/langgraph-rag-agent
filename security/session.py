"""
Session 管理 - 实现多用户状态隔离和文件隔离
"""
import os
import uuid
import json
from datetime import datetime

SESSIONS_DIR = "sessions"

class Session:
    """一个用户会话"""
    def __init__(self, user_id: str = "default"):
        self.session_id = str(uuid.uuid4())[:8]
        self.user_id = user_id
        self.workspace = os.path.abspath(f"workspace_{user_id}")
        self.created_at = datetime.now().isoformat(timespec="seconds")
        self.state = {
            "task": "",
            "workspace": "",
            "plan": [],
            "current_step": 0,
            "observation": "",
            "result": "",
            "retry_count": 0,
            "history": []
        }

        # 创建用户专属 workspace
        os.makedirs(self.workspace, exist_ok=True)

    def get_workspace(self) -> str:
        return self.workspace

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "workspace": self.workspace,
            "created_at": self.created_at
        }

class SessionManager:
    """管理所有活跃会话"""
    def __init__(self):
        self.sessions = {}  # session_id -> Session

    def create_session(self, user_id: str = "default") -> Session:
        """创建新会话"""
        session = Session(user_id)
        self.sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Session:
        """获取会话"""
        return self.sessions.get(session_id)

    def list_sessions(self) -> list:
        """列出所有会话"""
        return [s.to_dict() for s in self.sessions.values()]

    def close_session(self, session_id: str):
        """关闭会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]