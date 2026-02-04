"""Very small example components for a Reflex UI.

These are not real Reflex components but demonstrate what the UI code
structure would look like. When converting to Reflex, these functions
become `rx` component functions and call `UIState` actions.
"""
from reflex_ui.state import UIState


def login_page(state: UIState):
    """Pseudo-code example: a Reflex page would render inputs and bind actions.

    For demonstration we provide a simple Python function that runs the
    login flow synchronously.
    """
    email = input("Email: ")
    password = input("Password: ")
    uid = state.login(email, password)
    if uid:
        print("Logged in as user", uid)
    else:
        print("Login failed")


def progress_page(state: UIState):
    stats = state.get_stats()
    print("User stats:", stats)
