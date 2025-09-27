"""
Utility Functions

This module provides helper functions for the data visualization project.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Union
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


def get_column_info(df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
    """
    Get detailed information about each column in the DataFrame.
    
    Args:
        df: Input DataFrame
    
    Returns:
        Dictionary with column information
    """
    column_info = {}
    
    for col in df.columns:
        info = {
            'dtype': str(df[col].dtype),
            'non_null_count': df[col].count(),
            'null_count': df[col].isnull().sum(),
            'null_percentage': (df[col].isnull().sum() / len(df)) * 100,
            'unique_count': df[col].nunique(),
            'unique_percentage': (df[col].nunique() / len(df)) * 100
        }
        
        if df[col].dtype in ['int64', 'float64']:
            info.update({
                'mean': df[col].mean(),
                'median': df[col].median(),
                'std': df[col].std(),
                'min': df[col].min(),
                'max': df[col].max(),
                'q25': df[col].quantile(0.25),
                'q75': df[col].quantile(0.75)
            })
        else:
            info.update({
                'most_frequent': df[col].mode().iloc[0] if not df[col].mode().empty else None,
                'most_frequent_count': df[col].value_counts().iloc[0] if not df[col].empty else 0
            })
        
        column_info[col] = info
    
    return column_info


def detect_data_types(df: pd.DataFrame) -> Dict[str, List[str]]:
    """
    Automatically detect and categorize column data types.
    
    Args:
        df: Input DataFrame
    
    Returns:
        Dictionary categorizing columns by type
    """
    type_categories = {
        'numerical': [],
        'categorical': [],
        'datetime': [],
        'text': [],
        'boolean': []
    }
    
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            type_categories['numerical'].append(col)
        elif df[col].dtype == 'bool':
            type_categories['boolean'].append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            type_categories['datetime'].append(col)
        elif df[col].dtype == 'object':
            # Distinguish between categorical and text
            if df[col].nunique() / len(df) < 0.1 or df[col].nunique() < 20:
                type_categories['categorical'].append(col)
            else:
                type_categories['text'].append(col)
        else:
            type_categories['categorical'].append(col)
    
    return type_categories


def generate_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a comprehensive data summary.
    
    Args:
        df: Input DataFrame
    
    Returns:
        Dictionary with data summary
    """
    summary = {
        'basic_info': {
            'shape': df.shape,
            'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024**2),
            'total_missing_values': df.isnull().sum().sum(),
            'missing_percentage': (df.isnull().sum().sum() / (df.shape[0] * df.shape[1])) * 100
        },
        'column_types': detect_data_types(df),
        'column_details': get_column_info(df)
    }
    
    return summary


def save_summary_report(summary: Dict[str, Any], filename: str = 'data_summary.json'):
    """
    Save data summary to a JSON file.
    
    Args:
        summary: Summary dictionary
        filename: Output filename
    """
    # Convert numpy types to native Python types for JSON serialization
    def convert_numpy_types(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif pd.isna(obj):
            return None
        return obj
    
    # Recursively convert numpy types
    def deep_convert(obj):
        if isinstance(obj, dict):
            return {k: deep_convert(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [deep_convert(v) for v in obj]
        else:
            return convert_numpy_types(obj)
    
    summary_converted = deep_convert(summary)
    
    with open(filename, 'w') as f:
        json.dump(summary_converted, f, indent=2)
    
    print(f"Summary report saved to {filename}")


def create_sample_data(n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
    """
    Create sample data for testing and demonstration.
    
    Args:
        n_rows: Number of rows to generate
        seed: Random seed for reproducibility
    
    Returns:
        Sample DataFrame
    """
    np.random.seed(seed)
    
    data = {
        'id': range(1, n_rows + 1),
        'age': np.random.randint(18, 80, n_rows),
        'income': np.random.normal(50000, 15000, n_rows),
        'score': np.random.uniform(0, 100, n_rows),
        'category': np.random.choice(['A', 'B', 'C', 'D'], n_rows),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n_rows),
        'is_active': np.random.choice([True, False], n_rows),
        'date': pd.date_range('2020-01-01', periods=n_rows, freq='D')
    }
    
    # Add some missing values
    df = pd.DataFrame(data)
    missing_indices = np.random.choice(df.index, size=int(0.05 * n_rows), replace=False)
    df.loc[missing_indices, 'income'] = np.nan
    
    return df


def validate_data(df: pd.DataFrame, rules: Optional[Dict[str, Any]] = None) -> Dict[str, List[str]]:
    """
    Validate data against specified rules.
    
    Args:
        df: Input DataFrame
        rules: Validation rules dictionary
    
    Returns:
        Dictionary with validation results
    """
    issues = {
        'missing_values': [],
        'duplicates': [],
        'outliers': [],
        'data_types': [],
        'custom_rules': []
    }
    
    # Check for missing values
    for col in df.columns:
        if df[col].isnull().any():
            issues['missing_values'].append(f"Column '{col}' has {df[col].isnull().sum()} missing values")
    
    # Check for duplicates
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        issues['duplicates'].append(f"Found {duplicate_count} duplicate rows")
    
    # Check for outliers in numerical columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        outlier_count = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
        if outlier_count > 0:
            issues['outliers'].append(f"Column '{col}' has {outlier_count} outliers")
    
    # Apply custom rules if provided
    if rules:
        for rule_name, rule_func in rules.items():
            try:
                if not rule_func(df):
                    issues['custom_rules'].append(f"Rule '{rule_name}' failed")
            except Exception as e:
                issues['custom_rules'].append(f"Error applying rule '{rule_name}': {str(e)}")
    
    return issues


def format_number(value: Union[int, float], format_type: str = 'auto') -> str:
    """
    Format numbers for display.
    
    Args:
        value: Number to format
        format_type: Format type ('auto', 'currency', 'percentage', 'integer')
    
    Returns:
        Formatted string
    """
    if pd.isna(value):
        return 'N/A'
    
    if format_type == 'currency':
        return f"${value:,.2f}"
    elif format_type == 'percentage':
        return f"{value:.1f}%"
    elif format_type == 'integer':
        return f"{int(value):,}"
    else:  # auto
        if isinstance(value, int) or value.is_integer():
            return f"{int(value):,}"
        else:
            return f"{value:,.2f}"


def calculate_correlation_strength(correlation_value: float) -> str:
    """
    Interpret correlation strength.
    
    Args:
        correlation_value: Correlation coefficient
    
    Returns:
        Description of correlation strength
    """
    abs_corr = abs(correlation_value)
    
    if abs_corr >= 0.9:
        return "Very Strong"
    elif abs_corr >= 0.7:
        return "Strong"
    elif abs_corr >= 0.5:
        return "Moderate"
    elif abs_corr >= 0.3:
        return "Weak"
    else:
        return "Very Weak"


def print_data_overview(df: pd.DataFrame):
    """
    Print a formatted overview of the DataFrame.
    
    Args:
        df: Input DataFrame
    """
    print("=" * 50)
    print("DATA OVERVIEW")
    print("=" * 50)
    
    print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"Memory Usage: {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
    
    print("\nColumn Information:")
    print("-" * 30)
    for col in df.columns:
        null_count = df[col].isnull().sum()
        null_pct = (null_count / len(df)) * 100
        print(f"{col:20} {str(df[col].dtype):15} {null_count:5} nulls ({null_pct:5.1f}%)")
    
    print("\nData Types Summary:")
    print("-" * 20)
    type_categories = detect_data_types(df)
    for category, cols in type_categories.items():
        if cols:
            print(f"{category:15}: {len(cols):3} columns")
    
    print("=" * 50)


# Example usage
if __name__ == "__main__":
    print("Utils Module - Example Usage")
    print("=" * 40)
    
    # Create sample data
    sample_df = create_sample_data(100)
    
    # Generate summary
    summary = generate_data_summary(sample_df)
    
    # Print overview
    print_data_overview(sample_df)
    
    # Validate data
    validation_results = validate_data(sample_df)
    print("\nValidation Results:")
    for category, issues in validation_results.items():
        if issues:
            print(f"{category}: {len(issues)} issues found")