"""
Hong Kong Rainfall Statistical Analysis Demo

This script demonstrates comprehensive statistical analysis of Hong Kong rainfall data,
including seasonal precipitation totals, monthly averages, rainy day counts, and 
comprehensive summary statistics tables.
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from hk_rainfall_cleaner import HKRainfallCleaner
from hk_rainfall_collector import HKORainfallCollector

def demonstrate_statistical_analysis():
    """
    Demonstrate comprehensive statistical analysis of Hong Kong rainfall data.
    """
    print("📊 HONG KONG RAINFALL STATISTICAL ANALYSIS DEMO")
    print("=" * 65)
    
    # Step 1: Get rainfall data
    print("\n📥 STEP 1: PREPARE RAINFALL DATA")
    print("-" * 35)
    
    collector = HKORainfallCollector()
    df = collector.get_daily_rainfall_2024()
    
    if df.empty:
        print("❌ Could not get real data. Creating sample data for demonstration...")
        return None
    
    print(f"✅ Loaded {len(df)} days of rainfall data")
    print(f"   • Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"   • Total rainfall: {df['rainfall_mm'].sum():.1f} mm")
    
    # Step 2: Clean data with seasonal classification and generate statistics
    print(f"\n🧹 STEP 2: CLEAN DATA AND GENERATE STATISTICS")
    print("-" * 35)
    
    cleaner = HKRainfallCleaner()
    
    # Comprehensive cleaning with statistical analysis
    df_clean, statistics = cleaner.comprehensive_clean(
        df,
        missing_method='smart',
        outlier_method='iqr',
        add_seasons=True,
        seasonal_method='meteorological',
        generate_statistics=True,
        rainy_day_threshold=0.1
    )
    
    print(f"✅ Data cleaning and statistical analysis completed")
    print(f"   • Final dataset: {len(df_clean)} records with seasonal classification")
    
    return df_clean, statistics

def display_precipitation_totals(statistics):
    """Display seasonal precipitation totals analysis."""
    print(f"\n🌧️ STEP 3: SEASONAL PRECIPITATION TOTALS")
    print("-" * 35)
    
    precipitation_totals = statistics['precipitation_totals']
    
    print("📋 Seasonal Precipitation Summary:")
    print(precipitation_totals.to_string(index=False))
    
    # Key insights
    wettest_season = precipitation_totals.loc[precipitation_totals['total_precipitation_mm'].idxmax()]
    driest_season = precipitation_totals.loc[precipitation_totals['total_precipitation_mm'].idxmin()]
    
    print(f"\n🔍 Key Insights:")
    print(f"   • Wettest season: {wettest_season['season']} ({wettest_season['total_precipitation_mm']:.1f}mm - {wettest_season['percentage_of_annual']:.1f}% of annual)")
    print(f"   • Driest season: {driest_season['season']} ({driest_season['total_precipitation_mm']:.1f}mm - {driest_season['percentage_of_annual']:.1f}% of annual)")
    print(f"   • Rainfall ratio (wettest/driest): {wettest_season['total_precipitation_mm'] / driest_season['total_precipitation_mm']:.1f}x")
    
    return precipitation_totals

def display_monthly_averages(statistics):
    """Display monthly averages by season analysis."""
    print(f"\n📅 STEP 4: MONTHLY AVERAGES BY SEASON")
    print("-" * 35)
    
    monthly_averages = statistics['monthly_averages']
    
    print("📊 Monthly Averages Within Each Season:")
    print(monthly_averages[['season', 'month_name', 'monthly_total_mm', 'monthly_average_mm', 
                           'vs_seasonal_avg', 'days_in_month']].to_string(index=False))
    
    # Seasonal variations
    print(f"\n📈 Seasonal Variation Analysis:")
    for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
        season_data = monthly_averages[monthly_averages['season'] == season]
        if not season_data.empty:
            max_month = season_data.loc[season_data['monthly_average_mm'].idxmax()]
            min_month = season_data.loc[season_data['monthly_average_mm'].idxmin()]
            
            print(f"   • {season}:")
            print(f"     - Wettest month: {max_month['month_name']} ({max_month['monthly_average_mm']:.1f}mm daily avg)")
            print(f"     - Driest month: {min_month['month_name']} ({min_month['monthly_average_mm']:.1f}mm daily avg)")
    
    return monthly_averages

def display_rainy_day_analysis(statistics):
    """Display rainy day counts and analysis."""
    print(f"\n☔ STEP 5: RAINY DAY ANALYSIS (>0.1mm)")
    print("-" * 35)
    
    rainy_day_counts = statistics['rainy_day_counts']
    
    print("🌧️ Rainy Day Statistics by Season:")
    print(rainy_day_counts[['season', 'total_days', 'rainy_days', 'rainy_day_percentage',
                           'dry_days', 'light_rain_days', 'moderate_rain_days', 
                           'heavy_rain_days', 'extreme_rain_days']].to_string(index=False))
    
    # Rain intensity analysis
    print(f"\n💧 Rain Intensity Analysis:")
    for _, row in rainy_day_counts.iterrows():
        season = row['season']
        avg_rainy = row['avg_on_rainy_days']
        max_daily = row['max_daily_rainfall']
        heavy_pct = (row['heavy_rain_days'] / row['rainy_days'] * 100) if row['rainy_days'] > 0 else 0
        
        print(f"   • {season:6}: {avg_rainy:5.1f}mm avg on rainy days, "
              f"{max_daily:6.1f}mm max daily, {heavy_pct:4.1f}% heavy rain days")
    
    return rainy_day_counts

def display_comprehensive_statistics_table(statistics):
    """Display the comprehensive statistics table."""
    print(f"\n📋 STEP 6: COMPREHENSIVE STATISTICS TABLE")
    print("-" * 35)
    
    comprehensive_table = statistics['comprehensive_table']
    
    print("📊 Complete Statistical Summary:")
    
    # Display in sections for better readability
    print("\n🌧️ Basic Precipitation Metrics:")
    basic_cols = ['season', 'days_in_season', 'total_precipitation_mm', 'percentage_of_annual',
                 'average_daily_mm', 'median_daily_mm', 'max_daily_mm']
    available_basic = [col for col in basic_cols if col in comprehensive_table.columns]
    print(comprehensive_table[available_basic].to_string(index=False))
    
    print("\n☔ Rainy Day Breakdown:")
    rainy_cols = ['season', 'rainy_days', 'rainy_day_percentage', 'light_rain_days',
                 'moderate_rain_days', 'heavy_rain_days', 'extreme_rain_days']
    available_rainy = [col for col in rainy_cols if col in comprehensive_table.columns]
    print(comprehensive_table[available_rainy].to_string(index=False))
    
    print("\n📈 Derived Metrics:")
    derived_cols = ['season', 'avg_on_rainy_days', 'rainfall_intensity', 'seasonal_efficiency']
    available_derived = [col for col in derived_cols if col in comprehensive_table.columns]
    print(comprehensive_table[available_derived].to_string(index=False))
    
    return comprehensive_table

def create_statistical_visualizations(df_clean, statistics):
    """Create visualizations for statistical analysis."""
    print(f"\n📈 STEP 7: CREATE STATISTICAL VISUALIZATIONS")
    print("-" * 35)
    
    try:
        import os
        viz_dir = 'visualizations'
        os.makedirs(viz_dir, exist_ok=True)
        
        plt.style.use('default')
        
        # 1. Comprehensive seasonal overview (2x2 grid)
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        precipitation_totals = statistics['precipitation_totals']
        rainy_day_counts = statistics['rainy_day_counts']
        
        # Total precipitation by season
        colors = ['lightgreen', 'gold', 'orange', 'lightblue']
        bars1 = ax1.bar(precipitation_totals['season'], precipitation_totals['total_precipitation_mm'], 
                       color=colors, alpha=0.8, edgecolor='black')
        ax1.set_title('Total Precipitation by Season', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Total Precipitation (mm)')
        ax1.grid(True, alpha=0.3, axis='y')
        
        for bar, value in zip(bars1, precipitation_totals['total_precipitation_mm']):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10, 
                    f'{value:.0f}mm', ha='center', va='bottom', fontweight='bold')
        
        # Rainy day percentages
        bars2 = ax2.bar(rainy_day_counts['season'], rainy_day_counts['rainy_day_percentage'], 
                       color=colors, alpha=0.8, edgecolor='black')
        ax2.set_title('Rainy Day Percentage by Season', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Rainy Days (%)')
        ax2.set_ylim(0, 100)
        ax2.grid(True, alpha=0.3, axis='y')
        
        for bar, value in zip(bars2, rainy_day_counts['rainy_day_percentage']):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # Average rainfall on rainy days
        bars3 = ax3.bar(rainy_day_counts['season'], rainy_day_counts['avg_on_rainy_days'], 
                       color=colors, alpha=0.8, edgecolor='black')
        ax3.set_title('Average Rainfall on Rainy Days', fontsize=14, fontweight='bold')
        ax3.set_ylabel('Average Rainfall (mm)')
        ax3.grid(True, alpha=0.3, axis='y')
        
        for bar, value in zip(bars3, rainy_day_counts['avg_on_rainy_days']):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                    f'{value:.1f}mm', ha='center', va='bottom', fontweight='bold')
        
        # Extreme weather events stacked bar
        categories = ['Light (0.1-10mm)', 'Moderate (10-50mm)', 'Heavy (50-100mm)', 'Extreme (>100mm)']
        light = rainy_day_counts['light_rain_days']
        moderate = rainy_day_counts['moderate_rain_days'] 
        heavy = rainy_day_counts['heavy_rain_days']
        extreme = rainy_day_counts['extreme_rain_days']
        
        ax4.bar(rainy_day_counts['season'], light, label=categories[0], color='lightblue', alpha=0.8)
        ax4.bar(rainy_day_counts['season'], moderate, bottom=light, label=categories[1], color='yellow', alpha=0.8)
        ax4.bar(rainy_day_counts['season'], heavy, bottom=light+moderate, label=categories[2], color='orange', alpha=0.8)
        ax4.bar(rainy_day_counts['season'], extreme, bottom=light+moderate+heavy, label=categories[3], color='red', alpha=0.8)
        
        ax4.set_title('Rain Intensity Distribution by Season', fontsize=14, fontweight='bold')
        ax4.set_ylabel('Number of Days')
        ax4.legend()
        ax4.grid(True, alpha=0.3, axis='y')
        
        plt.suptitle('Hong Kong 2024 Rainfall - Comprehensive Statistical Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/statistical_analysis_overview.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 2. Monthly rainfall heatmap by season
        fig, ax = plt.subplots(figsize=(12, 8))
        
        monthly_averages = statistics['monthly_averages']
        pivot_data = monthly_averages.pivot_table(
            values='monthly_average_mm', 
            index='season', 
            columns='month_name', 
            fill_value=0
        )
        
        # Reorder columns by month
        month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        available_months = [month for month in month_order if month in pivot_data.columns]
        pivot_data = pivot_data[available_months]
        
        sns.heatmap(pivot_data, annot=True, fmt='.1f', cmap='Blues', cbar_kws={'label': 'Average Daily Rainfall (mm)'})
        ax.set_title('Monthly Average Daily Rainfall by Season (mm)', fontsize=14, fontweight='bold')
        ax.set_xlabel('Month')
        ax.set_ylabel('Season')
        
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/monthly_rainfall_heatmap.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ Statistical visualizations saved to '{viz_dir}' directory")
        
    except Exception as e:
        print(f"❌ Error creating statistical visualizations: {e}")

def save_statistical_results(df_clean, statistics):
    """Save all statistical results to files."""
    print(f"\n💾 STEP 8: SAVE STATISTICAL RESULTS")
    print("-" * 35)
    
    try:
        import os
        os.makedirs('data/processed', exist_ok=True)
        
        # Save cleaned data with seasons
        df_clean.to_csv('data/processed/hk_rainfall_2024_with_seasons_stats.csv', index=False)
        print(f"✅ Cleaned data saved: data/processed/hk_rainfall_2024_with_seasons_stats.csv")
        
        # Save individual statistical tables
        statistics['precipitation_totals'].to_csv('data/processed/seasonal_precipitation_totals.csv', index=False)
        print(f"✅ Precipitation totals saved: data/processed/seasonal_precipitation_totals.csv")
        
        statistics['monthly_averages'].to_csv('data/processed/monthly_averages_by_season.csv', index=False)
        print(f"✅ Monthly averages saved: data/processed/monthly_averages_by_season.csv")
        
        statistics['rainy_day_counts'].to_csv('data/processed/rainy_day_analysis.csv', index=False)
        print(f"✅ Rainy day analysis saved: data/processed/rainy_day_analysis.csv")
        
        statistics['comprehensive_table'].to_csv('data/processed/comprehensive_statistics_table.csv', index=False)
        print(f"✅ Comprehensive table saved: data/processed/comprehensive_statistics_table.csv")
        
        # Save summary report
        with open('data/processed/statistical_analysis_summary.txt', 'w') as f:
            f.write("HONG KONG 2024 RAINFALL STATISTICAL ANALYSIS SUMMARY\\n")
            f.write("=" * 55 + "\\n\\n")
            
            # Basic stats
            total_rainfall = df_clean['rainfall_mm'].sum()
            avg_daily = df_clean['rainfall_mm'].mean()
            rainy_days = (df_clean['rainfall_mm'] > 0.1).sum()
            
            f.write(f"OVERALL STATISTICS:\\n")
            f.write(f"Total Days Analyzed: {len(df_clean)}\\n")
            f.write(f"Total Rainfall: {total_rainfall:.1f} mm\\n")
            f.write(f"Average Daily Rainfall: {avg_daily:.2f} mm\\n")
            f.write(f"Rainy Days (>0.1mm): {rainy_days} ({rainy_days/len(df_clean)*100:.1f}%)\\n\\n")
            
            # Seasonal summary
            f.write("SEASONAL BREAKDOWN:\\n")
            for _, row in statistics['precipitation_totals'].iterrows():
                f.write(f"{row['season']:6}: {row['total_precipitation_mm']:6.1f}mm "
                       f"({row['percentage_of_annual']:4.1f}% of annual)\\n")
        
        print(f"✅ Summary report saved: data/processed/statistical_analysis_summary.txt")
        
    except Exception as e:
        print(f"❌ Error saving statistical results: {e}")

def main():
    """
    Main function to run the complete statistical analysis demonstration.
    """
    try:
        # Run statistical analysis demo
        result = demonstrate_statistical_analysis()
        if result is None:
            print("\\n❌ Demo could not be completed due to data issues.")
            return None
            
        df_clean, statistics = result
        
        # Display all statistical analyses
        precipitation_totals = display_precipitation_totals(statistics)
        monthly_averages = display_monthly_averages(statistics)
        rainy_day_counts = display_rainy_day_analysis(statistics)
        comprehensive_table = display_comprehensive_statistics_table(statistics)
        
        # Create visualizations
        create_statistical_visualizations(df_clean, statistics)
        
        # Save results
        save_statistical_results(df_clean, statistics)
        
        print(f"\\n🎉 STATISTICAL ANALYSIS DEMO COMPLETED!")
        print(f"📁 Check 'data/processed/' and 'visualizations/' for all outputs")
        
        return df_clean, statistics
        
    except Exception as e:
        print(f"\\n❌ Error during statistical analysis demo: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Run the comprehensive statistical analysis demonstration
    result = main()
    
    if result:
        df_clean, stats = result
        print(f"\\n📊 Analysis complete! Dataset has {len(df_clean)} records with comprehensive statistics.")
    else:
        print(f"\\n⚠️ Analysis could not be completed.")