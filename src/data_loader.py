"""
Data Loading Utilities

This module provides functions for loading various data formats
for the data visualization project.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Union, Optional, Dict, Any
import json


def load_csv(file_path: Union[str, Path], **kwargs) -> pd.DataFrame:
    """
    Load CSV file into pandas DataFrame.
    
    Args:
        file_path: Path to the CSV file
        **kwargs: Additional arguments for pd.read_csv()
    
    Returns:
        pandas DataFrame
    """
    try:
        df = pd.read_csv(file_path, **kwargs)
        print(f"Successfully loaded {len(df)} rows from {file_path}")
        return df
    except Exception as e:
        print(f"Error loading {file_path}: {str(e)}")
        raise


def load_json(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load JSON file.
    
    Args:
        file_path: Path to the JSON file
    
    Returns:
        Dictionary with JSON data
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"Successfully loaded JSON from {file_path}")
        return data
    except Exception as e:
        print(f"Error loading {file_path}: {str(e)}")
        raise


def load_excel(file_path: Union[str, Path], sheet_name: Optional[str] = None, **kwargs) -> pd.DataFrame:
    """
    Load Excel file into pandas DataFrame.
    
    Args:
        file_path: Path to the Excel file
        sheet_name: Name of the sheet to load (default: first sheet)
        **kwargs: Additional arguments for pd.read_excel()
    
    Returns:
        pandas DataFrame
    """
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
        print(f"Successfully loaded {len(df)} rows from {file_path}")
        return df
    except Exception as e:
        print(f"Error loading {file_path}: {str(e)}")
        raise


def load_data(file_path: Union[str, Path], file_type: Optional[str] = None, **kwargs) -> pd.DataFrame:
    """
    Auto-detect and load data from various formats.
    
    Args:
        file_path: Path to the data file
        file_type: Explicit file type ('csv', 'excel', 'json'). If None, auto-detect from extension
        **kwargs: Additional arguments for the specific loader
    
    Returns:
        pandas DataFrame
    """
    file_path = Path(file_path)
    
    if file_type is None:
        # Auto-detect from file extension
        extension = file_path.suffix.lower()
        if extension == '.csv':
            file_type = 'csv'
        elif extension in ['.xlsx', '.xls']:
            file_type = 'excel'
        elif extension == '.json':
            file_type = 'json'
        else:
            raise ValueError(f"Unsupported file extension: {extension}")
    
    if file_type == 'csv':
        return load_csv(file_path, **kwargs)
    elif file_type == 'excel':
        return load_excel(file_path, **kwargs)
    elif file_type == 'json':
        json_data = load_json(file_path)
        # Convert JSON to DataFrame (assuming it's in a suitable format)
        return pd.DataFrame(json_data)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def get_data_info(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Get basic information about the dataset.
    
    Args:
        df: pandas DataFrame
    
    Returns:
        Dictionary with dataset information
    """
    info = {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'memory_usage': f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
    }
    
    return info


# Example usage
if __name__ == "__main__":
    # Example of how to use the data loader
    print("Data Loader Module - Example Usage")
    print("=" * 40)
    
    # This would load a CSV file from the raw data directory
    # df = load_data('data/raw/sample_data.csv')
    # info = get_data_info(df)
    # print(f"Dataset info: {info}")