"""
Hong Kong 2024 Rainfall Data Collection Demo

This script demonstrates how to collect real rainfall data from Hong Kong Observatory
and process it for analysis.
"""

import sys
sys.path.append('src')

from hk_rainfall_collector import HKORainfallCollector
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

def collect_and_analyze_rainfall_data():
    """
    Collect Hong Kong rainfall data and perform basic analysis.
    """
    print("🌧️ Hong Kong 2024 Rainfall Data Collection & Analysis")
    print("=" * 60)
    
    # Initialize the data collector
    collector = HKORainfallCollector()
    
    # Step 1: Collect all available data
    print("\n📡 STEP 1: DATA COLLECTION")
    print("-" * 30)
    
    try:
        # Collect comprehensive data
        all_data = collector.collect_all_2024_data()
        
        if not all_data:
            print("❌ No data could be collected. Please check your internet connection.")
            return
        
        print(f"✅ Data collection successful!")
        
        # Step 2: Load and examine the daily rainfall data
        print("\n📊 STEP 2: DATA EXAMINATION")
        print("-" * 30)
        
        if 'daily_rainfall_2024' in all_data:
            df = pd.DataFrame(all_data['daily_rainfall_2024'])
            
            print(f"📅 Date range: {df['date'].min()} to {df['date'].max()}")
            print(f"📈 Total records: {len(df)}")
            print(f"🏭 Stations: {df['station'].unique()}")
            
            # Basic statistics
            print(f"\n📊 Rainfall Statistics for 2024:")
            print(f"   • Total rainfall: {df['rainfall_mm'].sum():.1f} mm")
            print(f"   • Average daily: {df['rainfall_mm'].mean():.1f} mm")
            print(f"   • Maximum daily: {df['rainfall_mm'].max():.1f} mm")
            print(f"   • Minimum daily: {df['rainfall_mm'].min():.1f} mm")
            print(f"   • Standard deviation: {df['rainfall_mm'].std():.1f} mm")
            
            # Rainy days analysis
            rainy_days = df[df['rainfall_mm'] > 0]
            heavy_rain_days = df[df['rainfall_mm'] > 50]  # Days with >50mm
            
            print(f"\n🌧️ Rainy Days Analysis:")
            print(f"   • Total rainy days: {len(rainy_days)}")
            print(f"   • Heavy rain days (>50mm): {len(heavy_rain_days)}")
            print(f"   • Percentage of rainy days: {len(rainy_days)/len(df)*100:.1f}%")
            
            # Monthly analysis
            if 'month' in df.columns or 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
                df['month'] = df['date'].dt.month
                df['month_name'] = df['date'].dt.strftime('%B')
                
                monthly_stats = df.groupby('month_name')['rainfall_mm'].agg(['sum', 'mean', 'count']).round(1)
                monthly_stats.columns = ['Total (mm)', 'Average (mm)', 'Days']
                
                print(f"\n📅 Monthly Rainfall Summary:")
                print(monthly_stats)
            
            return df
        
        else:
            print("❌ No daily rainfall data available in the collected dataset.")
            return None
            
    except Exception as e:
        print(f"❌ Error during data collection: {e}")
        return None

def create_rainfall_visualizations(df):
    """
    Create basic visualizations of the rainfall data.
    """
    if df is None or df.empty:
        print("No data available for visualization.")
        return
    
    print("\n📊 STEP 3: DATA VISUALIZATION")
    print("-" * 30)
    
    try:
        # Ensure we have the date column properly formatted
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.month
        df['month_name'] = df['date'].dt.strftime('%B')
        
        # Create visualizations directory
        import os
        viz_dir = 'visualizations'
        os.makedirs(viz_dir, exist_ok=True)
        
        plt.style.use('default')
        
        # 1. Daily rainfall time series
        plt.figure(figsize=(15, 6))
        plt.plot(df['date'], df['rainfall_mm'], linewidth=0.8, alpha=0.7, color='blue')
        plt.fill_between(df['date'], df['rainfall_mm'], alpha=0.3, color='lightblue')
        plt.title('Hong Kong Daily Rainfall 2024', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Rainfall (mm)', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/hk_daily_rainfall_2024.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 2. Monthly rainfall distribution
        plt.figure(figsize=(12, 6))
        monthly_totals = df.groupby('month_name')['rainfall_mm'].sum()
        # Reorder months properly
        month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        monthly_totals = monthly_totals.reindex([m for m in month_order if m in monthly_totals.index])
        
        bars = plt.bar(range(len(monthly_totals)), monthly_totals.values, color='steelblue', alpha=0.8)
        plt.title('Hong Kong Monthly Rainfall Totals 2024', fontsize=16, fontweight='bold')
        plt.xlabel('Month', fontsize=12)
        plt.ylabel('Total Rainfall (mm)', fontsize=12)
        plt.xticks(range(len(monthly_totals)), monthly_totals.index, rotation=45)
        
        # Add value labels on bars
        for i, v in enumerate(monthly_totals.values):
            plt.text(i, v + 10, f'{v:.0f}mm', ha='center', va='bottom', fontweight='bold')
        
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/hk_monthly_rainfall_2024.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 3. Rainfall distribution histogram
        plt.figure(figsize=(10, 6))
        # Only include rainy days (>0mm) for the histogram
        rainy_days = df[df['rainfall_mm'] > 0]['rainfall_mm']
        
        plt.hist(rainy_days, bins=30, color='lightgreen', alpha=0.7, edgecolor='black')
        plt.axvline(rainy_days.mean(), color='red', linestyle='--', linewidth=2, 
                   label=f'Average: {rainy_days.mean():.1f}mm')
        plt.axvline(rainy_days.median(), color='orange', linestyle='--', linewidth=2, 
                   label=f'Median: {rainy_days.median():.1f}mm')
        
        plt.title('Hong Kong Daily Rainfall Distribution 2024 (Rainy Days Only)', fontsize=14, fontweight='bold')
        plt.xlabel('Daily Rainfall (mm)', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/hk_rainfall_distribution_2024.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ Visualizations saved to '{viz_dir}' directory")
        
        # 4. Summary statistics table
        print(f"\n📋 DETAILED STATISTICS SUMMARY")
        print("-" * 40)
        
        # Overall statistics
        total_rainfall = df['rainfall_mm'].sum()
        avg_rainfall = df['rainfall_mm'].mean()
        rainy_days_count = (df['rainfall_mm'] > 0).sum()
        heavy_rain_days = (df['rainfall_mm'] > 50).sum()
        very_heavy_days = (df['rainfall_mm'] > 100).sum()
        
        print(f"📊 Annual Summary:")
        print(f"   • Total annual rainfall: {total_rainfall:.1f} mm")
        print(f"   • Average daily rainfall: {avg_rainfall:.1f} mm")
        print(f"   • Total rainy days: {rainy_days_count}")
        print(f"   • Heavy rain days (>50mm): {heavy_rain_days}")
        print(f"   • Very heavy rain days (>100mm): {very_heavy_days}")
        print(f"   • Dry days (0mm): {len(df) - rainy_days_count}")
        
        # Seasonal analysis
        df['season'] = df['month'].map({12: 'Winter', 1: 'Winter', 2: 'Winter',
                                       3: 'Spring', 4: 'Spring', 5: 'Spring',
                                       6: 'Summer', 7: 'Summer', 8: 'Summer',
                                       9: 'Autumn', 10: 'Autumn', 11: 'Autumn'})
        
        seasonal_stats = df.groupby('season')['rainfall_mm'].agg(['sum', 'mean', 'count']).round(1)
        print(f"\n🌸 Seasonal Statistics:")
        for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
            if season in seasonal_stats.index:
                total, avg, days = seasonal_stats.loc[season]
                print(f"   • {season}: {total:.1f}mm total, {avg:.1f}mm average")
        
    except Exception as e:
        print(f"❌ Error creating visualizations: {e}")

def main():
    """
    Main execution function.
    """
    # Collect the data
    df = collect_and_analyze_rainfall_data()
    
    # Create visualizations
    if df is not None:
        create_rainfall_visualizations(df)
        
        print(f"\n🎉 Hong Kong 2024 Rainfall Analysis Complete!")
        print(f"📁 Check the 'data/raw' and 'visualizations' directories for outputs.")
    else:
        print(f"\n❌ Analysis could not be completed due to data collection issues.")

if __name__ == "__main__":
    main()