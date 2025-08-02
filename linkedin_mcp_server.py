#!/usr/bin/env python3
"""
LinkedIn MCP Server for Automation
A complete end-to-end MCP server for LinkedIn automation tasks
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence
from urllib.parse import urlparse

import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LinkedInMCPServer:
    def __init__(self):
        self.server = Server("linkedin-automation")
        self.driver = None
        self.is_logged_in = False
        self.session_data = {}
        
        # Define tools
        self.tools = [
            Tool(
                name="linkedin_login",
                description="Login to LinkedIn with email and password",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "LinkedIn email"},
                        "password": {"type": "string", "description": "LinkedIn password"},
                        "headless": {"type": "boolean", "description": "Run browser in headless mode", "default": False}
                    },
                    "required": ["email", "password"]
                }
            ),
            Tool(
                name="linkedin_search_people",
                description="Search for people on LinkedIn with specific criteria",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "keywords": {"type": "string", "description": "Search keywords (e.g., 'software engineer')"},
                        "location": {"type": "string", "description": "Location filter"},
                        "company": {"type": "string", "description": "Company filter"},
                        "max_results": {"type": "integer", "description": "Maximum number of results", "default": 50}
                    },
                    "required": ["keywords"]
                }
            ),
            Tool(
                name="linkedin_connect_with_person",
                description="Send connection request to a specific person",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile_url": {"type": "string", "description": "LinkedIn profile URL"},
                        "message": {"type": "string", "description": "Custom connection message"},
                        "note": {"type": "string", "description": "Additional note for connection request"}
                    },
                    "required": ["profile_url"]
                }
            ),
            Tool(
                name="linkedin_send_message",
                description="Send a message to an existing connection",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile_url": {"type": "string", "description": "LinkedIn profile URL"},
                        "message": {"type": "string", "description": "Message content"},
                        "subject": {"type": "string", "description": "Message subject"}
                    },
                    "required": ["profile_url", "message"]
                }
            ),
            Tool(
                name="linkedin_post_content",
                description="Create a new post on LinkedIn",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "Post content"},
                        "visibility": {"type": "string", "description": "Post visibility (public, connections, etc.)", "default": "public"},
                        "hashtags": {"type": "array", "items": {"type": "string"}, "description": "List of hashtags"}
                    },
                    "required": ["content"]
                }
            ),
            Tool(
                name="linkedin_like_post",
                description="Like a specific LinkedIn post",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "post_url": {"type": "string", "description": "LinkedIn post URL"}
                    },
                    "required": ["post_url"]
                }
            ),
            Tool(
                name="linkedin_comment_on_post",
                description="Comment on a LinkedIn post",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "post_url": {"type": "string", "description": "LinkedIn post URL"},
                        "comment": {"type": "string", "description": "Comment content"}
                    },
                    "required": ["post_url", "comment"]
                }
            ),
            Tool(
                name="linkedin_get_profile_info",
                description="Extract information from a LinkedIn profile",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile_url": {"type": "string", "description": "LinkedIn profile URL"}
                    },
                    "required": ["profile_url"]
                }
            ),
            Tool(
                name="linkedin_scrape_company_info",
                description="Extract information from a LinkedIn company page",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "company_url": {"type": "string", "description": "LinkedIn company URL"}
                    },
                    "required": ["company_url"]
                }
            ),
            Tool(
                name="linkedin_logout",
                description="Logout from LinkedIn",
                inputSchema={
                    "type": "object",
                    "properties": {}
                }
            )
        ]
        
    async def list_tools(self, request: ListToolsRequest) -> ListToolsResult:
        """List all available LinkedIn automation tools."""
        tools = [
            Tool(
                name="linkedin_login",
                description="Login to LinkedIn with email and password",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "LinkedIn email"},
                        "password": {"type": "string", "description": "LinkedIn password"},
                        "headless": {"type": "boolean", "description": "Run browser in headless mode", "default": False}
                    },
                    "required": ["email", "password"]
                }
            ),
            Tool(
                name="linkedin_search_people",
                description="Search for people on LinkedIn with specific criteria",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "keywords": {"type": "string", "description": "Search keywords (e.g., 'software engineer')"},
                        "location": {"type": "string", "description": "Location filter"},
                        "company": {"type": "string", "description": "Company filter"},
                        "max_results": {"type": "integer", "description": "Maximum number of results", "default": 50}
                    },
                    "required": ["keywords"]
                }
            ),
            Tool(
                name="linkedin_connect_with_person",
                description="Send connection request to a specific person",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile_url": {"type": "string", "description": "LinkedIn profile URL"},
                        "message": {"type": "string", "description": "Custom connection message"},
                        "note": {"type": "string", "description": "Additional note for connection request"}
                    },
                    "required": ["profile_url"]
                }
            ),
            Tool(
                name="linkedin_send_message",
                description="Send a message to an existing connection",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile_url": {"type": "string", "description": "LinkedIn profile URL"},
                        "message": {"type": "string", "description": "Message content"},
                        "subject": {"type": "string", "description": "Message subject"}
                    },
                    "required": ["profile_url", "message"]
                }
            ),
            Tool(
                name="linkedin_post_content",
                description="Create a new post on LinkedIn",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "Post content"},
                        "visibility": {"type": "string", "description": "Post visibility (public, connections, etc.)", "default": "public"},
                        "hashtags": {"type": "array", "items": {"type": "string"}, "description": "List of hashtags"}
                    },
                    "required": ["content"]
                }
            ),
            Tool(
                name="linkedin_like_post",
                description="Like a specific LinkedIn post",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "post_url": {"type": "string", "description": "LinkedIn post URL"}
                    },
                    "required": ["post_url"]
                }
            ),
            Tool(
                name="linkedin_comment_on_post",
                description="Comment on a LinkedIn post",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "post_url": {"type": "string", "description": "LinkedIn post URL"},
                        "comment": {"type": "string", "description": "Comment content"}
                    },
                    "required": ["post_url", "comment"]
                }
            ),
            Tool(
                name="linkedin_get_profile_info",
                description="Extract information from a LinkedIn profile",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile_url": {"type": "string", "description": "LinkedIn profile URL"}
                    },
                    "required": ["profile_url"]
                }
            ),
            Tool(
                name="linkedin_scrape_company_info",
                description="Extract information from a LinkedIn company page",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "company_url": {"type": "string", "description": "LinkedIn company page URL"}
                    },
                    "required": ["company_url"]
                }
            ),
            Tool(
                name="linkedin_logout",
                description="Logout from LinkedIn and close browser",
                inputSchema={
                    "type": "object",
                    "properties": {}
                }
            )
        ]
        return ListToolsResult(tools=tools)

    async def call_tool(self, request: CallToolRequest) -> CallToolResult:
        """Handle tool calls for LinkedIn automation."""
        try:
            # Extract tool name and arguments from the new MCP format
            tool_name = request.params.name
            arguments = request.params.arguments
            
            if tool_name == "linkedin_login":
                return await self._handle_login(arguments)
            elif tool_name == "linkedin_search_people":
                return await self._handle_search_people(arguments)
            elif tool_name == "linkedin_connect_with_person":
                return await self._handle_connect_person(arguments)
            elif tool_name == "linkedin_send_message":
                return await self._handle_send_message(arguments)
            elif tool_name == "linkedin_post_content":
                return await self._handle_post_content(arguments)
            elif tool_name == "linkedin_like_post":
                return await self._handle_like_post(arguments)
            elif tool_name == "linkedin_comment_on_post":
                return await self._handle_comment_post(arguments)
            elif tool_name == "linkedin_get_profile_info":
                return await self._handle_get_profile_info(arguments)
            elif tool_name == "linkedin_scrape_company_info":
                return await self._handle_scrape_company_info(arguments)
            elif tool_name == "linkedin_logout":
                return await self._handle_logout(arguments)
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
        except Exception as e:
            logger.error(f"Error in tool call: {str(e)}")
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error: {str(e)}")]
            )

    def _setup_driver(self, headless: bool = False):
        """Setup Chrome WebDriver with appropriate options."""
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Add user agent to avoid detection
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    async def _handle_login(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle LinkedIn login."""
        try:
            email = args["email"]
            password = args["password"]
            headless = args.get("headless", False)
            
            self._setup_driver(headless)
            
            # Navigate to LinkedIn
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for page to load
            wait = WebDriverWait(self.driver, 10)
            
            # Enter email
            email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
            email_field.send_keys(email)
            
            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(password)
            
            # Click login button
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            # Wait for login to complete
            time.sleep(5)
            
            # Check if login was successful
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url:
                self.is_logged_in = True
                return CallToolResult(
                    content=[TextContent(type="text", text="Successfully logged in to LinkedIn")]
                )
            else:
                return CallToolResult(
                    content=[TextContent(type="text", text="Login failed. Please check credentials.")]
                )
                
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Login error: {str(e)}")]
            )

    async def _handle_search_people(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle LinkedIn people search."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            keywords = args["keywords"]
            location = args.get("location", "")
            company = args.get("company", "")
            max_results = args.get("max_results", 50)
            
            # Construct search URL
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={keywords}"
            if location:
                search_url += f"&location={location}"
            if company:
                search_url += f"&company={company}"
            
            self.driver.get(search_url)
            time.sleep(3)
            
            # Extract search results
            results = []
            people_elements = self.driver.find_elements(By.CSS_SELECTOR, ".entity-result__item")
            
            for i, element in enumerate(people_elements[:max_results]):
                try:
                    name_elem = element.find_element(By.CSS_SELECTOR, ".entity-result__title-text")
                    name = name_elem.text.strip()
                    
                    title_elem = element.find_element(By.CSS_SELECTOR, ".entity-result__primary-subtitle")
                    title = title_elem.text.strip()
                    
                    company_elem = element.find_element(By.CSS_SELECTOR, ".entity-result__secondary-subtitle")
                    company_name = company_elem.text.strip()
                    
                    profile_link = name_elem.find_element(By.TAG_NAME, "a").get_attribute("href")
                    
                    results.append({
                        "name": name,
                        "title": title,
                        "company": company_name,
                        "profile_url": profile_link
                    })
                except NoSuchElementException:
                    continue
            
            return CallToolResult(
                content=[TextContent(type="text", text=f"Found {len(results)} people:\n" + 
                        json.dumps(results, indent=2))]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Search error: {str(e)}")]
            )

    async def _handle_connect_person(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle sending connection request."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            profile_url = args["profile_url"]
            message = args.get("message", "")
            note = args.get("note", "")
            
            self.driver.get(profile_url)
            time.sleep(3)
            
            # Look for connect button
            connect_button = None
            try:
                connect_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Connect']")
            except NoSuchElementException:
                try:
                    connect_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Follow']")
                except NoSuchElementException:
                    return CallToolResult(
                        content=[TextContent(type="text", text="Connect button not found. User might already be connected.")]
                    )
            
            connect_button.click()
            time.sleep(2)
            
            # Add note if provided
            if note:
                try:
                    note_field = self.driver.find_element(By.CSS_SELECTOR, "textarea[name='message']")
                    note_field.send_keys(note)
                    time.sleep(1)
                except NoSuchElementException:
                    pass
            
            # Send request
            send_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Send now']")
            send_button.click()
            
            return CallToolResult(
                content=[TextContent(type="text", text="Connection request sent successfully")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Connection error: {str(e)}")]
            )

    async def _handle_send_message(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle sending message to connection."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            profile_url = args["profile_url"]
            message = args["message"]
            subject = args.get("subject", "")
            
            # Navigate to profile
            self.driver.get(profile_url)
            time.sleep(3)
            
            # Click message button
            message_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Message']")
            message_button.click()
            time.sleep(2)
            
            # Enter subject if provided
            if subject:
                subject_field = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder*='Subject']")
                subject_field.send_keys(subject)
            
            # Enter message
            message_field = self.driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
            message_field.send_keys(message)
            
            # Send message
            send_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Send message']")
            send_button.click()
            
            return CallToolResult(
                content=[TextContent(type="text", text="Message sent successfully")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Message error: {str(e)}")]
            )

    async def _handle_post_content(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle creating LinkedIn post."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            content = args["content"]
            visibility = args.get("visibility", "public")
            hashtags = args.get("hashtags", [])
            
            # Navigate to LinkedIn home
            self.driver.get("https://www.linkedin.com/feed/")
            time.sleep(3)
            
            # Click on post creation area
            post_area = self.driver.find_element(By.CSS_SELECTOR, "div[data-placeholder*='Start a post']")
            post_area.click()
            time.sleep(1)
            
            # Enter content
            post_field = self.driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
            post_text = content
            
            # Add hashtags
            if hashtags:
                post_text += "\n\n" + " ".join([f"#{tag}" for tag in hashtags])
            
            post_field.send_keys(post_text)
            time.sleep(2)
            
            # Set visibility
            if visibility != "public":
                visibility_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Anyone']")
                visibility_button.click()
                time.sleep(1)
                
                # Select appropriate visibility
                if visibility == "connections":
                    connections_option = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Connections']")
                    connections_option.click()
            
            # Post
            post_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Post']")
            post_button.click()
            
            return CallToolResult(
                content=[TextContent(type="text", text="Post created successfully")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Post error: {str(e)}")]
            )

    async def _handle_like_post(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle liking a LinkedIn post."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            post_url = args["post_url"]
            
            self.driver.get(post_url)
            time.sleep(3)
            
            # Find and click like button
            like_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Like']")
            like_button.click()
            
            return CallToolResult(
                content=[TextContent(type="text", text="Post liked successfully")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Like error: {str(e)}")]
            )

    async def _handle_comment_post(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle commenting on a LinkedIn post."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            post_url = args["post_url"]
            comment = args["comment"]
            
            self.driver.get(post_url)
            time.sleep(3)
            
            # Click comment button
            comment_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='Comment']")
            comment_button.click()
            time.sleep(1)
            
            # Enter comment
            comment_field = self.driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
            comment_field.send_keys(comment)
            time.sleep(1)
            
            # Post comment
            post_comment_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Post comment']")
            post_comment_button.click()
            
            return CallToolResult(
                content=[TextContent(type="text", text="Comment posted successfully")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Comment error: {str(e)}")]
            )

    async def _handle_get_profile_info(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle extracting profile information."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            profile_url = args["profile_url"]
            
            self.driver.get(profile_url)
            time.sleep(3)
            
            profile_info = {}
            
            # Extract name
            try:
                name_elem = self.driver.find_element(By.CSS_SELECTOR, "h1.text-heading-xlarge")
                profile_info["name"] = name_elem.text.strip()
            except NoSuchElementException:
                profile_info["name"] = "Not found"
            
            # Extract headline
            try:
                headline_elem = self.driver.find_element(By.CSS_SELECTOR, ".text-body-medium")
                profile_info["headline"] = headline_elem.text.strip()
            except NoSuchElementException:
                profile_info["headline"] = "Not found"
            
            # Extract location
            try:
                location_elem = self.driver.find_element(By.CSS_SELECTOR, ".text-body-small")
                profile_info["location"] = location_elem.text.strip()
            except NoSuchElementException:
                profile_info["location"] = "Not found"
            
            # Extract about section
            try:
                about_section = self.driver.find_element(By.CSS_SELECTOR, "section[aria-label='About']")
                about_text = about_section.find_element(By.CSS_SELECTOR, ".pv-shared-text-with-see-more").text.strip()
                profile_info["about"] = about_text
            except NoSuchElementException:
                profile_info["about"] = "Not found"
            
            return CallToolResult(
                content=[TextContent(type="text", text=f"Profile information:\n{json.dumps(profile_info, indent=2)}")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Profile extraction error: {str(e)}")]
            )

    async def _handle_scrape_company_info(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle scraping company information."""
        if not self.is_logged_in:
            return CallToolResult(
                content=[TextContent(type="text", text="Please login first using linkedin_login")]
            )
        
        try:
            company_url = args["company_url"]
            
            self.driver.get(company_url)
            time.sleep(3)
            
            company_info = {}
            
            # Extract company name
            try:
                name_elem = self.driver.find_element(By.CSS_SELECTOR, "h1.org-top-card-summary__title")
                company_info["name"] = name_elem.text.strip()
            except NoSuchElementException:
                company_info["name"] = "Not found"
            
            # Extract industry
            try:
                industry_elem = self.driver.find_element(By.CSS_SELECTOR, ".org-top-card-summary-info-list__info-item")
                company_info["industry"] = industry_elem.text.strip()
            except NoSuchElementException:
                company_info["industry"] = "Not found"
            
            # Extract company size
            try:
                size_elem = self.driver.find_element(By.CSS_SELECTOR, ".org-about-company-module__company-staff-count-range")
                company_info["size"] = size_elem.text.strip()
            except NoSuchElementException:
                company_info["size"] = "Not found"
            
            # Extract description
            try:
                desc_elem = self.driver.find_element(By.CSS_SELECTOR, ".org-about-us-organization-description__text")
                company_info["description"] = desc_elem.text.strip()
            except NoSuchElementException:
                company_info["description"] = "Not found"
            
            return CallToolResult(
                content=[TextContent(type="text", text=f"Company information:\n{json.dumps(company_info, indent=2)}")]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Company scraping error: {str(e)}")]
            )

    async def _handle_logout(self, args: Dict[str, Any]) -> CallToolResult:
        """Handle LinkedIn logout."""
        try:
            if self.driver:
                # Navigate to settings
                self.driver.get("https://www.linkedin.com/mypreferences/d/sign-out")
                time.sleep(2)
                
                # Click sign out
                sign_out_button = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Sign out']")
                sign_out_button.click()
                time.sleep(2)
                
                # Close browser
                self.driver.quit()
                self.driver = None
                self.is_logged_in = False
                
                return CallToolResult(
                    content=[TextContent(type="text", text="Successfully logged out and closed browser")]
                )
            else:
                return CallToolResult(
                    content=[TextContent(type="text", text="No active session to logout")]
                )
                
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Logout error: {str(e)}")]
            )

async def main():
    """Main function to run the LinkedIn MCP server."""
    server = LinkedInMCPServer()
    
    # Run the server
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

if __name__ == "__main__":
    asyncio.run(main()) 