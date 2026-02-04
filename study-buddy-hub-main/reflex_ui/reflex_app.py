"""Minimal Reflex app scaffold.

This file is a starting point for a Reflex frontend that calls the
beginner-friendly functions in `simple_app.py`. It is intentionally small
and documented so you can run and expand it locally after installing
the `reflex` package.

Run locally (after installing requirements):

pip install -r requirements.txt
reflex run -p 3000

Then open http://localhost:3000/ in your browser.

Notes:
- This uses simple server-side calls into `simple_app` for demo purposes.
- For production, move business logic into safe server actions or an API.
"""
try:
    import reflex as rx
except Exception:  # pragma: no cover - reflex may not be installed here
    rx = None

import simple_app


if rx is None:
    # Provide a helpful fallback when Reflex isn't installed in this environment.
    def _noop():
        print("Reflex is not installed. Install with: pip install reflex")

    if __name__ == "__main__":
        _noop()

else:
    class AppState(rx.State):
        username: str = ""
        email: str = ""
        password: str = ""
        current_user_id: str = ""

        def signup(self):
            # Call into the simple_app functions (server-side)
            uid = simple_app.create_user(self.username, self.email, self.password)
            self.current_user_id = uid
            return rx.window_alert(f"Signed up (id={uid})")

        def get_stats(self):
            if not self.current_user_id:
                return {}
            return simple_app.get_user_stats(self.current_user_id)


    def index() -> rx.Component:
        return rx.box(
            rx.heading("Study Buddy — Reflex demo"),
            rx.input(value=AppState.username, on_change=AppState.set_username, placeholder="Username"),
            rx.input(value=AppState.email, on_change=AppState.set_email, placeholder="Email"),
            rx.input(value=AppState.password, on_change=AppState.set_password, placeholder="Password", type_="password"),
            rx.button("Sign up", on_click=AppState.signup),
            rx.div(rx.text(lambda: f"Current user id: {AppState.current_user_id}")),
            rx.div(rx.text(lambda: str(AppState.get_stats()))),
        )

    app = rx.App(state=AppState)
    app.add_page(index, route="/")

    if __name__ == "__main__":
        app.run()
