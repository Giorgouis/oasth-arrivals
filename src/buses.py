

class Stop:
    def __init__(self, id: int, name: str, buses: list[str]):
        self.id = id
        self.name = name
        self.buses = buses
    
    def print_stop(self):
        print(f"{self.name} | {self.id} | {self.buses}")
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "buses": self.buses
            }
        

    @classmethod
    def from_dict(cls,d):
        return cls(d, d['name'], d['buses'])


class Route:
    def __init__(self, name: str, stops: list[int]):
        self.name = name
        self.stops = stops
    
