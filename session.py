from datetime import datetime


class Session:
    """Represents a user session in the e-commerce system"""

    def __init__(self, session_id: str, customer_id: str, start_time: datetime = None):
        self.session_id = session_id
        self.customer_id = customer_id
        self.start_time = start_time or datetime.now()
        self.end_time = None
        self.is_active = True

    def end_session(self):
        """Mark session as ended"""
        self.end_time = datetime.now()
        self.is_active = False