from turtle import ht
from scraping_functions import extract_html_selenium, scrape_team_list, team_list_url, scrape_team_details
import json

# Control variables. Scrape and process when True
TEAMS_BY_SEASON_LEAGUE = True

if TEAMS_BY_SEASON_LEAGUE:

    country = 'england'
    league = 'premier league'
    first_year = 1888

    # Create list of urls for each since league began
    urls = [(f'{year}-{year+1}', team_list_url(country=country, league=league, year1=year)) for year in range(first_year, 2027)]

    # Scrape team list for each season since league began
    team_list_outcome = []
    i = 1
    for season, url in urls:
        outcome, response = extract_html_selenium(url=url)

        # If saved html then scrape team name and url and record success
        if outcome:
            
            # Try extract team name and url. If fail save error
            try:
                teams_list = scrape_team_list(html=response)
                team_list_outcome.append({'season': season,
                                          'url': url,
                                          'saved html': 1,
                                          'saved html error': None,
                                          'extracted data': 1,
                                          'team list': teams_list})
            except Exception as e:
                team_list_outcome.append({'season': season,
                                          'url': url,
                                          'saved html': 1,
                                          'saved html error': None,
                                          'extracted data': 0,
                                          'extracted data error': str(e)})

        # If didn't save html then record fail
        else:
            team_list_outcome.append({'season': season,
                                      'url': url,
                                      'saved html': 0,
                                      'saved html error': response,
                                      'extracted data': None,
                                      'extracted data error': None})

        print(i)
        i = i + 1

    with open('output/team_list.json', 'w') as f:
        json.dump(team_list_outcome, f)




