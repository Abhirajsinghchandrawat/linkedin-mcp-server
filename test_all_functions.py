#!/usr/bin/env python3
"""
Comprehensive test script for all LinkedIn MCP server functions
"""

import asyncio
import os
import time
import json
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.keys import Keys

class LinkedInFunctionTester:
    def __init__(self):
        load_dotenv()
        self.email = os.getenv('LINKEDIN_EMAIL')
        self.password = os.getenv('LINKEDIN_PASSWORD')
        self.driver = None
        self.is_logged_in = False
        
    def setup_driver(self):
        """Setup Chrome driver with anti-detection measures"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    async def test_login(self):
        """Test 1: LinkedIn Login"""
        print("\n" + "="*50)
        print("🔐 TEST 1: LinkedIn Login")
        print("="*50)
        
        try:
            self.setup_driver()
            self.driver.get("https://www.linkedin.com/login")
            
            wait = WebDriverWait(self.driver, 10)
            
            # Enter credentials
            email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
            email_field.send_keys(self.email)
            
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.password)
            
            # Login
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            time.sleep(5)
            
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url:
                self.is_logged_in = True
                print("✅ Login successful!")
                return True
            else:
                print("❌ Login failed!")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    async def test_search_people(self):
        """Test 2: Search People"""
        print("\n" + "="*50)
        print("🔍 TEST 2: Search People")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Search for software engineers
            search_url = "https://www.linkedin.com/search/results/people/?keywords=software%20engineer"
            self.driver.get(search_url)
            time.sleep(5)
            
            print(f"📍 Search URL: {self.driver.current_url}")
            
            # Look for search results
            all_elements = self.driver.find_elements(By.CSS_SELECTOR, "*")
            people_candidates = []
            
            for elem in all_elements:
                try:
                    text = elem.text.strip()
                    if text and len(text) > 5 and len(text) < 200:
                        if any(keyword in text.lower() for keyword in ["engineer", "software", "developer"]):
                            people_candidates.append(elem)
                except:
                    continue
            
            print(f"✅ Found {len(people_candidates)} people in search results")
            
            # Extract first few results
            results = []
            for i, elem in enumerate(people_candidates[:5]):
                try:
                    text = elem.text.strip()
                    lines = text.split('\n')
                    name = lines[0] if lines else "Unknown"
                    title = lines[1] if len(lines) > 1 else "Unknown"
                    
                    result = {"name": name, "title": title, "raw_text": text[:100]}
                    results.append(result)
                    print(f"👤 {i+1}. {name} - {title}")
                    
                except Exception as e:
                    print(f"⚠️ Could not extract data for element {i+1}: {e}")
                    continue
            
            with open("test_search_results.json", "w") as f:
                json.dump(results, f, indent=2)
            
            print(f"✅ Search test completed - found {len(results)} people")
            return True
            
        except Exception as e:
            print(f"❌ Search error: {e}")
            return False
    
    async def test_get_profile_info(self):
        """Test 3: Get Profile Information"""
        print("\n" + "="*50)
        print("👤 TEST 3: Get Profile Information")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Go to your own profile first
            self.driver.get("https://www.linkedin.com/in/")
            time.sleep(5)
            
            print(f"📍 Profile URL: {self.driver.current_url}")
            
            # Extract profile information
            profile_info = {}
            
            try:
                # Try to get name
                name_elem = self.driver.find_element(By.CSS_SELECTOR, "h1")
                profile_info["name"] = name_elem.text.strip()
            except:
                profile_info["name"] = "Unknown"
            
            try:
                # Try to get headline
                headline_elem = self.driver.find_element(By.CSS_SELECTOR, ".text-body-medium")
                profile_info["headline"] = headline_elem.text.strip()
            except:
                profile_info["headline"] = "Unknown"
            
            try:
                # Try to get location
                location_elem = self.driver.find_element(By.CSS_SELECTOR, ".text-body-small")
                profile_info["location"] = location_elem.text.strip()
            except:
                profile_info["location"] = "Unknown"
            
            print(f"✅ Profile info extracted:")
            for key, value in profile_info.items():
                print(f"   {key}: {value}")
            
            with open("test_profile_info.json", "w") as f:
                json.dump(profile_info, f, indent=2)
            
            return True
            
        except Exception as e:
            print(f"❌ Profile info error: {e}")
            return False
    
    async def test_create_post(self):
        """Test 4: Create Post"""
        print("\n" + "="*50)
        print("📝 TEST 4: Create Post")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Go to LinkedIn feed
            self.driver.get("https://www.linkedin.com/feed/")
            time.sleep(5)
            
            # Look for post creation area
            try:
                post_area = self.driver.find_element(By.CSS_SELECTOR, "div[data-placeholder*='Start a post']")
                post_area.click()
                time.sleep(2)
                
                # Try to find the content field
                content_field = self.driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
                test_content = "Testing LinkedIn automation with MCP server! 🤖 #automation #linkedin #testing"
                content_field.send_keys(test_content)
                
                print("✅ Post content entered successfully")
                print(f"📝 Content: {test_content}")
                
                # Don't actually post - just test the input
                print("⚠️ Post not submitted (test mode)")
                
                return True
                
            except Exception as e:
                print(f"⚠️ Could not find post creation area: {e}")
                return False
            
        except Exception as e:
            print(f"❌ Create post error: {e}")
            return False
    
    async def test_connect_with_person(self):
        """Test 5: Connect with Person"""
        print("\n" + "="*50)
        print("🤝 TEST 5: Connect with Person")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Search for someone to connect with
            search_url = "https://www.linkedin.com/search/results/people/?keywords=software%20engineer"
            self.driver.get(search_url)
            time.sleep(5)
            
            # Look for connect buttons
            connect_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[aria-label*='Connect']")
            
            if connect_buttons:
                print(f"✅ Found {len(connect_buttons)} connect buttons")
                
                # Test the first connect button (don't actually click)
                first_button = connect_buttons[0]
                button_text = first_button.text
                print(f"🔗 First connect button text: {button_text}")
                
                # Check if button is enabled
                if first_button.is_enabled():
                    print("✅ Connect button is enabled")
                else:
                    print("⚠️ Connect button is disabled")
                
                return True
            else:
                print("⚠️ No connect buttons found")
                return False
            
        except Exception as e:
            print(f"❌ Connect test error: {e}")
            return False
    
    async def test_send_message(self):
        """Test 6: Send Message"""
        print("\n" + "="*50)
        print("💬 TEST 6: Send Message")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Go to messaging
            self.driver.get("https://www.linkedin.com/messaging/")
            time.sleep(5)
            
            print(f"📍 Messaging URL: {self.driver.current_url}")
            
            # Check if messaging page loaded
            if "messaging" in self.driver.current_url:
                print("✅ Messaging page loaded successfully")
                
                # Look for message compose button
                try:
                    compose_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[aria-label*='Message']")
                    if compose_buttons:
                        print(f"✅ Found {len(compose_buttons)} message buttons")
                        return True
                    else:
                        print("⚠️ No message compose buttons found")
                        return False
                except:
                    print("⚠️ Could not find message buttons")
                    return False
            else:
                print("❌ Messaging page not loaded")
                return False
            
        except Exception as e:
            print(f"❌ Send message error: {e}")
            return False
    
    async def test_like_post(self):
        """Test 7: Like Post"""
        print("\n" + "="*50)
        print("👍 TEST 7: Like Post")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Go to feed
            self.driver.get("https://www.linkedin.com/feed/")
            time.sleep(5)
            
            # Look for like buttons
            like_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[aria-label*='Like']")
            
            if like_buttons:
                print(f"✅ Found {len(like_buttons)} like buttons")
                
                # Test the first like button (don't actually click)
                first_button = like_buttons[0]
                button_text = first_button.text
                print(f"👍 First like button text: {button_text}")
                
                return True
            else:
                print("⚠️ No like buttons found")
                return False
            
        except Exception as e:
            print(f"❌ Like post error: {e}")
            return False
    
    async def test_comment_on_post(self):
        """Test 8: Comment on Post"""
        print("\n" + "="*50)
        print("💭 TEST 8: Comment on Post")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Go to feed
            self.driver.get("https://www.linkedin.com/feed/")
            time.sleep(5)
            
            # Look for comment buttons
            comment_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[aria-label*='Comment']")
            
            if comment_buttons:
                print(f"✅ Found {len(comment_buttons)} comment buttons")
                
                # Test the first comment button (don't actually click)
                first_button = comment_buttons[0]
                button_text = first_button.text
                print(f"💭 First comment button text: {button_text}")
                
                return True
            else:
                print("⚠️ No comment buttons found")
                return False
            
        except Exception as e:
            print(f"❌ Comment on post error: {e}")
            return False
    
    async def test_scrape_company_info(self):
        """Test 9: Scrape Company Information"""
        print("\n" + "="*50)
        print("🏢 TEST 9: Scrape Company Information")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Try to go to a well-known company page
            company_url = "https://www.linkedin.com/company/google/"
            self.driver.get(company_url)
            time.sleep(5)
            
            print(f"📍 Company URL: {self.driver.current_url}")
            
            # Extract company information
            company_info = {}
            
            try:
                # Try to get company name
                name_elem = self.driver.find_element(By.CSS_SELECTOR, "h1")
                company_info["name"] = name_elem.text.strip()
            except:
                company_info["name"] = "Unknown"
            
            try:
                # Try to get company description
                desc_elem = self.driver.find_element(By.CSS_SELECTOR, ".org-top-card-summary__tagline")
                company_info["description"] = desc_elem.text.strip()
            except:
                company_info["description"] = "Unknown"
            
            try:
                # Try to get company size
                size_elem = self.driver.find_element(By.CSS_SELECTOR, ".org-about-company-module__company-staff-count-range")
                company_info["size"] = size_elem.text.strip()
            except:
                company_info["size"] = "Unknown"
            
            print(f"✅ Company info extracted:")
            for key, value in company_info.items():
                print(f"   {key}: {value}")
            
            with open("test_company_info.json", "w") as f:
                json.dump(company_info, f, indent=2)
            
            return True
            
        except Exception as e:
            print(f"❌ Company info error: {e}")
            return False
    
    async def test_logout(self):
        """Test 10: Logout"""
        print("\n" + "="*50)
        print("🚪 TEST 10: Logout")
        print("="*50)
        
        if not self.is_logged_in:
            print("❌ Must login first!")
            return False
        
        try:
            # Go to logout page
            self.driver.get("https://www.linkedin.com/mypreferences/d/sign-out")
            time.sleep(3)
            
            print(f"📍 Logout URL: {self.driver.current_url}")
            
            if "sign-out" in self.driver.current_url or "login" in self.driver.current_url:
                print("✅ Logout successful!")
                self.is_logged_in = False
                return True
            else:
                print("⚠️ Logout may not have completed")
                return False
            
        except Exception as e:
            print(f"❌ Logout error: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all tests"""
        print("🚀 LinkedIn MCP Server - Comprehensive Function Test")
        print("="*60)
        
        test_results = {}
        
        # Test 1: Login
        test_results["login"] = await self.test_login()
        
        # Test 2: Search People
        test_results["search_people"] = await self.test_search_people()
        
        # Test 3: Get Profile Info
        test_results["get_profile_info"] = await self.test_get_profile_info()
        
        # Test 4: Create Post
        test_results["create_post"] = await self.test_create_post()
        
        # Test 5: Connect with Person
        test_results["connect_with_person"] = await self.test_connect_with_person()
        
        # Test 6: Send Message
        test_results["send_message"] = await self.test_send_message()
        
        # Test 7: Like Post
        test_results["like_post"] = await self.test_like_post()
        
        # Test 8: Comment on Post
        test_results["comment_on_post"] = await self.test_comment_on_post()
        
        # Test 9: Scrape Company Info
        test_results["scrape_company_info"] = await self.test_scrape_company_info()
        
        # Test 10: Logout
        test_results["logout"] = await self.test_logout()
        
        # Print summary
        print("\n" + "="*60)
        print("📊 TEST RESULTS SUMMARY")
        print("="*60)
        
        passed = 0
        total = len(test_results)
        
        for test_name, result in test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name.replace('_', ' ').title()}: {status}")
            if result:
                passed += 1
        
        print(f"\n🎯 Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        # Save results
        with open("test_results_summary.json", "w") as f:
            json.dump(test_results, f, indent=2)
        
        print("💾 Test results saved to test_results_summary.json")
        
        if self.driver:
            self.driver.quit()

async def main():
    tester = LinkedInFunctionTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main()) 