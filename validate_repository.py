#!/usr/bin/env python3
"""
🔍 GitHub Repository Validation Script
=====================================

This script validates that your Hong Kong Rainfall Analysis repository 
is ready for public GitHub submission.
"""

import os
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a required file exists"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (MISSING)")
        return False

def check_directory_exists(dirpath, description):
    """Check if a required directory exists"""
    if os.path.exists(dirpath) and os.path.isdir(dirpath):
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"❌ {description}: {dirpath} (MISSING)")
        return False

def main():
    """Main validation function"""
    print("🔍 GitHub Repository Validation")
    print("=" * 50)
    
    all_good = True
    
    # Essential files
    print("\n📄 Essential Files:")
    essential_files = [
        ("README.md", "Main documentation"),
        ("LICENSE", "Open source license"),
        ("requirements.txt", "Python dependencies"),
        (".gitignore", "Git ignore rules"),
        (".gitattributes", "Git file attributes"),
        ("CONTRIBUTING.md", "Contribution guidelines"),
        ("GITHUB_SETUP_GUIDE.md", "Setup instructions"),
    ]
    
    for filepath, description in essential_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    # Core directories
    print("\n📁 Core Directories:")
    core_dirs = [
        ("src", "Source code modules"),
        ("notebooks", "Analysis notebooks"),
        ("tests", "Unit tests"),
        ("config", "Configuration files"),
        ("data", "Data directories"),
        (".github", "GitHub templates"),
    ]
    
    for dirpath, description in core_dirs:
        if not check_directory_exists(dirpath, description):
            all_good = False
    
    # Key source files
    print("\n🐍 Key Source Files:")
    source_files = [
        ("notebooks/elegant_radar_visualization.py", "Main elegant visualization"),
        ("notebooks/radar_comparison.py", "Performance comparison"),
        ("src/hk_rainfall_cleaner.py", "Data cleaning module"),
        ("src/hk_rainfall_collector.py", "Data collection module"),
        ("ELEGANT_OPTIMIZATION_SUMMARY.py", "Optimization documentation"),
    ]
    
    for filepath, description in source_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    # GitHub specific files
    print("\n🐙 GitHub Files:")
    github_files = [
        (".github/workflows/ci.yml", "CI/CD workflow"),
        (".github/ISSUE_TEMPLATE/bug_report.md", "Bug report template"),
        (".github/ISSUE_TEMPLATE/feature_request.md", "Feature request template"),
        (".github/pull_request_template.md", "Pull request template"),
    ]
    
    for filepath, description in github_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    # Test core functionality
    print("\n🧪 Functionality Tests:")
    try:
        # Test imports
        sys.path.append('src')
        from hk_rainfall_cleaner import HKRainfallCleaner
        print("✅ Core modules import successfully")
        
        # Check if elegant visualization exists and has main content
        with open('notebooks/elegant_radar_visualization.py', 'r', encoding='utf-8') as f:
            content = f.read()
            if 'ElegantRadarVisualizer' in content:
                print("✅ Elegant radar visualization class found")
            else:
                print("❌ Elegant radar visualization class not found")
                all_good = False
                
    except ImportError as e:
        print(f"❌ Import error: {e}")
        all_good = False
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        all_good = False
    
    # Final validation
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 VALIDATION PASSED!")
        print("✅ Your repository is ready for GitHub submission!")
        print("\n🚀 Next steps:")
        print("1. Create new GitHub repository")
        print("2. Push your code: git push -u origin main")
        print("3. Update README links with your GitHub username")
        print("4. Test the elegant radar visualization online")
        return 0
    else:
        print("❌ VALIDATION FAILED!")
        print("⚠️  Please fix the missing files/directories above")
        print("📖 Check GITHUB_SETUP_GUIDE.md for details")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)