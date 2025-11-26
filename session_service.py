from datetime import datetime
from session import Session


class SessionService:
    """Service for handling user sessions"""

    def __init__(self):
        self.active_sessions = {}

    def create_session(self, customer_id: str) -> Session:
        """Create a new session for customer"""
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{customer_id}"
        session = Session(session_id, customer_id)
        self.active_sessions[session_id] = session
        return session

    def end_session(self, session_id: str):
        """End an active session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            session.end_session()
            del self.active_sessions[session_id]
            return session
        return None

    def get_session(self, session_id: str) -> Session:
        """Get session by ID"""
        return self.active_sessions.get(session_id)