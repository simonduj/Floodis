#!/usr/bin/env python3
"""
🌊 FLOODIS - Advanced Flood Prediction Dashboard
==============================================

Main entry point for the flood prediction system.
This creates an interactive web dashboard for flood visualization
based on rainfall, runoff, and river capacity parameters.

Usage:
    python main.py

The dashboard will open in your default web browser.
"""

import sys
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import and run the dashboard
from fast_parameters_dashboard import FastParametersDashboard

def main():
    """Main entry point"""
    print("🌊 FLOODIS - Advanced Flood Prediction Dashboard")
    print("=" * 50)
    print("Starting flood prediction system...")
    
    try:
        # Create and launch dashboard
        dashboard = FastParametersDashboard('liege')
        dashboard_file = dashboard.launch_dashboard()
        
        print(f"\n✅ Dashboard created successfully!")
        print(f"📂 Output: {dashboard_file}")
        print(f"🌐 The dashboard should open in your browser automatically")
        
        return dashboard_file
        
    except Exception as e:
        print(f"❌ Error creating dashboard: {e}")
        print(f"💡 Make sure all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)

if __name__ == "__main__":
    main()