from scraping_functions import extract_html, scrape_team_list, extract_html_selenium


url = 'https://www.nrl.com/stats/?competition=111&season=2025'
url = 'https://www.worldfootball.net/players/eng-premier-league-2025-2026/'
r = extract_html_selenium(url=url)

teams = scrape_team_list(html=r)



