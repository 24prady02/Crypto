import time
import shutil
from datetime import datetime
from final_complete_system import FinalCompleteSystem

def run_mode(mode: str):
    system = FinalCompleteSystem(total_capital=100000, mode=mode)
    symbols = ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana', 'tether', 'usd-coin', 'dai', 'true-usd']
    results = system.run_complete_analysis(symbols)
    return results

def copy_latest_report(prefix: str):
    """Copy the latest report with a specific prefix"""
    import glob
    import os
    
    # Find the latest complete report
    pattern = "output/complete_report_*.txt"
    files = glob.glob(pattern)
    if files:
        latest_file = max(files, key=os.path.getctime)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        new_name = f"output/{prefix}_report_{timestamp}.txt"
        shutil.copy2(latest_file, new_name)
        print(f"Copied {latest_file} -> {new_name}")
        return new_name
    return None

if __name__ == "__main__":
    print("Running CURRENT model only...")
    res_current = run_mode('current')
    current_file = copy_latest_report('current')
    print("\nDone.")
    print(f"Current report: {current_file}")

