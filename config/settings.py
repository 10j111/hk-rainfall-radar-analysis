# Configuration file for visualization settings
import matplotlib.pyplot as plt

# Color palettes
COLOR_PALETTES = {
    'default': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
    'pastel': ['#AEC7E8', '#FFBB78', '#98DF8A', '#FF9896', '#C5B0D5'],
    'dark': ['#1B4F72', '#B7950B', '#148F77', '#A93226', '#6C3483'],
    'viridis': ['#440154', '#31688e', '#35b779', '#fde725']
}

# Plot settings
PLOT_SETTINGS = {
    'figure_size': (12, 8),
    'dpi': 300,
    'font_size': 12,
    'title_size': 16,
    'label_size': 14,
    'legend_size': 10,
    'line_width': 2,
    'marker_size': 6,
    'alpha': 0.7
}

# Dashboard settings
DASHBOARD_CONFIG = {
    'theme': 'plotly_white',
    'height': 500,
    'width': 800,
    'margin': {'l': 40, 'r': 40, 't': 40, 'b': 40},
    'showlegend': True,
    'template': 'plotly_white'
}

# File paths
DATA_PATHS = {
    'raw': 'data/raw/',
    'processed': 'data/processed/',
    'outputs': 'visualizations/'
}

# Data processing settings
PROCESSING_CONFIG = {
    'missing_value_threshold': 0.5,  # Remove columns with >50% missing values
    'correlation_threshold': 0.95,   # Remove highly correlated features
    'outlier_method': 'iqr',         # Method for outlier detection
    'outlier_factor': 1.5            # IQR factor for outlier detection
}