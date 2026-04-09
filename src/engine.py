import numpy as np
import pandas as pd
from scipy.interpolate import griddata

def calculate_log_returns(df: pd.DataFrame) -> pd.DataFrame:
    return np.log(df / df.shift(1)).dropna()

def get_correlation_matrix(returns_df: pd.DataFrame) -> pd.DataFrame:
    return returns_df.corr()

def calculate_volatility(returns_df: pd.DataFrame) -> pd.Series:
    return returns_df.std() * np.sqrt(252)

def calculate_rolling_correlation(returns_df: pd.DataFrame, base_ticker: str, window: int = 60) -> pd.DataFrame:
    return returns_df.rolling(window=window).corr(returns_df[base_ticker]).dropna()

def prepare_3d_surface(df: pd.DataFrame):
    # Downsampled to 30x30 for faster WebGL rendering
    strikes = np.linspace(df['strike'].min(), df['strike'].max(), 30)
    dtes = np.linspace(df['DTE'].min(), df['DTE'].max(), 30)
    X, Y = np.meshgrid(strikes, dtes)
    Z = griddata((df['strike'], df['DTE']), df['impliedVolatility'], (X, Y), 
                 method='cubic', fill_value=np.nan)
    return X, Y, Z