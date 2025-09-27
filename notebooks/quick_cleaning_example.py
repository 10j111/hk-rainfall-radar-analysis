"""
Quick Example: Clean Hong Kong Rainfall Data

This script shows a simple example of how to clean Hong Kong rainfall data
that has been collected from the Hong Kong Observatory.
"""

import sys
sys.path.append('src')

from hk_rainfall_collector import HKORainfallCollector
from hk_rainfall_cleaner import HKRainfallCleaner, clean_hk_rainfall_csv
import pandas as pd

def quick_cleaning_example():
    """
    Quick example of collecting and cleaning Hong Kong rainfall data.
    """
    print("🌧️ QUICK HONG KONG RAINFALL DATA CLEANING EXAMPLE")
    print("=" * 55)
    
    # Step 1: Collect some data first
    print("\n📡 Step 1: Collecting Hong Kong rainfall data...")
    collector = HKORainfallCollector()
    
    # Get 2024 rainfall data (will generate sample data if real API not available)
    rainfall_data = collector.get_daily_rainfall_2024()
    
    if not rainfall_data.empty:
        # Save the raw data
        raw_file = 'data/raw/hk_rainfall_sample.csv'
        rainfall_data.to_csv(raw_file, index=False)
        print(f"   ✓ Raw data saved to: {raw_file}")
        print(f"   ✓ Records collected: {len(rainfall_data)}")
    else:
        print("   ❌ No data could be collected")
        return
    
    # Step 2: Clean the data using the convenience function
    print(f"\n🧹 Step 2: Cleaning the data...")
    
    # Quick cleaning using convenience function
    cleaned_data = clean_hk_rainfall_csv(
        input_file=raw_file,
        output_file='data/processed/hk_rainfall_cleaned.csv',
        missing_method='smart',
        outlier_method='iqr',
        outlier_action='cap'
    )
    
    print(f"   ✓ Data cleaned successfully!")
    print(f"   ✓ Cleaned records: {len(cleaned_data)}")
    
    # Step 3: Show basic statistics
    print(f"\n📊 Step 3: Basic statistics of cleaned data...")
    
    print(f"   • Date range: {cleaned_data['date'].min()} to {cleaned_data['date'].max()}")
    print(f"   • Total rainfall: {cleaned_data['rainfall_mm'].sum():.1f} mm")
    print(f"   • Average daily: {cleaned_data['rainfall_mm'].mean():.1f} mm")
    print(f"   • Maximum daily: {cleaned_data['rainfall_mm'].max():.1f} mm")
    print(f"   • Rainy days: {(cleaned_data['rainfall_mm'] > 0).sum()}")
    print(f"   • Heavy rain days (>50mm): {(cleaned_data['rainfall_mm'] > 50).sum()}")
    
    # Step 4: Show monthly summary
    print(f"\n📅 Step 4: Monthly rainfall summary...")
    
    cleaned_data['date'] = pd.to_datetime(cleaned_data['date'])
    cleaned_data['month'] = cleaned_data['date'].dt.month
    cleaned_data['month_name'] = cleaned_data['date'].dt.strftime('%B')
    
    monthly_summary = cleaned_data.groupby('month_name')['rainfall_mm'].agg(['sum', 'mean', 'count']).round(1)
    monthly_summary.columns = ['Total (mm)', 'Average (mm)', 'Days']
    
    # Reorder months properly
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December']
    monthly_summary = monthly_summary.reindex([m for m in month_order if m in monthly_summary.index])
    
    print(monthly_summary)
    
    print(f"\n✅ Example completed! Cleaned data is ready for analysis.")
    
    return cleaned_data

def advanced_cleaning_example():
    """
    Advanced example with custom cleaning parameters.
    """
    print(f"\n🔧 ADVANCED CLEANING EXAMPLE")
    print("=" * 35)
    
    # Initialize cleaner with custom settings
    cleaner = HKRainfallCleaner()
    
    # Let's assume we have a CSV file to clean
    csv_file = 'data/raw/hk_rainfall_sample.csv'
    
    try:
        # Step 1: Read the data with custom parameters
        print(f"\n📖 Reading data with custom parameters...")
        df = cleaner.read_rainfall_csv(
            csv_file,
            date_column='date',
            rainfall_column='rainfall_mm'
        )
        
        # Step 2: Handle missing values with different methods
        print(f"\n🔧 Testing different missing value methods...")
        
        methods = ['smart', 'zero', 'forward_fill', 'interpolate']
        for method in methods:
            test_df = cleaner.handle_missing_values(df.copy(), method=method)
            missing_count = test_df['rainfall_mm'].isna().sum()
            print(f"   • {method:12} method: {missing_count} missing values remaining")
        
        # Use the smart method
        df_clean = cleaner.handle_missing_values(df, method='smart')
        
        # Step 3: Try different outlier detection methods
        print(f"\n🔍 Testing outlier detection methods...")
        
        outlier_methods = ['iqr', 'zscore', 'hk_climate']
        for method in outlier_methods:
            test_df = cleaner.validate_and_fix_outliers(
                df_clean.copy(), 
                method=method, 
                action='flag'
            )
            if 'outlier_flag' in test_df.columns:
                outliers = test_df['outlier_flag'].sum()
                print(f"   • {method:10} method: {outliers} outliers detected")
        
        # Apply comprehensive cleaning
        df_final = cleaner.comprehensive_clean(
            df,
            missing_method='smart',
            outlier_method='iqr',
            outlier_action='cap',
            ensure_continuity=True
        )
        
        # Step 4: Get detailed cleaning report
        report = cleaner.get_cleaning_report()
        print(f"\n📋 Cleaning report generated with {len(report['cleaning_steps'])} steps")
        
        # Save everything
        cleaner.save_cleaned_data(df_final, 'data/processed/hk_rainfall_advanced_clean.csv')
        
        return df_final, report
        
    except FileNotFoundError:
        print(f"   ⚠️ Sample file not found. Run quick_cleaning_example() first.")
        return None, None
    except Exception as e:
        print(f"   ❌ Error in advanced cleaning: {e}")
        return None, None

def main():
    """
    Run both examples.
    """
    # Run quick example
    cleaned_data = quick_cleaning_example()
    
    # Run advanced example if we have data
    if cleaned_data is not None:
        advanced_data, report = advanced_cleaning_example()
        
        if report:
            print(f"\n📊 Final Summary:")
            print(f"   • Cleaning steps performed: {len(report['cleaning_steps'])}")
            print(f"   • Total records processed: {len(advanced_data) if advanced_data is not None else 'N/A'}")
    
    print(f"\n🎯 All examples completed!")
    print(f"📁 Check 'data/processed/' directory for cleaned files")

if __name__ == "__main__":
    main()