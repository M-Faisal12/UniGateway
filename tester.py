from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

# 1. SETUP
url = "https://szabist-isb.edu.pk/admissions"
selector = "#gdlr-core-column-30160 > div > div.gdlr-core-pbf-column-content.clearfix.gdlr-core-js > div:nth-child(3) > div > div > table > tbody > tr:nth-child(2) > td:nth-child(3) > b"

# 2. LAUNCH
options = Options()
options.add_argument("--headless") # Invisible mode
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

print(f"Visiting {url}...")
driver.get(url)
time.sleep(5) # Wait for load

# 3. FIND
try:
    element = driver.find_element(By.CSS_SELECTOR, selector)
    print("\n------------------------------------------------")
    print(f"🎉 SUCCESS! The bot sees this text:\n'{element.text}'")
    print("------------------------------------------------\n")
except Exception as e:
    print(f"\n❌ ERROR: Selector found nothing. {e}")

driver.quit()