# Program to send bulk customized message through WhatsApp web application
# Author @kesharwaniayush

from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException

try:
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError as e:
    raise ImportError(
        "Missing dependency: webdriver-manager. Install it with: pip install webdriver-manager"
    ) from e

import os
import pandas
import time

# Base folder of this script (so it works when executed from any current directory)
base_dir = Path(__file__).resolve().parent

# Excel file containing contacts/messages
excel_file = base_dir / "Customer bulk email data.xlsx"
if not excel_file.exists():
    raise FileNotFoundError(f"Could not find data file: {excel_file}")

# ChromeDriver (optional: if not on PATH, place it next to this script)
chromedriver_path = base_dir / "chromedriver.exe"

# Chrome binary (optional: if Chrome is not on PATH, try common install locations)
options = Options()
possible_chrome_paths = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
for p in possible_chrome_paths:
    if Path(p).exists():
        options.binary_location = p
        break

if not options.binary_location:
    raise RuntimeError(
        "Could not find a Chrome installation. Please install Chrome or set the PATH so Selenium can locate it."
    )

# Use local chromedriver if explicitly requested, otherwise auto-download a matching version.
# To force use of the local chromedriver.exe (if you know it is the correct version),
# set environment variable USE_LOCAL_CHROMEDRIVER=1.
use_local_driver = os.getenv("USE_LOCAL_CHROMEDRIVER", "").strip() == "1" and chromedriver_path.exists()

if use_local_driver:
    service = Service(str(chromedriver_path))
else:
    service = Service(ChromeDriverManager().install())

# Load the chrome driver
driver = webdriver.Chrome(service=service, options=options)
count = 0

# Open WhatsApp URL in chrome browser
driver.get("https://web.whatsapp.com/")

# Wait for user to scan the QR code and log in (takes longer than a typical page load)
print("Please scan the WhatsApp Web QR code in the browser. Press Enter once you are logged in and the chat list is visible.")
input()

wait = WebDriverWait(driver, 60)

# Read data from excel
excel_data = pandas.read_excel(excel_file, sheet_name='Customers')

# Iterate excel rows till to finish
for column in excel_data['Name'].tolist():
    # Assign customized message
    message = excel_data['Message'][0]

    # Locate the search box (WhatsApp Web UI may change; this is a common selector)
    search_box = "//div[@id='side']//div[@contenteditable='true' and @data-tab='3']"
    person_title = wait.until(lambda driver: driver.find_element(By.XPATH, search_box))

    # Clear search box if any contact number is written in it
    person_title.clear()

    # Send contact number in search box
    person_title.send_keys(str(excel_data['Contact'][count]))
    count = count + 1

    # Wait for 2 seconds to search contact number
    time.sleep(2)

    try:
        # Load error message in case unavailability of contact number
        element = driver.find_element(By.XPATH, '//*[@id="pane-side"]/div[1]/div/span')
    except NoSuchElementException:
        # Format the message from excel sheet
        message = message.replace('{customer_name}', column)
        person_title.send_keys(Keys.ENTER)
        actions = ActionChains(driver)
        actions.send_keys(message)
        actions.send_keys(Keys.ENTER)
        actions.perform()

# Close chrome browser
driver.quit()