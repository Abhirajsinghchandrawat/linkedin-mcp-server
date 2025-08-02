#!/usr/bin/env python3
"""
Debug LinkedIn Login
Tests login functionality with detailed output
"""

import asyncio
import os
import time
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

async def debug_login():
    """Debug LinkedIn login with detailed output"""
    
    # Load environment variables
    load_dotenv()
    
    # Get credentials from environment
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')
    
    print(f"Email: {email}")
    print(f"Password length: {len(password) if password else 0}")
    
    if not email or not password:
        print("❌ Missing credentials in .env file")
        return
    
    try:
        # Setup Chrome driver
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("🔍 Navigating to LinkedIn login page...")
        driver.get("https://www.linkedin.com/login")
        
        wait = WebDriverWait(driver, 10)
        
        print("📝 Entering email...")
        email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
        email_field.send_keys(email)
        
        print("🔐 Entering password...")
        password_field = driver.find_element(By.ID, "password")
        password_field.send_keys(password)
        
        print("🔄 Clicking login button...")
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()
        
        print("⏳ Waiting for login to complete...")
        time.sleep(5)
        
        print(f"📍 Current URL: {driver.current_url}")
        
        # Check for different scenarios
        page_source = driver.page_source.lower()
        
        if "feed" in driver.current_url or "mynetwork" in driver.current_url:
            print("✅ Successfully logged in!")
        elif "checkpoint" in driver.current_url:
            print("⚠️ LinkedIn is asking for additional verification (checkpoint)")
        elif "security" in driver.current_url:
            print("⚠️ LinkedIn is asking for security verification")
        elif "captcha" in page_source:
            print("⚠️ LinkedIn is asking for CAPTCHA verification")
        elif "password" in driver.current_url:
            print("❌ Login failed - still on password page")
        else:
            print("❓ Unknown login state")
        
        # Take screenshot for debugging
        driver.save_screenshot("login_debug.png")
        print("📸 Screenshot saved as login_debug.png")
        
    except Exception as e:
        print(f"❌ Login error: {e}")
    finally:
        print("🔒 Closing browser...")
        driver.quit()

if __name__ == "__main__":
    asyncio.run(debug_login()) 