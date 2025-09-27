"""
Hong Kong Rainfall Output & Validation Demo

This script demonstrates comprehensive output and validation functionality,
including data saving with validation, quality metrics, error handling,
and comprehensive reporting.
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
from pathlib import Path
from hk_rainfall_cleaner import HKRainfallCleaner
from hk_rainfall_collector import HKORainfallCollector

def demonstrate_output_and_validation():
    """
    Demonstrate comprehensive output and validation functionality.
    """
    print("💾 HONG KONG RAINFALL OUTPUT & VALIDATION DEMO")
    print("=" * 55)
    
    # Step 1: Get and process rainfall data
    print("\n📊 STEP 1: PREPARE AND PROCESS RAINFALL DATA")
    print("-" * 45)
    
    collector = HKORainfallCollector()
    df = collector.get_daily_rainfall_2024()
    
    if df.empty:
        print("⚠️ No real data available, creating comprehensive sample for testing...")
        # Create realistic sample data with known issues for validation testing
        dates = pd.date_range('2024-01-01', '2024-12-31', freq='D')
        np.random.seed(42)  # For reproducible results
        
        rainfall_data = []
        for i, date in enumerate(dates):
            month = date.month
            
            # Simulate seasonal patterns with some issues
            if month in [6, 7, 8, 9]:  # Summer - more rain
                base_rain = 20.0
            elif month in [12, 1, 2]:  # Winter - less rain
                base_rain = 3.0
            else:  # Spring/Autumn
                base_rain = 10.0
            
            # Add randomness and create some data quality issues for testing
            if np.random.random() < 0.35:  # 35% chance of rain
                rainfall = base_rain * (0.3 + np.random.random() * 2.5)
                
                # Add some extreme outliers for testing
                if np.random.random() < 0.02:  # 2% chance of extreme rain
                    rainfall *= 8
                    
                # Add some impossible negative values for testing validation
                if np.random.random() < 0.005:  # 0.5% chance of negative (data error)
                    rainfall = -5.0
                    
            else:
                rainfall = 0.0
            
            # Add some missing values for testing
            if np.random.random() < 0.01:  # 1% missing data
                rainfall = np.nan
                
            rainfall_data.append(rainfall)
        
        df = pd.DataFrame({
            'date': dates,
            'rainfall_mm': rainfall_data
        })
        
        # Add some duplicate rows for testing
        duplicate_rows = df.sample(n=5).copy()
        df = pd.concat([df, duplicate_rows], ignore_index=True)
        
        print(f"✅ Created sample dataset with known data quality issues for validation testing")
    
    print(f"📊 Dataset: {len(df)} records from {df['date'].min()} to {df['date'].max()}")
    print(f"    Total rainfall: {df['rainfall_mm'].sum():.1f}mm (including any data issues)")
    
    # Step 2: Comprehensive cleaning with statistics and validation
    print(f"\n🧹 STEP 2: COMPREHENSIVE CLEANING WITH FULL VALIDATION")
    print("-" * 45)
    
    cleaner = HKRainfallCleaner()
    
    try:
        # Run comprehensive cleaning with all features enabled
        df_clean, statistics = cleaner.comprehensive_clean(
            df,
            missing_method='smart',
            outlier_method='iqr',
            outlier_action='cap',
            ensure_continuity=True,
            add_seasons=True,
            seasonal_method='meteorological',
            generate_statistics=True,
            rainy_day_threshold=0.1
        )
        
        print(f"\n✅ Comprehensive cleaning completed successfully")
        print(f"   Final dataset: {len(df_clean)} records")
        
    except Exception as e:
        print(f"❌ Error during comprehensive cleaning: {e}")
        return None
    
    return df_clean, statistics

def demonstrate_validation_features(df_clean):
    """
    Demonstrate comprehensive validation features.
    """
    print(f"\n🔍 STEP 3: COMPREHENSIVE DATA VALIDATION")
    print("-" * 45)
    
    cleaner = HKRainfallCleaner()
    
    try:
        # Run comprehensive validation
        validation_results = cleaner.comprehensive_data_validation(df_clean)
        
        print(f"\n📋 Validation Results Summary:")
        print(f"   Quality Score: {validation_results['overall_quality_score']:.1f}/100")
        print(f"   Critical Issues: {len(validation_results['critical_issues'])}")
        print(f"   Warnings: {len(validation_results['warnings'])}")
        print(f"   Total Records Validated: {validation_results['total_records']:,}")
        
        return validation_results
        
    except Exception as e:
        print(f"❌ Error during validation: {e}")
        import traceback
        traceback.print_exc()
        return None

def demonstrate_output_features(df_clean, statistics, validation_results):
    """
    Demonstrate comprehensive output and file saving features.
    """
    print(f"\n💾 STEP 4: COMPREHENSIVE OUTPUT AND FILE SAVING")
    print("-" * 45)
    
    cleaner = HKRainfallCleaner()
    
    # Create output directory
    output_dir = Path('data/processed/validation_demo')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # Save processed data with full validation
        output_path = output_dir / 'hk_rainfall_2024_validated.csv'
        
        save_results = cleaner.save_processed_data_with_validation(
            df_clean,
            output_path,
            include_metadata=True,
            validate_before_save=True
        )
        
        print(f"\n📊 Save Results:")
        print(f"   Success: {'✅ Yes' if save_results['success'] else '❌ No'}")
        if save_results['success']:
            print(f"   Main file: {save_results['output_path']}")
            print(f"   Metadata: {save_results['metadata_path']}")
            print(f"   Quality Score: {save_results['data_quality_score']:.1f}/100")
        
        if save_results['errors']:
            print(f"   Errors: {save_results['errors']}")
        
        return save_results
        
    except Exception as e:
        print(f"❌ Error during output generation: {e}")
        import traceback
        traceback.print_exc()
        return None

def demonstrate_error_handling():
    """
    Demonstrate robust error handling throughout the pipeline.
    """
    print(f"\n🛡️ STEP 5: ERROR HANDLING DEMONSTRATION")
    print("-" * 45)
    
    cleaner = HKRainfallCleaner()
    
    # Test 1: Missing required columns
    print(f"\n🧪 Test 1: Missing Required Columns")
    try:
        bad_df = pd.DataFrame({'wrong_column': [1, 2, 3]})
        validation = cleaner.comprehensive_data_validation(bad_df)
        print(f"   ✅ Handled missing columns gracefully")
        print(f"   Critical issues found: {len(validation['critical_issues'])}")
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
    
    # Test 2: Invalid date formats
    print(f"\n🧪 Test 2: Invalid Date Formats")
    try:
        bad_dates_df = pd.DataFrame({
            'date': ['invalid_date', '2024-02-30', 'not_a_date'],
            'rainfall_mm': [1.0, 2.0, 3.0]
        })
        validation = cleaner.comprehensive_data_validation(bad_dates_df)
        print(f"   ✅ Handled invalid dates gracefully")
        print(f"   Critical issues found: {len(validation['critical_issues'])}")
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
    
    # Test 3: Extremely corrupted data
    print(f"\n🧪 Test 3: Extremely Corrupted Data")
    try:
        corrupted_df = pd.DataFrame({
            'date': [None, None, None],
            'rainfall_mm': [None, -999, 'not_a_number']
        })
        validation = cleaner.comprehensive_data_validation(corrupted_df)
        print(f"   ✅ Handled corrupted data gracefully")
        print(f"   Critical issues found: {len(validation['critical_issues'])}")
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
    
    # Test 4: Empty DataFrame
    print(f"\n🧪 Test 4: Empty DataFrame")
    try:
        empty_df = pd.DataFrame()
        validation = cleaner.comprehensive_data_validation(empty_df)
        print(f"   ✅ Handled empty DataFrame gracefully")
        print(f"   Critical issues found: {len(validation['critical_issues'])}")
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
    
    print(f"\n🛡️ Error handling tests completed")

def analyze_output_files(output_dir):
    """Analyze and display information about generated output files."""
    print(f"\n📁 STEP 6: OUTPUT FILE ANALYSIS")
    print("-" * 35)\n    \n    output_path = Path(output_dir) / 'validation_demo'\n    \n    if not output_path.exists():\n        print(f\"❌ Output directory not found: {output_path}\")\n        return\n    \n    files = list(output_path.glob('*'))\n    \n    if not files:\n        print(f\"❌ No output files found in {output_path}\")\n        return\n    \n    print(f\"📊 Generated Files in {output_path}:\")\n    \n    for file_path in sorted(files):\n        file_size = file_path.stat().st_size / 1024  # KB\n        print(f\"   📄 {file_path.name} ({file_size:.1f} KB)\")\n        \n        # Show preview of different file types\n        if file_path.suffix == '.csv':\n            try:\n                df = pd.read_csv(file_path)\n                print(f\"      CSV: {len(df):,} rows, {len(df.columns)} columns\")\n                if len(df) > 0:\n                    print(f\"      Columns: {', '.join(df.columns[:5])}{'...' if len(df.columns) > 5 else ''}\")\n            except Exception as e:\n                print(f\"      Error reading CSV: {e}\")\n        \n        elif file_path.suffix == '.json':\n            try:\n                import json\n                with open(file_path, 'r') as f:\n                    data = json.load(f)\n                print(f\"      JSON: {len(data)} top-level keys\")\n                if isinstance(data, dict):\n                    print(f\"      Keys: {', '.join(list(data.keys())[:3])}{'...' if len(data) > 3 else ''}\")\n            except Exception as e:\n                print(f\"      Error reading JSON: {e}\")\n        \n        elif file_path.suffix == '.txt':\n            try:\n                with open(file_path, 'r', encoding='utf-8') as f:\n                    lines = f.readlines()\n                print(f\"      Text: {len(lines)} lines\")\n                if lines:\n                    print(f\"      First line: {lines[0].strip()[:50]}{'...' if len(lines[0]) > 50 else ''}\")\n            except Exception as e:\n                print(f\"      Error reading text: {e}\")\n    \n    print(f\"\\n✅ Output file analysis completed\")\n\ndef main():\n    \"\"\"\n    Main function to run the complete output and validation demonstration.\n    \"\"\"\n    try:\n        # Step 1: Data processing\n        result = demonstrate_output_and_validation()\n        if result is None:\n            print(\"\\n❌ Demo could not be completed due to processing issues.\")\n            return\n        \n        df_clean, statistics = result\n        \n        # Step 2: Validation features\n        validation_results = demonstrate_validation_features(df_clean)\n        if validation_results is None:\n            print(\"\\n⚠️ Validation demonstration failed, continuing with output demo...\")\n        \n        # Step 3: Output features\n        save_results = demonstrate_output_features(df_clean, statistics, validation_results)\n        if save_results is None:\n            print(\"\\n⚠️ Output demonstration failed\")\n        \n        # Step 4: Error handling\n        demonstrate_error_handling()\n        \n        # Step 5: Analyze output files\n        analyze_output_files('data/processed')\n        \n        print(f\"\\n🎉 OUTPUT & VALIDATION DEMO COMPLETED!\")\n        print(f\"📊 Processed Dataset: {len(df_clean)} records with full validation\")\n        print(f\"📁 Output Files: Check 'data/processed/validation_demo/' directory\")\n        print(f\"✅ Pipeline Robustness: Error handling validated across multiple scenarios\")\n        \n        # Final summary\n        if validation_results:\n            quality_score = validation_results.get('overall_quality_score', 0)\n            if quality_score >= 90:\n                print(f\"🏆 Final Data Quality: EXCELLENT ({quality_score:.1f}/100)\")\n            elif quality_score >= 80:\n                print(f\"🥈 Final Data Quality: GOOD ({quality_score:.1f}/100)\")\n            else:\n                print(f\"🥉 Final Data Quality: ACCEPTABLE ({quality_score:.1f}/100)\")\n        \n        return df_clean, statistics, validation_results, save_results\n        \n    except Exception as e:\n        print(f\"\\n❌ Critical error during output and validation demo: {e}\")\n        import traceback\n        traceback.print_exc()\n        return None\n\nif __name__ == \"__main__\":\n    # Run the comprehensive output and validation demonstration\n    result = main()\n    \n    if result:\n        df_clean, stats, validation, save_info = result\n        print(f\"\\n📊 Demo successful!\")\n        print(f\"   - Data processing: ✅ {len(df_clean)} records\")\n        print(f\"   - Statistics generation: ✅ {len(stats)} components\" if stats else \"   - Statistics: ❌ Failed\")\n        print(f\"   - Validation: ✅ Quality score {validation.get('overall_quality_score', 0):.1f}\" if validation else \"   - Validation: ❌ Failed\")\n        print(f\"   - File output: ✅ Success\" if save_info and save_info.get('success') else \"   - File output: ❌ Failed\")\n    else:\n        print(f\"\\n⚠️ Demo completed with issues. Check error messages above.\")"