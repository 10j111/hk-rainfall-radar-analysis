"""
Test suite for the data visualization project modules.
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_loader import load_csv, get_data_info
from data_processor import remove_duplicates, handle_missing_values, clean_data
from utils import create_sample_data, detect_data_types, validate_data


class TestDataLoader:
    """Test cases for data_loader module."""
    
    def test_get_data_info(self):
        """Test data info generation."""
        df = create_sample_data(100)
        info = get_data_info(df)
        
        assert 'shape' in info
        assert 'columns' in info
        assert 'dtypes' in info
        assert info['shape'] == (100, 8)


class TestDataProcessor:
    """Test cases for data_processor module."""
    
    def test_remove_duplicates(self):
        """Test duplicate removal."""
        df = pd.DataFrame({
            'A': [1, 2, 2, 3],
            'B': [4, 5, 5, 6]
        })
        
        df_clean = remove_duplicates(df)
        assert len(df_clean) == 3
        assert not df_clean.duplicated().any()
    
    def test_handle_missing_values_mean(self):
        """Test missing value handling with mean strategy."""
        df = pd.DataFrame({
            'A': [1, 2, np.nan, 4],
            'B': [5, 6, 7, 8]
        })
        
        df_clean = handle_missing_values(df, strategy='mean')
        assert not df_clean.isnull().any().any()
        assert df_clean['A'].iloc[2] == 2.33  # Mean of 1, 2, 4
    
    def test_handle_missing_values_drop(self):
        """Test missing value handling with drop strategy."""
        df = pd.DataFrame({
            'A': [1, 2, np.nan, 4],
            'B': [5, 6, 7, 8]
        })
        
        df_clean = handle_missing_values(df, strategy='drop')
        assert len(df_clean) == 3
        assert not df_clean.isnull().any().any()
    
    def test_clean_data_pipeline(self):
        """Test the complete data cleaning pipeline."""
        df = create_sample_data(50)
        
        df_clean = clean_data(
            df,
            remove_dups=True,
            handle_missing='mean',
            remove_outlier_cols=['income'],
            normalize_cols=['score']
        )
        
        assert isinstance(df_clean, pd.DataFrame)
        assert len(df_clean) <= len(df)  # Should be same or fewer rows


class TestUtils:
    """Test cases for utils module."""
    
    def test_create_sample_data(self):
        """Test sample data creation."""
        df = create_sample_data(100, seed=42)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 100
        assert 'age' in df.columns
        assert 'income' in df.columns
        assert df['age'].dtype == 'int64'
    
    def test_detect_data_types(self):
        """Test data type detection."""
        df = create_sample_data(50)
        type_categories = detect_data_types(df)
        
        assert 'numerical' in type_categories
        assert 'categorical' in type_categories
        assert 'datetime' in type_categories
        assert 'boolean' in type_categories
        
        assert 'age' in type_categories['numerical']
        assert 'category' in type_categories['categorical']
        assert 'date' in type_categories['datetime']
        assert 'is_active' in type_categories['boolean']
    
    def test_validate_data(self):
        """Test data validation."""
        df = create_sample_data(50)
        validation_results = validate_data(df)
        
        assert isinstance(validation_results, dict)
        assert 'missing_values' in validation_results
        assert 'duplicates' in validation_results
        assert 'outliers' in validation_results


# Integration tests
class TestIntegration:
    """Integration tests for multiple modules."""
    
    def test_full_workflow(self):
        """Test a complete data processing workflow."""
        # Create sample data
        df = create_sample_data(100)
        
        # Clean the data
        df_clean = clean_data(df, handle_missing='mean')
        
        # Validate results
        assert isinstance(df_clean, pd.DataFrame)
        assert not df_clean.isnull().any().any()  # No missing values after cleaning
        
        # Check that essential columns are preserved
        expected_cols = ['age', 'income', 'score', 'category']
        for col in expected_cols:
            assert col in df_clean.columns


if __name__ == "__main__":
    # Run tests if script is executed directly
    pytest.main([__file__])