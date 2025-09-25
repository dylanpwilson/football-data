from configs import football_leagues_configs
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

    # Attempt to save html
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

        # Save webpage source code
        html = driver.page_source
        driver.quit()
        return True, html

    except WebDriverException as e:
        # Enure driver quits if an exception occurs
        try:
            driver.quit()
        except:
            pass
        return False, str(e)

# --------------------------------------------- Scrape, Process and Store Teams List Functions --------------------------------------------- #

def scrape_team_list(html):
    '''
    Extract team names and urls from a HTML page.
    
    Args:
        html (str): HTML content to parse.

    Returns:
        List of tuple: [(team_name (str), team_url (str)),]

    '''
    
    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')

    # CSS selector for rows in the team table
    sel_teams = 'div[class=data] table[class=standard_tabelle] tbody tr'
    rows = soup.select(sel_teams)

    teams = []

    for row in rows:
        # Find all <a> tags with href in this row
        row_data = row.select('td a[href]')

        # Extract team name and url from second cell in row
        team_name = row_data[1].get_text(strip=True)
        team_url = row_data[1].get('href').strip()

        # Store team name and url
        teams.append((team_name, team_url))


    return teams


