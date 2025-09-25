from configs import football_leagues_configs
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from bs4 import BeautifulSoup
import requests
import regex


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


def get_driver(headless=True):
    options = Options()

    # Run headless (no browser window)
    if headless:
        options.add_argument("--headless=new")

    # Suppress most warnings and extra logs
    options.add_argument("--log-level=3")  
    options.add_experimental_option("excludeSwitches", ["enable-logging"])

    # Disable things you don’t need for scraping
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-software-rasterizer")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")

    # make webpage thing window opening
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )

    # Faster page loads by not waiting for all resources (like ads/images)
    options.page_load_strategy = "eager"

    driver = webdriver.Chrome(options=options)
    return driver


def extract_html_selenium(url, timeout=10):
    
    '''
    Fetch HTML content from a URL

    Args:
        url (str): The URL to fetch
        timeout (int, optional): Request timeout in seconds. Defaults to 10.

    Returns:
        tuple: (success (bool), response or status code)
    '''

    # Create driver
    driver = get_driver(headless=True)

    # Attempt to save html
    try:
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
def join_team_url(team_url):
    return 'https://www.worldfootball.net' + team_url


def year_from_data(date_str):

    print(date_str)
    print(type(date_str))

    # Define all possible data patterns
    p1 = '^[0-9]{4}-[0-9]{2}-[0-9]{2}'
    p2 = '^[0-9]{4}\/[0-9]{2}\/[0-9]{2}'
    p3 = '^[0-9]{4}\\[0-9]{2}\\[0-9]{2}'

    p4 = '^[0-9]{2}-[0-9]{2}-[0-9]{4}'
    p5 = '^[0-9]{2}\/[0-9]{2}\/[0-9]{4}'
    p6 = '^[0-9]{2}\\[0-9]{2}\\[0-9]{4}'

    p7 = '^[0-9]{4}-[0-9]{2}'
    p8 = '^[0-9]{4}\/[0-9]{2}'
    p9 = '^[0-9]{4}\\[0-9]{2}'

    p10 = '^[0-9]{4}-[0-9]{2}'
    p11 = '^[0-9]{4}\/[0-9]{2}'
    p12 = '^[0-9]{4}\\[0-9]{2}'

    p13 = '^[0-9]{4}'

    
    if regex.search(pattern=p1, string=date_str) is not None:
        return int(date_str[:4]) 
    elif regex.search(pattern=p2, string=date_str) is not None:
        return int(date_str[:4]) 
    elif regex.search(pattern=p3, string=date_str) is not None:
        return int(date_str[:4]) 
    elif regex.search(pattern=p4, string=date_str) is not None:
        return int(date_str[:-4])
    elif regex.search(pattern=p5, string=date_str) is not None:
        return int(date_str[-4:])
    elif regex.search(pattern=p6, string=date_str) is not None:
        return int(date_str[-4:])
    elif regex.search(pattern=p7, string=date_str) is not None:
        return int(date_str[:4]) 
    elif regex.search(pattern=p8, string=date_str) is not None:
        return int(date_str[:4]) 
    elif regex.search(pattern=p9, string=date_str) is not None:
        return int(date_str[:4])
    elif regex.search(pattern=p10, string=date_str) is not None:
        return int(date_str[-4:])
    elif regex.search(pattern=p11, string=date_str) is not None:
        return int(date_str[-4:])
    elif regex.search(pattern=p12, string=date_str) is not None:
        return int(date_str[-4:])
    elif regex.search(pattern=p13, string=date_str) is not None:
        return int(date_str[:4])
    else:
        return None





def scrape_team_list(html):
    '''
    Extract team names and urls from a HTML page.
    
    Args:
        html (str): HTML content to parse.

    Returns:
        List of tuple: [(team_name (str), team_url (str)), ...]

    '''
    
    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')

    # CSS selector for rows in the team table
    sel = 'div[class=data] table[class=standard_tabelle] tbody tr'
    rows = soup.select(sel)

    teams = []

    for row in rows:
        # Find all <a> tags with href in this row
        row_data = row.select('td a[href]')

        # Extract team name and url from second cell in row
        team_name = row_data[1].get_text(strip=True)
        team_url = row_data[1].get('href').strip()
        full_team_url = join_team_url(team_url)

        # Store team name and url
        teams.append((team_name, full_team_url))


    return teams


def team_list_url(country, league, year1):
    '''
    Creates URL for a football league teams list for a specific season https://www.worldfootball.net/

    Args:
        country (str): country league is in
        league (str): league name
        year1 (int): first year of the seasons. 2023 in 2023-2024

    Return:
        url (str): url for the webpage with the team list for a league for a season
    '''
    return f'''{football_leagues_configs[country][league]['urls']['team']}{year1}-{year1+1}/'''


def scrape_team_details(html):

    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')

    # CSS selector for rows in the team table
    sel = 'div.box.emblemwrapper > div:nth-child(3) > table > tbody > tr'
    rows = soup.select(sel)

    data = {}

    for index, row in enumerate(rows):

        # Find all <td> in row
        row_data = row.select('td')
        print(row_data)

        # If first row then td contains full name
        if index == 1:
            team_name = row_data[0].get_text(strip=True)

        # If doesn't contain two cells then skip
        if len(row_data) < 2:
            continue
        else:
            # Text from first table cell tells what it is. Text from second cell is data
            td1 = row_data[0].get_text(strip=True).lower()
            td2 = row_data[1].get_text(strip=True).lower()

            if td1 == 'country:':
                data['country'] = td2
            elif td1 == 'founded:':
                # convert date string into year
                year_int = year_from_data(date_str=td2)
                data['founded'] = year_int
            elif td1 == 'stadium:':
                # test if missing data
                if td2 == '----------':
                    data['stadium'] = None
                else:
                    data['stadium'] = td2
            elif td1 == 'homepage:':
                # test if missing data
                if td2 == '----------':
                    data['homepage'] = None
                else:
                    data['homepage'] = td2
            else:
                continue
        
    print(data)
