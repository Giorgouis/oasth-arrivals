import requests
from datetime import datetime
from time import sleep, time
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import buses

ROUTES_URL = "https://oseth.com.gr/el/telematics-api/route?page=1&size=1000"
BASE_URL = "https://oseth.com.gr/el/telematics-api/stop/{}/timetable"

DATE_STR = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

PARAMS = {
    "date": DATE_STR,
    "shapeId": 4456,
    "language": "el"
}

def unique_preserve_order(lst):
    seen = set()
    result = []
    for x in lst:
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result

session = requests.Session()



# ---------- parsing ----------
def __get_buses(data):
    try:
        return [route.get("shortName") for route in data["data"].get("routes", [])]
    except Exception:
        return []


# ---------- fetch one stop ----------
def __fetch_stop(i, __is_reattempt=False):
    if i%100 == 0:
        print(f'reached {i}')
    url = BASE_URL.format(i)

    try:
        r = session.get(url, params=PARAMS, timeout=5)
    except requests.RequestException:
        return None

    # rate limiting
    if r.status_code in (403, 429):
        sleep(2)
        if __is_reattempt:
            return None
        else:
            print(f'reattempting {i}')
            __fetch_stop(i, True)

    if r.status_code != 200:
        return None

    # invalid responses
    text = r.text
    if text.startswith("<"):
        return None

    try:
        data = r.json()
    except ValueError:
        return None
    if not data.get("data"):
        return None

    try:
        return buses.Stop(
            i,
            data["data"]["name"],
            __get_buses(data)
        )
    except Exception:
        return None



def get_stops():
    total_stops = []

    # faster with threads (adjust depending on API tolerance)
    with ThreadPoolExecutor(max_workers=180) as executor:
        futures = {executor.submit(__fetch_stop, i): i for i in range(999, 99999)}

        for f in as_completed(futures):
            stop = f.result()
            if stop:
                total_stops.append(stop)
            

    # optional sorting (because threads scramble order)
    total_stops.sort(key=lambda x: x.id)


    return total_stops

def write_stops(file_name, stops):
    for stop in stops:
        stop.buses = unique_preserve_order(stop.buses)
    data = [stop.to_dict() for stop in stops]


    with open(file_name, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return

def read_stops(file_name):
    stops = []
    with open(file_name, 'r', encoding='utf-8') as f:
        res = json.loads(f)
    for x in res:
        stop = buses.Stop.from_dict(x)
        stop.buses = unique_preserve_order(stop.buses)
        stops.append(stop)
    
    return stops


def get_routes():
    all_routes = requests.get(ROUTES_URL).json()
    routes = {}

    for route in all_routes['data']['routes']:

        for x in route['tripHeadsigns']:
            routes[x['routeId']] = int(x['shapeId'])

    return routes


def write_route_data(routes, file_name):

    with open(file_name, 'w',encoding='utf-8') as f:
        f.write(str(routes).replace("'",'"'))
        
    return


def get_route_data(file_name):

    with open(file_name, 'r',encoding='utf-8') as f:
        r = json.loads(f.read())
    
    return r


if __name__ == '__main__':
    input('Are you sure you want to gather all data? This Migth take a while\nPress Enter to continue\n')
    print("Gathering stop data, this might take a while...")
    t1 = time()
    stops = get_stops()
    print("Finished")
    print(f'Took {time()-t1} seconds')
    print("Writing to data/stops.json")
    write_stops('data/stops.json', stops)
    print("Gathering all bus routes...")
    routes = get_routes()
    print("Finished\nWriting data to data/routes.json")
    write_route_data(routes, 'data/routes.json')