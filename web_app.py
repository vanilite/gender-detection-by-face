import streamlit as st

dashboard = st.Page(page="./pages/dashboard.py", title="📊 Dashboard")
cam = st.Page(page="./pages/run_cam.py", title="🔴 Run Camera")

pg = st.navigation(pages=[cam, dashboard])
# pg = st.navigation(pages=[cam])

pg.run()