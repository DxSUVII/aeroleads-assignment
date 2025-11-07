"""
LinkedIn Scraper with GitHub Fallback
-------------------------------------
Author: Subham Mohapatra
Description:
1. Attempts to scrape LinkedIn public profiles using Selenium
2. If LinkedIn blocks access, automatically switches to GitHub API
3. Saves all data to profiles.csv in structured format
"""

import time
import requests
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


# ---------- CONFIG ----------
LINKEDIN_URLS = [
    "https://www.linkedin.com/in/satya-nadella/",
    "https://www.linkedin.com/in/sheryl-sandberg/"
]
GITHUB_USERS = ["torvalds", "gvanrossum", "guido"]   # fallback usernames
OUTPUT_FILE = "profiles.csv"


# ---------- SELENIUM SETUP ----------
def init_driver():
    """Initialize Chrome browser in headless (invisible) mode."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")  # new engine for Chrome 109+
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


# ---------- LINKEDIN SCRAPER ----------
def scrape_linkedin(url):
    """Scrape public LinkedIn profile data if accessible."""
    driver = init_driver()
    data = {
        "url": url,
        "name": None,
        "headline": None,
        "company": None,
        "location": None,
        "source": "LinkedIn"
    }

    try:
        driver.get(url)
        time.sleep(6)  # allow full page to load

        # try to locate basic elements
        data["name"] = driver.find_element(By.TAG_NAME, "h1").text.strip()
        data["headline"] = driver.find_element(
            By.CSS_SELECTOR, "div.text-body-medium.break-words"
        ).text.strip()
        # optional fields
        try:
            data["location"] = driver.find_element(
                By.CSS_SELECTOR, "span.text-body-small.inline.t-black--light.break-words"
            ).text.strip()
        except:
            pass
    except Exception as e:
        print(f"⚠️  LinkedIn blocked or structure changed for {url}: {e}")
        data = None
    finally:
        driver.quit()

    return data


# ---------- GITHUB FALLBACK ----------
def scrape_github(username):
    """Fetch public user data from GitHub API."""
    api_url = f"https://api.github.com/users/{username}"
    r = requests.get(api_url)
    if r.status_code != 200:
        print(f"❌ GitHub API failed for {username}")
        return None
    j = r.json()
    return {
        "url": f"https://github.com/{username}",
        "name": j.get("name"),
        "headline": j.get("bio"),
        "company": j.get("company"),
        "location": j.get("location"),
        "source": "GitHub"
    }


# ---------- MAIN LOGIC ----------
def main():
    results = []

    print("🚀 Starting LinkedIn scraping...\n")
    for url in LINKEDIN_URLS:
        print(f"🔍 Trying {url}")
        profile = scrape_linkedin(url)
        if profile:
            results.append(profile)
        else:
            print("⚠️ Switching to GitHub fallback...\n")
            for user in GITHUB_USERS:
                gh_data = scrape_github(user)
                if gh_data:
                    results.append(gh_data)
            break

    # Save data
    df = pd.DataFrame(results)
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print(f"\n✅ Scraping completed. Saved {len(results)} profiles to {OUTPUT_FILE}.")


if __name__ == "__main__":
    main()
