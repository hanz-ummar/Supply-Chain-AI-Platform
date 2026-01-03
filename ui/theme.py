"""
Supply Chain AI Platform - Streamlit Theme & Styling
=====================================================
Custom CSS and theme configuration for premium UI.
"""

# Premium Dark Theme CSS
CUSTOM_CSS = """
<style>
/* ============================================
   Supply Chain AI Platform - Premium Dark Theme
   ============================================ */

/* Import Google Font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Root Variables */
:root {
    --primary-color: #6366f1;
    --primary-hover: #818cf8;
    --secondary-color: #22d3ee;
    --success-color: #10b981;
    --warning-color: #f59e0b;
    --danger-color: #ef4444;
    --bg-dark: #0f172a;
    --bg-card: #1e293b;
    --bg-card-hover: #334155;
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
    --border-color: #334155;
    --gradient-primary: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    --gradient-success: linear-gradient(135deg, #10b981 0%, #22d3ee 100%);
    --shadow-glow: 0 0 20px rgba(99, 102, 241, 0.3);
}

/* Global Styles */
.stApp {
    background: var(--bg-dark);
    font-family: 'Inter', sans-serif;
}

/* Main Content Area */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* Headers - HIGH VISIBILITY */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif;
    font-weight: 700 !important;
    color: #ffffff !important; /* Pure white */
    margin-bottom: 0.75rem !important;
    letter-spacing: -0.02em;
}

h1 {
    font-size: 2.25rem;
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.5rem;
}

h2, h3 {
    color: #f8fafc !important; /* Bright white */
}

/* Ensure chart titles are visible */
.js-plotly-plot .plotly .gtitle {
    fill: #f8fafc !important;
    color: #f8fafc !important;
}

.js-plotly-plot .plotly .xtitle, .js-plotly-plot .plotly .ytitle {
    fill: #cbd5e1 !important;
    color: #cbd5e1 !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #0f172a;
    background-image: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
    border-right: 1px solid var(--border-color);
}

[data-testid="stSidebar"] section {
    background: transparent;
}

[data-testid="stSidebar"] .stMarkdown h1 {
    font-size: 1.5rem;
    text-align: center;
    padding: 1rem 0;
    border-bottom: 1px solid var(--border-color);
    margin-bottom: 1.5rem;
    color: #f8fafc;
}

[data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label {
    color: #cbd5e1 !important; /* Lighter text for sidebar visibility */
}

/* Sidebar Inputs (Selectbox, Text Input) - FORCE DARK */
[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    border-color: #334155 !important;
    color: #f8fafc !important;
}

[data-testid="stSidebar"] div[data-baseweb="select"] span {
    color: #f8fafc !important;
}

/* Fix for the dropdown menu items when opened */
ul[data-baseweb="menu"] {
    background-color: #1e293b !important;
    border: 1px solid #334155 !important;
}

li[data-baseweb="option"] {
    color: #e2e8f0 !important;
}

/* Chat Input in Sidebar */
[data-testid="stSidebar"] .stChatInput textarea {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border: 1px solid #334155 !important;
}

/* Sidebar File Uploader - FORCE DARK */
[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    background-color: #1e293b !important; /* Make the whole dropzone dark */
    border: 1px dashed #475569 !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] div {
    background-color: transparent !important; /* Remove inner white backgrounds */
    color: #cbd5e1 !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] small {
    color: #94a3b8 !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background-color: #334155 !important;
    color: #f8fafc !important;
    border: 1px solid #475569 !important;
}

/* Chat Messages in Sidebar */
[data-testid="stSidebar"] .stChatMessage {
    background-color: transparent !important;
}

[data-testid="stSidebar"] .stChatMessageContent {
    color: #e2e8f0 !important;
}

/* Cards / Metrics */
[data-testid="stMetric"] {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 1.25rem;
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    background: var(--bg-card-hover);
    border-color: var(--primary-color);
    transform: translateY(-2px);
    box-shadow: var(--shadow-glow);
}

[data-testid="stMetricLabel"] {
    color: var(--text-secondary);
    font-size: 0.875rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

[data-testid="stMetricValue"] {
    color: var(--text-primary);
    font-size: 1.75rem;
    font-weight: 700;
}

[data-testid="stMetricDelta"] svg {
    width: 1rem;
    height: 1rem;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 0.5rem;
    gap: 0.5rem;
    border: 1px solid var(--border-color);
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: var(--text-secondary);
    border-radius: 8px;
    padding: 0.75rem 1.25rem;
    font-weight: 500;
    transition: all 0.2s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    background: var(--bg-card-hover);
    color: var(--text-primary);
}

.stTabs [aria-selected="true"] {
    background: var(--gradient-primary) !important;
    color: white !important;
}

/* Buttons */
.stButton > button {
    background: var(--gradient-primary);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.75rem 1.5rem;
    font-weight: 600;
    font-size: 0.95rem;
    transition: all 0.3s ease;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-glow);
}

.stButton > button:active {
    transform: translateY(0);
}

/* File Uploader */
[data-testid="stFileUploader"] {
    background: var(--bg-card);
    border: 2px dashed var(--border-color);
    border-radius: 12px;
    padding: 2rem;
    transition: all 0.3s ease;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    padding: 0.5rem;
    background-color: rgba(30, 41, 59, 0.5);
}

[data-testid="stFileUploader"] button {
    color: #f8fafc !important;
}

[data-testid="stFileUploader"] small {
    color: #94a3b8 !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--primary-color);
    background: var(--bg-card-hover);
}

[data-testid="stFileUploader"] label {
    color: var(--text-primary);
    font-weight: 500;
}

/* ============================================
   DataFrames & Tables - FORCE DARK MODE
   ============================================ */

/* Main Container */
[data-testid="stDataFrame"] {
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 0 !important;
}

[data-testid="stDataFrame"] > div {
    background-color: var(--bg-card) !important;
}

/* Target the Glide Data Grid wrapper (Streamlit's underlying table engine) */
[data-testid="stDataFrame"] div[class*="stDataFrame"] {
    background-color: var(--bg-card) !important;
}

/* Header Cells */
[data-testid="stDataFrame"] th,
[data-testid="stDataFrame"] .element-container div[class*="header"] {
    background-color: var(--bg-card-hover) !important;
    color: #f8fafc !important;
    font-weight: 600 !important;
    border-bottom: 1px solid var(--border-color) !important;
}

/* Data Cells - HIGH VISIBILITY TEXT */
[data-testid="stDataFrame"] td,
[data-testid="stDataFrame"] .element-container div[class*="cell"] {
    background-color: var(--bg-card) !important;
    color: #e2e8f0 !important; /* High contrast off-white */
    border-bottom: 1px solid #334155 !important;
}

/* Force text inside cells to be light */
[data-testid="stDataFrame"] td div,
[data-testid="stDataFrame"] td span,
[data-testid="stDataFrame"] td p {
    color: #e2e8f0 !important;
}

/* Index Column */
[data-testid="stDataFrame"] [col-id="index"] {
    background-color: var(--bg-card-hover) !important;
    color: #94a3b8 !important; /* Slightly dimmer for index */
}

/* Alternate Rows (Optional - currently forcing all dark) */
[data-testid="stDataFrame"] tr:hover td {
    background-color: #334155 !important; /* Slightly lighter on hover */
}

/* Standard HTML Tables (if any used via markdown) */
table {
    background-color: var(--bg-card) !important;
    color: #e2e8f0 !important;
    width: 100%;
    border-collapse: collapse;
}

table th {
    background-color: var(--bg-card-hover) !important;
    color: #f8fafc !important;
    padding: 12px;
    border-bottom: 1px solid var(--border-color);
    white-space: nowrap !important; /* Prevent header wrapping */
    text-align: left;
    font-weight: 600;
}

table td {
    background-color: var(--bg-card) !important;
    color: #e2e8f0 !important;
    padding: 12px; /* Increased padding */
    border-bottom: 1px solid #334155;
    white-space: nowrap !important; /* Prevent text wrapping */
    min-width: 50px; /* Ensure index column has space */
    text-align: left;
    vertical-align: middle;
}

/* Legacy class fallbacks */
.dataframe {
    background-color: var(--bg-card) !important;
    color: #e2e8f0 !important;
}

.dataframe td {
    color: #e2e8f0 !important;
}

/* Make sure text in tabs is visible */
.stMarkdown p {
    color: #e2e8f0; /* High legibility off-white */
    line-height: 1.6;
}

.stMarkdown li {
    color: #e2e8f0;
}

/* Expanders */
.streamlit-expanderHeader {
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-color);
    border-radius: 8px;
    color: #f8fafc !important; /* Bright white text */
    font-weight: 600 !important;
}

.streamlit-expanderHeader:hover {
    border-color: var(--primary-color);
    color: #ffffff !important;
}

.streamlit-expanderHeader p, .streamlit-expanderHeader span {
    color: #f8fafc !important; /* Force inner text to be white */
    font-size: 1rem !important;
}

.streamlit-expanderHeader svg {
    fill: #f8fafc !important; /* Make the arrow icon white */
    color: #f8fafc !important;
}

.streamlit-expanderContent {
    background-color: #1a202c !important; /* Ensure content area is dark */
    color: #e2e8f0 !important;
    border-bottom-left-radius: 8px;
    border-bottom-right-radius: 8px;
    border: 1px solid var(--border-color);
    border-top: none;
}

/* Progress Bar */
.stProgress > div > div {
    background: var(--gradient-primary);
    border-radius: 4px;
}

/* Text Areas & Inputs */
.stTextArea textarea, .stTextInput input {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    color: var(--text-primary);
}

.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--primary-color);
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
}

/* Select Boxes */
.stSelectbox > div > div {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 8px;
}

/* Alerts/Info Boxes */
.stAlert {
    border-radius: 12px;
    border: none;
}

[data-testid="stAlert"][data-baseweb="notification"] {
    background: var(--bg-card);
    border-left: 4px solid var(--primary-color);
}

/* Custom Card Component */
.custom-card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
}

.custom-card:hover {
    border-color: var(--primary-color);
    box-shadow: var(--shadow-glow);
}

.custom-card-header {
    display: flex;
    align-items: center;
    margin-bottom: 1rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border-color);
}

.custom-card-title {
    font-size: 1.125rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0;
}

.custom-card-icon {
    font-size: 1.5rem;
    margin-right: 0.75rem;
}

/* Status Badges */
.status-badge {
    display: inline-flex;
    align-items: center;
    padding: 0.35rem 0.75rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.status-success {
    background: rgba(16, 185, 129, 0.15);
    color: var(--success-color);
}

.status-warning {
    background: rgba(245, 158, 11, 0.15);
    color: var(--warning-color);
}

.status-danger {
    background: rgba(239, 68, 68, 0.15);
    color: var(--danger-color);
}

/* KPI Grid */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-bottom: 1.5rem;
}

/* Chart Container */
.chart-container {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 1.5rem;
}

/* Insights List */
.insight-item {
    display: flex;
    align-items: flex-start;
    padding: 1rem;
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    margin-bottom: 0.75rem;
    transition: all 0.2s ease;
}

.insight-item:hover {
    border-color: var(--primary-color);
    transform: translateX(4px);
}

.insight-icon {
    font-size: 1.25rem;
    margin-right: 1rem;
    flex-shrink: 0;
}

.insight-content {
    flex: 1;
}

.insight-title {
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 0.25rem;
}

.insight-description {
    font-size: 0.875rem;
    color: var(--text-secondary);
}

/* Scrollbar Styling */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-dark);
}

::-webkit-scrollbar-thumb {
    background: var(--border-color);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--primary-color);
}

/* Animation Classes */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in {
    animation: fadeIn 0.5s ease forwards;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.animate-pulse {
    animation: pulse 2s ease-in-out infinite;
}

/* Loading Spinner Text */
div[data-testid="stSpinner"] > div {
    color: #e2e8f0 !important; /* Visible light gray text */
    font-weight: 500;
}

/* Status Widget Text */
div[data-testid="stStatusWidget"] label {
    color: #e2e8f0 !important;
}

div[data-testid="stStatusWidget"] div {
    color: #cbd5e1 !important;
}

/* Loading Spinner Animation */
.loading-spinner {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 3rem;
}

.spinner {
    width: 50px;
    height: 50px;
    border: 3px solid var(--border-color);
    border-top-color: var(--primary-color);
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* Responsive Adjustments */
@media (max-width: 768px) {
    h1 {
        font-size: 1.75rem;
    }
    
    .kpi-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.5rem 0.75rem;
        font-size: 0.875rem;
    }
}
</style>
"""

# Streamlit page config
PAGE_CONFIG = {
    "page_title": "Supply Chain Intelligence Platform",
    "page_icon": "🏭",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# Chart color palette
CHART_COLORS = [
    "#6366f1",  # Primary purple
    "#22d3ee",  # Cyan
    "#10b981",  # Green
    "#f59e0b",  # Amber
    "#ef4444",  # Red
    "#8b5cf6",  # Violet
    "#ec4899",  # Pink
    "#14b8a6",  # Teal
]

# Plotly chart template
PLOTLY_TEMPLATE = {
    "layout": {
        "paper_bgcolor": "#1e293b",
        "plot_bgcolor": "#1e293b",
        "font": {
            "family": "Inter, sans-serif",
            "color": "#f8fafc",
        },
        "xaxis": {
            "gridcolor": "#334155",
            "linecolor": "#334155",
            "tickcolor": "#94a3b8",
        },
        "yaxis": {
            "gridcolor": "#334155",
            "linecolor": "#334155",
            "tickcolor": "#94a3b8",
        },
        "legend": {
            "bgcolor": "rgba(0,0,0,0)",
            "font": {"color": "#94a3b8"},
        },
        "colorway": CHART_COLORS,
    }
}

# Alias for backward compatibility
COLORS = CHART_COLORS

def apply_theme():
    """Apply the custom CSS theme to the Streamlit app."""
    import streamlit as st
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

