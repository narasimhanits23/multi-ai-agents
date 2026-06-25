#!/usr/bin/env python3
"""
Test script to verify all dependencies and imports work correctly
"""

import sys
import os

def test_imports():
    """Test all imports"""
    print("Testing imports...")
    
    try:
        # Test basic imports
        import json
        import time
        import sqlite3
        import hashlib
        import threading
        from collections import defaultdict
        from pathlib import Path
        from typing import Dict, List, Any, Optional
        from datetime import datetime, timedelta
        import re
        import shutil
        from textwrap import dedent
        print("✓ Basic Python imports successful")
        
        # Test third-party imports
        import requests
        print("✓ Requests import successful")
        
        import yaml
        print("✓ PyYAML import successful")
        
        from dotenv import load_dotenv
        print("✓ Python-dotenv import successful")
        
        # Test CrewAI imports
        from crewai import Agent, Crew, Process, Task
        print("✓ CrewAI imports successful")
        
        from crewai.project import CrewBase, agent, crew, task
        print("✓ CrewAI project imports successful")
        
        # Test LangChain imports
        from langchain_community.agent_toolkits.file_management.toolkit import FileManagementToolkit
        print("✓ LangChain community imports successful")
        
        # Test unstructured imports
        from unstructured.partition.html import partition_html
        print("✓ Unstructured imports successful")
        
        print("\n🎉 All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_modules():
    """Test our custom modules"""
    print("\nTesting custom modules...")
    
    try:
        # Add src to path
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
        
        # Test security module
        from landing_page_generator.security.security_validator import SecurityValidator
        validator = SecurityValidator()
        print("✓ Security validator import successful")
        
        # Test logger module
        from landing_page_generator.utils.logger import LandingPageLogger
        logger = LandingPageLogger()
        print("✓ Logger import successful")
        
        # Test template manager
        from landing_page_generator.template_manager.template_manager import TemplateManager
        tm = TemplateManager()
        print("✓ Template manager import successful")
        
        # Test content optimizer
        from landing_page_generator.content_optimizer.content_optimizer import ContentOptimizer
        co = ContentOptimizer()
        print("✓ Content optimizer import successful")
        
        # Test analytics tracker
        from landing_page_generator.analytics.analytics_tracker import AnalyticsTracker
        at = AnalyticsTracker()
        print("✓ Analytics tracker import successful")
        
        # Test A/B testing manager
        from landing_page_generator.ab_testing.ab_testing_manager import ABTestingManager
        abm = ABTestingManager()
        print("✓ A/B testing manager import successful")
        
        # Test original crew
        from landing_page_generator.crew import LandingPageCrew
        print("✓ Original crew import successful")
        
        # Test enhanced main
        from landing_page_generator.enhanced_main import EnhancedLandingPageGenerator
        generator = EnhancedLandingPageGenerator()
        print("✓ Enhanced main import successful")
        
        print("\n🎉 All custom modules import successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Module import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected module error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality"""
    print("\nTesting basic functionality...")
    
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
        
        # Test security validator
        from landing_page_generator.security.security_validator import SecurityValidator
        validator = SecurityValidator()
        
        # Test path validation
        is_valid, message = validator.validate_path("./test.jsx", Path("."))
        print(f"✓ Path validation test: {is_valid} - {message}")
        
        # Test content sanitization
        sanitized = validator.sanitize_content("<script>alert('test')</script>Hello")
        print(f"✓ Content sanitization test: {sanitized}")
        
        # Test logger
        from landing_page_generator.utils.logger import LandingPageLogger
        logger = LandingPageLogger()
        logger.start_generation("Test idea")
        print("✓ Logger functionality test successful")
        
        # Test content optimizer
        from landing_page_generator.content_optimizer.content_optimizer import ContentOptimizer
        co = ContentOptimizer()
        co.set_seo_keywords(['test', 'keyword'])
        metrics = co.analyze_content_quality("This is a test content.")
        print(f"✓ Content optimizer test: {metrics.word_count} words")
        
        # Test analytics tracker
        from landing_page_generator.analytics.analytics_tracker import AnalyticsTracker
        at = AnalyticsTracker()
        generation_id = at.start_generation_tracking("Test idea")
        print(f"✓ Analytics tracker test: Generation ID {generation_id}")
        
        print("\n🎉 All basic functionality tests successful!")
        return True
        
    except Exception as e:
        print(f"❌ Functionality test error: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Testing Landing Page Generator Setup")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test modules
    modules_ok = test_modules()
    
    # Test functionality
    functionality_ok = test_basic_functionality()
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"Modules: {'✅ PASS' if modules_ok else '❌ FAIL'}")
    print(f"Functionality: {'✅ PASS' if functionality_ok else '❌ FAIL'}")
    
    if imports_ok and modules_ok and functionality_ok:
        print("\n🎉 All tests passed! The setup is working correctly.")
        print("\nYou can now run:")
        print("  poetry run landing_page_generator")
        print("  poetry run enhanced_landing_page_generator")
        return True
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 