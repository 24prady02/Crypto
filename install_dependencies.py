"""
Install missing dependencies for the crypto trading system
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✓ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install {package}: {e}")
        return False

def main():
    """Install all required dependencies"""
    print("Installing missing dependencies for Crypto Trading System...")
    print("=" * 60)
    
    # List of required packages
    packages = [
        "cvxpy>=1.3.2",
        "pgmpy>=0.1.23", 
        "causalml>=0.13.0",
        "lingam>=1.8.2",
        "causal-learn>=0.1.3.3",
        "dowhy>=0.8",
        "PyPortfolioOpt>=1.5.5",
        "riskfolio-lib>=4.3.0",
        "empyrical>=0.5.5"
    ]
    
    success_count = 0
    total_count = len(packages)
    
    for package in packages:
        print(f"\nInstalling {package}...")
        if install_package(package):
            success_count += 1
    
    print("\n" + "=" * 60)
    print(f"Installation Summary: {success_count}/{total_count} packages installed successfully")
    
    if success_count == total_count:
        print("🎉 All dependencies installed successfully!")
        print("\nYou can now run the system:")
        print("python test_system.py")
    else:
        print("⚠️ Some packages failed to install. Please check the errors above.")
        print("You may need to install them manually or check your Python environment.")

if __name__ == "__main__":
    main()







