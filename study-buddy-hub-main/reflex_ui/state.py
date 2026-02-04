"""Reflex `State`-style placeholder that imports simple functions.

This file is a scaffold showing how Reflex server actions could call the
plain Python functions in `simple_app.py`. It is written so beginners can
understand the flow: UI calls state methods which call application logic.
"""
from dataclasses import dataclass
from typing import Optional, Dict

import simple_app


@dataclass
class UIState:
    """Very small state object to demonstrate calls.

    In a real Reflex app, you'd subclass `rx.State` and use server
    actions. Here we keep it simple and synchronous for demonstration.
    """
    current_user_id: Optional[str] = None

    def signup(self, username: str, email: str, password: str) -> str:
        user_id = simple_app.create_user(username, email, password)
        self.current_user_id = user_id
        return user_id

    def login(self, email: str, password: str) -> Optional[str]:
        uid = simple_app.check_login(email, password)
        if uid:
            self.current_user_id = uid
        return uid

    def add_goal(self, title: str, description: str = "") -> Dict:
        if not self.current_user_id:
            raise RuntimeError("Not logged in")
        return simple_app.add_goal(self.current_user_id, title, description)

    def get_stats(self) -> Dict:
        if not self.current_user_id:
            return {}
        return simple_app.get_user_stats(self.current_user_id)
