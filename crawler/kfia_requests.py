import json
import time
from collections import defaultdict

import requests
from datetime import datetime, timezone, timedelta

PROXY_PASSWORD="Almosafer_123"
PROXY_USERNAME="developer_z0AWY"

def get_rotating_proxy():
    proxy_username = PROXY_USERNAME
    proxy_password = PROXY_PASSWORD

    proxy_host = "pr.oxylabs.io"
    proxy_port = "7777"
    proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
    return {"http": proxy_url, "https": proxy_url}

def get_req(url, max_retries=5, base_delay=5):
    retries = 0
    session = requests.session()
    session.proxies = get_rotating_proxy()

    while retries < max_retries:
        try:
            headers = {
                "accept": "*/*",
                "accept-encoding": "gzip, deflate, br, zstd",
                "accept-language": "en-US,en;q=0.9",
                "cache-control": "no-cache",
                "connection": "keep-alive",
                "host": "kfia.sa",
                "pragma": "no-cache",
                "referer": "https://kfia.sa/Flights",
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36"
            }

            response = session.get(url, headers= headers)
            response.raise_for_status()

            return response
        except Exception as error:
            print(f"attempt {retries + 1} failed:\n\t"
                  f"{error}\n\t")
            retries += 1
            if retries < max_retries:
                delay = base_delay * (2 ** (retries - 1))  # Exponential backoff
                print(f"Retrying in {delay} seconds...")
                time.sleep(delay)
                print(f"Rotating proxy")
                proxy = get_rotating_proxy()
                session.proxies = proxy
    print(f"Max retries exceeded")
    return None


def get_results(response):
    flights = json.loads(response.content)
    results = []

    for flight in flights["FLIGHTS"]:
        data = defaultdict()

        data["AIRLINE"] = f'{flight["AIRLINE_DESCR"] + "/" + flight["AIRLINE"]}'
        data["DESTINATION"] = flight["ROUTING_ENG"]
        data["SCH"] = flight["SCH_TIME"]
        data["STATUS"] = flight["FL_STATUS_1"]

        results.append(data)

    return results


if __name__=="__main__":
    tz = timezone(timedelta(hours=3))

    # Create datetime (example: March 25, 2026 at midnight)
    date = datetime(2026, 3, 25, tzinfo=tz)

    today = datetime.now(tz)

    url = f"https://kfia.sa/api/aodb/flights?top=500"

    response = get_req(url) # AIRLINE,                              DESTINATION, SCH, STATUS ==>
                            # "AIRLINE"(code), "AIRLINE_DESCR"(name), "ROUTING_ENG"(name), "ROUTING"(code), "SCH_TIME", "FL_STATUS_1"

    if response is not None:
        result = get_results(response, )

        with open("results.json", "w") as f:
            json.dump(result, f)
    else:
        print("failed after retries")
