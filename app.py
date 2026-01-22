
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Silicon Commodity Risk Platform v9", layout="wide")

@st.cache_data
def load_synthetic():
    np.random.seed(44)
    dates = pd.date_range("2016-01-01","2026-01-01",freq="D")
    price = 2000.0
    prices=[]
    for _ in range(len(dates)):
        price *= 1 + np.random.normal(0.0002,0.01)
        prices.append(price)
    df = pd.DataFrame(index=dates)
    df["Close"]=prices
    df["Open"]=df["Close"].shift(1).fillna(df["Close"])
    df["High"]=df[["Open","Close"]].max(axis=1)*(1+np.random.rand(len(df))*0.01)
    df["Low"]=df[["Open","Close"]].min(axis=1)*(1-np.random.rand(len(df))*0.01)
    df["Volume"]=np.random.randint(800,1500,len(df))
    df["VIX"]=15+np.random.randn(len(df))*3
    df["DXY"]=100+np.random.randn(len(df))*2
    df["Copper"]=4+np.random.randn(len(df))*0.05
    df["SMA20"]=df["Close"].rolling(20).mean()
    df["SMA50"]=df["Close"].rolling(50).mean()
    df["Volatility"]=df["Close"].pct_change().rolling(20).std()
    return df.dropna()

df = load_synthetic()

tabs = st.tabs([
    "Advanced Candlestick","Technical Indicators","Macro Overlay",
    "Correlation Heatmap","Volatility & Volume","Reports"
])

# ---------- Advanced Candlestick ----------
with tabs[0]:
    st.subheader("📊 Multi-Axis Interactive Candlestick")
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.02,
        row_heights=[0.6,0.2,0.2]
    )

    fig.add_trace(go.Candlestick(
        x=df.index, open=df.Open, high=df.High, low=df.Low, close=df.Close,
        name="Silicon Price"
    ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=df.index, y=df.SMA20, name="SMA 20",
        line=dict(color="cyan")
    ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=df.index, y=df.SMA50, name="SMA 50",
        line=dict(color="orange")
    ), row=1, col=1)

    fig.add_trace(go.Bar(
        x=df.index, y=df.Volume, name="Volume",
        marker_color="purple"
    ), row=2, col=1)

    fig.add_trace(go.Scatter(
        x=df.index, y=df.Volatility, name="Volatility",
        line=dict(color="red")
    ), row=3, col=1)

    fig.update_layout(
        height=700,
        xaxis_rangeslider_visible=True,
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------- Technical Indicators ----------
with tabs[1]:
    st.subheader("📈 Technical Indicator Explorer")
    indicator = st.multiselect(
        "Select indicators",
        ["SMA20","SMA50","Volatility"],
        default=["SMA20","SMA50"]
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index,y=df.Close,name="Close",line=dict(color="white")))
    for ind in indicator:
        fig.add_trace(go.Scatter(x=df.index,y=df[ind],name=ind))
    fig.update_layout(template="plotly_dark",height=500)
    st.plotly_chart(fig,use_container_width=True)

# ---------- Macro Overlay ----------
with tabs[2]:
    st.subheader("🌍 Macro Overlay (Dual Axis)")
    macro = st.selectbox("Overlay macro variable",["VIX","DXY","Copper"])
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(x=df.index,y=df.Close,name="Silicon Price"),secondary_y=False)
    fig.add_trace(go.Scatter(x=df.index,y=df[macro],name=macro,line=dict(dash="dot")),secondary_y=True)
    fig.update_layout(template="plotly_dark",height=500)
    st.plotly_chart(fig,use_container_width=True)

# ---------- Correlation Heatmap ----------
with tabs[3]:
    st.subheader("🔥 Rolling Correlation Heatmap")
    corr = df[["Close","VIX","DXY","Copper"]].rolling(90).corr().dropna()
    latest_corr = corr.loc[corr.index.levels[0][-1]]
    fig = go.Figure(data=go.Heatmap(
        z=latest_corr.values,
        x=latest_corr.columns,
        y=latest_corr.index,
        colorscale="RdBu",
        zmid=0
    ))
    fig.update_layout(template="plotly_dark",height=500)
    st.plotly_chart(fig,use_container_width=True)

# ---------- Volatility & Volume ----------
with tabs[4]:
    st.subheader("⚡ Volatility vs Volume Dynamics")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=df.index,y=df.Volume,name="Volume",marker_color="purple"),secondary_y=False)
    fig.add_trace(go.Scatter(x=df.index,y=df.Volatility,name="Volatility",line=dict(color="red")),secondary_y=True)
    fig.update_layout(template="plotly_dark",height=500)
    st.plotly_chart(fig,use_container_width=True)

with tabs[5]:
    st.download_button("Download Dataset",df.to_csv().encode(),"dataset.csv")
