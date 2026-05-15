import dash
import os
from dash import dcc, html, Input, Output, State, callback_context
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from data_processing import (
    load_and_preprocess_data, 
    compute_statistics, 
    get_funnel_data, 
    get_time_series, 
    get_geo_data, 
    get_behavior_data,
    get_device_browser_data
)

from assets_inlined import LOGO_B64, CSS_INLINED

# Initialize Dash App
app = dash.Dash(__name__, 
                suppress_callback_exceptions=True,
                include_assets_files=True,
                external_scripts=[
                    "https://kit.fontawesome.com/a076d05399.js", # FontAwesome for icons
                ],
                meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}])
app.title = "AI Solutions"
server = app.server

# Authentication Constants
VALID_EMAIL = "khafaphillimon@gmail.com"
VALID_PASSWORD = "Pa553ord"


# Constants
CSV_PATH = os.path.join(os.path.dirname(__file__), "synthetic_web_logs.csv")
THEME_LIGHT = {
    'layout': {
        'plot_bgcolor': '#ffffff',
        'paper_bgcolor': '#ffffff',
        'font': {'color': '#475569', 'family': 'Plus Jakarta Sans, sans-serif'},
        'xaxis': {'gridcolor': '#f1f5f9', 'zeroline': False, 'showline': True, 'linecolor': '#e2e8f0'},
        'yaxis': {'gridcolor': '#f1f5f9', 'zeroline': False, 'showline': True, 'linecolor': '#e2e8f0'},
    }
}

# Pre-load data for initial sizing
FULL_DF = load_and_preprocess_data(CSV_PATH)

# --- Components ---

def make_kpi_card(label, value, id):
    return html.Div([
        html.Div(label, className="kpi-label"),
        html.Div(value, className="kpi-value", id=id)
    ], className="card kpi-card")

def make_chart_card(title, chart_id, className=""):
    return html.Div([
        html.H3(title, style={"fontSize": "1rem", "marginBottom": "1rem", "color": "#94a3b8"}),
        dcc.Loading(
            dcc.Graph(id=chart_id, config={'displayModeBar': False}, style={"height": "350px"}),
            type="dot", color="#008de4"
        )
    ], className=f"card {className}")

# --- Layout Components ---

def get_header(active_tab):
    return html.Div([
        html.Div([
            html.Div([
                html.Img(src=f"data:image/png;base64,{LOGO_B64}", className="header-logo"),
                html.Span("AI Solutions", style={"fontWeight": "800", "color": "#0f172a"}),
            ], className="header-brand", style={"marginLeft": "1rem", "display": "flex", "alignItems": "center"})
        ], style={"display": "flex", "alignItems": "center"}),
        html.Div([
            html.Button("Overview", id="btn-overview", className=f"nav-item {'active' if active_tab == 'overview' else ''}"),
            html.Button("Geographic", id="btn-geo", className=f"nav-item {'active' if active_tab == 'geo' else ''}"),
            html.Button("Technology", id="btn-tech", className=f"nav-item {'active' if active_tab == 'tech' else ''}"),
            html.Button("Data Explorer", id="btn-data", className=f"nav-item {'active' if active_tab == 'data' else ''}"),
            html.Button("Logout", id="btn-logout", className="nav-item btn-logout")
        ], className="nav-tabs")
    ], className="top-header")

def get_sidebar():
    return html.Div([
        html.Div("Analysis Filters", className="sidebar-header"),
        
        html.Div([
            html.Label("Country Origin", className="filter-label"),
            dcc.Dropdown(
                id="filter-country",
                options=[{"label": c, "value": c} for c in sorted(FULL_DF['country'].unique())],
                placeholder="Global View",
                className="custom-dropdown"
            ),
        ], className="filter-group"),

        html.Div([
            html.Label("Request Type", className="filter-label"),
            dcc.Dropdown(
                id="filter-type",
                options=[{"label": t.replace('_', ' ').title(), "value": t} for t in FULL_DF['request_type'].unique()],
                placeholder="All Actions"
            ),
        ], className="filter-group"),

        html.Div([
            html.Label("Device Segment", className="filter-label"),
            dcc.Dropdown(
                id="filter-device",
                options=[{"label": d, "value": d} for d in FULL_DF['device_type'].unique()],
                placeholder="All Devices"
            ),
        ], className="filter-group"),

        html.Div([
            html.Label("Browser Segment", className="filter-label"),
            dcc.Dropdown(
                id="filter-browser",
                options=[{"label": b, "value": b} for b in FULL_DF['browser'].unique()],
                placeholder="All Browsers"
            ),
        ], className="filter-group"),

        # Persistent Pagination Controls (Hidden when not in Data tab)
        html.Div([
            html.Div("Explorer Controls", className="sidebar-header", style={"marginTop": "2rem"}),
            html.Div(id="pagination-info", style={"fontSize": "0.75rem", "color": "#94a3b8", "marginBottom": "1rem"}),
            html.Div([
                html.Button("← Prev", id="btn-prev", className="nav-item", style={"flex": "1", "padding": "0.5rem"}),
                html.Button("Next →", id="btn-next", className="nav-item", style={"flex": "1", "padding": "0.5rem", "marginLeft": "8px"}),
            ], style={"display": "flex"})
        ], id="explorer-controls-sidebar", style={"display": "none"})

    ], id="sidebar-nav", className="sidebar-container")

# --- Page Layouts ---

def layout_overview():
    return html.Div([
        html.Div([
            html.Div([
                html.Div("Total Traffic", className="kpi-card-title"),
                html.Div(id="kpi-total", className="kpi-card-value")
            ], className="kpi-card bg-blue"),
            html.Div([
                html.Div("Job Applications", className="kpi-card-title"),
                html.Div(id="kpi-jobs", className="kpi-card-value")
            ], className="kpi-card bg-green"),
            html.Div([
                html.Div("Demo Requests", className="kpi-card-title"),
                html.Div(id="kpi-demos", className="kpi-card-value")
            ], className="kpi-card bg-red"),
            html.Div([
                html.Div("Success vs Failure", className="kpi-card-title"),
                html.Div(id="kpi-health", className="kpi-card-value")
            ], className="kpi-card bg-purple"),
        ], className="kpi-grid", style={"gridTemplateColumns": "repeat(4, 1fr)"}),

        html.Div([
            html.Div([
                html.Div([
                    html.Div("Traffic Velocity per Hour", className="card-title"),
                    html.Div("Real-time Trends", className="chart-badge")
                ], className="card-header"),
                dcc.Loading(dcc.Graph(id="chart-trends", style={"height": "350px"}), type="dot", color="#008de4")
            ], className="card"),
            
            html.Div([
                html.Div([
                    html.Div("Action Intensity Breakdown", className="card-title"),
                    html.Div("User Behavior", className="chart-badge")
                ], className="card-header"),
                dcc.Loading(dcc.Graph(id="chart-behavior", style={"height": "350px"}), type="dot", color="#008de4")
            ], className="card"),
        ], className="grid-cols-2", style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "1.5rem"}),

        html.Div([
            html.Div([
                html.Div([
                    html.Div("Regional Traffic Leaders", className="card-title"),
                    html.Div("Top 10 Countries", className="chart-badge")
                ], className="card-header"),
                dcc.Loading(dcc.Graph(id="chart-top-countries", style={"height": "300px"}), type="dot", color="#008de4")
            ], className="card"),
            
            html.Div([
                html.Div([
                    html.Div("Response Health Status", className="card-title"),
                    html.Div("HTTP Codes", className="chart-badge")
                ], className="card-header"),
                dcc.Loading(dcc.Graph(id="chart-status-codes", style={"height": "300px"}), type="dot", color="#008de4")
            ], className="card"),
        ], className="grid-cols-2", style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "1.5rem"}),

        html.Div([
            html.Div([
                html.Div([
                    html.Div("Request Distribution Intensity", className="card-title"),
                    html.Div("Scatterplot Analysis", className="chart-badge")
                ], className="card-header"),
                dcc.Loading(dcc.Graph(id="chart-scatter", style={"height": "400px"}), type="dot", color="#008de4")
            ], className="card")
        ], style={"marginTop": "1.5rem"}),
    ])

def layout_geo():
    return html.Div([
        html.Div([
            html.Div([
                html.Div("Global Request Distribution", className="card-title"),
                html.Div("Heatmap", className="chart-badge")
            ], className="card-header"),
            dcc.Loading(dcc.Graph(id="chart-geo-main", style={"height": "600px"}), type="dot", color="#008de4")
        ], className="card")
    ])

def layout_tech():
    return html.Div([
        html.Div([
            html.Div([
                html.Div("Device Segment Performance", className="card-title"),
                html.Div("Hardware distribution", className="chart-badge")
            ], className="card-header"),
            dcc.Loading(dcc.Graph(id="chart-tech-device", style={"height": "350px"}), type="dot", color="#008de4")
        ], className="card"),
        html.Div([
            html.Div([
                html.Div("Browser Engine Usage", className="card-title"),
                html.Div("Software distribution", className="chart-badge")
            ], className="card-header"),
            dcc.Loading(dcc.Graph(id="chart-tech-browser", style={"height": "350px"}), type="dot", color="#008de4")
        ], className="card")
    ], className="grid-row")

def layout_data():
    return html.Div([
        html.Div([
            html.Div([
                html.Div([
                    html.Div("Raw Log Inspector", className="card-title"),
                    html.Div("Interactive Dataset", className="chart-badge")
                ], className="card-header"),
                
                html.Div(id="data-table-container")
            ])
        ], className="card")
    ])

# --- Main App Orchestration ---

app.index_string = f'''
<!DOCTYPE html>
<html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <style>
        {CSS_INLINED}
        </style>
    </head>
    <body>
        {{%app_entry%}}
        <footer>
            {{%config%}}
            {{%scripts%}}
            {{%renderer%}}
        </footer>
    </body>
</html>
'''

app.layout = html.Div([
    dcc.Store(id="auth-store", storage_type="session", data={"logged_in": False}),
    html.Div(id="page-container")
])

def layout_login(error=False):
    return html.Div([
        html.Div([
            html.Img(src=f"data:image/png;base64,{LOGO_B64}", className="login-logo"),
            html.Div([
                html.H1("Welcome Back"),
                html.P("Log in to access your analytics dashboard")
            ], className="login-header"),
            
            html.Div([
                html.Div("Invalid email or password. Please try again.", 
                         id="login-error-msg", 
                         className="login-error", 
                         style={"display": "block" if error else "none"}),
                
                html.Div([
                    html.Label("Email Address"),
                    dcc.Input(id="login-email", type="email", placeholder="name@company.com", className="login-input")
                ], className="input-group"),
                
                html.Div([
                    html.Label("Password"),
                    dcc.Input(id="login-password", type="password", placeholder="••••••••", className="login-input")
                ], className="input-group"),
                
                html.Button("Sign In", id="btn-login", n_clicks=0, className="login-button")
            ], className="login-form")
        ], className="login-box")
    ], className="login-container")

def layout_dashboard():
    return html.Div([
        dcc.Store(id="active-tab", data="overview"),
        dcc.Store(id="current-page", data=0),
        
        # Static Navigation (Always present)
        html.Div(id="header-placeholder"), 
        get_sidebar(),
        
        # All Page Layouts (Hidden/Shown via CSS)
        html.Div([
            html.Div(layout_overview(), id="tab-overview-content", style={"display": "block"}),
            html.Div(layout_geo(), id="tab-geo-content", style={"display": "none"}),
            html.Div(layout_tech(), id="tab-tech-content", style={"display": "none"}),
            html.Div(layout_data(), id="tab-data-content", style={"display": "none"}),
        ], id="tab-content", className="main-content")
    ])

# Validation layout to prevent "nonexistent object" errors on startup
app.validation_layout = html.Div([
    app.layout,
    layout_login(),
    layout_dashboard()
])

# --- Authentication Callbacks ---
@app.callback(
    Output("auth-store", "data", allow_duplicate=True),
    Output("login-error-msg", "style", allow_duplicate=True),
    Input("btn-login", "n_clicks"),
    State("login-email", "value"),
    State("login-password", "value"),
    prevent_initial_call=True
)
def handle_login(n_login, email, password):
    if n_login:
        if email == VALID_EMAIL and password == VALID_PASSWORD:
            return {"logged_in": True}, {"display": "none"}
        else:
            return {"logged_in": False}, {"display": "block"}
    return dash.no_update, dash.no_update

@app.callback(
    Output("auth-store", "data", allow_duplicate=True),
    Input("btn-logout", "n_clicks"),
    prevent_initial_call=True
)
def handle_logout(n_logout):
    if n_logout:
        return {"logged_in": False}
    return dash.no_update


# --- Page Routing Callback ---
@app.callback(
    Output("page-container", "children"),
    Input("auth-store", "data")
)
def render_page(auth_data):
    if auth_data and auth_data.get("logged_in"):
        return layout_dashboard()
    return layout_login()

# Initialize Header content
@app.callback(
    Output("header-placeholder", "children"),
    Input("active-tab", "data")
)
def update_header(active_tab):
    return get_header(active_tab)

@app.callback(
    Output("active-tab", "data"),
    Input("btn-overview", "n_clicks"),
    Input("btn-geo", "n_clicks"),
    Input("btn-tech", "n_clicks"),
    Input("btn-data", "n_clicks"),
    prevent_initial_call=True
)
def update_tab(*args):
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update
    button_id = ctx.triggered[0]["prop_id"].split(".")[0]
    return button_id.replace("btn-", "")

@app.callback(
    Output("explorer-controls-sidebar", "style"),
    Input("active-tab", "data")
)
def toggle_explorer_controls(active_tab):
    if active_tab == "data":
        return {"display": "block"}
    return {"display": "none"}

@app.callback(
    Output("current-page", "data"),
    Input("btn-prev", "n_clicks"),
    Input("btn-next", "n_clicks"),
    Input("filter-country", "value"),
    Input("filter-type", "value"),
    Input("filter-device", "value"),
    Input("filter-browser", "value"),
    State("current-page", "data"),
    prevent_initial_call=True
)
def update_page(n_prev, n_next, c, t, d, b, current):
    ctx = dash.callback_context
    if not ctx.triggered:
        return 0
    trigger = ctx.triggered[0]["prop_id"].split(".")[0]
    
    if trigger in ["filter-country", "filter-type", "filter-device", "filter-browser"]:
        return 0
    
    if trigger == "btn-prev":
        return max(0, current - 1)
    if trigger == "btn-next":
        return current + 1
    return 0

@app.callback(
    Output("tab-overview-content", "style"),
    Output("tab-geo-content", "style"),
    Output("tab-tech-content", "style"),
    Output("tab-data-content", "style"),
    Input("active-tab", "data")
)
def update_tab_visibility(active_tab):
    styles = [{"display": "none"}] * 4
    if active_tab == "overview": styles[0] = {"display": "block"}
    elif active_tab == "geo": styles[1] = {"display": "block"}
    elif active_tab == "tech": styles[2] = {"display": "block"}
    elif active_tab == "data": styles[3] = {"display": "block"}
    return styles

# --- Analysis Callbacks ---

@app.callback(
    Output("kpi-total", "children"),
    Output("kpi-jobs", "children"),
    Output("kpi-demos", "children"),
    Output("kpi-health", "children"),
    Output("chart-trends", "figure"),
    Output("chart-behavior", "figure"),
    Output("chart-top-countries", "figure"),
    Output("chart-status-codes", "figure"),
    Output("chart-scatter", "figure"),
    Input("filter-country", "value"),
    Input("filter-type", "value"),
    Input("filter-device", "value"),
    Input("filter-browser", "value"),
    Input("active-tab", "data")
)
def update_overview(country, rtype, device, browser, tab):
    if tab != "overview": return [dash.no_update] * 9
    
    dff = FULL_DF
    if country: dff = dff[dff['country'] == country]
    if rtype: dff = dff[dff['request_type'] == rtype]
    if device: dff = dff[dff['device_type'] == device]
    if browser: dff = dff[dff['browser'] == browser]
    
    stats = compute_statistics(dff)
    
    # 1. Trends
    trends_df = get_time_series(dff)
    trends_df.columns = ['hour', 'Requests']
    fig_trends = px.line(trends_df, x='hour', y='Requests', markers=True)
    fig_trends.update_traces(line_color='#008de4', fill='tozeroy', fillcolor='rgba(0, 141, 228, 0.05)', line_width=2, marker=dict(size=6, line=dict(width=1, color='#fff')))
    fig_trends.update_layout(THEME_LIGHT['layout'], margin=dict(t=10, b=10, l=10, r=10), xaxis_title="Hour", yaxis_title="Total Requests")
    
    # 2. Behavior
    behavior_df = get_behavior_data(dff)
    behavior_df.columns = ['request_type', 'Requests']
    fig_behavior = px.bar(behavior_df, x='Requests', y='request_type', orientation='h', color='Requests', color_continuous_scale='Blues')
    fig_behavior.update_layout(THEME_LIGHT['layout'], margin=dict(t=10, b=10, l=10, r=10), showlegend=False, coloraxis_showscale=False)

    # 3. Top Countries (Bar)
    country_counts = dff['country'].value_counts().head(10).reset_index()
    country_counts.columns = ['country', 'Requests']
    fig_countries = px.bar(country_counts, x='country', y='Requests', color='Requests', color_continuous_scale='Blues')
    fig_countries.update_layout(THEME_LIGHT['layout'], margin=dict(t=10, b=10, l=10, r=10), showlegend=False, coloraxis_showscale=False)

    # 4. Status Codes (Pie)
    status_counts = dff['status_code'].value_counts().reset_index()
    status_counts.columns = ['status_code', 'Requests']

    status_counts['status_code'] = status_counts['status_code'].astype(str)
    fig_status = px.pie(status_counts, values='Requests', names='status_code', hole=0.5, color_discrete_sequence=['#008de4', '#64748b', '#10b981', '#ef4444'])

    fig_status.update_layout(THEME_LIGHT['layout'], margin=dict(t=20, b=20, l=20, r=20))
    
    # 5. Scatterplot (Use WebGL for performance if many points)
    scatter_df = dff.groupby(['hour', 'status_code']).size().reset_index(name='Requests')
    scatter_df['status_code'] = scatter_df['status_code'].astype(str)
    fig_scatter = px.scatter(scatter_df, x="hour", y="status_code", size="Requests", color="status_code",
                             hover_name="status_code", size_max=20, 
                             color_discrete_sequence=['#008de4', '#64748b', '#10b981', '#ef4444'],
                             render_mode='webgl') # Enable WebGL for performance
    fig_scatter.update_layout(THEME_LIGHT['layout'], margin=dict(t=30, b=30, l=30, r=30), xaxis_title="Hour", yaxis_title="Status Code")

    return (
        f"{stats['total_requests']:,}",
        f"{stats['job_apps']:,}",
        f"{stats['demo_requests']:,}",
        f"{stats['successes']:,} vs {stats['failures']:,}",
        fig_trends, fig_behavior, fig_countries, fig_status, fig_scatter
    )

@app.callback(
    Output("chart-geo-main", "figure"),
    Input("filter-country", "value"),
    Input("filter-type", "value"),
    Input("filter-device", "value"),
    Input("filter-browser", "value"),
    Input("active-tab", "data")
)
def update_geo(country, rtype, device, browser, tab):
    if tab != "geo": return dash.no_update
    
    dff = FULL_DF
    if country: dff = dff[dff['country'] == country]
    if rtype: dff = dff[dff['request_type'] == rtype]
    if device: dff = dff[dff['device_type'] == device]
    if browser: dff = dff[dff['browser'] == browser]
    
    geo_df = get_geo_data(dff)
    geo_df.columns = ['country', 'Requests']
    fig_geo = px.choropleth(geo_df, locations="country", locationmode='country names', color="Requests", color_continuous_scale="Blues")
    fig_geo.update_layout(THEME_LIGHT['layout'], margin=dict(t=0, b=0, l=0, r=0), geo=dict(bgcolor='rgba(0,0,0,0)', showframe=False, showcoastlines=True, coastlinecolor='#e2e8f0', lakecolor='#f8fafc'))
    
    return fig_geo

@app.callback(
    Output("chart-tech-device", "figure"),
    Output("chart-tech-browser", "figure"),
    Input("filter-country", "value"),
    Input("filter-type", "value"),
    Input("filter-device", "value"),
    Input("filter-browser", "value"),
    Input("active-tab", "data")
)
def update_tech(country, rtype, device, browser, tab):
    if tab != "tech": return dash.no_update, dash.no_update
    
    dff = FULL_DF
    if country: dff = dff[dff['country'] == country]
    if rtype: dff = dff[dff['request_type'] == rtype]
    if device: dff = dff[dff['device_type'] == device]
    if browser: dff = dff[dff['browser'] == browser]
    
    dev_df, brow_df = get_device_browser_data(dff)
    dev_df.columns = ['device_type', 'Requests']
    brow_df.columns = ['browser', 'Requests']
    fig_device = px.pie(dev_df, values='Requests', names='device_type', hole=0.5, color_discrete_sequence=['#008de4', '#64748b', '#94a3b8'])
    fig_browser = px.pie(brow_df, values='Requests', names='browser', hole=0.5, color_discrete_sequence=['#008de4', '#64748b', '#94a3b8', '#cbd5e1'])
    
    fig_device.update_layout(THEME_LIGHT['layout'], margin=dict(t=20, b=20, l=20, r=20))
    fig_browser.update_layout(THEME_LIGHT['layout'], margin=dict(t=20, b=20, l=20, r=20))
    
    return fig_device, fig_browser

@app.callback(
    Output("data-table-container", "children"),
    Output("pagination-info", "children"),
    Input("filter-country", "value"),
    Input("filter-type", "value"),
    Input("filter-device", "value"),
    Input("filter-browser", "value"),
    Input("active-tab", "data"),
    Input("current-page", "data")
)
def update_data(country, rtype, device, browser, tab, page):
    if tab != "data": return dash.no_update, dash.no_update
    
    dff = FULL_DF
    if country: dff = dff[dff['country'] == country]
    if rtype: dff = dff[dff['request_type'] == rtype]
    if device: dff = dff[dff['device_type'] == device]
    if browser: dff = dff[dff['browser'] == browser]
    
    total_rows = len(dff)
    rows_per_page = 100
    start = page * rows_per_page
    end = min(start + rows_per_page, total_rows)
    
    cols = ['timestamp', 'ip_address', 'http_method', 'url_requested', 'status_code', 'country', 'device_type', 'browser', 'request_type']
    
    table_header = html.Thead(html.Tr([html.Th(c.replace('_', ' ').title()) for c in cols]))
    
    table_rows = []
    for i in range(start, end):
        row = dff.iloc[i]
        
        # Determine status badge class
        try:
            s_code = int(float(row['status_code']))
        except:
            s_code = 0
            
        s_class = "status-badge "
        if 200 <= s_code < 300: s_class += "status-2xx"
        elif 300 <= s_code < 400: s_class += "status-3xx"
        elif 400 <= s_code < 500: s_class += "status-4xx"
        else: s_class += "status-5xx"
        
        cells = [
            html.Td(row['timestamp'], className="tech-data"),
            html.Td(row['ip_address'], className="tech-data"),
            html.Td(row['http_method']),
            html.Td(row['url_requested'], className="tech-data"),
            html.Td(html.Span(str(s_code), className=s_class)),
            html.Td(row['country']),
            html.Td(row['device_type']),
            html.Td(row['browser']),
            html.Td(row['request_type'])
        ]
        table_rows.append(html.Tr(cells))
    
    table_body = html.Tbody(table_rows)
    
    info_text = f"Showing {start+1:,} - {end:,} of {total_rows:,} entries"
    if total_rows == 0: info_text = "No entries found"
    
    return html.Table([table_header, table_body], className="data-table"), info_text

if __name__ == '__main__':
    app.run(debug=True)
