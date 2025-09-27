"""
Sample data generation and example usage

This notebook demonstrates how to use the data visualization project modules.
"""

# Import required libraries
import sys
sys.path.append('../src')

from data_loader import load_data, get_data_info
from data_processor import clean_data, handle_missing_values
from visualizer import create_scatter_plot, create_histogram, create_correlation_heatmap
from utils import create_sample_data, generate_data_summary, print_data_overview

# Create sample dataset
print("Creating sample dataset...")
df = create_sample_data(n_rows=500, seed=42)

# Display data overview
print_data_overview(df)

# Generate data summary
summary = generate_data_summary(df)
print(f"\\nData Summary Generated - {len(summary['column_details'])} columns analyzed")

# Clean the data
print("\\nCleaning data...")
df_clean = clean_data(
    df, 
    remove_dups=True,
    handle_missing='mean',
    remove_outlier_cols=['income', 'score'],
    normalize_cols=['income', 'score']
)

# Create visualizations
print("\\nCreating visualizations...")

# Scatter plot
fig_scatter = create_scatter_plot(df_clean, 'age', 'income', color='category')
print("✓ Scatter plot created")

# Histogram
fig_hist = create_histogram(df_clean, 'score', bins=20)
print("✓ Histogram created")

# Correlation heatmap
fig_corr = create_correlation_heatmap(df_clean)
print("✓ Correlation heatmap created")

print("\\n" + "="*50)
print("EXAMPLE COMPLETE!")
print("="*50)
print("\\nNext steps:")
print("1. Install required packages: pip install -r requirements.txt")
print("2. Place your data files in the 'data/raw/' directory")
print("3. Use the modules in 'src/' to analyze your data")
print("4. Create interactive visualizations and dashboards")