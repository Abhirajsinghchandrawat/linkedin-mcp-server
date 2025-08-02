#!/usr/bin/env python3
"""
Interactive Demo for LinkedIn MCP Server
Provides a user-friendly interface to test LinkedIn automation
"""

import asyncio
import json
import os
import sys
from dotenv import load_dotenv
from complete_mcp_server import CompleteLinkedInMCPServer
from mcp.types import CallToolRequest

async def interactive_demo():
    """Interactive demonstration of LinkedIn MCP server capabilities."""
    
    print("🚀 LinkedIn MCP Server - Interactive Demo")
    print("=" * 50)
    
    # Load environment variables
    load_dotenv()
    
    # Initialize server
    server = CompleteLinkedInMCPServer()
    print("✅ Server initialized successfully")
    
    # Show available tools
    print("\n📋 Available LinkedIn Tools:")
    print("-" * 30)
    
    tools_request = type('MockRequest', (), {'method': 'tools/list'})()
    tools_result = await server.list_tools(tools_request)
    
    for i, tool in enumerate(tools_result.tools, 1):
        print(f"{i}. {tool.name}: {tool.description}")
    
    print("\n" + "=" * 50)
    print("🎯 Interactive Testing")
    print("=" * 50)
    
    # Get credentials
    print("\n🔐 LinkedIn Login Setup")
    print("-" * 30)
    
    # Try to get credentials from environment variables
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')
    
    if not email:
        email = input("Enter your LinkedIn email: ").strip()
    else:
        print(f"Using email from environment: {email}")
    
    if not password:
        password = input("Enter your LinkedIn password: ").strip()
    else:
        print("Using password from environment")
    
    if not email or not password:
        print("❌ Email and password are required")
        return
    
    # Test login
    print("\n🔐 Testing LinkedIn Login...")
    
    # Create a proper request object
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    login_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_login",
            "arguments": {
                "email": email,
                "password": password,
                "headless": False
            }
        }
    )
    
    try:
        result = await server.call_tool(login_request)
        print(f"Login result: {result.content[0].text}")
        
        if "Successfully logged in" in result.content[0].text:
            print("✅ Login successful!")
            
            # Show available actions
            while True:
                print("\n" + "=" * 50)
                print("🎯 Available Actions:")
                print("1. Search for people")
                print("2. Create a post")
                print("3. Get profile info")
                print("4. Send connection request")
                print("5. Send message")
                print("6. Logout and exit")
                print("=" * 50)
                
                choice = input("\nEnter your choice (1-6): ").strip()
                
                if choice == "1":
                    await test_search_people(server)
                elif choice == "2":
                    await test_create_post(server)
                elif choice == "3":
                    await test_get_profile_info(server)
                elif choice == "4":
                    await test_connect_person(server)
                elif choice == "5":
                    await test_send_message(server)
                elif choice == "6":
                    await test_logout(server)
                    break
                else:
                    print("❌ Invalid choice. Please enter 1-6.")
        else:
            print("❌ Login failed. Please check your credentials.")
            
    except Exception as e:
        print(f"❌ Error during login: {e}")

async def test_search_people(server):
    """Test search people functionality."""
    print("\n🔍 Testing Search People...")
    
    keywords = input("Enter search keywords (e.g., 'software engineer'): ").strip()
    if not keywords:
        keywords = "software engineer"
    
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    search_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_search_people",
            "arguments": {
                "keywords": keywords,
                "max_results": 10
            }
        }
    )
    
    try:
        result = await server.call_tool(search_request)
        print(f"Search result: {result.content[0].text}")
    except Exception as e:
        print(f"❌ Search error: {e}")

async def test_create_post(server):
    """Test create post functionality."""
    print("\n📝 Testing Create Post...")
    
    content = input("Enter post content: ").strip()
    if not content:
        content = "Testing LinkedIn automation with MCP server! #automation #linkedin"
    
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    post_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_post_content",
            "arguments": {
                "content": content,
                "hashtags": ["automation", "linkedin", "testing"]
            }
        }
    )
    
    try:
        result = await server.call_tool(post_request)
        print(f"Post result: {result.content[0].text}")
    except Exception as e:
        print(f"❌ Post error: {e}")

async def test_get_profile_info(server):
    """Test get profile info functionality."""
    print("\n👤 Testing Get Profile Info...")
    
    profile_url = input("Enter LinkedIn profile URL: ").strip()
    if not profile_url:
        profile_url = "https://www.linkedin.com/in/username/"
    
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    profile_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_get_profile_info",
            "arguments": {
                "profile_url": profile_url
            }
        }
    )
    
    try:
        result = await server.call_tool(profile_request)
        print(f"Profile result: {result.content[0].text}")
    except Exception as e:
        print(f"❌ Profile error: {e}")

async def test_connect_person(server):
    """Test connect with person functionality."""
    print("\n🤝 Testing Connect with Person...")
    
    profile_url = input("Enter LinkedIn profile URL: ").strip()
    if not profile_url:
        profile_url = "https://www.linkedin.com/in/username/"
    
    message = input("Enter connection message (optional): ").strip()
    if not message:
        message = "Hi! I'd like to connect and learn from your experience."
    
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    connect_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_connect_with_person",
            "arguments": {
                "profile_url": profile_url,
                "message": message
            }
        }
    )
    
    try:
        result = await server.call_tool(connect_request)
        print(f"Connect result: {result.content[0].text}")
    except Exception as e:
        print(f"❌ Connect error: {e}")

async def test_send_message(server):
    """Test send message functionality."""
    print("\n💬 Testing Send Message...")
    
    profile_url = input("Enter LinkedIn profile URL: ").strip()
    if not profile_url:
        profile_url = "https://www.linkedin.com/in/username/"
    
    message = input("Enter message content: ").strip()
    if not message:
        message = "Hello! How are you doing?"
    
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    message_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_send_message",
            "arguments": {
                "profile_url": profile_url,
                "message": message
            }
        }
    )
    
    try:
        result = await server.call_tool(message_request)
        print(f"Message result: {result.content[0].text}")
    except Exception as e:
        print(f"❌ Message error: {e}")

async def test_logout(server):
    """Test logout functionality."""
    print("\n🚪 Testing Logout...")
    
    class MockRequest:
        def __init__(self, method, params):
            self.method = method
            self.params = params
    
    logout_request = MockRequest(
        method="tools/call",
        params={
            "name": "linkedin_logout",
            "arguments": {}
        }
    )
    
    try:
        result = await server.call_tool(logout_request)
        print(f"Logout result: {result.content[0].text}")
        print("✅ Logout successful!")
    except Exception as e:
        print(f"❌ Logout error: {e}")

def main():
    """Main function to run the interactive demo."""
    try:
        asyncio.run(interactive_demo())
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")

if __name__ == "__main__":
    main() 