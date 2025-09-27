"""
Data Visualization Utilities

This module provides functions for creating various types of visualizations
using different plotting libraries (matplotlib, seaborn, plotly).
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Union, Tuple
from pathlib import Path


# Set default styling
plt.style.use('default')
sns.set_palette("husl")


def setup_matplotlib_style(style: str = 'seaborn-v0_8', figsize: Tuple[int, int] = (10, 6)):
    """
    Set up matplotlib styling.
    
    Args:
        style: Matplotlib style to use
        figsize: Default figure size
    """
    try:
        plt.style.use(style)
    except:
        plt.style.use('default')
    
    plt.rcParams['figure.figsize'] = figsize
    plt.rcParams['font.size'] = 12


def create_scatter_plot(df: pd.DataFrame, 
                       x: str, 
                       y: str, 
                       color: Optional[str] = None,
                       size: Optional[str] = None,
                       title: Optional[str] = None,
                       library: str = 'plotly') -> Union[plt.Figure, go.Figure]:
    """
    Create a scatter plot.
    
    Args:
        df: Input DataFrame
        x: Column name for x-axis
        y: Column name for y-axis
        color: Column name for color coding
        size: Column name for size coding
        title: Plot title
        library: Plotting library ('matplotlib', 'seaborn', or 'plotly')
    
    Returns:
        Plot figure
    """
    if title is None:
        title = f'{y} vs {x}'
    
    if library == 'plotly':
        fig = px.scatter(df, x=x, y=y, color=color, size=size, title=title,
                        hover_data=df.columns.tolist())
        fig.update_layout(template='plotly_white')
        return fig
    
    elif library == 'matplotlib':
        fig, ax = plt.subplots(figsize=(10, 6))
        scatter = ax.scatter(df[x], df[y], 
                           c=df[color] if color else 'blue',
                           s=df[size]*50 if size else 50,
                           alpha=0.6)
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        ax.set_title(title)
        if color:
            plt.colorbar(scatter, label=color)
        return fig
    
    elif library == 'seaborn':
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.scatterplot(data=df, x=x, y=y, hue=color, size=size, ax=ax)
        ax.set_title(title)
        return fig


def create_line_plot(df: pd.DataFrame,
                    x: str,
                    y: Union[str, List[str]],
                    color: Optional[str] = None,
                    title: Optional[str] = None,
                    library: str = 'plotly') -> Union[plt.Figure, go.Figure]:
    """
    Create a line plot.
    
    Args:
        df: Input DataFrame
        x: Column name for x-axis
        y: Column name(s) for y-axis
        color: Column name for color coding
        title: Plot title
        library: Plotting library
    
    Returns:
        Plot figure
    """
    if title is None:
        title = f'{y} over {x}' if isinstance(y, str) else f'Multiple variables over {x}'
    
    if library == 'plotly':
        if isinstance(y, str):
            fig = px.line(df, x=x, y=y, color=color, title=title)
        else:
            # Multiple y variables
            fig = go.Figure()
            for col in y:
                fig.add_trace(go.Scatter(x=df[x], y=df[col], name=col, mode='lines'))
            fig.update_layout(title=title, template='plotly_white')
        return fig
    
    elif library == 'matplotlib':
        fig, ax = plt.subplots(figsize=(10, 6))
        if isinstance(y, str):
            if color:
                for group in df[color].unique():
                    group_data = df[df[color] == group]
                    ax.plot(group_data[x], group_data[y], label=group)
                ax.legend()
            else:
                ax.plot(df[x], df[y])
        else:
            for col in y:
                ax.plot(df[x], df[col], label=col)
            ax.legend()
        
        ax.set_xlabel(x)
        ax.set_ylabel('Value')
        ax.set_title(title)
        return fig


def create_bar_plot(df: pd.DataFrame,
                   x: str,
                   y: str,
                   color: Optional[str] = None,
                   title: Optional[str] = None,
                   orientation: str = 'vertical',
                   library: str = 'plotly') -> Union[plt.Figure, go.Figure]:
    """
    Create a bar plot.
    
    Args:
        df: Input DataFrame
        x: Column name for x-axis
        y: Column name for y-axis
        color: Column name for color coding
        title: Plot title
        orientation: 'vertical' or 'horizontal'
        library: Plotting library
    
    Returns:
        Plot figure
    """
    if title is None:
        title = f'{y} by {x}'
    
    if library == 'plotly':
        if orientation == 'vertical':
            fig = px.bar(df, x=x, y=y, color=color, title=title)
        else:
            fig = px.bar(df, x=y, y=x, color=color, orientation='h', title=title)
        fig.update_layout(template='plotly_white')
        return fig
    
    elif library == 'seaborn':
        fig, ax = plt.subplots(figsize=(10, 6))
        if orientation == 'vertical':
            sns.barplot(data=df, x=x, y=y, hue=color, ax=ax)
        else:
            sns.barplot(data=df, x=y, y=x, hue=color, orient='h', ax=ax)
        ax.set_title(title)
        plt.xticks(rotation=45)
        return fig


def create_histogram(df: pd.DataFrame,
                    column: str,
                    bins: int = 30,
                    color: Optional[str] = None,
                    title: Optional[str] = None,
                    library: str = 'plotly') -> Union[plt.Figure, go.Figure]:
    """
    Create a histogram.
    
    Args:
        df: Input DataFrame
        column: Column name to plot
        bins: Number of bins
        color: Column name for color coding
        title: Plot title
        library: Plotting library
    
    Returns:
        Plot figure
    """
    if title is None:
        title = f'Distribution of {column}'
    
    if library == 'plotly':
        fig = px.histogram(df, x=column, color=color, nbins=bins, title=title)
        fig.update_layout(template='plotly_white')
        return fig
    
    elif library == 'matplotlib':
        fig, ax = plt.subplots(figsize=(10, 6))
        if color:
            for group in df[color].unique():
                group_data = df[df[color] == group]
                ax.hist(group_data[column], bins=bins, alpha=0.6, label=group)
            ax.legend()
        else:
            ax.hist(df[column], bins=bins, alpha=0.7)
        
        ax.set_xlabel(column)
        ax.set_ylabel('Frequency')
        ax.set_title(title)
        return fig


def create_box_plot(df: pd.DataFrame,
                   x: Optional[str] = None,
                   y: str = None,
                   title: Optional[str] = None,
                   library: str = 'plotly') -> Union[plt.Figure, go.Figure]:
    """
    Create a box plot.
    
    Args:
        df: Input DataFrame
        x: Column name for grouping
        y: Column name for values
        title: Plot title
        library: Plotting library
    
    Returns:
        Plot figure
    """
    if title is None:
        title = f'Box plot of {y}' + (f' by {x}' if x else '')
    
    if library == 'plotly':
        fig = px.box(df, x=x, y=y, title=title)
        fig.update_layout(template='plotly_white')
        return fig
    
    elif library == 'seaborn':
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.boxplot(data=df, x=x, y=y, ax=ax)
        ax.set_title(title)
        if x:
            plt.xticks(rotation=45)
        return fig


def create_correlation_heatmap(df: pd.DataFrame,
                              title: str = 'Correlation Heatmap',
                              library: str = 'seaborn') -> Union[plt.Figure, go.Figure]:
    """
    Create a correlation heatmap for numerical columns.
    
    Args:
        df: Input DataFrame
        title: Plot title
        library: Plotting library
    
    Returns:
        Plot figure
    """
    # Select only numerical columns
    numeric_df = df.select_dtypes(include=[np.number])
    correlation_matrix = numeric_df.corr()
    
    if library == 'seaborn':
        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                   square=True, ax=ax)
        ax.set_title(title)
        return fig
    
    elif library == 'plotly':
        fig = px.imshow(correlation_matrix, 
                       text_auto=True, 
                       aspect="auto",
                       title=title,
                       color_continuous_scale='RdBu_r')
        return fig


def save_plot(fig, filename: str, output_dir: str = 'visualizations', format: str = 'png'):
    """
    Save plot to file.
    
    Args:
        fig: Plot figure
        filename: Output filename
        output_dir: Output directory
        format: File format ('png', 'pdf', 'svg', 'html')
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    file_path = output_path / f"{filename}.{format}"
    
    if hasattr(fig, 'write_html') and format == 'html':
        # Plotly figure
        fig.write_html(str(file_path))
    elif hasattr(fig, 'write_image'):
        # Plotly figure
        fig.write_image(str(file_path))
    else:
        # Matplotlib figure
        fig.savefig(str(file_path), dpi=300, bbox_inches='tight')
    
    print(f"Plot saved to {file_path}")


def create_dashboard_plots(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Create a set of standard dashboard plots.
    
    Args:
        df: Input DataFrame
    
    Returns:
        Dictionary of plots
    """
    plots = {}
    
    # Get numerical and categorical columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    # Correlation heatmap
    if len(numeric_cols) > 1:
        plots['correlation'] = create_correlation_heatmap(df)
    
    # Distribution plots for numerical columns
    for col in numeric_cols[:3]:  # Limit to first 3 columns
        plots[f'dist_{col}'] = create_histogram(df, col)
    
    # Box plots for numerical vs categorical
    if numeric_cols and categorical_cols:
        plots['boxplot'] = create_box_plot(df, x=categorical_cols[0], y=numeric_cols[0])
    
    # Scatter plot if we have at least 2 numerical columns
    if len(numeric_cols) >= 2:
        plots['scatter'] = create_scatter_plot(df, numeric_cols[0], numeric_cols[1])
    
    return plots


# Example usage
if __name__ == "__main__":
    print("Visualizer Module - Example Usage")
    print("=" * 40)
    
    # Create sample data for demonstration
    np.random.seed(42)
    sample_data = pd.DataFrame({
        'x': np.random.randn(100),
        'y': np.random.randn(100),
        'category': np.random.choice(['A', 'B', 'C'], 100),
        'value': np.random.randint(1, 100, 100)
    })
    
    # Create example plots
    scatter_fig = create_scatter_plot(sample_data, 'x', 'y', color='category')
    hist_fig = create_histogram(sample_data, 'value')
    
    print("Sample plots created successfully!")