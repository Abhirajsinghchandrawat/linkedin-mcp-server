#!/usr/bin/env python3
"""
Unit tests for LinkedIn MCP Server
"""

import unittest
import asyncio
import json
from unittest.mock import Mock, patch, MagicMock
from linkedin_mcp_server import LinkedInMCPServer
from mcp.types import CallToolRequest, CallToolResult

class TestLinkedInMCPServer(unittest.TestCase):
    """Test cases for LinkedIn MCP Server."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.server = LinkedInMCPServer()
    
    def test_server_initialization(self):
        """Test server initialization."""
        self.assertIsNotNone(self.server)
        self.assertFalse(self.server.is_logged_in)
        self.assertIsNone(self.server.driver)
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_setup_driver(self, mock_driver_manager, mock_chrome):
        """Test driver setup."""
        mock_driver_manager.return_value.install.return_value = "/path/to/chromedriver"
        mock_chrome.return_value = Mock()
        
        self.server._setup_driver(headless=True)
        
        self.assertIsNotNone(self.server.driver)
        mock_chrome.assert_called_once()
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_login_success(self, mock_driver_manager, mock_chrome):
        """Test successful login."""
        # Mock the driver and its methods
        mock_driver = Mock()
        mock_driver.current_url = "https://www.linkedin.com/feed/"
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.send_keys = Mock()
        mock_driver.find_element.return_value.click = Mock()
        
        mock_chrome.return_value = mock_driver
        
        # Create login request
        request = CallToolRequest(
            name="linkedin_login",
            arguments={
                "email": "test@example.com",
                "password": "password123",
                "headless": False
            }
        )
        
        # Test login
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Successfully logged in", result.content[0].text)
        self.assertTrue(self.server.is_logged_in)
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_login_failure(self, mock_driver_manager, mock_chrome):
        """Test login failure."""
        # Mock the driver with failed login
        mock_driver = Mock()
        mock_driver.current_url = "https://www.linkedin.com/login"
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.send_keys = Mock()
        mock_driver.find_element.return_value.click = Mock()
        
        mock_chrome.return_value = mock_driver
        
        # Create login request
        request = CallToolRequest(
            name="linkedin_login",
            arguments={
                "email": "test@example.com",
                "password": "wrongpassword",
                "headless": False
            }
        )
        
        # Test login
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Login failed", result.content[0].text)
        self.assertFalse(self.server.is_logged_in)
    
    def test_search_people_not_logged_in(self):
        """Test search people when not logged in."""
        request = CallToolRequest(
            name="linkedin_search_people",
            arguments={
                "keywords": "software engineer",
                "max_results": 10
            }
        )
        
        result = asyncio.run(self.server.call_tool(request))
        self.assertIn("Please login first", result.content[0].text)
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_search_people_success(self, mock_driver_manager, mock_chrome):
        """Test successful people search."""
        # Mock logged in state
        self.server.is_logged_in = True
        
        # Mock the driver
        mock_driver = Mock()
        mock_driver.get = Mock()
        mock_driver.find_elements.return_value = []
        
        mock_chrome.return_value = mock_driver
        self.server.driver = mock_driver
        
        # Create search request
        request = CallToolRequest(
            name="linkedin_search_people",
            arguments={
                "keywords": "software engineer",
                "max_results": 10
            }
        )
        
        # Test search
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Found 0 people", result.content[0].text)
    
    def test_connect_person_not_logged_in(self):
        """Test connect with person when not logged in."""
        request = CallToolRequest(
            name="linkedin_connect_with_person",
            arguments={
                "profile_url": "https://www.linkedin.com/in/test/"
            }
        )
        
        result = asyncio.run(self.server.call_tool(request))
        self.assertIn("Please login first", result.content[0].text)
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_connect_person_success(self, mock_driver_manager, mock_chrome):
        """Test successful connection request."""
        # Mock logged in state
        self.server.is_logged_in = True
        
        # Mock the driver
        mock_driver = Mock()
        mock_driver.get = Mock()
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.click = Mock()
        
        mock_chrome.return_value = mock_driver
        self.server.driver = mock_driver
        
        # Create connect request
        request = CallToolRequest(
            name="linkedin_connect_with_person",
            arguments={
                "profile_url": "https://www.linkedin.com/in/test/",
                "note": "Hi, let's connect!"
            }
        )
        
        # Test connect
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Connection request sent", result.content[0].text)
    
    def test_send_message_not_logged_in(self):
        """Test send message when not logged in."""
        request = CallToolRequest(
            name="linkedin_send_message",
            arguments={
                "profile_url": "https://www.linkedin.com/in/test/",
                "message": "Hello!"
            }
        )
        
        result = asyncio.run(self.server.call_tool(request))
        self.assertIn("Please login first", result.content[0].text)
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_send_message_success(self, mock_driver_manager, mock_chrome):
        """Test successful message sending."""
        # Mock logged in state
        self.server.is_logged_in = True
        
        # Mock the driver
        mock_driver = Mock()
        mock_driver.get = Mock()
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.click = Mock()
        mock_driver.find_element.return_value.send_keys = Mock()
        
        mock_chrome.return_value = mock_driver
        self.server.driver = mock_driver
        
        # Create message request
        request = CallToolRequest(
            name="linkedin_send_message",
            arguments={
                "profile_url": "https://www.linkedin.com/in/test/",
                "message": "Hello!",
                "subject": "Greeting"
            }
        )
        
        # Test send message
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Message sent", result.content[0].text)
    
    def test_post_content_not_logged_in(self):
        """Test post content when not logged in."""
        request = CallToolRequest(
            name="linkedin_post_content",
            arguments={
                "content": "Test post",
                "visibility": "public"
            }
        )
        
        result = asyncio.run(self.server.call_tool(request))
        self.assertIn("Please login first", result.content[0].text)
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_post_content_success(self, mock_driver_manager, mock_chrome):
        """Test successful post creation."""
        # Mock logged in state
        self.server.is_logged_in = True
        
        # Mock the driver
        mock_driver = Mock()
        mock_driver.get = Mock()
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.click = Mock()
        mock_driver.find_element.return_value.send_keys = Mock()
        
        mock_chrome.return_value = mock_driver
        self.server.driver = mock_driver
        
        # Create post request
        request = CallToolRequest(
            name="linkedin_post_content",
            arguments={
                "content": "Test post content",
                "visibility": "public",
                "hashtags": ["test", "automation"]
            }
        )
        
        # Test post creation
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Post created", result.content[0].text)
    
    def test_logout_success(self):
        """Test successful logout."""
        # Mock driver
        mock_driver = Mock()
        mock_driver.get = Mock()
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.click = Mock()
        mock_driver.quit = Mock()
        
        self.server.driver = mock_driver
        self.server.is_logged_in = True
        
        # Create logout request
        request = CallToolRequest(
            name="linkedin_logout",
            arguments={}
        )
        
        # Test logout
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(request))
        
        self.assertIn("Successfully logged out", result.content[0].text)
        self.assertFalse(self.server.is_logged_in)
        self.assertIsNone(self.server.driver)
    
    def test_logout_no_session(self):
        """Test logout when no active session."""
        request = CallToolRequest(
            name="linkedin_logout",
            arguments={}
        )
        
        result = asyncio.run(self.server.call_tool(request))
        self.assertIn("No active session", result.content[0].text)
    
    def test_unknown_tool(self):
        """Test calling unknown tool."""
        request = CallToolRequest(
            name="unknown_tool",
            arguments={}
        )
        
        with self.assertRaises(ValueError):
            asyncio.run(self.server.call_tool(request))
    
    def test_list_tools(self):
        """Test listing available tools."""
        request = Mock()
        result = asyncio.run(self.server.list_tools(request))
        
        self.assertIsNotNone(result)
        self.assertGreater(len(result.tools), 0)
        
        # Check for specific tools
        tool_names = [tool.name for tool in result.tools]
        expected_tools = [
            "linkedin_login",
            "linkedin_search_people", 
            "linkedin_connect_with_person",
            "linkedin_send_message",
            "linkedin_post_content",
            "linkedin_like_post",
            "linkedin_comment_on_post",
            "linkedin_get_profile_info",
            "linkedin_scrape_company_info",
            "linkedin_logout"
        ]
        
        for expected_tool in expected_tools:
            self.assertIn(expected_tool, tool_names)

class TestLinkedInMCPServerIntegration(unittest.TestCase):
    """Integration tests for LinkedIn MCP Server."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.server = LinkedInMCPServer()
    
    @patch('linkedin_mcp_server.webdriver.Chrome')
    @patch('linkedin_mcp_server.ChromeDriverManager')
    def test_full_workflow(self, mock_driver_manager, mock_chrome):
        """Test complete workflow from login to logout."""
        # Mock the driver
        mock_driver = Mock()
        mock_driver.current_url = "https://www.linkedin.com/feed/"
        mock_driver.get = Mock()
        mock_driver.find_element.return_value = Mock()
        mock_driver.find_element.return_value.send_keys = Mock()
        mock_driver.find_element.return_value.click = Mock()
        mock_driver.find_elements.return_value = []
        mock_driver.quit = Mock()
        
        mock_chrome.return_value = mock_driver
        
        # Test login
        login_request = CallToolRequest(
            name="linkedin_login",
            arguments={
                "email": "test@example.com",
                "password": "password123",
                "headless": True
            }
        )
        
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(login_request))
            self.assertIn("Successfully logged in", result.content[0].text)
        
        # Test search
        search_request = CallToolRequest(
            name="linkedin_search_people",
            arguments={
                "keywords": "software engineer",
                "max_results": 5
            }
        )
        
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(search_request))
            self.assertIn("Found 0 people", result.content[0].text)
        
        # Test logout
        logout_request = CallToolRequest(
            name="linkedin_logout",
            arguments={}
        )
        
        with patch('time.sleep'):
            result = asyncio.run(self.server.call_tool(logout_request))
            self.assertIn("Successfully logged out", result.content[0].text)

if __name__ == '__main__':
    unittest.main() 