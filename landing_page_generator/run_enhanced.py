#!/usr/bin/env python3
"""
Simple runner script for the enhanced landing page generator
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the enhanced main
from landing_page_generator.enhanced_main import main

if __name__ == "__main__":
    main() 