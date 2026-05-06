# 99% chatgpt cant be bothered to learn kivy

from kivy.app import App
import route_stops
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
import re


# ----------- SCREENS -----------

def bus_sort_key(bus):
    # Extract the leading number
    m = re.match(r'(\d+)', bus)
    if m:
        return (int(m.group(1)), bus)  # sort by number first, then full string
    return (float('inf'), bus)  # if no number, put it at the end

sorted_buses = sorted(set(route_stops.ALL_ROUTES), key=bus_sort_key)
class HomeScreen(Screen):
    def on_enter(self):
        self.clear_widgets()
        layout = BoxLayout(orientation='vertical', size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))
        layout.add_widget(Label(text="Select a Bus:", size_hint_y=None, height=40))

        for bus in sorted(set(route_stops.ALL_ROUTES), key=bus_sort_key):
            btn = Button(text=bus, size_hint_y=None, height=40)
            btn.bind(on_release=lambda b, bus=bus: self.select_bus(bus))
            layout.add_widget(btn)

        scroll = ScrollView()
        scroll.add_widget(layout)
        self.add_widget(scroll)

    def select_bus(self, bus):
        self.manager.get_screen('route').set_bus(bus)
        self.manager.current = 'route'


class RouteSelectionScreen(Screen):
    def set_bus(self, bus):
        self.bus = bus
        self.route_obj = route_stops.Route(bus)
        self.clear_widgets()

        main_layout = BoxLayout(orientation='vertical')

        # --- Top bar with Back button ---
        top_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        back_btn = Button(text="< Back", size_hint_x=None, width=100)
        # Top bar back button goes to Home
        back_btn.bind(on_release=lambda b: setattr(self.manager, 'current', 'home'))
        top_bar.add_widget(back_btn)

        # Title showing selected bus
        top_bar.add_widget(Label(text=f"Bus {bus} - Select route", halign='left'))
        main_layout.add_widget(top_bar)

        # --- Scrollable route list ---
        content_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        content_layout.bind(minimum_height=content_layout.setter('height'))

        routes_info = self.route_obj.get_routes_info()
        for i, r in enumerate(routes_info):
            btn = Button(text=f"{i}: {r}", size_hint_y=None, height=40)
            btn.bind(on_release=lambda b, idx=i: self.select_route(idx))
            content_layout.add_widget(btn)

        scroll = ScrollView()
        scroll.add_widget(content_layout)
        main_layout.add_widget(scroll)

        self.add_widget(main_layout)

    def select_route(self, r_index):
        self.manager.get_screen('stop').set_route(self.route_obj, r_index)
        self.manager.current = 'stop'


class StopSelectionScreen(Screen):
    def set_route(self, route_obj, r_index):
        self.route_obj = route_obj
        self.r_index = r_index
        self.stops = route_obj.get_all_stops(r_index)['stops']

        self.clear_widgets()

        main_layout = BoxLayout(orientation='vertical')

        # --- Top bar: always visible ---
        top_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        back_btn = Button(text="< Back", size_hint_x=None, width=100)
        back_btn.bind(on_release=lambda b: setattr(self.manager, 'current', 'route'))
        top_bar.add_widget(back_btn)

        # Title with bus number
        top_bar.add_widget(Label(text=f"{self.route_obj.bus_number} - Select stop", halign='left'))
        main_layout.add_widget(top_bar)

        # --- Scrollable stop list ---
        content_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        content_layout.bind(minimum_height=content_layout.setter('height'))

        for i, (sid, name) in enumerate(self.stops):
            btn = Button(text=f"{i}: {name}", size_hint_y=None, height=40)
            btn.bind(on_release=lambda b, idx=i: self.select_stop(idx))
            content_layout.add_widget(btn)

        scroll = ScrollView()
        scroll.add_widget(content_layout)
        main_layout.add_widget(scroll)

        self.add_widget(main_layout)

    def select_stop(self, s_index):
        self.manager.get_screen('arrival').set_stop(self.route_obj, self.r_index, s_index)
        self.manager.current = 'arrival'


class ArrivalScreen(Screen):
    def set_stop(self, route_obj, r_index, s_index):
        stop = route_obj.get_stop(r_index, s_index)
        self.clear_widgets()

        main_layout = BoxLayout(orientation='vertical')

        # Top bar with Back button
        top_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        back_btn = Button(text="< Back", size_hint_x=None, width=100)
        back_btn.bind(on_release=lambda b: setattr(self.manager, 'current', 'stop'))
        top_bar.add_widget(back_btn)
        # optional: title label
        top_bar.add_widget(Label(text=f"{stop.name}", halign='left'))
        main_layout.add_widget(top_bar)

        # Scrollable content below
        content_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        content_layout.bind(minimum_height=content_layout.setter('height'))

        if stop.buses:
            for bus, times in stop.buses.items():
                content_layout.add_widget(Label(text=f"{bus}: {times if times else 'No upcoming buses'}", size_hint_y=None, height=30))
        else:
            content_layout.add_widget(Label(text="No bus data", size_hint_y=None, height=30))

        content_layout.add_widget(Label(text=f"Last updated: {stop.get_last_update()}", size_hint_y=None, height=30))


        scroll = ScrollView()
        scroll.add_widget(content_layout)

        main_layout.add_widget(scroll)
        self.add_widget(main_layout)


# ----------- APP -----------

class BusApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(RouteSelectionScreen(name='route'))
        sm.add_widget(StopSelectionScreen(name='stop'))
        sm.add_widget(ArrivalScreen(name='arrival'))
        return sm


if __name__ == "__main__":
    BusApp().run()