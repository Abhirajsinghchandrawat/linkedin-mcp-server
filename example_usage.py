#!/usr/bin/env python3
"""
Example usage of LinkedIn MCP Server
Demonstrates various automation tasks
"""

import asyncio
import json
import logging
import os
from linkedin_mcp_server import LinkedInMCPServer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def example_linkedin_automation():
    """Example of LinkedIn automation workflow."""
    
    # Initialize the server
    server = LinkedInMCPServer()
    
    # Example 1: Login to LinkedIn
    print("=== Example 1: LinkedIn Login ===")
    
    # Get credentials from environment variables (more secure)
    email = os.getenv('LINKEDIN_EMAIL', 'your-email@example.com')
    password = os.getenv('LINKEDIN_PASSWORD', 'your-password')
    
    login_request = CallToolRequest(
        name="linkedin_login",
        arguments={
            "email": email,
            "password": password,
            "headless": False
        }
    )
    
    try:
        result = await server.call_tool(login_request)
        print(f"Login result: {result.content[0].text}")
    except Exception as e:
        print(f"Login error: {e}")
        return
    
    # Example 2: Search for people
    print("\n=== Example 2: Search People ===")
    search_request = CallToolRequest(
        name="linkedin_search_people",
        arguments={
            "keywords": "software engineer",
            "location": "San Francisco",
            "max_results": 10
        }
    )
    
    try:
        result = await server.call_tool(search_request)
        print(f"Search result: {result.content[0].text}")
    except Exception as e:
        print(f"Search error: {e}")
    
    # Example 3: Extract profile information
    print("\n=== Example 3: Extract Profile Info ===")
    profile_request = CallToolRequest(
        name="linkedin_get_profile_info",
        arguments={
            "profile_url": "https://www.linkedin.com/in/example-profile/"
        }
    )
    
    try:
        result = await server.call_tool(profile_request)
        print(f"Profile info: {result.content[0].text}")
    except Exception as e:
        print(f"Profile extraction error: {e}")
    
    # Example 4: Create a post
    print("\n=== Example 4: Create Post ===")
    post_request = CallToolRequest(
        name="linkedin_post_content",
        arguments={
            "content": "Excited to share my latest automation project! #LinkedInAutomation #Python",
            "visibility": "public",
            "hashtags": ["automation", "linkedin", "python"]
        }
    )
    
    try:
        result = await server.call_tool(post_request)
        print(f"Post result: {result.content[0].text}")
    except Exception as e:
        print(f"Post error: {e}")
    
    # Example 5: Logout
    print("\n=== Example 5: Logout ===")
    logout_request = CallToolRequest(
        name="linkedin_logout",
        arguments={}
    )
    
    try:
        result = await server.call_tool(logout_request)
        print(f"Logout result: {result.content[0].text}")
    except Exception as e:
        print(f"Logout error: {e}")

async def example_bulk_operations():
    """Example of bulk operations for LinkedIn automation."""
    
    server = LinkedInMCPServer()
    
    # Login first
    login_request = CallToolRequest(
        name="linkedin_login",
        arguments={
            "email": "your-email@example.com",
            "password": "your-password",
            "headless": True  # Use headless for bulk operations
        }
    )
    
    try:
        result = await server.call_tool(login_request)
        print("Logged in successfully")
    except Exception as e:
        print(f"Login failed: {e}")
        return
    
    # Bulk search and connect workflow
    search_keywords = [
        "software engineer",
        "data scientist", 
        "product manager",
        "UX designer"
    ]
    
    for keyword in search_keywords:
        print(f"\nSearching for: {keyword}")
        
        # Search for people
        search_request = CallToolRequest(
            name="linkedin_search_people",
            arguments={
                "keywords": keyword,
                "max_results": 5
            }
        )
        
        try:
            result = await server.call_tool(search_request)
            print(f"Found results for {keyword}")
            
            # Parse results and potentially connect
            # (This would require parsing the JSON response)
            
        except Exception as e:
            print(f"Search error for {keyword}: {e}")
        
        # Add delay between searches
        await asyncio.sleep(5)
    
    # Logout
    logout_request = CallToolRequest(
        name="linkedin_logout",
        arguments={}
    )
    
    try:
        result = await server.call_tool(logout_request)
        print("Logged out successfully")
    except Exception as e:
        print(f"Logout error: {e}")

async def example_data_extraction():
    """Example of data extraction from LinkedIn."""
    
    server = LinkedInMCPServer()
    
    # Login
    login_request = CallToolRequest(
        name="linkedin_login",
        arguments={
            "email": "your-email@example.com",
            "password": "your-password",
            "headless": True
        }
    )
    
    try:
        result = await server.call_tool(login_request)
        print("Logged in successfully")
    except Exception as e:
        print(f"Login failed: {e}")
        return
    
    # Extract company information
    companies = [
        "https://www.linkedin.com/company/google/",
        "https://www.linkedin.com/company/microsoft/",
        "https://www.linkedin.com/company/apple/"
    ]
    
    for company_url in companies:
        print(f"\nExtracting info for: {company_url}")
        
        company_request = CallToolRequest(
            name="linkedin_scrape_company_info",
            arguments={
                "company_url": company_url
            }
        )
        
        try:
            result = await server.call_tool(company_request)
            print(f"Company info: {result.content[0].text}")
        except Exception as e:
            print(f"Company extraction error: {e}")
        
        await asyncio.sleep(3)
    
    # Logout
    logout_request = CallToolRequest(
        name="linkedin_logout",
        arguments={}
    )
    
    try:
        result = await server.call_tool(logout_request)
        print("Logged out successfully")
    except Exception as e:
        print(f"Logout error: {e}")

def main():
    """Main function to run examples."""
    print("LinkedIn MCP Server Examples")
    print("=" * 40)
    
    # Run basic examples
    asyncio.run(example_linkedin_automation())
    
    print("\n" + "=" * 40)
    print("Bulk Operations Example")
    print("=" * 40)
    
    # Run bulk operations example
    # asyncio.run(example_bulk_operations())
    
    print("\n" + "=" * 40)
    print("Data Extraction Example")
    print("=" * 40)
    
    # Run data extraction example
    # asyncio.run(example_data_extraction())

if __name__ == "__main__":
    main() 