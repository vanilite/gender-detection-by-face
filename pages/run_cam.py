import streamlit as st
import datetime as dt
import subprocess
import os

st.set_page_config(page_title="UNIQ Visitor Dashboard", layout="wide")

st.title("Run the Camera")

@st.cache_data

def run_cam():
    result = subprocess.run(['python', 'objdetection.py'], capture_output=True, text=True)
    st.write(result.stdout)
    if result.stderr:
        st.error(result.stderr)

# Get the current date
today = dt.datetime.now()
today = today.strftime("%d-%m-%Y")

if st.button('Run Camera'):
    if os.path.exists('stop_flag.txt'):
        os.remove('stop_flag.txt')
    run_cam()
elif st.button('Stop Camera'):
    with open('stop_flag.txt', 'w', encoding='utf-8') as f:
        f.write('Stop')
    st.write('Camera stopped')

st.cache_data.clear()