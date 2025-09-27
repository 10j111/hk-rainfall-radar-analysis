"""
Data Processing and Cleaning Utilities

This module provides functions for cleaning and processing data
for visualization and analysis.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Union
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.impute import SimpleImputer


def remove_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Remove duplicate rows from DataFrame.
    
    Args:
        df: Input DataFrame
        subset: Columns to consider for identifying duplicates
    
    Returns:
        DataFrame with duplicates removed
    """
    initial_count = len(df)
    df_clean = df.drop_duplicates(subset=subset)
    removed_count = initial_count - len(df_clean)
    
    if removed_count > 0:
        print(f"Removed {removed_count} duplicate rows")
    
    return df_clean


def handle_missing_values(df: pd.DataFrame, strategy: str = 'mean', columns: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Handle missing values in the DataFrame.
    
    Args:
        df: Input DataFrame
        strategy: Strategy for imputation ('mean', 'median', 'most_frequent', 'drop')
        columns: Specific columns to process (if None, process all columns)
    
    Returns:
        DataFrame with missing values handled
    """
    df_clean = df.copy()
    
    if columns is None:
        columns = df_clean.columns.tolist()
    
    if strategy == 'drop':
        initial_count = len(df_clean)
        df_clean = df_clean.dropna(subset=columns)
        removed_count = initial_count - len(df_clean)
        if removed_count > 0:
            print(f"Dropped {removed_count} rows with missing values")
    else:
        for col in columns:
            if df_clean[col].isnull().any():
                if df_clean[col].dtype in ['int64', 'float64']:
                    if strategy == 'mean':
                        df_clean[col].fillna(df_clean[col].mean(), inplace=True)
                    elif strategy == 'median':
                        df_clean[col].fillna(df_clean[col].median(), inplace=True)
                else:
                    # For categorical data, use most frequent
                    df_clean[col].fillna(df_clean[col].mode()[0], inplace=True)
                    
                print(f"Filled missing values in column '{col}' using {strategy}")
    
    return df_clean


def remove_outliers(df: pd.DataFrame, columns: List[str], method: str = 'iqr') -> pd.DataFrame:
    """
    Remove outliers from specified columns.
    
    Args:
        df: Input DataFrame
        columns: Columns to check for outliers
        method: Method to use ('iqr' or 'zscore')
    
    Returns:
        DataFrame with outliers removed
    """
    df_clean = df.copy()
    initial_count = len(df_clean)
    
    for col in columns:
        if method == 'iqr':
            Q1 = df_clean[col].quantile(0.25)
            Q3 = df_clean[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            df_clean = df_clean[(df_clean[col] >= lower_bound) & (df_clean[col] <= upper_bound)]
        
        elif method == 'zscore':
            z_scores = np.abs((df_clean[col] - df_clean[col].mean()) / df_clean[col].std())
            df_clean = df_clean[z_scores < 3]
    
    removed_count = initial_count - len(df_clean)
    if removed_count > 0:
        print(f"Removed {removed_count} outlier rows")
    
    return df_clean


def normalize_data(df: pd.DataFrame, columns: List[str], method: str = 'standard') -> pd.DataFrame:
    """
    Normalize numerical columns.
    
    Args:
        df: Input DataFrame
        columns: Columns to normalize
        method: Normalization method ('standard' or 'minmax')
    
    Returns:
        DataFrame with normalized columns
    """
    df_normalized = df.copy()
    
    if method == 'standard':
        scaler = StandardScaler()
    elif method == 'minmax':
        scaler = MinMaxScaler()
    else:
        raise ValueError("Method must be 'standard' or 'minmax'")
    
    df_normalized[columns] = scaler.fit_transform(df_normalized[columns])
    print(f"Normalized columns {columns} using {method} scaling")
    
    return df_normalized


def convert_data_types(df: pd.DataFrame, type_mapping: Dict[str, str]) -> pd.DataFrame:
    """
    Convert data types of specified columns.
    
    Args:
        df: Input DataFrame
        type_mapping: Dictionary mapping column names to target data types
    
    Returns:
        DataFrame with converted data types
    """
    df_converted = df.copy()
    
    for col, target_type in type_mapping.items():
        if col in df_converted.columns:
            try:
                if target_type == 'datetime':
                    df_converted[col] = pd.to_datetime(df_converted[col])
                elif target_type == 'category':
                    df_converted[col] = df_converted[col].astype('category')
                else:
                    df_converted[col] = df_converted[col].astype(target_type)
                
                print(f"Converted column '{col}' to {target_type}")
            except Exception as e:
                print(f"Error converting column '{col}' to {target_type}: {str(e)}")
    
    return df_converted


def create_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create derived features from existing columns.
    
    Args:
        df: Input DataFrame
    
    Returns:
        DataFrame with additional derived features
    """
    df_enhanced = df.copy()
    
    # Example derived features (customize based on your data)
    for col in df_enhanced.select_dtypes(include=[np.number]).columns:
        # Create log transformation (for positive values)
        if (df_enhanced[col] > 0).all():
            df_enhanced[f'{col}_log'] = np.log(df_enhanced[col])
        
        # Create squared feature
        df_enhanced[f'{col}_squared'] = df_enhanced[col] ** 2
    
    # Create date-based features if datetime columns exist
    for col in df_enhanced.select_dtypes(include=['datetime64']).columns:
        df_enhanced[f'{col}_year'] = df_enhanced[col].dt.year
        df_enhanced[f'{col}_month'] = df_enhanced[col].dt.month
        df_enhanced[f'{col}_dayofweek'] = df_enhanced[col].dt.dayofweek
    
    print(f"Created derived features. New shape: {df_enhanced.shape}")
    return df_enhanced


def clean_data(df: pd.DataFrame, 
               remove_dups: bool = True,
               handle_missing: str = 'mean',
               remove_outlier_cols: Optional[List[str]] = None,
               normalize_cols: Optional[List[str]] = None,
               type_conversions: Optional[Dict[str, str]] = None) -> pd.DataFrame:
    """
    Comprehensive data cleaning pipeline.
    
    Args:
        df: Input DataFrame
        remove_dups: Whether to remove duplicates
        handle_missing: Strategy for missing values
        remove_outlier_cols: Columns to check for outliers
        normalize_cols: Columns to normalize
        type_conversions: Data type conversions to apply
    
    Returns:
        Cleaned DataFrame
    """
    print("Starting data cleaning pipeline...")
    print(f"Initial data shape: {df.shape}")
    
    df_clean = df.copy()
    
    # Remove duplicates
    if remove_dups:
        df_clean = remove_duplicates(df_clean)
    
    # Handle missing values
    if handle_missing:
        df_clean = handle_missing_values(df_clean, strategy=handle_missing)
    
    # Convert data types
    if type_conversions:
        df_clean = convert_data_types(df_clean, type_conversions)
    
    # Remove outliers
    if remove_outlier_cols:
        df_clean = remove_outliers(df_clean, remove_outlier_cols)
    
    # Normalize data
    if normalize_cols:
        df_clean = normalize_data(df_clean, normalize_cols)
    
    print(f"Final data shape: {df_clean.shape}")
    print("Data cleaning completed!")
    
    return df_clean


# Example usage
if __name__ == "__main__":
    print("Data Processor Module - Example Usage")
    print("=" * 40)
    
    # Example cleaning pipeline
    # df = pd.read_csv('data/raw/sample_data.csv')
    # df_clean = clean_data(
    #     df,
    #     remove_dups=True,
    #     handle_missing='mean',
    #     remove_outlier_cols=['numeric_col1', 'numeric_col2'],
    #     normalize_cols=['numeric_col1', 'numeric_col2'],
    #     type_conversions={'date_col': 'datetime', 'category_col': 'category'}
    # )