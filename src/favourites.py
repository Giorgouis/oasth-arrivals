import buses
import json

class Favourites:
    
    def __init__(self, file_name='data/favourites.json'):
        self.file_name = file_name
        with open(self.file_name, 'r') as f:
            self.data = json.loads(f.read())
        
        self.buses = self.data['buses']
        self.stops = self.data['stops']
    
    def read_data(self):
        with open(self.file_name, 'r') as f:
            self.data = json.loads(f.read())
        
        self.buses = self.data['buses']
        self.stops = self.data['stops']
    
    
    def add_bus(self, bus):
        if bus in self.buses:
            return
        self.buses.append(bus)
    
    def remove_bus(self,bus):
        i = 0
        while (i<len(self.buses)):
            if self.buses[i] == bus:
                self.buses.pop(i)
            else:
                i+=1
    
    def add_stop(self, stop):
        if isinstance(stop, int):
            stop = str(stop)
        
        elif isinstance(stop, buses.Stop):
            stop = stop.id
        
        if stop in self.stops:
            return
        self.stops.append(stop)
    
    def remove_stop(self,stop):
        if isinstance(stop, int):
            stop = str(stop)
        
        elif isinstance(stop, buses.Stop):
            stop = stop.id
    
        i = 0
        while (i<len(self.stops)):
            if self.stops[i] == stop:
                self.stops.pop(i)

            else:
                i+=1
    
    def write_data(self):
        with open(self.file_name, 'w') as f:
            json.dump({'buses':self.buses, 'stops':self.stops}, f, indent=4)
    
# test