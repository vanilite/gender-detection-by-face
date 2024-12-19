import streamlit as st
import pandas as pd
import datetime as dt
import time as tm
import plotly.express as px
from data.db import get_connection

st.set_page_config(page_title="UNIQ Visitor Dashboard", layout="wide")

st.title("Visitor Analytics")

# Get the current date
today = dt.datetime.now()
today = today.strftime("%d-%m-%Y")

@st.cache_data
def get_data():
    try:
        client = get_connection()
        print("(dashboard) Connected to MongoDB")
        db = client['restaurant']
        collection = db['visitor_data']
        data = list(collection.find())
        data = pd.DataFrame(data)
        return data
    except:
        print("(dashboard) Could not connect to MongoDB")

def dailyChart(title):
    df_line = get_data()
    df_line['gender'] = df_line['gender'].map({'M': 'Laki-laki', 'F': 'Perempuan'})  # Map gender values
    df_line['hari'] = df_line['hari'].map({'Monday': 'Senin', 
                                        'Tuesday': 'Selasa',
                                        'Wednesday': 'Rabu',
                                        'Thursday': 'Kamis',
                                        'Friday': 'Jumat',
                                        'Saturday' : 'Sabtu',
                                        'Sunday' : 'Minggu'
                                        })  # Get the day name
    df_line_grouped = df_line.groupby(['hari', 'gender']).size().reset_index(name='jumlah_pengunjung')
    df_line_total = df_line.groupby('hari').size().reset_index(name='jumlah_pengunjung')
    df_line_total['gender'] = 'Total'
    df_line_combined = pd.concat([df_line_grouped, df_line_total])
    fig = px.line(df_line_combined, x='hari', y='jumlah_pengunjung', color='gender', title=title, markers=True)
    st.write(fig)

def age_distChart(title):
    df_pie = get_data()
    df_pie['age'] = pd.to_numeric(df_pie['age'], errors='coerce')  # Convert to numeric, set errors to NaN
    df_pie = df_pie.dropna(subset=['age'])  # Drop rows with NaN values in 'age'
    bins = [0, 20, 30, 40, 50, 60, 70]
    labels = ['<20', '20-29', '30-39', '40-49', '50-59', '60+']
    df_pie['age_group'] = pd.cut(df_pie['age'], bins=bins, labels=labels, right=False)
    age_dist = df_pie['age_group'].value_counts().sort_index().reset_index()
    age_dist.columns = ['age_group', 'count']
    fig = px.pie(age_dist, values='count', names='age_group', title=title, hole=0.3)
    st.write(fig)

def outletChart(title):
    df_bar = get_data()
    df_bar['gender'] = df_bar['gender'].map({'M': 'Laki-laki', 'F': 'Perempuan'})  # Map gender values
    df_bar_grouped = df_bar.groupby(['outlet', 'gender']).size().reset_index(name='count')
    fig = px.bar(df_bar_grouped, x='outlet', y='count', color='gender', barmode='group', title=title, labels={'outlet': 'Cabang', 'count': 'Jumlah Pengunjung', 'gender': 'Gender'})
    st.write(fig)
    
def timeChart(title):
    df_bar = get_data()
    df_bar['gender'] = df_bar['gender'].map({'M': 'Laki-laki', 'F': 'Perempuan'})  # Map gender values
    df_bar_grouped = df_bar.groupby(['jam_dilayani', 'gender']).size().reset_index(name='count')
    df_bar_total = df_bar.groupby('jam_dilayani').size().reset_index(name='count')
    df_bar_total['gender'] = 'Total'
    df_bar_combined = pd.concat([df_bar_grouped, df_bar_total])
    df_bar_combined['time'] = pd.to_datetime(df_bar_combined['jam_dilayani'], unit='s').dt.strftime('%H:%M:%S')
    fig = px.bar(df_bar_combined, x='time', y='count', color='gender', barmode='group', title=title, labels={'time': 'Jam Dilayani', 'count': 'Jumlah Pengunjung', 'gender': 'Gender'})
    st.write(fig)

# Display the chart
timeChart("Hourly Visitor Distribution")
dailyChart("Daily Visitor Count")
age_distChart("Age Group Distribution")
outletChart("Outlet Visitor")

st.cache_data.clear()
# Refresh the page every 1 seconds
# tm.sleep(1)
# st.rerun()