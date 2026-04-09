import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Import our custom engine and data loader functions
from src.data_loader import fetch_stock_data, fetch_volatility_surface
from src.engine import (
    calculate_log_returns, 
    get_correlation_matrix, 
    calculate_volatility, 
    calculate_rolling_correlation,
    prepare_3d_surface
)

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="QuantVision", layout="wide")
st.title("📈 QuantVision: Asset Correlation & Risk Engine")

# --- CACHING DATA LOAD ---
@st.cache_data(ttl=3600)
def load_data(ticker_list):
    return fetch_stock_data(ticker_list)

# --- SIDEBAR CONTROLS ---
st.sidebar.header("Dashboard Controls")
tickers_input = st.sidebar.text_input("Enter Tickers (comma separated)", "AAPL,MSFT,GOOGL,NVDA,TSLA,AMD,META")
tickers = [t.strip().upper() for t in tickers_input.split(",")]

st.sidebar.markdown("---")
base_asset = st.sidebar.selectbox("Base Asset for Analysis", tickers)
rolling_window = st.sidebar.slider("Rolling Window (Days)", min_value=20, max_value=252, value=60, step=10)

# --- MAIN EXECUTION BLOCK ---
if st.sidebar.button("Run Analysis"):
    with st.spinner("Executing Quant Pipeline..."):
        
        # 1. Fetch Data
        raw_data = load_data(tickers)
        
        # 2. Process Core Metrics
        returns = calculate_log_returns(raw_data)
        corr_matrix = get_correlation_matrix(returns)
        
        # ==========================================
        # VISUALIZATION 1: CORRELATION HEATMAP
        # ==========================================
        st.subheader("Asset Correlation Matrix")
        fig_corr = px.imshow(corr_matrix, 
                        text_auto=True, 
                        color_continuous_scale='RdYlGn',
                        aspect="auto")
        st.plotly_chart(fig_corr, use_container_width=True)
        
        # ==========================================
        # VISUALIZATION 2: HISTORICAL PRICES
        # ==========================================
        st.subheader("Historical Adjusted Close")
        st.line_chart(raw_data)

        # ==========================================
        # VISUALIZATION 3: RISK VS RETURN SCATTER
        # ==========================================
        st.subheader("Risk vs. Return Profile (Annualized)")
        annual_returns = returns.mean() * 252 
        annual_volatility = calculate_volatility(returns)
        
        risk_return_df = pd.DataFrame({
            'Return': annual_returns,
            'Risk (Volatility)': annual_volatility,
            'Ticker': annual_volatility.index
        }).reset_index(drop=True)
        
        fig_scatter = px.scatter(risk_return_df, 
                                 x='Risk (Volatility)', 
                                 y='Return', 
                                 text='Ticker',
                                 color='Return',
                                 color_continuous_scale='Viridis',
                                 labels={'Risk (Volatility)': 'Annualized Risk (Volatility)', 
                                         'Return': 'Annualized Expected Return'})
        fig_scatter.update_traces(textposition='top center', marker=dict(size=12))
        st.plotly_chart(fig_scatter, use_container_width=True)

        # ==========================================
        # VISUALIZATION 4: ROLLING CORRELATION
        # ==========================================
        st.subheader(f"Dynamic Relationships: {rolling_window}-Day Rolling Correlation vs {base_asset}")
        rolling_corr_df = calculate_rolling_correlation(returns, base_ticker=base_asset, window=rolling_window)
        assets_to_plot = [t for t in tickers if t != base_asset]
        
        fig_rolling = px.line(rolling_corr_df, 
                              y=assets_to_plot,
                              labels={'value': 'Correlation', 'Date': 'Date', 'variable': 'Ticker'},
                              color_discrete_sequence=px.colors.qualitative.Plotly)
        fig_rolling.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.7)
        st.plotly_chart(fig_rolling, use_container_width=True)

        # ==========================================
        # VISUALIZATION 5: 3D VOLATILITY SURFACE
        # ==========================================
        st.markdown("---")
        st.subheader(f"3D Implied Volatility Surface: {base_asset} (Calls)")
        
        with st.spinner(f"Pulling Options Chain for {base_asset}..."):
            vol_df = fetch_volatility_surface(base_asset)
            
            if not vol_df.empty:
                X, Y, Z = prepare_3d_surface(vol_df)
                fig_3d = go.Figure(data=[go.Surface(
                    z=Z, x=X, y=Y, 
                    colorscale='Plasma',
                    opacity=0.9
                )])
                
                fig_3d.update_layout(
                    scene=dict(
                        xaxis_title='Strike Price ($)',
                        yaxis_title='Days to Expiration (DTE)',
                        zaxis_title='Implied Volatility (IV)',
                        camera=dict(eye=dict(x=1.5, y=1.5, z=0.5))
                    ),
                    margin=dict(l=0, r=0, b=0, t=30),
                    height=700
                )
                st.plotly_chart(fig_3d, use_container_width=True)
            else:
                st.warning(f"No options data available for {base_asset}.")