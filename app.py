import streamlit as st

import auth

st.set_page_config(page_title="School portal", page_icon="🔐")


def login_page():
    st.title("Log in")
    if notice := st.session_state.pop("notice", None):
        st.info(notice)
    # A form submits both fields together, including browser-autofilled values.
    with st.form("login"):
        email = st.text_input("Email", key="email", autocomplete="email")
        password = st.text_input("Password", type="password", key="password", autocomplete="current-password")
        submitted = st.form_submit_button("Log in", type="primary")
    if submitted:
        try:
            with st.spinner("Logging in"):
                auth.login(email, password)
        except (auth.ConfigError, auth.LoginError) as exc:
            st.error(str(exc))
        else:
            st.rerun()


try:
    auth.get_client()  # show configuration problems immediately
    user = auth.current_user()
except auth.ConfigError as exc:
    st.error(str(exc))
    st.stop()
except auth.LoginError as exc:
    st.error(str(exc))
    st.button("Try again")
    st.button("Log out", on_click=auth.logout)
    st.stop()

if not user:
    st.navigation([st.Page(login_page, title="Log in")], position="hidden").run()
    st.stop()

pages = [st.Page("views/dashboard.py", title="Dashboard", default=True)]
if user["role"] == "admin":
    pages.append(st.Page("views/admin.py", title="Administration"))

with st.sidebar:
    st.write(user["email"])
    st.caption(f"Role: {user['role']}")
    st.button("Log out", on_click=auth.logout)

st.navigation(pages).run()
