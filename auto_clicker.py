from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

# 1. Set up Selenium (using Chrome here)
driver = webdriver.Chrome()  # Make sure chromedriver is installed and in PATH
driver.get("file:///C:/Users/Teoh Wei Hong/Documents/Degree/y3s1/adb/Game-Leaderboard/index.html")  # your local HTML path

# 2. Fill in player name
player_input = driver.find_element(By.ID, "playerName")
player_input.clear()
player_input.send_keys("GundamPilot")

# 3. Press the click button multiple times
click_button = driver.find_element(By.ID, "clickButton")
for _ in range(1000):  # number of fake clicks
    click_button.click()
    time.sleep(0.1)  # small delay to avoid overloading the server

# 4. Optional: refresh leaderboard
refresh_button = driver.find_element(By.ID, "refreshLeaderboard")
refresh_button.click()

# 5. Close browser
time.sleep(2)
driver.quit()
