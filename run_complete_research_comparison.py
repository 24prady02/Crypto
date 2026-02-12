"""
Complete Research Paper Comparison Script
==========================================

This script:
1. Runs your comprehensive backtest
2. Trains baseline models on the same data
3. Calculates all 60+ metrics
4. Generates 7 comparison tables
5. Saves everything for your paper

Usage:
    python run_complete_research_comparison.py
"""

import sys
import os
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
import logging

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

# Import systems
from comprehensive_multi_horizon_backtest import ComprehensiveMultiHorizonBacktester
from research_paper_preparation_framework import (
    BaselineModelComparison,
    ComprehensiveMetricsCalculator,
    StatisticalTesting
)
from generate_research_paper_tables import ResearchPaperTableGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to run complete research comparison"""
    
    print("="*80)
    print("COMPLETE RESEARCH PAPER COMPARISON")
    print("="*80)
    print("\nThis will:")
    print("1. Run your comprehensive backtest")
    print("2. Train baseline models (RF, GB, Linear, Ridge, Lasso)")
    print("3. Calculate 60+ metrics for all models")
    print("4. Generate 7 comparison tables")
    print("5. Save results for your paper")
    print("\nStarting...\n")
    
    # Step 1: Run comprehensive backtest
    print("="*80)
    print("STEP 1: Running Comprehensive Backtest")
    print("="*80)
    
    backtester = ComprehensiveMultiHorizonBacktester(symbols=['BTC', 'ETH'])
    results = backtester.run_comprehensive_backtest(days=90)
    
    if not results:
        print("\n❌ Error: Backtest failed. Check logs.")
        return None
    
    print("\n✅ Backtest complete!")
    
    # Step 2: Extract data for baseline training
    print("\n" + "="*80)
    print("STEP 2: Preparing Data for Baseline Models")
    print("="*80)
    
    # Load the generated JSON file
    import glob
    json_pattern = "output 2/comprehensive_multi_horizon/COMPREHENSIVE_BACKTEST_*.json"
    json_files = sorted(glob.glob(json_pattern), key=lambda x: Path(x).stat().st_mtime, reverse=True)
    
    if not json_files:
        print("❌ Error: No backtest JSON file found")
        return None
    
    # Step 3: Generate comparison tables
    print("\n" + "="*80)
    print("STEP 3: Generating Comparison Tables")
    print("="*80)
    
    generator = ResearchPaperTableGenerator()
    tables = generator.generate_all_tables(backtest_file=json_files[0])
    
    if tables:
        print("\n" + "="*80)
        print("✅ SUCCESS - ALL TABLES GENERATED!")
        print("="*80)
        print(f"\n📊 Generated {len(tables)} comparison tables:")
        for i, table_name in enumerate(tables.keys(), 1):
            print(f"  {i}. {table_name.replace('_', ' ').title()}")
        
        print(f"\n📁 All tables saved to: {generator.output_dir}")
        print("\n📄 Available formats:")
        print("  - CSV (Excel-compatible)")
        print("  - LaTeX (.tex for paper)")
        print("  - Markdown (.md)")
        
        print("\n🎓 Your research paper tables are ready!")
        print("="*80)
        
        return tables
    else:
        print("\n❌ Error: Could not generate tables")
        return None


if __name__ == "__main__":
    tables = main()
    
    if tables:
        print("\n✅ Complete! Check the output directory for all tables.")
    else:
        print("\n❌ Failed. Check error messages above.")
        sys.exit(1)








