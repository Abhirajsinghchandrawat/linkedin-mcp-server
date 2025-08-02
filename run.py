#!/usr/bin/env python3
"""
Simple Run Script for LinkedIn MCP Server
Handles setup, validation, and execution with proper error handling
"""

import os
import sys
import subprocess
import json
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required")
        logger.info(f"Current version: {sys.version}")
        return False
    logger.info(f"Python version: {sys.version}")
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    required_packages = ['selenium', 'mcp', 'requests', 'webdriver_manager']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            logger.info(f"✓ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            logger.warning(f"✗ {package} is missing")
    
    if missing_packages:
        logger.error(f"Missing packages: {', '.join(missing_packages)}")
        logger.info("Run: pip install -r requirements.txt")
        return False
    
    return True

def check_chrome():
    """Check if Chrome browser is available."""
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        ChromeDriverManager().install()
        logger.info("✓ Chrome WebDriver is ready")
        return True
    except Exception as e:
        logger.error(f"✗ Chrome WebDriver error: {e}")
        logger.info("Install Chrome browser and try again")
        return False

def check_config():
    """Check if configuration file exists and is valid."""
    config_file = Path("config.json")
    if not config_file.exists():
        logger.error("✗ config.json not found")
        return False
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        logger.info("✓ Configuration file is valid")
        return True
    except json.JSONDecodeError as e:
        logger.error(f"✗ Invalid JSON in config.json: {e}")
        return False

def install_dependencies():
    """Install missing dependencies."""
    logger.info("Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        logger.info("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ Failed to install dependencies: {e}")
        return False

def run_server():
    """Run the LinkedIn MCP server."""
    logger.info("Starting LinkedIn MCP Server...")
    try:
        # Import and run the server
        from linkedin_mcp_server import LinkedInMCPServer
        import asyncio
        
        async def main():
            server = LinkedInMCPServer()
            logger.info("Server initialized successfully")
            
            # Run the server
            from mcp.server.stdio import stdio_server
            from mcp.server import InitializationOptions
            
            async with stdio_server() as (read_stream, write_stream):
                await server.server.run(
                    read_stream,
                    write_stream,
                    InitializationOptions(
                        server_name="linkedin-automation",
                        server_version="1.0.0",
                        capabilities=server.server.get_capabilities(
                            notification_options=None,
                            experimental_capabilities=None,
                        ),
                    ),
                )
        
        asyncio.run(main())
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        return False
    
    return True

def run_demo():
    """Run the quick demo."""
    logger.info("Running quick demo...")
    try:
        subprocess.run([sys.executable, "quick_start.py"], check=True)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Demo error: {e}")
        return False

def run_tests():
    """Run the test suite."""
    logger.info("Running tests...")
    try:
        subprocess.run([sys.executable, "test_linkedin_mcp.py"], check=True)
        logger.info("✓ All tests passed")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ Tests failed: {e}")
        return False

def run_interactive_demo():
    """Run the interactive demo."""
    logger.info("Running interactive demo...")
    try:
        subprocess.run([sys.executable, "interactive_demo.py"], check=True)
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Demo error: {e}")
        return False

def main():
    """Main function with menu-driven interface."""
    print("🚀 LinkedIn MCP Server - Run Script")
    print("=" * 50)
    
    # Check prerequisites
    print("\n📋 Checking prerequisites...")
    if not check_python_version():
        sys.exit(1)
    
    if not check_dependencies():
        print("\n❓ Would you like to install missing dependencies? (y/n): ", end="")
        if input().lower() == 'y':
            if not install_dependencies():
                sys.exit(1)
        else:
            sys.exit(1)
    
    if not check_chrome():
        print("\n❓ Chrome WebDriver is required. Please install Chrome browser.")
        sys.exit(1)
    
    if not check_config():
        print("\n❓ Configuration file is missing or invalid.")
        sys.exit(1)
    
    print("\n✅ All prerequisites met!")
    
    # Menu
    while True:
        print("\n" + "=" * 50)
        print("📋 Available Options:")
        print("1. Run Server")
        print("2. Run Demo")
        print("3. Run Tests")
        print("4. Interactive Demo")
        print("5. Install Dependencies")
        print("6. Check System")
        print("7. Exit")
        print("=" * 50)
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == "1":
            print("\n🏃‍♂️ Starting server...")
            if run_server():
                print("✅ Server completed successfully")
            else:
                print("❌ Server failed")
        
        elif choice == "2":
            print("\n🎬 Running demo...")
            if run_demo():
                print("✅ Demo completed successfully")
            else:
                print("❌ Demo failed")
        
        elif choice == "3":
            print("\n🧪 Running tests...")
            if run_tests():
                print("✅ Tests completed successfully")
            else:
                print("❌ Tests failed")
        
        elif choice == "4":
            print("\n🎯 Running interactive demo...")
            if run_interactive_demo():
                print("✅ Interactive demo completed successfully")
            else:
                print("❌ Interactive demo failed")
        
        elif choice == "5":
            print("\n📦 Installing dependencies...")
            if install_dependencies():
                print("✅ Dependencies installed successfully")
            else:
                print("❌ Dependency installation failed")
        
        elif choice == "6":
            print("\n🔍 System check...")
            check_python_version()
            check_dependencies()
            check_chrome()
            check_config()
        
        elif choice == "7":
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-7.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1) 