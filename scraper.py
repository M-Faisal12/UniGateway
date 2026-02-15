import gspread
import time
from datetime import datetime, timedelta
from dateutil import parser  # 🌟 The "Best Solution" for date extraction

# Selenium Imports
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
SHEET_NAME = "UniGateway_Database" # ⚠️ Make sure this matches your Sheet Name exactly
CREDENTIALS_FILE = "service_account.json"

# 💡 TIP: For XPaths, Chrome DevTools -> Right Click Element -> Copy -> Copy XPath
targets = [
    # 🟢 WORKING UNIS
    { "name": "NUST", "url": "https://ugadmissions.nust.edu.pk/", "selector": "//span[contains(text(), 'Last Date') or contains(text(), 'Closing')]/following-sibling::span | //*[@id='body']/div[1]/table/tbody/tr/td[2]/div[1]/div/span" },
    { "name": "BAHRIA", "url": "https://www.bahria.edu.pk/page/PageTemplate4?pageContentId=5546&WebsiteID=1", "selector": "body > div.container-fluid > div.container > div > div:nth-child(1) > div:nth-child(4) > table > tbody > tr:nth-child(4) > td:nth-child(2)" },
    { "name": "NUML", "url": "https://numl.edu.pk/admission", "selector": "//*[@id='PageContentDiv']/div/div/div[1]/table/tbody/tr[3]/td[2]/span" },
    { "name": "COMSATS", "url": "https://admissions.comsats.edu.pk/Home/Keydates", "selector": '//*[@id="main"]/section[8]/div/div/div[1]/div/div/div/div[2]/ul/li[1]/div[1]/p'}
    
    # 🔴 ADD NEW ONES BELOW
    # { "name": "FAST", "url": "...", "selector": "..." },
]

# ==========================================
# 1. CONNECT TO GOOGLE SHEETS
# ==========================================
print("🔌 Connecting to Google Sheet...")
try:
    client = gspread.service_account(filename=CREDENTIALS_FILE)
    sheet = client.open(SHEET_NAME).sheet1
    print("   ✅ Connected Successfully!")
except Exception as e:
    print(f"   ❌ Connection Error: {e}")
    print("   💡 Hint: Check your filename 'service_account.json' and Sheet Name.")
    exit()

# ==========================================
# 2. LAUNCH BROWSER (Headless Mode)
# ==========================================
print("🚀 Launching Browser...")
options = Options()
options.add_argument("--headless=new") # 🏃 Runs in background (faster)
options.add_argument("--disable-blink-features=AutomationControlled") 
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ==========================================
# 3. INTELLIGENT DATE PARSER
# ==========================================
def smart_extract_date(text):
    """
    Uses 'fuzzy' parsing to find a date inside any text string.
    Example: "The deadline is 15th Jan 2026." -> Returns "2026-01-15"
    """
    if not text: return "Check Site"
    
    clean_text = text.strip()
    
    # 1. Check for "Closed" keywords
    if any(x in clean_text.lower() for x in ["closed", "ended", "expired"]):
        return "Closed"

    try:
        # 🌟 MAGIC: fuzzy=True finds the date even if surrounded by other text
        dt = parser.parse(clean_text, fuzzy=True, dayfirst=True)
        
        # Logic: If parsed date is seemingly valid
        # Note: parser.parse can sometimes misinterpret numbers as dates (e.g. "Step 1"), 
        # so we ensure year is reasonable (current year or +1)
        current_year = datetime.now().year
        if current_year <= dt.year <= current_year + 1:
            return dt.strftime("%Y-%m-%d") # The format your App loves
            
    except:
        pass # Parsing failed

    return "Check Site" # Fallback if no date found

# ==========================================
# 4. MAIN SCRAPING LOOP
# ==========================================
updates_count = 0

for uni in targets:
    if "PASTE_XPATH" in uni['selector']:
        print(f"⚠️ Skipping {uni['name']} - Selector missing.")
        continue

    print(f"🌐 Visiting {uni['name']}...")
    try:
        driver.get(uni['url'])
        
        # Auto-detect Selector Type (XPath vs CSS)
        selector = uni['selector'].strip()
        by_method = By.XPATH if (selector.startswith("/") or selector.startswith("(")) else By.CSS_SELECTOR
        
        # Wait up to 10 seconds for element
        wait = WebDriverWait(driver, 10)
        element = wait.until(EC.presence_of_element_located((by_method, selector)))
        
        raw_text = element.text.strip()
        print(f"   📄 Raw Text: '{raw_text[:50]}...'") # Show first 50 chars
        
        # Process Date
        final_deadline = smart_extract_date(raw_text)
        print(f"   ✅ Parsed Date: {final_deadline}")

        # Update Sheet
        try:
            cell = sheet.find(uni['name'])
            # Update columns based on your sheet structure
            sheet.update_cell(cell.row, 5, final_deadline) # Col 5 = Deadline
            sheet.update_cell(cell.row, 9, datetime.now().strftime("%Y-%m-%d")) # Col 9 = Last Checked
            updates_count += 1
            print(f"   📝 Sheet Updated!")
        except gspread.exceptions.CellNotFound:
            print(f"   ⚠️ Could not find '{uni['name']}' in the Google Sheet. Check spelling.")

    except Exception as e:
        print(f"   ❌ Error scanning {uni['name']}: {e}")

# ==========================================
# 5. CLEANUP & SORT
# ==========================================
driver.quit()

if updates_count > 0:
    print("\n📊 Sorting sheet by Deadline...")
    try:
        # Sort by Column 5 (Deadline) Ascending
        sheet.sort((5, 'asc'), range='A2:I100')
    except:
        print("   (Sorting skipped - check permissions)")

print("\n🎉 Sync Complete.")