import requests
from datetime import datetime,timedelta
import data
import re

def parse_route(route_key: str):
    route = route_key.split('_')[0]
    m = re.match(r"(\d+)([A-ZΑ-Ω]*)", route) #chatgpt regex magic
    if not m:
        return 'None','None'
    num = str(int(m.group(1)))
    letter = m.group(2)
    return num, letter

t1 = datetime.now()
BASE_URL = "https://oseth.com.gr/el/telematics-api/route/{}/info?language=el&shapeId={}"
STOP_URL = "https://oseth.com.gr/el/telematics-api/stop/{}/timetable"
routes = data.get_route_data('data/routes.json')
ALL_ROUTES = [y[0]+y[1] for y in list(parse_route(x) for x in routes.keys())]
session = requests.Session()

class Stop:
    def __init__(self, id):
        self.id = id
        self.time = None
        self.name = None
        self.buses = {}
        self.update()
        
    
    def update(self):
        if self.time is not None and (datetime.now() - self.time)<timedelta(seconds=20):
            return
        self.time = datetime.now()
        DATE_STR = self.time.strftime("%d/%m/%Y %H:%M:%S")
        PARAMS = {
                "date": DATE_STR,
                "shapeId": 4456,
                "language": "el"
            }
        res = session.get(STOP_URL.format(self.id), params=PARAMS)
        res = res.json()
        
        self.name = res['data']['name']
        for route in res['data']['routes']:
            self.buses[route['shortName']] = []
        for bus in res['data']['trips']:
            if bus['monitored']:
                self.buses[bus['route']['shortName']].append(bus['arrivalInMinutes'])
        return
    
    def get_last_update(self):
        return datetime.now() - self.time
        


class Route:
    def __init__(self, bus_number):
        self.bus_number = bus_number
        all_routes = self.__get_bus_routes()
        routes_info = map(self.__get_route_stops_info, all_routes)
        routes_info = map(self.__extract_data, routes_info)
        self.routes = list(routes_info)
        self.stops_checked = {}

    def __get_bus_routes(self):
        res = []

        user_num, user_letter = parse_route(str(self.bus_number))

        for route_key, value in routes.items():
            num, letter = parse_route(route_key)
            if num != user_num:
                continue

            # strict match
            if user_letter:
                if letter == user_letter:
                    res.append([route_key, value])
            else:
                # no letter, accept all variants
                res.append([route_key, value])

        return res

    def __get_route_stops_info(self, route: list[str,int]):
        r = session.get(BASE_URL.format(route[0], route[1])).json()
        return r

    def __extract_data(self, route):
            res = {}
            res['id'] = route['data']['id'] #id
            res['route'] = route['data']['headsign'] # route
            stop_list = []
            for stop in route['data']['stops']:
                stop_list.append([int(stop['id']),stop['name']])
            res['stops'] = stop_list
            return res

    def get_stop(self, route, stop_number):
        stop = self.routes[route]['stops'][stop_number]
        if stop[0] in self.stops_checked:
            self.stops_checked[stop[0]].update()
            return self.stops_checked[stop[0]]
        info = Stop(stop[0])
        self.stops_checked[stop[0]] = info
        return info

    def get_routes_info(self):
        res = []
        for route in self.routes:
            res.append(route['route'])
        return res

    def get_all_stops(self,route):
        return self.routes[route]

    def __len__(self):
        return len(self.routes)
    
    def __getitem__(self, key):
        return self.routes[key]


# chatgpt main to test
def main():
    available_buses = sorted(set(ALL_ROUTES))

    print("Available buses:")
    print(", ".join(available_buses))

    # select bus by value
    while True:
        bus = input("Type bus (e.g. 30, 5A): ").strip().upper()
        if bus in available_buses:
            break
        print("Invalid bus")

    route_obj = Route(bus)

    # show routes (directions)
    print("\nAvailable routes:")
    routes_info = route_obj.get_routes_info()
    for i, r in enumerate(routes_info):
        print(f"{i}: {r}")

    # select route (index is fine here)
    while True:
        try:
            r_choice = int(input("Select route index: "))
            if 0 <= r_choice < len(routes_info):
                break
        except:
            pass
        print("Invalid input")

    # show stops
    stops = route_obj.get_all_stops(r_choice)['stops']
    print("\nStops:")
    for i, (sid, name) in enumerate(stops):
        print(f"{i}: {name} ({sid})")

    # select stop
    while True:
        try:
            s_choice = int(input("Select stop index: "))
            if 0 <= s_choice < len(stops):
                break
        except Exception:
            pass
        print("Invalid input")

    # fetch stop info
    stop = route_obj.get_stop(r_choice, s_choice)

    print(f"\nStop: {stop.name}")
    print("Arrivals (minutes):")
    for bus, times in stop.buses.items():
        print(f"{bus}: {times if times else 'No upcoming buses'}")

    print(f"\nLast updated: {stop.get_last_update()}")


if __name__ == '__main__':
    main()
