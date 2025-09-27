"""
Hong Kong Rainfall Data Cleaning Demo

This script demonstrates comprehensive data cleaning for Hong Kong rainfall data,
including CSV reading with proper date parsing, missing value handling, and outlier detection.
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from hk_rainfall_cleaner import HKRainfallCleaner, clean_hk_rainfall_csv
from hk_rainfall_collector import HKORainfallCollector

def create_sample_messy_data():
    """
    Create sample messy rainfall data that needs cleaning.
    This simulates real-world data issues commonly found in weather datasets.
    """
    print("🔧 Creating sample messy rainfall data for demonstration...")
    
    np.random.seed(42)  # For reproducible results
    
    # Generate base date range for 2024 (with some gaps)
    date_range = pd.date_range('2024-01-01', '2024-12-31', freq='D')
    
    # Introduce some date gaps (simulate missing data periods)
    missing_periods = [
        (pd.Timestamp('2024-02-15'), pd.Timestamp('2024-02-18')),  # 4 days missing
        (pd.Timestamp('2024-07-10'), pd.Timestamp('2024-07-12')),  # 3 days missing
        (pd.Timestamp('2024-10-05'), pd.Timestamp('2024-10-05')),  # 1 day missing
    ]
    
    # Remove missing periods
    available_dates = []
    for date in date_range:
        is_missing = any(start <= date <= end for start, end in missing_periods)
        if not is_missing:
            available_dates.append(date)
    
    # Create realistic Hong Kong rainfall data with issues
    rainfall_data = []
    
    for date in available_dates:
        month = date.month
        
        # Seasonal patterns for Hong Kong
        if month in [6, 7, 8]:  # Summer monsoon season
            base_rainfall = np.random.gamma(2, 15)
            rainy_day_prob = 0.7
        elif month in [4, 5, 9, 10]:  # Spring/Autumn
            base_rainfall = np.random.gamma(1.5, 8)
            rainy_day_prob = 0.5
        else:  # Winter dry season
            base_rainfall = np.random.gamma(1, 3)
            rainy_day_prob = 0.3
        
        # Generate rainfall value
        if np.random.random() < rainy_day_prob:
            # Occasionally add extreme outliers (data errors)
            if np.random.random() < 0.002:  # 0.2% chance of extreme outlier
                rainfall = np.random.uniform(600, 1000)  # Unrealistic high values
            elif np.random.random() < 0.01:  # 1% chance of typhoon-like extreme
                rainfall = base_rainfall + np.random.gamma(3, 40)
            else:
                rainfall = max(0, base_rainfall)
        else:
            rainfall = 0
        
        # Introduce some negative values (sensor errors)
        if np.random.random() < 0.005:  # 0.5% chance
            rainfall = -np.random.uniform(1, 10)
        
        rainfall_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'rainfall_mm': rainfall,
            'station': 'Hong Kong Observatory',
            'source': 'Sample_Data'
        })
    
    # Create DataFrame
    df = pd.DataFrame(rainfall_data)
    
    # Introduce missing values randomly
    missing_indices = np.random.choice(df.index, size=int(0.08 * len(df)), replace=False)
    df.loc[missing_indices, 'rainfall_mm'] = np.nan
    
    # Add some duplicate dates (data entry errors)
    duplicate_dates = np.random.choice(df.index[:-1], size=5, replace=False)
    for idx in duplicate_dates:
        # Insert duplicate row
        dup_row = df.iloc[idx].copy()
        dup_row['rainfall_mm'] = df.iloc[idx]['rainfall_mm'] * 0.8  # Slightly different value
        df = pd.concat([df, pd.DataFrame([dup_row])], ignore_index=True)
    
    # Introduce some wrong date formats (mixed formats)
    wrong_format_indices = np.random.choice(df.index, size=10, replace=False)
    for idx in wrong_format_indices:
        original_date = pd.to_datetime(df.loc[idx, 'date'])
        # Convert to different format
        df.loc[idx, 'date'] = original_date.strftime('%d/%m/%Y')
    
    print(f"   ✓ Created {len(df)} records with intentional data quality issues")
    print(f"   ✓ Issues include: missing values, outliers, duplicates, date format inconsistencies")
    
    return df

def demonstrate_cleaning_process():
    """
    Demonstrate the complete data cleaning process.
    """
    print("🧹 HONG KONG RAINFALL DATA CLEANING DEMONSTRATION")
    print("=" * 60)
    
    # Step 1: Create sample messy data
    print("\n📊 STEP 1: CREATE SAMPLE MESSY DATA")
    print("-" * 40)
    messy_df = create_sample_messy_data()
    
    # Save messy data for reference
    messy_file = 'data/raw/hk_rainfall_2024_messy.csv'
    messy_df.to_csv(messy_file, index=False)
    print(f"💾 Messy data saved to: {messy_file}")
    
    # Display initial data quality issues
    print(f"\n🔍 Initial Data Quality Assessment:")
    print(f"   • Total records: {len(messy_df)}")
    print(f"   • Missing rainfall values: {messy_df['rainfall_mm'].isna().sum()}")
    print(f"   • Negative values: {(messy_df['rainfall_mm'] < 0).sum()}")
    print(f"   • Extreme values (>500mm): {(messy_df['rainfall_mm'] > 500).sum()}")
    print(f"   • Unique dates: {messy_df['date'].nunique()} (should match record count for no duplicates)")
    
    # Step 2: Initialize cleaner and read data
    print(f"\n🔧 STEP 2: INITIALIZE CLEANER AND READ DATA")
    print("-" * 40)
    
    cleaner = HKRainfallCleaner()
    
    # Read the messy CSV data
    df = cleaner.read_rainfall_csv(messy_file)
    
    # Step 3: Handle missing values
    print(f"\n🔧 STEP 3: HANDLE MISSING VALUES")
    print("-" * 40)
    
    # Demonstrate different missing value strategies
    methods = ['smart', 'zero', 'forward_fill']
    
    for method in methods:
        print(f"\n   Testing '{method}' method:")
        df_test = cleaner.handle_missing_values(df.copy(), method=method)
        missing_after = df_test['rainfall_mm'].isna().sum()
        print(f"      → Missing values after: {missing_after}")
    
    # Use smart method for main cleaning
    df_cleaned = cleaner.handle_missing_values(df.copy(), method='smart')
    
    # Step 4: Validate and fix outliers
    print(f"\n🔍 STEP 4: VALIDATE AND FIX OUTLIERS")
    print("-" * 40)
    
    # Show outlier detection methods
    methods = ['iqr', 'zscore', 'hk_climate']
    
    for method in methods:
        print(f"\n   Testing '{method}' outlier detection:")
        df_test = cleaner.validate_and_fix_outliers(df_cleaned.copy(), method=method, action='flag')
        if 'outlier_flag' in df_test.columns:
            outliers_found = df_test['outlier_flag'].sum()
            print(f"      → Outliers detected: {outliers_found}")
    
    # Use IQR method with capping for main cleaning
    df_cleaned = cleaner.validate_and_fix_outliers(df_cleaned, method='iqr', action='cap')
    
    # Step 5: Ensure date continuity
    print(f"\n📅 STEP 5: ENSURE DATE CONTINUITY")
    print("-" * 40)
    
    df_cleaned = cleaner.ensure_date_continuity(df_cleaned, fill_missing_dates=True)
    
    # Step 6: Final comprehensive cleaning
    print(f"\n🎯 STEP 6: COMPREHENSIVE CLEANING PIPELINE")
    print("-" * 40)
    
    # Start fresh and run comprehensive cleaning
    df_final = cleaner.comprehensive_clean(
        df.copy(),
        missing_method='smart',
        outlier_method='iqr',
        outlier_action='cap',
        ensure_continuity=True
    )
    
    # Step 7: Save cleaned data and generate report
    print(f"\n💾 STEP 7: SAVE RESULTS AND GENERATE REPORT")
    print("-" * 40)
    
    # Save cleaned data
    cleaned_file = 'data/processed/hk_rainfall_2024_cleaned.csv'
    cleaner.save_cleaned_data(df_final, cleaned_file)
    
    # Generate cleaning report
    cleaning_report = cleaner.get_cleaning_report()
    
    # Save report
    import json
    report_file = 'data/processed/cleaning_report.json'
    with open(report_file, 'w') as f:
        json.dump(cleaning_report, f, indent=2, default=str)
    print(f"📋 Cleaning report saved to: {report_file}")
    
    return messy_df, df_final, cleaning_report

def create_before_after_visualizations(messy_df, clean_df):
    """
    Create visualizations showing before and after cleaning.
    """
    print(f"\n📊 STEP 8: CREATE BEFORE/AFTER VISUALIZATIONS")
    print("-" * 40)
    
    try:
        # Create visualizations directory
        import os
        viz_dir = 'visualizations'
        os.makedirs(viz_dir, exist_ok=True)
        
        # Parse dates for messy data (handling mixed formats)
        messy_df_viz = messy_df.copy()
        try:
            messy_df_viz['date'] = pd.to_datetime(messy_df_viz['date'], errors='coerce')
            # Remove rows where date parsing failed
            messy_df_viz = messy_df_viz.dropna(subset=['date'])
        except:
            print("   ⚠️ Warning: Some date parsing issues in messy data")
        
        clean_df_viz = clean_df.copy()
        clean_df_viz['date'] = pd.to_datetime(clean_df_viz['date'])
        
        # 1. Before/After comparison
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))
        
        # Before cleaning
        ax1.scatter(messy_df_viz['date'], messy_df_viz['rainfall_mm'], 
                   alpha=0.6, color='red', s=10)
        ax1.set_title('BEFORE CLEANING: Raw Hong Kong Rainfall Data 2024', 
                     fontsize=14, fontweight='bold', color='red')
        ax1.set_ylabel('Rainfall (mm)')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(bottom=-50, top=600)  # Show negative values and outliers
        
        # After cleaning
        ax2.scatter(clean_df_viz['date'], clean_df_viz['rainfall_mm'], 
                   alpha=0.6, color='green', s=10)
        ax2.set_title('AFTER CLEANING: Cleaned Hong Kong Rainfall Data 2024', 
                     fontsize=14, fontweight='bold', color='green')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Rainfall (mm)')
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(bottom=0, top=300)  # Cleaned range
        
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/before_after_cleaning.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 2. Data quality statistics comparison
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Missing values comparison
        missing_before = messy_df['rainfall_mm'].isna().sum()
        missing_after = clean_df['rainfall_mm'].isna().sum()
        
        ax1.bar(['Before', 'After'], [missing_before, missing_after], 
               color=['red', 'green'], alpha=0.7)
        ax1.set_title('Missing Values')
        ax1.set_ylabel('Count')
        for i, v in enumerate([missing_before, missing_after]):
            ax1.text(i, v + 0.5, str(v), ha='center', va='bottom', fontweight='bold')
        
        # Outliers comparison (>300mm)
        outliers_before = (messy_df['rainfall_mm'] > 300).sum()
        outliers_after = (clean_df['rainfall_mm'] > 300).sum()
        
        ax2.bar(['Before', 'After'], [outliers_before, outliers_after], 
               color=['red', 'green'], alpha=0.7)
        ax2.set_title('Outliers (>300mm)')
        ax2.set_ylabel('Count')
        for i, v in enumerate([outliers_before, outliers_after]):
            ax2.text(i, v + 0.05, str(v), ha='center', va='bottom', fontweight='bold')
        
        # Data range comparison
        range_before = messy_df['rainfall_mm'].max() - messy_df['rainfall_mm'].min()
        range_after = clean_df['rainfall_mm'].max() - clean_df['rainfall_mm'].min()
        
        ax3.bar(['Before', 'After'], [range_before, range_after], 
               color=['red', 'green'], alpha=0.7)
        ax3.set_title('Data Range (Max - Min)')
        ax3.set_ylabel('Range (mm)')
        for i, v in enumerate([range_before, range_after]):
            ax3.text(i, v + 5, f'{v:.1f}', ha='center', va='bottom', fontweight='bold')
        
        # Record count comparison
        records_before = len(messy_df)
        records_after = len(clean_df)
        
        ax4.bar(['Before', 'After'], [records_before, records_after], 
               color=['red', 'green'], alpha=0.7)
        ax4.set_title('Total Records')
        ax4.set_ylabel('Count')
        for i, v in enumerate([records_before, records_after]):
            ax4.text(i, v + 2, str(v), ha='center', va='bottom', fontweight='bold')
        
        plt.suptitle('Data Quality Improvement Summary', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/data_quality_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 3. Distribution comparison
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Before cleaning histogram
        valid_messy = messy_df['rainfall_mm'].dropna()
        ax1.hist(valid_messy[valid_messy >= 0], bins=30, alpha=0.7, color='red', edgecolor='black')
        ax1.set_title('BEFORE: Rainfall Distribution\n(Valid values only)', fontweight='bold')
        ax1.set_xlabel('Rainfall (mm)')
        ax1.set_ylabel('Frequency')
        ax1.axvline(valid_messy.mean(), color='darkred', linestyle='--', 
                   label=f'Mean: {valid_messy.mean():.1f}mm')
        ax1.legend()
        
        # After cleaning histogram  
        ax2.hist(clean_df['rainfall_mm'], bins=30, alpha=0.7, color='green', edgecolor='black')
        ax2.set_title('AFTER: Rainfall Distribution\n(All values)', fontweight='bold')
        ax2.set_xlabel('Rainfall (mm)')
        ax2.set_ylabel('Frequency')
        ax2.axvline(clean_df['rainfall_mm'].mean(), color='darkgreen', linestyle='--',
                   label=f'Mean: {clean_df["rainfall_mm"].mean():.1f}mm')
        ax2.legend()
        
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/distribution_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ Visualizations saved to '{viz_dir}' directory")
        
    except Exception as e:
        print(f"❌ Error creating visualizations: {e}")

def print_cleaning_summary(messy_df, clean_df, report):
    """
    Print a comprehensive cleaning summary.
    """
    print(f"\n📋 COMPREHENSIVE CLEANING SUMMARY")
    print("=" * 60)
    
    # Data quantity changes
    print(f"📊 Data Quantity Changes:")
    print(f"   • Records before: {len(messy_df):,}")
    print(f"   • Records after: {len(clean_df):,}")
    print(f"   • Net change: {len(clean_df) - len(messy_df):+,}")
    
    # Data quality improvements
    missing_before = messy_df['rainfall_mm'].isna().sum()
    missing_after = clean_df['rainfall_mm'].isna().sum()
    
    outliers_before = ((messy_df['rainfall_mm'] > 300) | (messy_df['rainfall_mm'] < 0)).sum()
    outliers_after = ((clean_df['rainfall_mm'] > 300) | (clean_df['rainfall_mm'] < 0)).sum()
    
    print(f"\n🔧 Data Quality Improvements:")
    print(f"   • Missing values: {missing_before} → {missing_after} ({missing_before-missing_after:+} improvement)")
    print(f"   • Outliers/Invalid: {outliers_before} → {outliers_after} ({outliers_before-outliers_after:+} improvement)")
    
    # Statistical comparison
    valid_messy = messy_df['rainfall_mm'].dropna()
    valid_messy = valid_messy[valid_messy >= 0]
    
    print(f"\n📈 Statistical Summary:")
    print(f"   • Mean rainfall: {valid_messy.mean():.1f}mm → {clean_df['rainfall_mm'].mean():.1f}mm")
    print(f"   • Median rainfall: {valid_messy.median():.1f}mm → {clean_df['rainfall_mm'].median():.1f}mm")
    print(f"   • Max rainfall: {valid_messy.max():.1f}mm → {clean_df['rainfall_mm'].max():.1f}mm")
    print(f"   • Standard deviation: {valid_messy.std():.1f}mm → {clean_df['rainfall_mm'].std():.1f}mm")
    
    # Cleaning steps performed
    print(f"\n⚙️ Cleaning Steps Performed:")
    for i, step in enumerate(report['cleaning_steps'], 1):
        step_name = step['step'].replace('_', ' ').title()
        print(f"   {i}. {step_name}")
    
    print(f"\n✅ Data cleaning pipeline completed successfully!")
    print(f"📁 Cleaned data ready for analysis and visualization.")

def main():
    """
    Main function to run the complete cleaning demonstration.
    """
    try:
        # Run the demonstration
        messy_df, clean_df, report = demonstrate_cleaning_process()
        
        # Create visualizations
        create_before_after_visualizations(messy_df, clean_df)
        
        # Print summary
        print_cleaning_summary(messy_df, clean_df, report)
        
        print(f"\n🎉 DEMONSTRATION COMPLETED SUCCESSFULLY!")
        print(f"📁 Check 'data/processed/' and 'visualizations/' directories for outputs")
        
        return clean_df
        
    except Exception as e:
        print(f"\n❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Run the cleaning demonstration
    cleaned_data = main()