#!/usr/bin/env python3
"""
Quick Start Script for LinkedIn MCP Server
A simple demonstration of the LinkedIn automation capabilities
"""

import asyncio
import json
import sys
from linkedin_mcp_server import LinkedInMCPServer

async def quick_demo():
    """Quick demonstration of LinkedIn MCP server capabilities."""
    
    print("🚀 LinkedIn MCP Server Quick Start Demo")
    print("=" * 50)
    
    # Initialize server
    server = LinkedInMCPServer()
    
    # Demo 1: List available tools
    print("\n📋 Available Tools:")
    print("-" * 30)
    
    tools_request = type('MockRequest', (), {})()
    tools_result = await server.list_tools(tools_request)
    
    for i, tool in enumerate(tools_result.tools, 1):
        print(f"{i}. {tool.name}: {tool.description}")
    
    # Demo 2: Show configuration
    print("\n⚙️  Configuration:")
    print("-" * 30)
    
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
            print(f"Browser settings: {config['linkedin_automation']['browser_settings']}")
            print(f"Rate limiting: {config['linkedin_automation']['automation_settings']['rate_limiting']}")
    except FileNotFoundError:
        print("Configuration file not found")
    
    # Demo 3: Show usage examples
    print("\n💡 Usage Examples:")
    print("-" * 30)
    
    examples = [
        {
            "name": "linkedin_login",
            "description": "Login to LinkedIn",
            "example": {
                "email": "your-email@example.com",
                "password": "your-password",
                "headless": False
            }
        },
        {
            "name": "linkedin_search_people",
            "description": "Search for people",
            "example": {
                "keywords": "software engineer",
                "location": "San Francisco",
                "max_results": 10
            }
        },
        {
            "name": "linkedin_post_content",
            "description": "Create a post",
            "example": {
                "content": "Excited to share my latest project!",
                "visibility": "public",
                "hashtags": ["automation", "linkedin"]
            }
        }
    ]
    
    for example in examples:
        print(f"\n{example['name']}:")
        print(f"  Description: {example['description']}")
        print(f"  Example: {json.dumps(example['example'], indent=2)}")
    
    print("\n✅ Quick start demo completed!")
    print("\nTo run the server:")
    print("  python linkedin_mcp_server.py")
    print("\nTo run tests:")
    print("  python test_linkedin_mcp.py")
    print("\nTo see more examples:")
    print("  python example_usage.py")

def main():
    """Main function."""
    try:
        asyncio.run(quick_demo())
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during demo: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 