QuantVision: High-Frequency Correlation & Risk Engine

QuantVision is a quantitative analytics dashboard built to visualize asset relationships, risk profiles, and derivative pricing dynamics in real-time.

Core Features

- Real-Time Data Ingestion: Automated pipeline using yfinance with robust handling for 2026 data schema changes.

- Asset Correlation Matrix: Heatmap visualization of Pearson correlation coefficients across custom ticker lists.

- Dynamic Regime Tracking: 60-day rolling correlation analysis to identify shifting market relationships.

- Risk/Reward Profiling: Annualized volatility vs. return scatter plots to identify the Efficient Frontier.

- 3D Volatility Surface: Advanced derivative pricing visualization using cubic spline interpolation to map Implied Volatility (IV) across strikes and tenors.

Tech Stack

Programming Language: Python

Dashboard: Streamlit

Data Science: NumPy, Pandas, SciPy

Visualization: Plotly (Express & Graph Objects)

API: Yahoo Finance


