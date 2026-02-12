"""
Installation script for the Advanced Crypto Trading System
Automatically installs dependencies and sets up the environment
"""

import subprocess
import sys
import os
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required, found {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python packages...")
    
    # Upgrade pip first
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing requirements"):
        return False
    
    return True

def install_system_dependencies():
    """Install system-level dependencies"""
    print("🔧 Installing system dependencies...")
    
    system = platform.system().lower()
    
    if system == "windows":
        print("ℹ️  Windows detected - some packages may require Visual Studio Build Tools")
        print("   If installation fails, install Visual Studio Build Tools from:")
        print("   https://visualstudio.microsoft.com/visual-cpp-build-tools/")
    
    elif system == "darwin":  # macOS
        print("ℹ️  macOS detected - installing via Homebrew if available")
        run_command("brew install ta-lib", "Installing TA-Lib via Homebrew")
    
    elif system == "linux":
        print("ℹ️  Linux detected - installing system packages")
        run_command("sudo apt-get update", "Updating package list")
        run_command("sudo apt-get install -y build-essential", "Installing build tools")
        run_command("sudo apt-get install -y libta-lib-dev", "Installing TA-Lib development files")
    
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = [
        "output",
        "logs", 
        "models",
        "data",
        "reports"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def create_env_file():
    """Create environment file template"""
    print("⚙️  Creating environment file template...")
    
    env_content = """# API Keys Configuration
# Uncomment and add your API keys below

# Crypto APIs
# COINGECKO_API_KEY=your_coingecko_api_key_here
# CRYPTOQUANT_API_KEY=your_cryptoquant_api_key_here
# GLASSNODE_API_KEY=your_glassnode_api_key_here

# Traditional Finance APIs
# FRED_API_KEY=your_fred_api_key_here
# ALPHA_VANTAGE_API_KEY=your_alpha_vantage_api_key_here
# QUANDL_API_KEY=your_quandl_api_key_here

# Social Media APIs
# TWITTER_BEARER_TOKEN=your_twitter_bearer_token_here
# REDDIT_CLIENT_ID=your_reddit_client_id_here
# REDDIT_CLIENT_SECRET=your_reddit_client_secret_here

# Exchange APIs (for live trading)
# BINANCE_API_KEY=your_binance_api_key_here
# BINANCE_SECRET_KEY=your_binance_secret_key_here
# COINBASE_API_KEY=your_coinbase_api_key_here
# COINBASE_SECRET_KEY=your_coinbase_secret_key_here

# Trading Configuration
# MAX_POSITION_SIZE=0.1
# STOP_LOSS_PCT=0.02
# TAKE_PROFIT_PCT=0.06
# KELLY_FRACTION=0.25
# MIN_CONFIDENCE=0.6

# Portfolio Configuration
# TARGET_RETURN=0.15
# MAX_VOLATILITY=0.25
# REBALANCE_FREQUENCY=weekly
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env file template")
    return True

def test_installation():
    """Test if installation was successful"""
    print("🧪 Testing installation...")
    
    try:
        # Test basic imports
        import numpy as np
        import pandas as pd
        import tensorflow as tf
        import sklearn
        print("✅ Core packages imported successfully")
        
        # Test system components
        from config import config
        from data_collector import DataCollector
        from causal_dag_system import CausalDAGSystem
        from lstm_prediction_system import LSTMPredictionSystem
        print("✅ System components imported successfully")
        
        # Test data collector
        collector = DataCollector()
        print("✅ Data collector initialized")
        
        # Test causal system
        causal_system = CausalDAGSystem()
        print("✅ Causal system initialized")
        
        # Test LSTM system
        lstm_system = LSTMPredictionSystem(causal_system)
        print("✅ LSTM system initialized")
        
        print("🎉 Installation test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False

def main():
    """Main installation function"""
    print("🚀 Advanced Crypto Trading System - Installation")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install system dependencies
    install_system_dependencies()
    
    # Install Python requirements
    if not install_requirements():
        print("❌ Failed to install Python requirements")
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("❌ Failed to create directories")
        sys.exit(1)
    
    # Create environment file
    if not create_env_file():
        print("❌ Failed to create environment file")
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("❌ Installation test failed")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 Installation completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Edit .env file with your API keys (optional)")
    print("2. Run the demo: python run_complete_demo.py")
    print("3. Check the README.md for detailed usage instructions")
    print("\nFor support, check the logs/ directory or create an issue on GitHub")
    print("\n⚠️  Remember: This system is for educational purposes only!")
    print("   Never trade with money you cannot afford to lose.")

if __name__ == "__main__":
    main()







