"""
Hong Kong Rainfall Data Cleaning Module

This module provides comprehensive data cleaning functions specifically designed
for Hong Kong Observatory rainfall data, including proper date parsing,
missing value handling, and outlier detection/removal.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union
import warnings
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

warnings.filterwarnings('ignore')


class HKRainfallCleaner:
    """
    Hong Kong Rainfall Data Cleaning Class
    
    Specialized for cleaning Hong Kong Observatory rainfall data with
    knowledge of local weather patterns and data quality issues.
    """
    
    def __init__(self):
        """Initialize the data cleaner with HK-specific parameters."""
        # Hong Kong rainfall data validation parameters
        self.min_rainfall = 0.0  # Minimum possible rainfall (mm)
        self.max_daily_rainfall = 500.0  # Maximum realistic daily rainfall (mm)
        self.max_hourly_rainfall = 200.0  # Maximum realistic hourly rainfall (mm)
        
        # Hong Kong climate context for validation
        self.hk_climate_ranges = {
            'dry_season_months': [11, 12, 1, 2, 3],  # Typical dry months
            'wet_season_months': [4, 5, 6, 7, 8, 9, 10],  # Wet/typhoon months
            'max_monthly_rainfall': 800.0,  # Historical maximum monthly total
            'typical_annual_rainfall': (1500, 3000)  # Typical annual range (mm)
        }
        
        self.cleaning_log = []
        
    def read_rainfall_csv(self, file_path: str, 
                         date_column: str = 'date',
                         rainfall_column: str = 'rainfall_mm',
                         **kwargs) -> pd.DataFrame:
        """
        Read rainfall CSV data with proper date parsing and initial validation.
        
        Args:
            file_path: Path to the CSV file
            date_column: Name of the date column
            rainfall_column: Name of the rainfall column
            **kwargs: Additional arguments for pd.read_csv()
        
        Returns:
            DataFrame with parsed dates and initial validation
        """
        print(f"🔍 Reading rainfall data from: {file_path}")
        
        try:
            # Read CSV with flexible date parsing
            df = pd.read_csv(file_path, **kwargs)
            
            print(f"   • Initial shape: {df.shape}")
            print(f"   • Columns found: {list(df.columns)}")
            
            # Validate required columns exist
            if date_column not in df.columns:
                # Try to find date column with different names
                possible_date_cols = ['date', 'Date', 'DATE', 'datetime', 'time', 'timestamp']
                found_date_col = None
                for col in possible_date_cols:
                    if col in df.columns:
                        found_date_col = col
                        break
                
                if found_date_col:
                    print(f"   • Found date column: '{found_date_col}' (renamed to '{date_column}')")
                    df.rename(columns={found_date_col: date_column}, inplace=True)
                else:
                    raise ValueError(f"Date column '{date_column}' not found in CSV")
            
            if rainfall_column not in df.columns:
                # Try to find rainfall column with different names
                possible_rain_cols = ['rainfall', 'Rainfall', 'RAINFALL', 'rain', 'precipitation', 
                                    'rainfall_mm', 'rain_mm', 'precip_mm']
                found_rain_col = None
                for col in possible_rain_cols:
                    if col in df.columns:
                        found_rain_col = col
                        break
                
                if found_rain_col:
                    print(f"   • Found rainfall column: '{found_rain_col}' (renamed to '{rainfall_column}')")
                    df.rename(columns={found_rain_col: rainfall_column}, inplace=True)
                else:
                    raise ValueError(f"Rainfall column '{rainfall_column}' not found in CSV")
            
            # Parse dates with multiple format attempts
            df = self._parse_dates_flexible(df, date_column)
            
            # Sort by date
            df = df.sort_values(date_column).reset_index(drop=True)
            
            # Log initial statistics
            self._log_initial_stats(df, date_column, rainfall_column)
            
            print(f"✅ Successfully read {len(df)} records")
            print(f"   • Date range: {df[date_column].min()} to {df[date_column].max()}")
            
            return df
            
        except Exception as e:
            print(f"❌ Error reading CSV file: {str(e)}")
            raise
    
    def _parse_dates_flexible(self, df: pd.DataFrame, date_column: str) -> pd.DataFrame:
        """
        Parse dates with multiple format attempts for Hong Kong data.
        
        Args:
            df: Input DataFrame
            date_column: Name of the date column
        
        Returns:
            DataFrame with parsed dates
        """
        print(f"   • Parsing dates in column '{date_column}'...")
        
        # Common date formats in Hong Kong data
        date_formats = [
            '%Y-%m-%d',           # 2024-01-15
            '%d/%m/%Y',           # 15/01/2024
            '%m/%d/%Y',           # 01/15/2024
            '%Y/%m/%d',           # 2024/01/15
            '%d-%m-%Y',           # 15-01-2024
            '%Y%m%d',             # 20240115
            '%Y-%m-%d %H:%M:%S',  # 2024-01-15 12:00:00
            '%d/%m/%Y %H:%M',     # 15/01/2024 12:00
        ]
        
        # First try pandas' automatic parsing
        try:
            df[date_column] = pd.to_datetime(df[date_column])
            print(f"   • Automatic date parsing successful")
            return df
        except:
            pass
        
        # Try specific formats
        for date_format in date_formats:
            try:
                df[date_column] = pd.to_datetime(df[date_column], format=date_format)
                print(f"   • Date parsing successful with format: {date_format}")
                return df
            except:
                continue
        
        # Last resort: try mixed format and dayfirst options
        try:
            df[date_column] = pd.to_datetime(df[date_column], format='mixed', dayfirst=True)
            print(f"   • Date parsing successful with mixed format")
            return df
        except:
            try:
                df[date_column] = pd.to_datetime(df[date_column], errors='coerce', dayfirst=True)
                print(f"   • Date parsing successful with coercion (some dates may be NaT)")
                return df
            except Exception as e:
                raise ValueError(f"Could not parse dates in column '{date_column}': {str(e)}")
    
    def _log_initial_stats(self, df: pd.DataFrame, date_column: str, rainfall_column: str):
        """Log initial data statistics."""
        stats = {
            'total_records': len(df),
            'date_range': f"{df[date_column].min()} to {df[date_column].max()}",
            'missing_dates': df[date_column].isna().sum(),
            'missing_rainfall': df[rainfall_column].isna().sum(),
            'rainfall_range': f"{df[rainfall_column].min():.1f} to {df[rainfall_column].max():.1f} mm"
        }
        
        self.cleaning_log.append({
            'step': 'initial_load',
            'timestamp': datetime.now().isoformat(),
            'statistics': stats
        })
    
    def handle_missing_values(self, df: pd.DataFrame, 
                            date_column: str = 'date',
                            rainfall_column: str = 'rainfall_mm',
                            method: str = 'smart') -> pd.DataFrame:
        """
        Handle missing values in rainfall data using appropriate methods.
        
        Args:
            df: Input DataFrame
            date_column: Name of the date column
            rainfall_column: Name of the rainfall column
            method: Method for handling missing values
                   - 'smart': Intelligent method based on weather patterns
                   - 'zero': Fill with zeros (assume no rain)
                   - 'forward_fill': Forward fill from previous day
                   - 'interpolate': Linear interpolation
                   - 'drop': Drop missing values
        
        Returns:
            DataFrame with missing values handled
        """
        print(f"\n🔧 Handling missing values using '{method}' method...")
        
        df_clean = df.copy()
        initial_missing = df_clean[rainfall_column].isna().sum()
        
        if initial_missing == 0:
            print(f"   • No missing values found in rainfall data")
            return df_clean
        
        print(f"   • Found {initial_missing} missing rainfall values ({initial_missing/len(df_clean)*100:.1f}%)")
        
        if method == 'smart':
            df_clean = self._smart_missing_value_handling(df_clean, date_column, rainfall_column)
        
        elif method == 'zero':
            df_clean[rainfall_column] = df_clean[rainfall_column].fillna(0)
            print(f"   • Filled missing values with zeros")
        
        elif method == 'forward_fill':
            df_clean[rainfall_column] = df_clean[rainfall_column].fillna(method='ffill')
            # Fill any remaining NaN (at the beginning) with 0
            df_clean[rainfall_column] = df_clean[rainfall_column].fillna(0)
            print(f"   • Applied forward fill")
        
        elif method == 'interpolate':
            df_clean[rainfall_column] = df_clean[rainfall_column].interpolate(method='linear')
            # Fill any remaining NaN with 0
            df_clean[rainfall_column] = df_clean[rainfall_column].fillna(0)
            print(f"   • Applied linear interpolation")
        
        elif method == 'drop':
            initial_length = len(df_clean)
            df_clean = df_clean.dropna(subset=[rainfall_column])
            dropped = initial_length - len(df_clean)
            print(f"   • Dropped {dropped} rows with missing values")
        
        else:
            raise ValueError(f"Unknown missing value method: {method}")
        
        # Log the changes
        final_missing = df_clean[rainfall_column].isna().sum()
        self.cleaning_log.append({
            'step': 'missing_values',
            'method': method,
            'initial_missing': initial_missing,
            'final_missing': final_missing,
            'records_processed': len(df_clean)
        })
        
        print(f"✅ Missing value handling complete. Remaining missing values: {final_missing}")
        
        return df_clean
    
    def _smart_missing_value_handling(self, df: pd.DataFrame, 
                                    date_column: str, 
                                    rainfall_column: str) -> pd.DataFrame:
        """
        Intelligent missing value handling based on Hong Kong weather patterns.
        """
        print(f"   • Applying smart missing value strategy...")
        
        df_clean = df.copy()
        
        # Add temporal features for smart filling
        df_clean['month'] = df_clean[date_column].dt.month
        df_clean['day_of_year'] = df_clean[date_column].dt.dayofyear
        
        # Strategy 1: Fill based on seasonal patterns
        missing_mask = df_clean[rainfall_column].isna()
        
        for idx in df_clean[missing_mask].index:
            month = df_clean.loc[idx, 'month']
            
            # Get surrounding days (±3 days) rainfall average
            date_val = df_clean.loc[idx, date_column]
            start_date = date_val - timedelta(days=3)
            end_date = date_val + timedelta(days=3)
            
            nearby_data = df_clean[
                (df_clean[date_column] >= start_date) & 
                (df_clean[date_column] <= end_date) & 
                (df_clean[rainfall_column].notna())
            ]
            
            if len(nearby_data) > 0:
                # Use average of nearby days
                fill_value = nearby_data[rainfall_column].mean()
            else:
                # Use seasonal default based on Hong Kong climate
                if month in self.hk_climate_ranges['dry_season_months']:
                    fill_value = 0.0  # Dry season - likely no rain
                else:
                    fill_value = 2.0  # Wet season - small amount possible
            
            df_clean.loc[idx, rainfall_column] = fill_value
        
        # Clean up temporary columns
        df_clean.drop(['month', 'day_of_year'], axis=1, inplace=True, errors='ignore')
        
        print(f"   • Applied seasonal and proximity-based filling")
        
        return df_clean
    
    def validate_and_fix_outliers(self, df: pd.DataFrame,
                                 rainfall_column: str = 'rainfall_mm',
                                 method: str = 'iqr',
                                 action: str = 'cap') -> pd.DataFrame:
        """
        Validate data ranges and handle outliers in rainfall data.
        
        Args:
            df: Input DataFrame
            rainfall_column: Name of the rainfall column
            method: Method for outlier detection ('iqr', 'zscore', 'hk_climate')
            action: Action for outliers ('cap', 'remove', 'flag')
        
        Returns:
            DataFrame with outliers handled
        """
        print(f"\n🔍 Validating data ranges and detecting outliers using '{method}' method...")
        
        df_clean = df.copy()
        initial_count = len(df_clean)
        
        # Basic range validation
        print(f"   • Checking basic rainfall range (0 to {self.max_daily_rainfall} mm)...")
        
        # Fix negative values (set to 0)
        negative_count = (df_clean[rainfall_column] < 0).sum()
        if negative_count > 0:
            print(f"   • Found {negative_count} negative values - setting to 0")
            df_clean.loc[df_clean[rainfall_column] < 0, rainfall_column] = 0
        
        # Detect outliers using specified method
        outliers_mask = self._detect_outliers(df_clean, rainfall_column, method)
        outliers_count = outliers_mask.sum()
        
        if outliers_count > 0:
            print(f"   • Found {outliers_count} outliers ({outliers_count/len(df_clean)*100:.1f}%)")
            
            if action == 'cap':
                df_clean = self._cap_outliers(df_clean, rainfall_column, outliers_mask)
            elif action == 'remove':
                df_clean = df_clean[~outliers_mask].reset_index(drop=True)
                print(f"   • Removed {outliers_count} outlier records")
            elif action == 'flag':
                df_clean['outlier_flag'] = outliers_mask
                print(f"   • Flagged {outliers_count} outliers in 'outlier_flag' column")
        else:
            print(f"   • No outliers detected")
        
        # Log the validation results
        self.cleaning_log.append({
            'step': 'outlier_handling',
            'method': method,
            'action': action,
            'initial_records': initial_count,
            'final_records': len(df_clean),
            'outliers_found': outliers_count,
            'negative_values_fixed': negative_count
        })
        
        print(f"✅ Data validation complete. Final record count: {len(df_clean)}")
        
        return df_clean
    
    def _detect_outliers(self, df: pd.DataFrame, rainfall_column: str, method: str) -> pd.Series:
        """
        Detect outliers using various methods.
        
        Returns:
            Boolean series indicating outlier positions
        """
        if method == 'iqr':
            Q1 = df[rainfall_column].quantile(0.25)
            Q3 = df[rainfall_column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            # For rainfall, lower bound should not be below 0
            lower_bound = max(0, lower_bound)
            
            outliers = (df[rainfall_column] < lower_bound) | (df[rainfall_column] > upper_bound)
            print(f"   • IQR bounds: {lower_bound:.1f} to {upper_bound:.1f} mm")
            
        elif method == 'zscore':
            z_scores = np.abs((df[rainfall_column] - df[rainfall_column].mean()) / df[rainfall_column].std())
            outliers = z_scores > 3
            print(f"   • Z-score threshold: 3.0")
            
        elif method == 'hk_climate':
            # Hong Kong climate-based outlier detection
            outliers = df[rainfall_column] > self.max_daily_rainfall
            print(f"   • HK climate threshold: {self.max_daily_rainfall} mm")
            
        else:
            raise ValueError(f"Unknown outlier detection method: {method}")
        
        return outliers
    
    def _cap_outliers(self, df: pd.DataFrame, rainfall_column: str, outliers_mask: pd.Series) -> pd.DataFrame:
        """
        Cap outliers at reasonable limits for Hong Kong rainfall.
        """
        df_clean = df.copy()
        
        # Cap extremely high values at maximum realistic daily rainfall
        high_outliers = df_clean[rainfall_column] > self.max_daily_rainfall
        capped_count = high_outliers.sum()
        
        if capped_count > 0:
            df_clean.loc[high_outliers, rainfall_column] = self.max_daily_rainfall
            print(f"   • Capped {capped_count} values at {self.max_daily_rainfall} mm")
        
        return df_clean
    
    def ensure_date_continuity(self, df: pd.DataFrame,
                              date_column: str = 'date',
                              rainfall_column: str = 'rainfall_mm',
                              fill_missing_dates: bool = True) -> pd.DataFrame:
        """
        Ensure continuous date sequence and fill missing dates if requested.
        
        Args:
            df: Input DataFrame
            date_column: Name of the date column
            rainfall_column: Name of the rainfall column
            fill_missing_dates: Whether to fill missing dates in sequence
        
        Returns:
            DataFrame with continuous date sequence
        """
        print(f"\n📅 Checking date continuity...")
        
        df_clean = df.copy()
        
        # Sort by date
        df_clean = df_clean.sort_values(date_column).reset_index(drop=True)
        
        # Check for date gaps
        df_clean['date_diff'] = df_clean[date_column].diff().dt.days
        gaps = df_clean[df_clean['date_diff'] > 1]
        
        if len(gaps) > 0:
            print(f"   • Found {len(gaps)} date gaps")
            
            if fill_missing_dates:
                print(f"   • Filling missing dates...")
                
                # Create complete date range
                start_date = df_clean[date_column].min()
                end_date = df_clean[date_column].max()
                complete_dates = pd.date_range(start=start_date, end=end_date, freq='D')
                
                # Create complete DataFrame
                complete_df = pd.DataFrame({date_column: complete_dates})
                
                # Merge with existing data
                df_clean = complete_df.merge(df_clean.drop('date_diff', axis=1), 
                                           on=date_column, how='left')
                
                # Fill missing rainfall values with 0 (assume no rain on missing days)
                df_clean[rainfall_column] = df_clean[rainfall_column].fillna(0)
                
                # Fill other columns if they exist
                for col in df_clean.columns:
                    if col not in [date_column, rainfall_column]:
                        if df_clean[col].dtype == 'object':
                            df_clean[col] = df_clean[col].fillna('Unknown')
                        else:
                            df_clean[col] = df_clean[col].fillna(0)
                
                added_dates = len(complete_dates) - len(df.drop_duplicates(subset=[date_column]))
                print(f"   • Added {added_dates} missing dates")
            else:
                print(f"   • Date gaps identified but not filled (fill_missing_dates=False)")
        else:
            print(f"   • No date gaps found")
        
        # Remove duplicate dates (keep first occurrence)
        initial_length = len(df_clean)
        df_clean = df_clean.drop_duplicates(subset=[date_column], keep='first')
        duplicates_removed = initial_length - len(df_clean)
        
        if duplicates_removed > 0:
            print(f"   • Removed {duplicates_removed} duplicate dates")
        
        # Clean up temporary columns
        df_clean.drop(['date_diff'], axis=1, inplace=True, errors='ignore')
        
        # Log the results
        self.cleaning_log.append({
            'step': 'date_continuity',
            'gaps_found': len(gaps) if len(gaps) > 0 else 0,
            'missing_dates_filled': fill_missing_dates,
            'duplicates_removed': duplicates_removed,
            'final_records': len(df_clean)
        })
        
        print(f"✅ Date continuity check complete. Final records: {len(df_clean)}")
        
        return df_clean
    
    def comprehensive_clean(self, df: pd.DataFrame,
                          date_column: str = 'date',
                          rainfall_column: str = 'rainfall_mm',
                          missing_method: str = 'smart',
                          outlier_method: str = 'iqr',
                          outlier_action: str = 'cap',
                          ensure_continuity: bool = True,
                          add_seasons: bool = True,
                          seasonal_method: str = 'meteorological',
                          generate_statistics: bool = False,
                          rainy_day_threshold: float = 0.1):
        """
        Perform comprehensive data cleaning pipeline with optional statistical analysis.
        
        Args:
            df: Input DataFrame
            date_column: Name of the date column
            rainfall_column: Name of the rainfall column
            missing_method: Method for handling missing values
            outlier_method: Method for outlier detection
            outlier_action: Action for handling outliers
            ensure_continuity: Whether to ensure date continuity
            add_seasons: Whether to add seasonal classification
            seasonal_method: Method for seasonal classification
            generate_statistics: Whether to generate comprehensive statistics
            rainy_day_threshold: Threshold (mm) for counting rainy days
        
        Returns:
            Comprehensively cleaned DataFrame, optionally with statistics dict
        """
        print("🧹 Starting comprehensive data cleaning pipeline...")
        print("=" * 60)
        
        df_clean = df.copy()
        
        # Step 1: Handle missing values
        df_clean = self.handle_missing_values(df_clean, date_column, rainfall_column, missing_method)
        
        # Step 2: Validate and fix outliers
        df_clean = self.validate_and_fix_outliers(df_clean, rainfall_column, outlier_method, outlier_action)
        
        # Step 3: Ensure date continuity
        if ensure_continuity:
            df_clean = self.ensure_date_continuity(df_clean, date_column, rainfall_column)
        
        # Step 4: Add seasonal classification
        if add_seasons:
            df_clean = self.add_seasonal_classification(df_clean, date_column, seasonal_method)
        
        # Step 5: Generate comprehensive statistics if requested
        if generate_statistics and 'season' in df_clean.columns:
            print("\n📊 Generating comprehensive statistical analysis...")
            statistics = {
                'precipitation_totals': self.calculate_seasonal_precipitation_totals(df_clean),
                'monthly_averages': self.calculate_monthly_averages_by_season(df_clean),
                'rainy_day_counts': self.count_rainy_days_by_season(df_clean, rainy_day_threshold),
                'comprehensive_table': self.generate_comprehensive_statistics_table(df_clean, rainy_day_threshold)
            }
            
            # Step 6: Final validation and summary
            self._final_validation_summary(df_clean, date_column, rainfall_column)
            
            # Step 7: Print comprehensive seasonal summary
            self.print_comprehensive_seasonal_summary(df_clean, statistics)
            
            print("\n✅ Comprehensive data cleaning and statistical analysis completed!")
            return df_clean, statistics
        
        # Step 6: Final validation and summary
        self._final_validation_summary(df_clean, date_column, rainfall_column)
        
        print("\n✅ Comprehensive data cleaning completed!")
        
        return df_clean
    
    def add_seasonal_classification(self, df: pd.DataFrame,
                                  date_column: str = 'date',
                                  method: str = 'meteorological') -> pd.DataFrame:
        """
        Add seasonal classification to rainfall data.
        
        Args:
            df: Input DataFrame with date column
            date_column: Name of the date column
            method: Classification method ('meteorological', 'astronomical', 'hk_climate')
        
        Returns:
            DataFrame with added seasonal columns
        """
        print(f"\n🍂 Adding seasonal classification using '{method}' method...")
        
        df_seasonal = df.copy()
        
        # Ensure date column is datetime
        if not pd.api.types.is_datetime64_any_dtype(df_seasonal[date_column]):
            df_seasonal[date_column] = pd.to_datetime(df_seasonal[date_column])
        
        # Extract temporal components
        df_seasonal['year'] = df_seasonal[date_column].dt.year
        df_seasonal['month'] = df_seasonal[date_column].dt.month
        df_seasonal['day_of_year'] = df_seasonal[date_column].dt.dayofyear
        df_seasonal['month_name'] = df_seasonal[date_column].dt.strftime('%B')
        
        # Apply seasonal classification
        if method == 'meteorological':
            df_seasonal['season'] = df_seasonal['month'].apply(self._get_meteorological_season)
        elif method == 'astronomical':
            df_seasonal['season'] = df_seasonal.apply(
                lambda row: self._get_astronomical_season(row['month'], row['day_of_year']), axis=1
            )
        elif method == 'hk_climate':
            df_seasonal['season'] = df_seasonal['month'].apply(self._get_hk_climate_season)
        else:
            raise ValueError(f"Unknown seasonal classification method: {method}")
        
        # Add season number (for sorting/analysis)
        season_numbers = {'Spring': 1, 'Summer': 2, 'Autumn': 3, 'Winter': 4}
        df_seasonal['season_number'] = df_seasonal['season'].map(season_numbers)
        
        # Log seasonal distribution
        season_counts = df_seasonal['season'].value_counts()
        print(f"   • Seasonal distribution:")
        for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
            if season in season_counts:
                count = season_counts[season]
                percentage = (count / len(df_seasonal)) * 100
                print(f"     - {season}: {count} days ({percentage:.1f}%)")
        
        print(f"✅ Seasonal classification completed using {method} method")
        
        return df_seasonal
    
    def _get_meteorological_season(self, month: int) -> str:
        """
        Get meteorological season based on month.
        Meteorological seasons: Dec-Feb (Winter), Mar-May (Spring), 
                               Jun-Aug (Summer), Sep-Nov (Autumn)
        """
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:  # months 9, 10, 11
            return 'Autumn'
    
    def _get_astronomical_season(self, month: int, day_of_year: int) -> str:
        """
        Get astronomical season based on solstices and equinoxes.
        Approximate dates for Northern Hemisphere:
        - Spring: March 20 (day ~79) to June 20 (day ~171)
        - Summer: June 21 (day ~172) to September 22 (day ~265)
        - Autumn: September 23 (day ~266) to December 20 (day ~354)
        - Winter: December 21 (day ~355) to March 19 (day ~78)
        """
        # Approximate day of year for season boundaries (non-leap year)
        spring_start = 79   # March 20
        summer_start = 172  # June 21
        autumn_start = 266  # September 23
        winter_start = 355  # December 21
        
        if spring_start <= day_of_year < summer_start:
            return 'Spring'
        elif summer_start <= day_of_year < autumn_start:
            return 'Summer'
        elif autumn_start <= day_of_year < winter_start:
            return 'Autumn'
        else:
            return 'Winter'
    
    def _get_hk_climate_season(self, month: int) -> str:
        """
        Get Hong Kong climate-based seasons considering local weather patterns.
        HK Climate seasons:
        - Winter: Dec-Feb (cool, dry northeast monsoon)
        - Spring: Mar-May (warm, humid, increasing rainfall)
        - Summer: Jun-Sep (hot, wet southwest monsoon, typhoon season)
        - Autumn: Oct-Nov (cool, dry, pleasant weather)
        """
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8, 9]:
            return 'Summer'  # Extended summer includes Sept (typhoon season)
        else:  # months 10, 11
            return 'Autumn'
    
    def get_seasonal_statistics(self, df: pd.DataFrame, 
                              rainfall_column: str = 'rainfall_mm') -> Dict[str, Dict[str, float]]:
        """
        Calculate comprehensive seasonal rainfall statistics.
        
        Args:
            df: DataFrame with seasonal classification
            rainfall_column: Name of the rainfall column
        
        Returns:
            Dictionary with seasonal statistics
        """
        if 'season' not in df.columns:
            raise ValueError("DataFrame must have 'season' column. Run add_seasonal_classification() first.")
        
        print(f"\n📊 Calculating seasonal rainfall statistics...")
        
        seasonal_stats = {}
        
        for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
            season_data = df[df['season'] == season][rainfall_column]
            
            if len(season_data) > 0:
                stats = {
                    'total_rainfall': season_data.sum(),
                    'mean_daily': season_data.mean(),
                    'median_daily': season_data.median(),
                    'max_daily': season_data.max(),
                    'min_daily': season_data.min(),
                    'std_dev': season_data.std(),
                    'total_days': len(season_data),
                    'rainy_days': (season_data > 0).sum(),
                    'dry_days': (season_data == 0).sum(),
                    'heavy_rain_days': (season_data > 50).sum(),
                    'extreme_rain_days': (season_data > 100).sum(),
                    'rainy_day_percentage': ((season_data > 0).sum() / len(season_data)) * 100
                }
                
                seasonal_stats[season] = stats
                
                print(f"   • {season:6}: {stats['total_rainfall']:6.1f}mm total, "
                      f"{stats['mean_daily']:5.1f}mm avg, {stats['rainy_days']:3d} rainy days")
        
        return seasonal_stats
    
    def create_seasonal_summary_table(self, seasonal_stats: Dict[str, Dict[str, float]]) -> pd.DataFrame:
        """
        Create a formatted table of seasonal statistics.
        
        Args:
            seasonal_stats: Dictionary from get_seasonal_statistics()
        
        Returns:
            DataFrame with formatted seasonal summary
        """
        summary_data = []
        
        for season, stats in seasonal_stats.items():
            summary_data.append({
                'Season': season,
                'Total Rainfall (mm)': f"{stats['total_rainfall']:.1f}",
                'Average Daily (mm)': f"{stats['mean_daily']:.1f}",
                'Max Daily (mm)': f"{stats['max_daily']:.1f}",
                'Total Days': stats['total_days'],
                'Rainy Days': stats['rainy_days'],
                'Rainy %': f"{stats['rainy_day_percentage']:.1f}%",
                'Heavy Rain Days': stats['heavy_rain_days']
            })
        
        summary_df = pd.DataFrame(summary_data)
        
        # Reorder by season
        season_order = ['Spring', 'Summer', 'Autumn', 'Winter']
        summary_df['Season'] = pd.Categorical(summary_df['Season'], categories=season_order, ordered=True)
        summary_df = summary_df.sort_values('Season').reset_index(drop=True)
        
        return summary_df
    
    def _final_validation_summary(self, df: pd.DataFrame, date_column: str, rainfall_column: str):
        """Generate final validation summary."""
        print(f"\n📋 FINAL DATA QUALITY SUMMARY")
        print("-" * 40)
        
        # Basic statistics
        total_records = len(df)
        date_range = f"{df[date_column].min().strftime('%Y-%m-%d')} to {df[date_column].max().strftime('%Y-%m-%d')}"
        missing_rainfall = df[rainfall_column].isna().sum()
        
        # Rainfall statistics
        rainfall_stats = {
            'total': df[rainfall_column].sum(),
            'mean': df[rainfall_column].mean(),
            'median': df[rainfall_column].median(),
            'max': df[rainfall_column].max(),
            'min': df[rainfall_column].min(),
            'std': df[rainfall_column].std()
        }
        
        # Quality indicators
        rainy_days = (df[rainfall_column] > 0).sum()
        heavy_rain_days = (df[rainfall_column] > 50).sum()
        extreme_rain_days = (df[rainfall_column] > 100).sum()
        
        print(f"📊 Data Overview:")
        print(f"   • Total records: {total_records:,}")
        print(f"   • Date range: {date_range}")
        print(f"   • Missing rainfall values: {missing_rainfall}")
        print(f"   • Data completeness: {(1-missing_rainfall/total_records)*100:.1f}%")
        
        print(f"\n🌧️ Rainfall Statistics:")
        print(f"   • Total rainfall: {rainfall_stats['total']:.1f} mm")
        print(f"   • Average daily: {rainfall_stats['mean']:.1f} mm")
        print(f"   • Median daily: {rainfall_stats['median']:.1f} mm")
        print(f"   • Maximum daily: {rainfall_stats['max']:.1f} mm")
        print(f"   • Standard deviation: {rainfall_stats['std']:.1f} mm")
        
        print(f"\n☔ Rain Day Analysis:")
        print(f"   • Rainy days (>0mm): {rainy_days} ({rainy_days/total_records*100:.1f}%)")
        print(f"   • Heavy rain days (>50mm): {heavy_rain_days}")
        print(f"   • Extreme rain days (>100mm): {extreme_rain_days}")
        
        # Log final summary
        self.cleaning_log.append({
            'step': 'final_summary',
            'timestamp': datetime.now().isoformat(),
            'total_records': total_records,
            'date_range': date_range,
            'missing_rainfall': missing_rainfall,
            'rainfall_statistics': rainfall_stats,
            'rain_days': {
                'rainy_days': rainy_days,
                'heavy_rain_days': heavy_rain_days,
                'extreme_rain_days': extreme_rain_days
            }
        })
    
    def get_cleaning_report(self) -> Dict:
        """
        Get comprehensive cleaning report.
        
        Returns:
            Dictionary containing all cleaning steps and statistics
        """
        return {
            'cleaning_steps': self.cleaning_log,
            'total_steps': len(self.cleaning_log),
            'cleaning_timestamp': datetime.now().isoformat()
        }
    
    def save_cleaned_data(self, df: pd.DataFrame, output_path: str) -> str:
        """
        Save cleaned data to file.
        
        Args:
            df: Cleaned DataFrame
            output_path: Output file path
        
        Returns:
            Path to saved file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if output_path.suffix.lower() == '.csv':
            df.to_csv(output_path, index=False)
        elif output_path.suffix.lower() in ['.xlsx', '.xls']:
            df.to_excel(output_path, index=False)
        else:
            # Default to CSV
            output_path = output_path.with_suffix('.csv')
            df.to_csv(output_path, index=False)
        
        print(f"💾 Cleaned data saved to: {output_path}")
        return str(output_path)

    def calculate_seasonal_precipitation_totals(self, df):
        """
        Group data by season and calculate total precipitation for each season.
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with 'season' and 'rainfall_mm' columns
            
        Returns:
        --------
        pd.DataFrame
            DataFrame with seasonal precipitation totals
        """
        if 'season' not in df.columns:
            raise ValueError("DataFrame must contain 'season' column. Use add_seasonal_classification() first.")
        
        seasonal_totals = df.groupby('season')['rainfall_mm'].agg([
            ('total_precipitation_mm', 'sum'),
            ('days_in_season', 'count'),
            ('average_daily_mm', 'mean'),
            ('median_daily_mm', 'median'),
            ('max_daily_mm', 'max'),
            ('min_daily_mm', 'min'),
            ('std_deviation_mm', 'std')
        ]).round(2)
        
        # Reset index to make season a column
        seasonal_totals = seasonal_totals.reset_index()
        
        # Calculate percentage of annual rainfall
        total_annual = seasonal_totals['total_precipitation_mm'].sum()
        seasonal_totals['percentage_of_annual'] = (seasonal_totals['total_precipitation_mm'] / total_annual * 100).round(1)
        
        # Reorder by standard season order
        season_order = ['Spring', 'Summer', 'Autumn', 'Winter']
        seasonal_totals['season_order'] = seasonal_totals['season'].map(
            {season: i for i, season in enumerate(season_order)}
        )
        seasonal_totals = seasonal_totals.sort_values('season_order').drop('season_order', axis=1)
        
        return seasonal_totals
    
    def calculate_monthly_averages_by_season(self, df):
        """
        Compute monthly averages for each season.
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with 'season', 'month', 'month_name', and 'rainfall_mm' columns
            
        Returns:
        --------
        pd.DataFrame
            DataFrame with monthly averages grouped by season
        """
        if not all(col in df.columns for col in ['season', 'month', 'rainfall_mm']):
            raise ValueError("DataFrame must contain 'season', 'month', and 'rainfall_mm' columns.")
        
        # Calculate monthly statistics within each season
        monthly_seasonal = df.groupby(['season', 'month', 'month_name'])['rainfall_mm'].agg([
            ('monthly_total_mm', 'sum'),
            ('monthly_average_mm', 'mean'),
            ('monthly_median_mm', 'median'),
            ('monthly_max_mm', 'max'),
            ('days_in_month', 'count')
        ]).round(2)
        
        monthly_seasonal = monthly_seasonal.reset_index()
        
        # Calculate seasonal averages for each month position
        seasonal_monthly_avg = df.groupby(['season'])['rainfall_mm'].agg([
            ('seasonal_daily_avg', 'mean')
        ]).reset_index()
        
        # Merge to add seasonal context
        monthly_seasonal = monthly_seasonal.merge(seasonal_monthly_avg, on='season')
        
        # Calculate how each month compares to its seasonal average
        monthly_seasonal['vs_seasonal_avg'] = (
            (monthly_seasonal['monthly_average_mm'] / monthly_seasonal['seasonal_daily_avg'] - 1) * 100
        ).round(1)
        
        # Sort by season and month
        season_order = ['Spring', 'Summer', 'Autumn', 'Winter']
        monthly_seasonal['season_order'] = monthly_seasonal['season'].map(
            {season: i for i, season in enumerate(season_order)}
        )
        monthly_seasonal = monthly_seasonal.sort_values(['season_order', 'month']).drop('season_order', axis=1)
        
        return monthly_seasonal
    
    def count_rainy_days_by_season(self, df, threshold_mm=0.1):
        """
        Count rainy days per season (precipitation > threshold).
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with 'season' and 'rainfall_mm' columns
        threshold_mm : float, default=0.1
            Minimum precipitation threshold to count as a rainy day (mm)
            
        Returns:
        --------
        pd.DataFrame
            DataFrame with rainy day counts and percentages by season
        """
        if not all(col in df.columns for col in ['season', 'rainfall_mm']):
            raise ValueError("DataFrame must contain 'season' and 'rainfall_mm' columns.")
        
        # Calculate rainy day statistics by season
        seasonal_rain_stats = df.groupby('season').agg({
            'rainfall_mm': [
                ('total_days', 'count'),
                ('rainy_days', lambda x: (x > threshold_mm).sum()),
                ('dry_days', lambda x: (x <= threshold_mm).sum()),
                ('light_rain_days', lambda x: ((x > threshold_mm) & (x <= 10)).sum()),
                ('moderate_rain_days', lambda x: ((x > 10) & (x <= 50)).sum()),
                ('heavy_rain_days', lambda x: ((x > 50) & (x <= 100)).sum()),
                ('extreme_rain_days', lambda x: (x > 100).sum()),
                ('max_daily_rainfall', 'max'),
                ('avg_on_rainy_days', lambda x: x[x > threshold_mm].mean() if (x > threshold_mm).any() else 0)
            ]
        })
        
        # Flatten column names
        seasonal_rain_stats.columns = seasonal_rain_stats.columns.droplevel(0)
        seasonal_rain_stats = seasonal_rain_stats.reset_index()
        
        # Calculate percentages
        seasonal_rain_stats['rainy_day_percentage'] = (
            seasonal_rain_stats['rainy_days'] / seasonal_rain_stats['total_days'] * 100
        ).round(1)
        
        seasonal_rain_stats['dry_day_percentage'] = (
            seasonal_rain_stats['dry_days'] / seasonal_rain_stats['total_days'] * 100
        ).round(1)
        
        # Round numerical columns
        numerical_cols = ['max_daily_rainfall', 'avg_on_rainy_days']
        for col in numerical_cols:
            seasonal_rain_stats[col] = seasonal_rain_stats[col].round(2)
        
        # Sort by season order
        season_order = ['Spring', 'Summer', 'Autumn', 'Winter']
        seasonal_rain_stats['season_order'] = seasonal_rain_stats['season'].map(
            {season: i for i, season in enumerate(season_order)}
        )
        seasonal_rain_stats = seasonal_rain_stats.sort_values('season_order').drop('season_order', axis=1)
        
        return seasonal_rain_stats
    
    def generate_comprehensive_statistics_table(self, df, threshold_mm=0.1):
        """
        Generate a comprehensive summary statistics table combining all seasonal analyses.
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with seasonal classification applied
        threshold_mm : float, default=0.1
            Minimum precipitation threshold for rainy day classification
            
        Returns:
        --------
        pd.DataFrame
            Comprehensive statistics table with all key metrics by season
        """
        if 'season' not in df.columns:
            raise ValueError("DataFrame must contain 'season' column. Use add_seasonal_classification() first.")
        
        # Get all component statistics
        precipitation_totals = self.calculate_seasonal_precipitation_totals(df)
        rainy_day_stats = self.count_rainy_days_by_season(df, threshold_mm)
        
        # Merge all statistics
        comprehensive_stats = precipitation_totals.merge(
            rainy_day_stats[['season', 'rainy_days', 'rainy_day_percentage', 'dry_days', 
                           'light_rain_days', 'moderate_rain_days', 'heavy_rain_days', 
                           'extreme_rain_days', 'avg_on_rainy_days']], 
            on='season'
        )
        
        # Add some derived metrics
        comprehensive_stats['rainfall_intensity'] = (
            comprehensive_stats['total_precipitation_mm'] / comprehensive_stats['rainy_days']
        ).round(2)
        
        comprehensive_stats['seasonal_efficiency'] = (
            comprehensive_stats['rainy_day_percentage'] / 100 * comprehensive_stats['average_daily_mm']
        ).round(2)
        
        # Reorder columns for better readability
        column_order = [
            'season', 'days_in_season', 'total_precipitation_mm', 'percentage_of_annual',
            'average_daily_mm', 'median_daily_mm', 'max_daily_mm', 'std_deviation_mm',
            'rainy_days', 'rainy_day_percentage', 'dry_days', 
            'light_rain_days', 'moderate_rain_days', 'heavy_rain_days', 'extreme_rain_days',
            'avg_on_rainy_days', 'rainfall_intensity', 'seasonal_efficiency'
        ]
        
        # Select and reorder columns that exist
        available_columns = [col for col in column_order if col in comprehensive_stats.columns]
        comprehensive_stats = comprehensive_stats[available_columns]
        
        return comprehensive_stats
    
    def save_processed_data_with_validation(self, df, output_path, include_metadata=True, 
                                          validate_before_save=True):
        """
        Save processed data to CSV file with comprehensive validation and metadata.
        
        Parameters:
        -----------
        df : pd.DataFrame
            Processed DataFrame to save
        output_path : str
            Path for output CSV file
        include_metadata : bool, default=True
            Whether to create accompanying metadata file
        validate_before_save : bool, default=True
            Whether to perform validation before saving
            
        Returns:
        --------
        dict
            Dictionary with save results and validation metrics
        """
        import os
        from pathlib import Path
        
        print(f"\n💾 SAVING PROCESSED DATA WITH VALIDATION")
        print("=" * 45)
        
        save_results = {
            'success': False,
            'output_path': None,
            'metadata_path': None,
            'validation_results': None,
            'data_quality_score': None,
            'errors': []
        }
        
        try:
            # Create output directory if it doesn't exist
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Validation before saving
            if validate_before_save:
                print(f"🔍 Performing pre-save validation...")
                validation_results = self.comprehensive_data_validation(df)
                save_results['validation_results'] = validation_results
                
                # Check if validation passed critical checks
                critical_issues = validation_results.get('critical_issues', [])
                if critical_issues:
                    error_msg = f"Critical validation issues found: {critical_issues}"
                    save_results['errors'].append(error_msg)
                    print(f"❌ {error_msg}")
                    return save_results
                
                save_results['data_quality_score'] = validation_results.get('overall_quality_score', 0)
                print(f"✅ Validation passed (Quality Score: {save_results['data_quality_score']:.1f}/100)")
            
            # Save main CSV file
            df.to_csv(output_path, index=False)
            save_results['output_path'] = str(output_path)
            print(f"✅ Data saved to: {output_path}")
            
            # Create metadata file if requested
            if include_metadata:
                metadata_path = output_path.with_suffix('.metadata.json')
                metadata = self._create_data_metadata(df, validation_results if validate_before_save else None)
                
                import json
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2, default=str)
                
                save_results['metadata_path'] = str(metadata_path)
                print(f"✅ Metadata saved to: {metadata_path}")
            
            # Save summary report
            summary_path = output_path.with_suffix('.summary.txt')
            self._create_summary_report(df, summary_path, validation_results if validate_before_save else None)
            print(f"✅ Summary report saved to: {summary_path}")
            
            save_results['success'] = True
            print(f"\n🎉 Data successfully saved with validation complete!")
            
        except Exception as e:
            error_msg = f"Error saving processed data: {str(e)}"
            save_results['errors'].append(error_msg)
            print(f"❌ {error_msg}")
            import traceback
            traceback.print_exc()
        
        return save_results
    
    def comprehensive_data_validation(self, df):
        """
        Perform comprehensive validation of processed rainfall data.
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame to validate
            
        Returns:
        --------
        dict
            Comprehensive validation results
        """
        print(f"\n🔍 COMPREHENSIVE DATA VALIDATION")
        print("=" * 35)
        
        validation_results = {
            'total_records': len(df),
            'validation_timestamp': pd.Timestamp.now(),
            'critical_issues': [],
            'warnings': [],
            'quality_metrics': {},
            'column_validation': {},
            'data_integrity_checks': {},
            'overall_quality_score': 0
        }
        
        try:
            # Basic structure validation
            print(f"📋 Basic Structure Validation:")
            
            # Check required columns
            required_columns = ['date', 'rainfall_mm']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                validation_results['critical_issues'].append(f"Missing required columns: {missing_columns}")
                print(f"   ❌ Missing columns: {missing_columns}")
            else:
                print(f"   ✅ All required columns present")
            
            # Date column validation
            if 'date' in df.columns:
                print(f"\n📅 Date Column Validation:")
                date_validation = self._validate_date_column(df['date'])
                validation_results['column_validation']['date'] = date_validation
                
                if date_validation['has_nulls']:
                    validation_results['warnings'].append(f"Date column has {date_validation['null_count']} null values")
                    print(f"   ⚠️ {date_validation['null_count']} null dates found")
                else:
                    print(f"   ✅ No null dates")
                
                if not date_validation['is_sorted']:
                    validation_results['warnings'].append("Dates are not in chronological order")
                    print(f"   ⚠️ Dates not in chronological order")
                else:
                    print(f"   ✅ Dates in chronological order")
                
                print(f"   📊 Date range: {date_validation['min_date']} to {date_validation['max_date']}")
                print(f"   📊 Date gaps: {date_validation['gaps']} missing days")
            
            # Rainfall column validation
            if 'rainfall_mm' in df.columns:
                print(f"\n🌧️ Rainfall Column Validation:")
                rainfall_validation = self._validate_rainfall_column(df['rainfall_mm'])
                validation_results['column_validation']['rainfall_mm'] = rainfall_validation
                
                if rainfall_validation['has_negatives']:
                    validation_results['critical_issues'].append(f"Negative rainfall values found: {rainfall_validation['negative_count']}")
                    print(f"   ❌ {rainfall_validation['negative_count']} negative values found")
                else:
                    print(f"   ✅ No negative rainfall values")
                
                if rainfall_validation['extreme_outliers'] > 0:
                    validation_results['warnings'].append(f"Extreme outliers detected: {rainfall_validation['extreme_outliers']}")
                    print(f"   ⚠️ {rainfall_validation['extreme_outliers']} extreme outliers (>{self.max_daily_rainfall}mm)")
                else:
                    print(f"   ✅ No extreme outliers detected")
                
                print(f"   📊 Range: {rainfall_validation['min_value']:.1f} to {rainfall_validation['max_value']:.1f} mm")
                print(f"   📊 Mean: {rainfall_validation['mean_value']:.2f} mm, Std: {rainfall_validation['std_value']:.2f} mm")
            
            # Seasonal validation (if seasons present)
            if 'season' in df.columns:
                print(f"\n🌺 Seasonal Classification Validation:")
                seasonal_validation = self._validate_seasonal_classification(df)
                validation_results['column_validation']['season'] = seasonal_validation
                
                expected_seasons = {'Spring', 'Summer', 'Autumn', 'Winter'}
                actual_seasons = set(df['season'].unique())
                missing_seasons = expected_seasons - actual_seasons
                
                if missing_seasons:
                    validation_results['warnings'].append(f"Missing seasons in data: {missing_seasons}")
                    print(f"   ⚠️ Missing seasons: {missing_seasons}")
                else:
                    print(f"   ✅ All four seasons represented")
                
                print(f"   📊 Season distribution: {dict(df['season'].value_counts())}")
            
            # Data integrity checks
            print(f"\n🔒 Data Integrity Checks:")
            integrity_checks = self._perform_integrity_checks(df)
            validation_results['data_integrity_checks'] = integrity_checks
            
            # Duplicate records
            if integrity_checks['duplicate_count'] > 0:
                validation_results['warnings'].append(f"Duplicate records found: {integrity_checks['duplicate_count']}")
                print(f"   ⚠️ {integrity_checks['duplicate_count']} duplicate records")
            else:
                print(f"   ✅ No duplicate records")
            
            # Data completeness
            completeness = integrity_checks['completeness_percentage']
            print(f"   📊 Data completeness: {completeness:.1f}%")
            
            if completeness < 95:
                validation_results['warnings'].append(f"Data completeness below 95%: {completeness:.1f}%")
            
            # Calculate overall quality score
            quality_score = self._calculate_quality_score(validation_results)
            validation_results['overall_quality_score'] = quality_score
            validation_results['quality_metrics'] = {
                'completeness_score': min(completeness, 100),
                'integrity_score': 100 - (len(validation_results['critical_issues']) * 20 + len(validation_results['warnings']) * 5),
                'structure_score': 100 if not validation_results['critical_issues'] else 60
            }
            
            print(f"\n📊 VALIDATION SUMMARY:")
            print(f"   Overall Quality Score: {quality_score:.1f}/100")
            print(f"   Critical Issues: {len(validation_results['critical_issues'])}")
            print(f"   Warnings: {len(validation_results['warnings'])}")
            
            if validation_results['critical_issues']:
                print(f"\n❌ Critical Issues:")
                for issue in validation_results['critical_issues']:
                    print(f"   • {issue}")
            
            if validation_results['warnings']:
                print(f"\n⚠️ Warnings:")
                for warning in validation_results['warnings']:
                    print(f"   • {warning}")
            
            if quality_score >= 90:
                print(f"\n✅ Data quality: EXCELLENT")
            elif quality_score >= 80:
                print(f"\n✅ Data quality: GOOD")
            elif quality_score >= 70:
                print(f"\n⚠️ Data quality: FAIR")
            else:
                print(f"\n❌ Data quality: POOR")
        
        except Exception as e:
            error_msg = f"Error during validation: {str(e)}"
            validation_results['critical_issues'].append(error_msg)
            print(f"❌ {error_msg}")
        
        return validation_results
    
    def print_comprehensive_seasonal_summary(self, df, statistics=None):
        """
        Print a comprehensive summary of seasonal statistics with formatting.
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with seasonal classification
        statistics : dict, optional
            Pre-calculated statistics dictionary
        """
        print(f"\n📊 COMPREHENSIVE SEASONAL STATISTICS SUMMARY")
        print("=" * 55)
        
        try:
            if 'season' not in df.columns:
                print(f"❌ No seasonal classification found. Run add_seasonal_classification() first.")
                return
            
            # Generate statistics if not provided
            if statistics is None:
                print(f"🔄 Calculating seasonal statistics...")
                statistics = {
                    'precipitation_totals': self.calculate_seasonal_precipitation_totals(df),
                    'rainy_day_counts': self.count_rainy_days_by_season(df),
                    'comprehensive_table': self.generate_comprehensive_statistics_table(df)
                }
            
            # Overall dataset summary
            total_days = len(df)
            total_rainfall = df['rainfall_mm'].sum()
            avg_daily = df['rainfall_mm'].mean()
            rainy_days = (df['rainfall_mm'] > 0.1).sum()
            
            print(f"\n🌧️ OVERALL DATASET SUMMARY")
            print(f"{'='*30}")
            print(f"   Total Days Analyzed: {total_days:,}")
            print(f"   Date Range: {df['date'].min()} to {df['date'].max()}")
            print(f"   Total Rainfall: {total_rainfall:,.1f} mm")
            print(f"   Average Daily: {avg_daily:.2f} mm")
            print(f"   Rainy Days (>0.1mm): {rainy_days} ({rainy_days/total_days*100:.1f}%)")
            print(f"   Dry Days: {total_days - rainy_days} ({(total_days-rainy_days)/total_days*100:.1f}%)")
            
            # Seasonal breakdown
            print(f"\n🌺 SEASONAL BREAKDOWN")
            print(f"{'='*25}")
            
            if 'precipitation_totals' in statistics:
                precip_totals = statistics['precipitation_totals']
                
                for _, row in precip_totals.iterrows():
                    season = row['season']
                    print(f"\n   🌿 {season.upper()}:")
                    print(f"      Days in Season: {row['days_in_season']}")
                    print(f"      Total Rainfall: {row['total_precipitation_mm']:,.1f} mm ({row['percentage_of_annual']:.1f}% of annual)")
                    print(f"      Daily Average: {row['average_daily_mm']:.2f} mm")
                    print(f"      Daily Median: {row['median_daily_mm']:.2f} mm")
                    print(f"      Maximum Daily: {row['max_daily_mm']:.1f} mm")
                    print(f"      Standard Dev: {row['std_deviation_mm']:.2f} mm")
            
            # Rainy day analysis
            if 'rainy_day_counts' in statistics:
                print(f"\n☔ RAINY DAY ANALYSIS")
                print(f"{'='*23}")
                
                rainy_counts = statistics['rainy_day_counts']
                
                for _, row in rainy_counts.iterrows():
                    season = row['season']
                    print(f"\n   🌧️ {season.upper()}:")
                    print(f"      Rainy Days: {row['rainy_days']} ({row['rainy_day_percentage']:.1f}%)")
                    print(f"      Light Rain (0.1-10mm): {row['light_rain_days']} days")
                    print(f"      Moderate Rain (10-50mm): {row['moderate_rain_days']} days")
                    print(f"      Heavy Rain (50-100mm): {row['heavy_rain_days']} days")
                    print(f"      Extreme Rain (>100mm): {row['extreme_rain_days']} days")
                    print(f"      Avg on Rainy Days: {row['avg_on_rainy_days']:.1f} mm")
                    print(f"      Max Daily Rainfall: {row['max_daily_rainfall']:.1f} mm")
            
            # Key insights
            print(f"\n🔍 KEY INSIGHTS")
            print(f"{'='*15}")
            
            if 'precipitation_totals' in statistics:
                precip_totals = statistics['precipitation_totals']
                wettest = precip_totals.loc[precip_totals['total_precipitation_mm'].idxmax()]
                driest = precip_totals.loc[precip_totals['total_precipitation_mm'].idxmin()]
                
                print(f"   • Wettest Season: {wettest['season']} ({wettest['total_precipitation_mm']:.1f}mm)")
                print(f"   • Driest Season: {driest['season']} ({driest['total_precipitation_mm']:.1f}mm)")
                print(f"   • Seasonal Contrast: {wettest['total_precipitation_mm']/driest['total_precipitation_mm']:.1f}x difference")
                
                # Most/least rainy seasons
                if 'rainy_day_counts' in statistics:
                    rainy_counts = statistics['rainy_day_counts']
                    most_rainy = rainy_counts.loc[rainy_counts['rainy_day_percentage'].idxmax()]
                    least_rainy = rainy_counts.loc[rainy_counts['rainy_day_percentage'].idxmin()]
                    
                    print(f"   • Most Rainy Season: {most_rainy['season']} ({most_rainy['rainy_day_percentage']:.1f}% rainy days)")
                    print(f"   • Least Rainy Season: {least_rainy['season']} ({least_rainy['rainy_day_percentage']:.1f}% rainy days)")
            
            # Data quality summary
            print(f"\n✅ DATA QUALITY SUMMARY")
            print(f"{'='*25}")
            
            # Check for missing data
            missing_dates = self._check_date_continuity(df)
            missing_rainfall = df['rainfall_mm'].isna().sum()
            
            print(f"   • Date Continuity: {'✅ Complete' if missing_dates == 0 else f'⚠️ {missing_dates} gaps'}")
            print(f"   • Rainfall Data: {'✅ Complete' if missing_rainfall == 0 else f'⚠️ {missing_rainfall} missing'}")
            print(f"   • Seasonal Classification: {'✅ Applied' if 'season' in df.columns else '❌ Not applied'}")
            
            # Outlier summary
            extreme_values = (df['rainfall_mm'] > self.max_daily_rainfall).sum()
            print(f"   • Extreme Values (>{self.max_daily_rainfall}mm): {'✅ None' if extreme_values == 0 else f'⚠️ {extreme_values} found'}")
            
            print(f"\n🎉 SEASONAL SUMMARY COMPLETE!")
            
        except Exception as e:
            print(f"❌ Error generating seasonal summary: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def _validate_date_column(self, date_series):
        """Validate date column and return metrics."""
        validation = {
            'has_nulls': date_series.isna().any(),
            'null_count': date_series.isna().sum(),
            'is_sorted': date_series.is_monotonic_increasing,
            'min_date': date_series.min(),
            'max_date': date_series.max(),
            'unique_count': date_series.nunique(),
            'total_count': len(date_series),
            'gaps': 0
        }
        
        # Check for date gaps
        if not validation['has_nulls'] and len(date_series) > 1:
            date_range = pd.date_range(validation['min_date'], validation['max_date'], freq='D')
            expected_days = len(date_range)
            actual_days = validation['unique_count']
            validation['gaps'] = expected_days - actual_days
        
        return validation
    
    def _validate_rainfall_column(self, rainfall_series):
        """Validate rainfall column and return metrics."""
        validation = {
            'has_nulls': rainfall_series.isna().any(),
            'null_count': rainfall_series.isna().sum(),
            'has_negatives': (rainfall_series < 0).any(),
            'negative_count': (rainfall_series < 0).sum(),
            'min_value': rainfall_series.min(),
            'max_value': rainfall_series.max(),
            'mean_value': rainfall_series.mean(),
            'std_value': rainfall_series.std(),
            'zero_count': (rainfall_series == 0).sum(),
            'extreme_outliers': (rainfall_series > self.max_daily_rainfall).sum()
        }
        
        return validation
    
    def _validate_seasonal_classification(self, df):
        """Validate seasonal classification consistency."""
        validation = {
            'has_season_column': 'season' in df.columns,
            'seasons_present': list(df['season'].unique()) if 'season' in df.columns else [],
            'season_distribution': dict(df['season'].value_counts()) if 'season' in df.columns else {},
            'consistent_mapping': True
        }
        
        # Check month-season consistency if month column exists
        if 'season' in df.columns and 'month' in df.columns:
            month_season_mapping = df.groupby('month')['season'].unique()
            inconsistent_months = []
            
            for month, seasons in month_season_mapping.items():
                if len(seasons) > 1:
                    inconsistent_months.append((month, seasons))
            
            if inconsistent_months:
                validation['consistent_mapping'] = False
                validation['inconsistent_months'] = inconsistent_months
        
        return validation
    
    def _perform_integrity_checks(self, df):
        """Perform comprehensive data integrity checks."""
        checks = {
            'total_records': len(df),
            'duplicate_count': df.duplicated().sum(),
            'completeness_percentage': ((df.size - df.isna().sum().sum()) / df.size) * 100,
            'column_count': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024
        }
        
        return checks
    
    def _calculate_quality_score(self, validation_results):
        """Calculate overall data quality score (0-100)."""
        base_score = 100
        
        # Deduct for critical issues
        critical_penalty = len(validation_results['critical_issues']) * 25
        
        # Deduct for warnings
        warning_penalty = len(validation_results['warnings']) * 5
        
        # Adjust for completeness
        integrity_checks = validation_results.get('data_integrity_checks', {})
        completeness = integrity_checks.get('completeness_percentage', 100)
        completeness_penalty = max(0, (100 - completeness) * 2)
        
        final_score = max(0, base_score - critical_penalty - warning_penalty - completeness_penalty)
        
        return final_score
    
    def _create_data_metadata(self, df, validation_results=None):
        """Create metadata dictionary for the processed data."""
        metadata = {
            'creation_timestamp': pd.Timestamp.now().isoformat(),
            'data_summary': {
                'total_records': len(df),
                'date_range': {
                    'start': df['date'].min().isoformat() if 'date' in df.columns else None,
                    'end': df['date'].max().isoformat() if 'date' in df.columns else None
                },
                'columns': list(df.columns),
                'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()}
            },
            'processing_info': {
                'has_seasonal_classification': 'season' in df.columns,
                'seasonal_method': 'meteorological',  # Default assumption
                'cleaning_applied': True
            }
        }
        
        # Add validation results if available
        if validation_results:
            metadata['validation'] = {
                'quality_score': validation_results.get('overall_quality_score', 0),
                'critical_issues_count': len(validation_results.get('critical_issues', [])),
                'warnings_count': len(validation_results.get('warnings', [])),
                'validation_timestamp': validation_results.get('validation_timestamp', '').isoformat() if validation_results.get('validation_timestamp') else ''
            }
        
        # Add rainfall statistics if available
        if 'rainfall_mm' in df.columns:
            metadata['rainfall_statistics'] = {
                'total_rainfall_mm': float(df['rainfall_mm'].sum()),
                'average_daily_mm': float(df['rainfall_mm'].mean()),
                'max_daily_mm': float(df['rainfall_mm'].max()),
                'rainy_days_count': int((df['rainfall_mm'] > 0.1).sum()),
                'dry_days_count': int((df['rainfall_mm'] <= 0.1).sum())
            }
        
        return metadata
    
    def _create_summary_report(self, df, output_path, validation_results=None):
        """Create a comprehensive text summary report."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("HONG KONG RAINFALL DATA PROCESSING SUMMARY REPORT\n")
                f.write("=" * 55 + "\n\n")
                
                # Basic information
                f.write(f"Report Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Dataset Records: {len(df):,}\n")
                
                if 'date' in df.columns:
                    f.write(f"Date Range: {df['date'].min()} to {df['date'].max()}\n")
                
                f.write(f"Columns: {', '.join(df.columns)}\n\n")
                
                # Rainfall summary
                if 'rainfall_mm' in df.columns:
                    f.write("RAINFALL STATISTICS\n")
                    f.write("-" * 20 + "\n")
                    f.write(f"Total Rainfall: {df['rainfall_mm'].sum():,.1f} mm\n")
                    f.write(f"Average Daily: {df['rainfall_mm'].mean():.2f} mm\n")
                    f.write(f"Maximum Daily: {df['rainfall_mm'].max():.1f} mm\n")
                    f.write(f"Standard Deviation: {df['rainfall_mm'].std():.2f} mm\n")
                    
                    rainy_days = (df['rainfall_mm'] > 0.1).sum()
                    f.write(f"Rainy Days (>0.1mm): {rainy_days} ({rainy_days/len(df)*100:.1f}%)\n")
                    f.write(f"Dry Days: {len(df) - rainy_days} ({(len(df)-rainy_days)/len(df)*100:.1f}%)\n\n")
                
                # Seasonal summary
                if 'season' in df.columns:
                    f.write("SEASONAL DISTRIBUTION\n")
                    f.write("-" * 21 + "\n")
                    
                    seasonal_summary = df.groupby('season')['rainfall_mm'].agg([
                        ('count', 'count'),
                        ('total', 'sum'),
                        ('average', 'mean')
                    ])
                    
                    for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
                        if season in seasonal_summary.index:
                            stats = seasonal_summary.loc[season]
                            f.write(f"{season:8}: {stats['count']:3d} days, {stats['total']:6.1f}mm total, {stats['average']:5.2f}mm avg\n")
                    f.write("\n")
                
                # Validation results
                if validation_results:
                    f.write("DATA QUALITY ASSESSMENT\n")
                    f.write("-" * 24 + "\n")
                    f.write(f"Overall Quality Score: {validation_results.get('overall_quality_score', 0):.1f}/100\n")
                    f.write(f"Critical Issues: {len(validation_results.get('critical_issues', []))}\n")
                    f.write(f"Warnings: {len(validation_results.get('warnings', []))}\n\n")
                    
                    if validation_results.get('critical_issues'):
                        f.write("Critical Issues:\n")
                        for issue in validation_results['critical_issues']:
                            f.write(f"  • {issue}\n")
                        f.write("\n")
                    
                    if validation_results.get('warnings'):
                        f.write("Warnings:\n")
                        for warning in validation_results['warnings']:
                            f.write(f"  • {warning}\n")
                        f.write("\n")
                
                f.write("PROCESSING PIPELINE COMPLETED SUCCESSFULLY\n")
                f.write("Data is ready for analysis and visualization.\n")
                
        except Exception as e:
            print(f"Warning: Could not create summary report: {e}")
    
    def _check_date_continuity(self, df):
        """Check for missing dates in the sequence."""
        if 'date' not in df.columns or len(df) == 0:
            return 0
        
        date_col = pd.to_datetime(df['date'])
        min_date = date_col.min()
        max_date = date_col.max()
        
        expected_range = pd.date_range(min_date, max_date, freq='D')
        actual_dates = set(date_col.dt.date)
        expected_dates = set(expected_range.date)
        
        missing_dates = expected_dates - actual_dates
        return len(missing_dates)


# Convenience function for quick cleaning
def clean_hk_rainfall_csv(input_file: str, 
                         output_file: Optional[str] = None,
                         **cleaning_kwargs) -> pd.DataFrame:
    """
    Convenience function to clean Hong Kong rainfall CSV data.
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to save cleaned data (optional)
        **cleaning_kwargs: Additional arguments for cleaning
    
    Returns:
        Cleaned DataFrame
    """
    cleaner = HKRainfallCleaner()
    
    # Read data
    df = cleaner.read_rainfall_csv(input_file)
    
    # Clean data
    df_clean = cleaner.comprehensive_clean(df, **cleaning_kwargs)
    
    # Save if output file specified
    if output_file:
        cleaner.save_cleaned_data(df_clean, output_file)
    
    return df_clean


if __name__ == "__main__":
    print("🧹 Hong Kong Rainfall Data Cleaning Module")
    print("This module provides comprehensive data cleaning for HK rainfall data")
    print("Use the HKRainfallCleaner class or clean_hk_rainfall_csv() function")