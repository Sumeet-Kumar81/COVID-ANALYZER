import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import sys

# Guard: ensure the app is run via `streamlit run` so Streamlit's runtime (ScriptRunContext) is available.
# If not, print a helpful message and exit to avoid confusing warnings.
try:
    from streamlit.runtime.scriptrunner import get_script_run_ctx
except Exception:
    def get_script_run_ctx():
        return None

if get_script_run_ctx() is None:
    print("Please run this app with: streamlit run streamlit_app.py")
    sys.exit(1)

st.set_page_config(layout="wide", page_title="COVID-19 Dashboard")
st.title("COVID-19 Time-Series Dashboard")

@st.cache_data
def load_data(path="full_grouped.csv"):
    df = pd.read_csv(path, parse_dates=["Date"] )
    df['Date'] = pd.to_datetime(df['Date'])
    return df

@st.cache_data
def prepare_ts(df, country=None, start_date=None, end_date=None):
    if country:
        d = df[df['Country/Region'] == country].copy()
    else:
        d = df.copy()
    if start_date:
        d = d[d['Date'] >= pd.to_datetime(start_date)]
    if end_date:
        d = d[d['Date'] <= pd.to_datetime(end_date)]

    cols = ['Confirmed','Deaths','Recovered','Active','New cases','New deaths','New recovered']
    for c in cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce').fillna(0)
        else:
            d[c] = 0

    # aggregate by date
    d = d.groupby('Date', as_index=False)[cols].sum()
    d['recovery_rate'] = d['Recovered'] / d['Confirmed'].replace(0, pd.NA)
    d['death_ratio'] = d['Deaths'] / d['Confirmed'].replace(0, pd.NA)
    d = d.set_index('Date').sort_index()
    d['new_cases_7d'] = d['New cases'].rolling(7, min_periods=1).mean()
    d['new_deaths_7d'] = d['New deaths'].rolling(7, min_periods=1).mean()
    d['new_recovered_7d'] = d['New recovered'].rolling(7, min_periods=1).mean()
    return d.reset_index()

# Load data
with st.spinner('Loading data...'):
    df = load_data()

# Sidebar controls
st.sidebar.header('Controls')
all_countries = sorted(df['Country/Region'].unique())
selected_countries = st.sidebar.multiselect('Select countries (up to 8)', options=all_countries, default=['US','India','Brazil'])

min_date = df['Date'].min().date()
max_date = df['Date'].max().date()
# `st.date_input` may return a single date or a (start, end) tuple depending on the dataset
date_input_val = st.sidebar.date_input('Date range', value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(date_input_val, (tuple, list)):
    start_date, end_date = date_input_val
else:
    # single date returned — use it for both start and end
    start_date = end_date = date_input_val

normalize = st.sidebar.checkbox('Normalize per 100k population', value=True)

# population (approx 2020 estimates) - extend as needed
population = {
    'US': 331002651,
    'India': 1380004385,
    'Brazil': 212559417,
}

tick_choice = st.sidebar.selectbox('X-axis ticks', ['Monthly','Quarterly','Semi-Annual'], index=1)
_tick_map = {'Monthly':'M1','Quarterly':'M3','Semi-Annual':'M6'}
dtick = _tick_map[tick_choice]

st.markdown('''
**How to use**: select countries and date range, toggle normalization per 100k to compare countries fairly.
''')

# Main: comparison plot
st.subheader('Comparison — 7-day average new cases')
fig = go.Figure()
for c in selected_countries:
    ts = prepare_ts(df, c, start_date=start_date, end_date=end_date)
    y = ts['new_cases_7d']
    if normalize:
        if c in population:
            y = y / (population[c] / 100_000)
        else:
            st.warning(f'No population available for {c}; showing absolute counts.')
    fig.add_trace(go.Scatter(x=ts['Date'], y=y, mode='lines', name=c, line=dict(width=2)))

ylabel = 'New cases (7-day avg)'
if normalize:
    ylabel += ' per 100k'

fig.update_layout(xaxis=dict(title='Date', tickformat='%b %Y', tickangle=-45, dtick=dtick, nticks=20),
                  yaxis=dict(title=ylabel), hovermode='x unified', title='7-day avg new cases')

# Use the new `width` argument as `use_container_width` is deprecated
st.plotly_chart(fig, width='stretch')

# Download button (HTML)
html = fig.to_html(include_plotlyjs='cdn')
st.download_button('Download interactive plot (HTML)', data=html, file_name='multi_country_plot.html', mime='text/html')

# Show metrics for selected countries (latest values)
st.subheader('Latest metrics')
cols = st.columns(len(selected_countries))
for i, c in enumerate(selected_countries):
    ts = prepare_ts(df, c, start_date=start_date, end_date=end_date)
    latest = ts.iloc[-1] if not ts.empty else None
    if latest is not None:
        if normalize and c in population:
            cases_val = latest['new_cases_7d'] / (population[c] / 100_000)
            metric_label = 'New cases (7d avg) per 100k'
        else:
            cases_val = latest['new_cases_7d']
            metric_label = 'New cases (7d avg)'
        cols[i].metric(label=f"{c} — {metric_label}", value=f"{cases_val:,.1f}")
        cols[i].metric(label='Recovery rate (%)', value=f"{latest['recovery_rate']*100:.2f}%")
        cols[i].metric(label='Death ratio (%)', value=f"{latest['death_ratio']*100:.2f}%")
    else:
        cols[i].write('No data for range')

st.markdown('---')
st.caption('Streamlit app generated by GitHub Copilot')
