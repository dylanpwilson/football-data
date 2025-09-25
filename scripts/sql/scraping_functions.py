import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from bs4 import BeautifulSoup
import requests


# --------------------------------------------- Request Functions --------------------------------------------- #
def extract_html(url, timeout=10):

    '''
    Fetch HTML content from a URL

    Args:
        url (str): The URL to fetch
        timeout (int, optional): Request timeout in seconds. Defaults to 10.

    Returns:
        tuple: (success (bool), response or status code)
    '''

    # Fetch the page politely
    # Polite delay 
    time.sleep(1)
    try:
        response = requests.get(url=url, allow_redirects=False, timeout=timeout, headers=headers)
        # Raise error for 4XX/5XX status codes. E.g. if requested page doesn't exist.
        response.raise_for_status()
        return True, response.text
    except requests.exceptions.RequestException as e:
        # Return False and status code or exception
        status = getattr(e.response, 'status_code', None)
        return False, status or str(e)


def extract_html_selenium(url, timeout=10):
    
    '''
    Fetch HTML content from a URL

    Args:
        url (str): The URL to fetch
        timeout (int, optional): Request timeout in seconds. Defaults to 10.

    Returns:
        tuple: (success (bool), response or status code)
    '''

    # Set up Selenium (headless Chrome)
    options = Options()
    # run without opening a window
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )

    try:
        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(timeout)
        driver.get(url)

        # Try to accept cookies if present
        try:
            accept_btn = driver.find_element(By.XPATH, '//*[@id="cmpwelcomebtnyes"]/a')
            accept_btn.click()
            time.sleep(1) # allow DOM to update
        except NoSuchElementException:
            pass # No cookies button found, continue silently

        # Wait a bit for any dynamic content / JS to render
        time.sleep(1)

    except WebDriverException as e:
        pass



    # Try to find and click the accept cookies button
    try:
        accept_btn = driver.find_element(By.XPATH, '//*[@id="cmpwelcomebtnyes"]/a')
        accept_btn.click()
        print("Cookies accepted")
    except:
        print("No cookies button found")

    # Wait a bit in case Cloudflare inserts a challenge
    time.sleep(3)

    # Get rendered HTML
    html = driver.page_source
    driver.quit()

    return html


# --------------------------------------------- Scrape Teams List Functions --------------------------------------------- #
def scrape_team_list(html):
    '''
    Fetch team name, team URL from html file
    
    Args:
        html (str): html file data is extracted from

    Returns:
        tuple: (success (bool), team name, team URL)

    '''
    
    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    # Define CSS selector
    sel_teams = 'div[class=data] table[class=standard_tabelle] tbody tr'
    rows = soup.select(sel_teams)

    # Fetch team name and team url for each row in table
    teams = []
    for row in rows:
        team = row.select('td a[href]')[1].get_text()
        team_url = row.select('td a[href]')[1].get('href')
        teams.append((team, team_url))

    return teams

