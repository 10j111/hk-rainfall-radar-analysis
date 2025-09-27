"""
Hong Kong Rainfall Seasonal Classification Demo

This script demonstrates seasonal classification functionality for Hong Kong rainfall data,
including meteorological, astronomical, and Hong Kong climate-based seasonal mappings.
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

def demonstrate_seasonal_classification():
    """
    Demonstrate seasonal classification methods for Hong Kong rainfall data.
    """
    print("🌸 HONG KONG RAINFALL SEASONAL CLASSIFICATION DEMO")
    print("=" * 60)
    
    # Step 1: Get or create sample rainfall data
    print("\n📊 STEP 1: PREPARE RAINFALL DATA")
    print("-" * 30)
    
    # First, try to collect real data
    collector = HKORainfallCollector()
    df = collector.get_daily_rainfall_2024()
    
    if df.empty:
        print("❌ Could not get rainfall data. Creating sample data...")
        return None, None, None
    
    print(f"✅ Loaded {len(df)} days of rainfall data")
    print(f"   • Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"   • Total rainfall: {df['rainfall_mm'].sum():.1f} mm")
    
    # Step 2: Initialize cleaner and basic cleaning
    print(f"\n🧹 STEP 2: BASIC DATA CLEANING")
    print("-" * 30)
    
    cleaner = HKRainfallCleaner()
    
    # Basic cleaning without seasons first
    df_clean = cleaner.comprehensive_clean(
        df,
        add_seasons=False,  # We'll add seasons separately to demonstrate
        missing_method='smart',
        outlier_method='iqr'
    )
    
    # Step 3: Demonstrate different seasonal classification methods
    print(f"\n🌺 STEP 3: SEASONAL CLASSIFICATION METHODS")
    print("-" * 30)
    
    seasonal_methods = [
        ('meteorological', 'Standard meteorological seasons (Dec-Feb, Mar-May, Jun-Aug, Sep-Nov)'),
        ('astronomical', 'Astronomical seasons based on solstices and equinoxes'),
        ('hk_climate', 'Hong Kong climate-based seasons (considers monsoons and typhoons)')
    ]
    
    seasonal_dataframes = {}
    
    for method, description in seasonal_methods:
        print(f"\n🌿 {method.upper()} METHOD:")
        print(f"   {description}")
        
        # Apply seasonal classification
        df_seasonal = cleaner.add_seasonal_classification(
            df_clean.copy(), 
            method=method
        )
        
        seasonal_dataframes[method] = df_seasonal
        
        # Show sample of the seasonal classification
        sample_months = [1, 4, 7, 10]  # Representative months
        for month in sample_months:
            month_data = df_seasonal[df_seasonal['month'] == month]
            if not month_data.empty:
                season = month_data['season'].iloc[0]
                month_name = month_data['month_name'].iloc[0]
                print(f"     • {month_name} → {season}")
    
    # Step 4: Compare seasonal classifications
    print(f"\n🔍 STEP 4: COMPARE SEASONAL METHODS")
    print("-" * 30)
    
    # Create comparison table
    comparison_data = []
    
    for month in range(1, 13):
        month_name = pd.Timestamp(f'2024-{month:02d}-15').strftime('%B')
        
        seasons = {}
        for method in ['meteorological', 'astronomical', 'hk_climate']:
            month_data = seasonal_dataframes[method][seasonal_dataframes[method]['month'] == month]
            if not month_data.empty:
                seasons[method] = month_data['season'].iloc[0]
        
        comparison_data.append({
            'Month': month_name,
            'Meteorological': seasons.get('meteorological', 'N/A'),
            'Astronomical': seasons.get('astronomical', 'N/A'), 
            'HK Climate': seasons.get('hk_climate', 'N/A')
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    
    print("📅 Seasonal Classification Comparison:")
    print(comparison_df.to_string(index=False))
    
    # Step 5: Calculate seasonal statistics
    print(f"\n📊 STEP 5: SEASONAL RAINFALL STATISTICS")
    print("-" * 30)
    
    # Use meteorological method as primary
    df_final = seasonal_dataframes['meteorological']
    
    # Get comprehensive seasonal statistics
    seasonal_stats = cleaner.get_seasonal_statistics(df_final)
    
    # Create formatted summary table
    summary_table = cleaner.create_seasonal_summary_table(seasonal_stats)
    
    print(f"\n📋 Seasonal Rainfall Summary (Meteorological Method):")
    print(summary_table.to_string(index=False))
    
    return df_final, seasonal_stats, comparison_df

def create_seasonal_visualizations(df_seasonal, seasonal_stats):
    """
    Create visualizations for seasonal rainfall patterns.
    """
    print(f"\n📊 STEP 6: CREATE SEASONAL VISUALIZATIONS")
    print("-" * 30)
    
    try:
        # Create visualizations directory
        import os
        viz_dir = 'visualizations'
        os.makedirs(viz_dir, exist_ok=True)
        
        # Set up plotting style
        plt.style.use('default')
        
        # 1. Seasonal rainfall totals
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Seasonal totals bar chart
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        seasonal_totals = [seasonal_stats[season]['total_rainfall'] for season in seasons]
        colors = ['lightgreen', 'gold', 'orange', 'lightblue']
        
        bars = ax1.bar(seasons, seasonal_totals, color=colors, alpha=0.8, edgecolor='black')
        ax1.set_title('Total Seasonal Rainfall 2024', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Total Rainfall (mm)')
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for i, (bar, value) in enumerate(zip(bars, seasonal_totals)):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10, 
                    f'{value:.0f}mm', ha='center', va='bottom', fontweight='bold')
        
        # Seasonal average daily rainfall
        seasonal_averages = [seasonal_stats[season]['mean_daily'] for season in seasons]
        
        bars2 = ax2.bar(seasons, seasonal_averages, color=colors, alpha=0.8, edgecolor='black')
        ax2.set_title('Average Daily Rainfall by Season', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Average Daily Rainfall (mm)')
        ax2.grid(True, alpha=0.3, axis='y')
        
        for i, (bar, value) in enumerate(zip(bars2, seasonal_averages)):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                    f'{value:.1f}mm', ha='center', va='bottom', fontweight='bold')
        
        # Rainy days percentage
        rainy_percentages = [seasonal_stats[season]['rainy_day_percentage'] for season in seasons]
        
        bars3 = ax3.bar(seasons, rainy_percentages, color=colors, alpha=0.8, edgecolor='black')
        ax3.set_title('Percentage of Rainy Days by Season', fontsize=14, fontweight='bold')
        ax3.set_ylabel('Rainy Days (%)')
        ax3.set_ylim(0, 100)
        ax3.grid(True, alpha=0.3, axis='y')
        
        for i, (bar, value) in enumerate(zip(bars3, rainy_percentages)):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                    f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # Heavy rain days
        heavy_rain_days = [seasonal_stats[season]['heavy_rain_days'] for season in seasons]
        
        bars4 = ax4.bar(seasons, heavy_rain_days, color=colors, alpha=0.8, edgecolor='black')
        ax4.set_title('Heavy Rain Days (>50mm) by Season', fontsize=14, fontweight='bold')
        ax4.set_ylabel('Heavy Rain Days')
        ax4.grid(True, alpha=0.3, axis='y')
        
        for i, (bar, value) in enumerate(zip(bars4, heavy_rain_days)):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    f'{value}', ha='center', va='bottom', fontweight='bold')
        
        plt.suptitle('Hong Kong 2024 Rainfall - Seasonal Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/seasonal_rainfall_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 2. Monthly rainfall with seasonal colors
        fig, ax = plt.subplots(figsize=(15, 8))
        
        # Prepare monthly data
        monthly_data = df_seasonal.groupby(['month', 'month_name', 'season'])['rainfall_mm'].sum().reset_index()
        monthly_data = monthly_data.sort_values('month')
        
        # Color mapping for seasons
        season_colors = {
            'Spring': 'lightgreen',
            'Summer': 'gold', 
            'Autumn': 'orange',
            'Winter': 'lightblue'
        }
        
        colors_list = [season_colors[season] for season in monthly_data['season']]
        
        bars = ax.bar(monthly_data['month_name'], monthly_data['rainfall_mm'], 
                     color=colors_list, alpha=0.8, edgecolor='black')
        
        ax.set_title('Hong Kong 2024 Monthly Rainfall with Seasonal Classification', 
                    fontsize=14, fontweight='bold')
        ax.set_xlabel('Month')
        ax.set_ylabel('Total Rainfall (mm)')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar, value in zip(bars, monthly_data['rainfall_mm']):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10, 
                   f'{value:.0f}', ha='center', va='bottom', rotation=90, fontsize=9)
        
        # Create legend for seasons
        legend_elements = [plt.Rectangle((0,0),1,1, facecolor=season_colors[season], 
                                       edgecolor='black', alpha=0.8, label=season) 
                          for season in seasons]
        ax.legend(handles=legend_elements, loc='upper right')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(f'{viz_dir}/monthly_rainfall_seasonal.png', dpi=300, bbox_inches='tight')
        plt.show()\n        \n        # 3. Seasonal rainfall distribution (box plot)\n        fig, ax = plt.subplots(figsize=(12, 8))\n        \n        # Prepare data for box plot\n        seasonal_data = []\n        season_labels = []\n        \n        for season in seasons:\n            season_rainfall = df_seasonal[df_seasonal['season'] == season]['rainfall_mm']\n            seasonal_data.append(season_rainfall)\n            season_labels.append(season)\n        \n        # Create box plot\n        bp = ax.boxplot(seasonal_data, labels=season_labels, patch_artist=True, \n                       notch=True, showmeans=True)\n        \n        # Color the boxes\n        for patch, color in zip(bp['boxes'], colors):\n            patch.set_facecolor(color)\n            patch.set_alpha(0.7)\n        \n        ax.set_title('Hong Kong 2024 Daily Rainfall Distribution by Season', \n                    fontsize=14, fontweight='bold')\n        ax.set_xlabel('Season')\n        ax.set_ylabel('Daily Rainfall (mm)')\n        ax.grid(True, alpha=0.3)\n        \n        # Add statistical annotations\n        for i, season in enumerate(seasons):\n            median_val = seasonal_stats[season]['median_daily']\n            mean_val = seasonal_stats[season]['mean_daily']\n            ax.text(i+1, ax.get_ylim()[1]*0.9, f'Median: {median_val:.1f}mm\\nMean: {mean_val:.1f}mm', \n                   ha='center', va='top', bbox=dict(boxstyle='round,pad=0.3', \n                   facecolor=colors[i], alpha=0.3))\n        \n        plt.tight_layout()\n        plt.savefig(f'{viz_dir}/seasonal_rainfall_distribution.png', dpi=300, bbox_inches='tight')\n        plt.show()\n        \n        print(f\"✅ Seasonal visualizations saved to '{viz_dir}' directory\")\n        \n    except Exception as e:\n        print(f\"❌ Error creating seasonal visualizations: {e}\")\n\ndef analyze_seasonal_patterns(df_seasonal, seasonal_stats):\n    \"\"\"\n    Provide detailed analysis of seasonal rainfall patterns.\n    \"\"\"\n    print(f\"\\n🔬 STEP 7: DETAILED SEASONAL ANALYSIS\")\n    print(\"-\" * 30)\n    \n    print(f\"📊 Key Seasonal Insights:\")\n    \n    # Find wettest and driest seasons\n    season_totals = {season: stats['total_rainfall'] for season, stats in seasonal_stats.items()}\n    wettest_season = max(season_totals, key=season_totals.get)\n    driest_season = min(season_totals, key=season_totals.get)\n    \n    print(f\"   • Wettest season: {wettest_season} ({season_totals[wettest_season]:.1f}mm)\")\n    print(f\"   • Driest season: {driest_season} ({season_totals[driest_season]:.1f}mm)\")\n    \n    # Rainfall concentration\n    total_annual = sum(season_totals.values())\n    wettest_percentage = (season_totals[wettest_season] / total_annual) * 100\n    driest_percentage = (season_totals[driest_season] / total_annual) * 100\n    \n    print(f\"   • {wettest_season} accounts for {wettest_percentage:.1f}% of annual rainfall\")\n    print(f\"   • {driest_season} accounts for only {driest_percentage:.1f}% of annual rainfall\")\n    \n    # Rainy day patterns\n    print(f\"\\n☔ Rainy Day Patterns:\")\n    for season in ['Spring', 'Summer', 'Autumn', 'Winter']:\n        if season in seasonal_stats:\n            rainy_pct = seasonal_stats[season]['rainy_day_percentage']\n            heavy_days = seasonal_stats[season]['heavy_rain_days']\n            total_days = seasonal_stats[season]['total_days']\n            print(f\"   • {season}: {rainy_pct:.1f}% rainy days, {heavy_days} heavy rain days out of {total_days} total\")\n    \n    # Extreme rainfall analysis\n    print(f\"\\n⛈️ Extreme Rainfall Analysis:\")\n    for season in ['Spring', 'Summer', 'Autumn', 'Winter']:\n        if season in seasonal_stats:\n            max_daily = seasonal_stats[season]['max_daily']\n            extreme_days = seasonal_stats[season]['extreme_rain_days']\n            print(f\"   • {season}: Max daily rainfall {max_daily:.1f}mm, {extreme_days} extreme days (>100mm)\")\n    \n    # Seasonal variability\n    print(f\"\\n📈 Seasonal Variability:\")\n    variability_data = []\n    for season in ['Spring', 'Summer', 'Autumn', 'Winter']:\n        if season in seasonal_stats:\n            cv = seasonal_stats[season]['std_dev'] / seasonal_stats[season]['mean_daily']\n            variability_data.append((season, cv))\n    \n    # Sort by coefficient of variation\n    variability_data.sort(key=lambda x: x[1], reverse=True)\n    \n    print(f\"   • Most variable: {variability_data[0][0]} (CV: {variability_data[0][1]:.2f})\")\n    print(f\"   • Most consistent: {variability_data[-1][0]} (CV: {variability_data[-1][1]:.2f})\")\n    \n    # Hong Kong climate context\n    print(f\"\\n🌏 Hong Kong Climate Context:\")\n    print(f\"   • Summer monsoon brings most rainfall ({seasonal_stats.get('Summer', {}).get('total_rainfall', 0):.1f}mm)\")\n    print(f\"   • Winter dry season has least rainfall ({seasonal_stats.get('Winter', {}).get('total_rainfall', 0):.1f}mm)\")\n    print(f\"   • Spring transition shows increasing rainfall\")\n    print(f\"   • Autumn typically pleasant with moderate rainfall\")\n\ndef main():\n    \"\"\"\n    Main function to run the complete seasonal classification demonstration.\n    \"\"\"\n    try:\n        # Run seasonal classification demo\n        df_seasonal, seasonal_stats, comparison_df = demonstrate_seasonal_classification()\n        \n        if df_seasonal is not None:\n            # Create visualizations\n            create_seasonal_visualizations(df_seasonal, seasonal_stats)\n            \n            # Detailed analysis\n            analyze_seasonal_patterns(df_seasonal, seasonal_stats)\n            \n            # Save results\n            output_file = 'data/processed/hk_rainfall_2024_with_seasons.csv'\n            df_seasonal.to_csv(output_file, index=False)\n            print(f\"\\n💾 Seasonal data saved to: {output_file}\")\n            \n            # Save seasonal statistics\n            import json\n            stats_file = 'data/processed/seasonal_statistics.json'\n            with open(stats_file, 'w') as f:\n                json.dump(seasonal_stats, f, indent=2, default=str)\n            print(f\"📊 Seasonal statistics saved to: {stats_file}\")\n            \n            print(f\"\\n🎉 SEASONAL CLASSIFICATION DEMO COMPLETED!\")\n            print(f\"📁 Check 'data/processed/' and 'visualizations/' for outputs\")\n            \n            return df_seasonal\n            \n        else:\n            print(f\"\\n❌ Demo could not be completed due to data issues.\")\n            return None\n            \n    except Exception as e:\n        print(f\"\\n❌ Error during seasonal classification demo: {e}\")\n        import traceback\n        traceback.print_exc()\n        return None\n\nif __name__ == \"__main__\":\n    # Run the seasonal classification demonstration\n    seasonal_data = main()