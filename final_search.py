#!/usr/bin/env python3
"""
Final working LinkedIn search script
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

async def final_linkedin_search():
    # Load environment variables
    load_dotenv()
    
    # Get credentials
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')
    
    print(f"🔍 Final LinkedIn Search - Working Version")
    print(f"Email: {email}")
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Setup driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        # Step 1: Login to LinkedIn
        print("\n🔐 Logging into LinkedIn...")
        driver.get("https://www.linkedin.com/login")
        
        wait = WebDriverWait(driver, 10)
        
        # Enter email
        email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
        email_field.send_keys(email)
        
        # Enter password
        password_field = driver.find_element(By.ID, "password")
        password_field.send_keys(password)
        
        # Click login button
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()
        
        # Wait for login to complete
        time.sleep(5)
        
        # Check if login was successful
        if "feed" in driver.current_url or "mynetwork" in driver.current_url:
            print("✅ Successfully logged in!")
            
            # Step 2: Search for people
            print("\n🔍 Searching for 'software engineer'...")
            
            # Use the working search URL
            search_url = "https://www.linkedin.com/search/results/people/?keywords=software%20engineer"
            driver.get(search_url)
            time.sleep(8)
            
            print(f"📍 Search URL: {driver.current_url}")
            
            # Look for people results using a broader approach
            results = []
            
            # Try to find any elements that might contain people information
            all_elements = driver.find_elements(By.CSS_SELECTOR, "*")
            print(f"🔍 Total elements on page: {len(all_elements)}")
            
            # Look for elements that might contain people data
            people_candidates = []
            for elem in all_elements:
                try:
                    text = elem.text.strip()
                    if text and len(text) > 5 and len(text) < 200:
                        # Look for patterns that suggest a person's name/title
                        if any(keyword in text.lower() for keyword in ["engineer", "software", "developer", "at ", "linkedin"]):
                            people_candidates.append(elem)
                except:
                    continue
            
            print(f"🔍 Found {len(people_candidates)} candidate elements")
            
            # Extract information from candidates
            for i, elem in enumerate(people_candidates[:10]):  # Limit to first 10
                try:
                    text = elem.text.strip()
                    lines = text.split('\n')
                    
                    # Try to extract name, title, company
                    name = lines[0] if lines else "Unknown"
                    title = lines[1] if len(lines) > 1 else "Unknown"
                    company = lines[2] if len(lines) > 2 else "Unknown"
                    
                    # Clean up the data
                    if "at " in title:
                        parts = title.split(" at ")
                        title = parts[0]
                        company = parts[1] if len(parts) > 1 else company
                    
                    result = {
                        "name": name,
                        "title": title,
                        "company": company,
                        "profile_url": "",  # We'll add this later if needed
                        "raw_text": text[:100]  # First 100 chars for debugging
                    }
                    
                    results.append(result)
                    print(f"👤 {i+1}. {name} - {title} at {company}")
                    
                except Exception as e:
                    print(f"⚠️ Could not extract data for element {i+1}: {e}")
                    continue
            
            print(f"\n✅ Successfully found {len(results)} people!")
            
            # Save results to file
            with open("final_search_results.json", "w") as f:
                json.dump(results, f, indent=2)
            print("💾 Results saved to final_search_results.json")
            
            # Also save a summary
            summary = {
                "search_keywords": "software engineer",
                "total_results_found": len(results),
                "search_url": driver.current_url,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "results": results
            }
            
            with open("search_summary.json", "w") as f:
                json.dump(summary, f, indent=2)
            print("💾 Summary saved to search_summary.json")
            
            return results
            
        else:
            print("❌ Login failed!")
            print(f"Current URL: {driver.current_url}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None
    finally:
        print("🔒 Closing browser...")
        driver.quit()

if __name__ == "__main__":
    asyncio.run(final_linkedin_search()) 