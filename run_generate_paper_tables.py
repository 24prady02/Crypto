"""
Quick script to generate research paper tables from your backtest results

Usage:
    python run_generate_paper_tables.py
"""

import sys
from pathlib import Path
from generate_research_paper_tables import ResearchPaperTableGenerator

if __name__ == "__main__":
    print("\n" + "="*80)
    print("RESEARCH PAPER TABLE GENERATOR")
    print("="*80)
    print("\nGenerating all comparison tables for your research paper...")
    print("This includes:")
    print("  - 7 comparison tables")
    print("  - 60+ metrics")
    print("  - Statistical significance tests")
    print("  - Published paper comparisons")
    print("\nStarting...\n")
    
    # Create generator
    generator = ResearchPaperTableGenerator()
    
    # Generate tables (will auto-find latest backtest file)
    tables = generator.generate_all_tables()
    
    if tables:
        print("\n" + "="*80)
        print("✅ SUCCESS!")
        print("="*80)
        print(f"\nGenerated {len(tables)} tables:")
        for i, table_name in enumerate(tables.keys(), 1):
            print(f"  {i}. {table_name.replace('_', ' ').title()}")
        print(f"\n📁 Saved to: {generator.output_dir}")
        print("\n📄 Formats: CSV, LaTeX (.tex), Markdown (.md)")
        print("\n🎓 Ready for your research paper!")
        print("="*80)
    else:
        print("\n❌ Error: Could not generate tables.")
        print("Make sure you have backtest results available.")
        sys.exit(1)








