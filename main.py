

import sys
if sys.platform.startswith('win'):
    from kivy.config import Config
    Config.set('graphics', 'width', '499')
    Config.set('graphics', 'height', '1080')

import requests
import re
import random
import threading

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label

from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle, Line, RoundedRectangle
from kivy.clock import Clock

class scraperJ:


    def __init__(self, reg):
        self.reg = reg
        self.src = random.randint(1000, 9999999)
        self.url = f'https://vehiclescore.co.uk/api/score?registration={self.reg}&src={self.src}'
        self.response = requests.get(self.url)

    @property
    def data(self):
        return self.response.json()


class scrap1:


    def __init__(self, reg, make):
        self.reg = reg
        self.make = make
        self.url = f'https://www.carcheck.co.uk/{self.make}/{self.reg}'

    @property
    def scrap1_data(self):
        html = requests.get(self.url).text
        tables = html.split("<table")

        self.scraped1 = {}

        for t in tables[1:]:
            rows = t.split("<tr")

            for r in rows[1:]:
                th_cells = r.split("<th")
                td_cells = r.split("<td")

                ths = []
                tds = []

                for c in th_cells[1:]:
                    data = c.split(">")[1].split("<")[0].strip()

                    if data:
                        ths.append(data)

                for c in td_cells[1:]:
                    data = c.split(">")[1].split("<")[0].strip()

                    if data:
                        tds.append(data)

                for key, value in zip(ths, tds):
                    clean_key = key.lower().replace(" ", "_")
                    self.scraped1[clean_key] = value

        return self.scraped1


class scrap2:


    def __init__(self, reg):
        self.reg = reg
        self.url = f'https://vehiclescore.co.uk/score?registration={self.reg}'
        self.html = requests.get(self.url).text

    @property
    def scrap2Data(self):

        # isolate the performance section
        section = re.search(r'Performance</p>(.*?)Drive', self.html, re.DOTALL)

        if section:
            block = section.group(1)

            # find all p tags
            values = re.findall(r'<p[^>]*>(.*?)</p>', block)

            # pair them
            data = {}

            for i in range(0, len(values), 2):
                key = values[i]
                val = values[i + 1]
                data[key] = val

            return data


class scrap3:


    def __init__(self, reg):
        self.reg = reg
        self.url = f'https://www.carwow.co.uk/car-check-result?vrm={self.reg}'

    @property
    def scrap3Data(self):
        html = requests.get(self.url).text
        tables = html.split("<table")

        self.scraped1 = {}

        for t in tables[1:]:
            rows = t.split("<tr")

            for r in rows[1:]:
                cells = r.split("<td")
                values = []

                for c in cells[1:]:
                    data = c.split(">")[1].split("<")[0].strip()

                    if data:
                        values.append(data)

                if len(values) == 2:
                    key = values[0].lower().replace(" ", "_")
                    self.scraped1[key] = values[1]

        return self.scraped1


class init:
    """Main class that combines all vehicle data from multiple sources"""

    def __init__(self, reg):

        # Fetch and organize data from all sources
        data = scraperJ(reg).data

        self.vehicle = data.get("vehicle", {})
        self.mot = data.get("motData", {})
        self.tax = data.get("taxData", {})
        self.engine = self.vehicle.get("engine", {})
        self.motSource = data.get("motSourceMeta", {})

        self.scrap1_data = scrap1(
            reg,
            self.vehicle.get("make")
        ).scrap1_data

        self.scrap2_data = scrap2(reg).scrap2Data
        self.scrap3_data = scrap3(reg).scrap3Data

    # --- EMISSIONS & SPECS ---

    @property
    def co2(self):
        return self.scrap3_data.get("co2")

    @property
    def kerb_weight(self):
        return self.scrap3_data.get("kerb_weight")

    @property
    def driven_axle(self):
        return self.scrap3_data.get("driven_axle")

    @property
    def power(self):
        return self.scrap2_data.get("Power")

    @property
    def torque(self):
        return self.scrap2_data.get("Torque")

    @property
    def zero_to_sixty(self):
        return self.scrap2_data.get("0-62 mph")

    @property
    def top_speed(self):
        return self.scrap2_data.get("Top Speed")

    # --- VEHICLE BASICS ---

    @property
    def registration(self):
        return self.vehicle.get("registration")

    @property
    def make(self):
        return self.vehicle.get("make")

    @property
    def model(self):
        return self.vehicle.get("model")

    @property
    def year(self):
        return self.vehicle.get("year")

    @property
    def age(self):
        return self.vehicle.get("age")

    @property
    def colour(self):
        return self.vehicle.get("color")

    @property
    def vin(self):
        return self.mot.get("vin")

    @property
    def last_V5(self):
        return self.tax.get("dateOfLastV5CIssued")

    @property
    def expected_mileage(self):
        return self.vehicle.get("expectedCurrentMileage")

    # --- ENGINE INFO ---

    @property
    def engine_number(self):
        return self.scrap1_data.get("engine_number")

    @property
    def engine_size(self):
        return self.engine.get("capacityCc")

    @property
    def fuel(self):
        value = self.vehicle.get("fuelType")
        return value.capitalize() if value else None

    @property
    def cylinders(self):
        return self.scrap1_data.get("cylinders")

    @property
    def consumption_city(self):
        return self.scrap1_data.get("consumption_city")

    @property
    def consumption_extra_urban(self):
        return self.scrap1_data.get("consumption_extra_urban")

    @property
    def consumption_combined(self):
        return self.scrap1_data.get("consumption_combined")

    @property
    def gearbox(self):
        return self.scrap3_data.get("gearbox")

    # --- MOT INFO ---

    @property
    def mot_status(self):
        return self.tax.get("motStatus")

    @property
    def mot_expiry(self):
        return self.tax.get("motExpiryDate")

    @property
    def mileage(self):
        return self.tax.get("mileage")

    # --- TAX INFO ---

    @property
    def tax_status(self):
        return self.tax.get("taxStatus")

    @property
    def tax_due_date(self):
        return self.tax.get("taxDueDate")


class CarInfoApp(App):
    """Kivy GUI Application for Car Information"""


    def build(self):
        from kivy.metrics import dp
        from kivy.core.window import Window

        main_layout = BoxLayout(
            orientation='vertical',
            padding=[dp(10), dp(10), dp(10), dp(10)],
            spacing=dp(10),
        )

        with main_layout.canvas.before:
            Color(0.043, 0.082, 0.11, 1)
            main_layout.bg_rect = Rectangle(pos=main_layout.pos, size=main_layout.size)
        main_layout.bind(pos=self.update_rect, size=self.update_rect)

        # Title
        title = Label(
            text='Car Info Checker',
            size_hint_y=0.12,
            bold=True,
            color=(1, 1, 1, 1)
        )

        with title.canvas.before:
            Color(0.024, 0.349, 0.204, 1)
            title.bg_rect = Rectangle(pos=title.pos, size=title.size)
        title.bind(pos=self.update_rect, size=self.update_rect)
        main_layout.add_widget(title)

        # Input section
        input_layout = BoxLayout(
            size_hint_y=0.05,
            spacing=dp(5)
        )

        input_label = Label(
            text='Registration:',
            size_hint_x=0.3,
            color=(1, 1, 1, 1)
        )

        self.reg_input = TextInput(
            text='WN64ZRV',
            multiline=False,
            size_hint_x=0.4,
            size_hint_y=1,
            background_normal='',
            background_color=(0, 0, 0, 0),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(1, 1, 1, 1),
            padding=[dp(10), 0, dp(10), 0],
        )

        with self.reg_input.canvas.before:
            Color(0.051, 0.102, 0.149, 1)
            self.reg_input.bg_rect = RoundedRectangle(
                pos=self.reg_input.pos,
                size=self.reg_input.size,
                radius=[dp(5), dp(5), dp(5), dp(5)]
            )
            Color(1, 1, 1, 1)
        self.reg_input.bind(pos=self.update_rect, size=self.update_rect)
        self.reg_input.bind(size=self.center_text_vertically, focus=self.center_text_vertically)

        self.center_text_vertically(self.reg_input)

        fetch_btn = Button(
            text='Get Car Info',
            background_color=(0.086, 0.659, 0.353, 0),
            size_hint_x=0.3,
            size_hint_y=1,
            background_normal='',
        )

        with fetch_btn.canvas.before:
            # Color(0.086, 0.659, 0.353, 1)
            Color(0.024, 0.349, 0.204, 1)
            fetch_btn.bg_rect = RoundedRectangle(
                pos=fetch_btn.pos,
                size=fetch_btn.size,
                radius=[dp(5), dp(5), dp(5), dp(5)]
            )
            Color(1, 1, 1, 1)
        fetch_btn.bind(on_press=self.fetch_info)
        fetch_btn.bind(pos=self.update_rect, size=self.update_rect)

        input_layout.add_widget(input_label)
        input_layout.add_widget(self.reg_input)
        input_layout.add_widget(fetch_btn)
        main_layout.add_widget(input_layout)

        # Output area
        scroll = ScrollView(size_hint=(1, 0.68))

        self.output = Label(
            text='Enter a registration number',
            size_hint_y=None,
            markup=True,
            color=(1, 1, 1, 1),
        )
        self.output.bind(texture_size=self.output.setter('size'))

        with self.output.canvas.before:
            Color(0.051, 0.102, 0.149, 1)
            self.output.bg_rect = Rectangle(pos=self.output.pos, size=self.output.size)
            Color(0.208, 0.239, 0.267, 1)
            Color(1, 1, 1, 1)
        self.output.bind(pos=self.update_rect, size=self.update_rect)
        scroll.add_widget(self.output)
        main_layout.add_widget(scroll)

        credits = Label(
            text='Made by Dwaine Glover',
            size_hint_y=0.04,
            color=(1, 1, 1, 1)
        )
        main_layout.add_widget(credits)

        # --- DYNAMIC FONT SCALING ---

        def update_fonts(*args):
            h = Window.height

            title.font_size = h * 0.035
            input_label.font_size = h * 0.021
            self.reg_input.font_size = h * 0.021
            fetch_btn.font_size = h * 0.021
            self.output.font_size = h * 0.023
            credits.font_size = h * 0.021

        Window.bind(size=update_fonts)
        update_fonts()

        return main_layout
    
    def update_rect(self, instance, value):
  
        if hasattr(instance, 'bg_rect'):
            instance.bg_rect.pos = instance.pos
            instance.bg_rect.size = instance.size
            

        if hasattr(instance, 'bg_line'):
            
            if hasattr(instance, 'bg_rect') and isinstance(instance.bg_rect, RoundedRectangle):
                r = instance.bg_rect.radius[0][0]  
                instance.bg_line.rounded_rectangle = (instance.x, instance.y, instance.width, instance.height, r)
            else:
                instance.bg_line.rectangle = (instance.x, instance.y, instance.width, instance.height)

        
    def center_text_vertically(self, instance, *args):

        if instance.line_height > 1:
            th = instance.line_height
        else:

            th = instance.font_size 


        padding_y = (instance.height - th) / 2

        instance.padding = [10, padding_y - 2, 10, padding_y]
    def fetch_info(self, instance):
        self.output.text = "Loading..."

        threading.Thread(target=self.load_car_data_thread, daemon=True).start()

    def load_car_data_thread(self):
        try:
            reg = self.reg_input.text.strip().upper()
            if not reg:
                Clock.schedule_once(lambda dt: self.set_output("[color=ff0000]Please enter a registration number[/color]"))
                return
            carinfo = init(reg)
            output_text = (f"""
[u][b]VEHICLE IDENTIFICATION[/b][/u]
• VIN: {carinfo.vin or 'N/A'}
• Engine Number: {carinfo.engine_number or 'N/A'}

[u][b]VEHICLE BASICS[/b][/u]
• Make: {carinfo.make or 'N/A'}
• Model: {carinfo.model or 'N/A'}
• Year: {carinfo.year or 'N/A'}
• Color: {carinfo.colour or 'N/A'}
• Registration: {carinfo.registration or 'N/A'}
• Expected Mileage: {carinfo.expected_mileage or 'N/A'}
• Last V5 Issued: {carinfo.last_V5 or 'N/A'}

[u][b]TAX & MOT[/b][/u]
• Tax Status: {carinfo.tax_status or 'N/A'}
• Tax Due Date: {carinfo.tax_due_date or 'N/A'}
• MOT Status: {carinfo.mot_status or 'N/A'}
• MOT Expiry: {carinfo.mot_expiry or 'N/A'}

[u][b]ENGINE SPECS[/b][/u]
• Fuel Type: {carinfo.fuel or 'N/A'}
• Capacity (cc): {carinfo.engine_size or 'N/A'}
• Cylinders: {carinfo.cylinders or 'N/A'}
• Gearbox: {carinfo.gearbox or 'N/A'}

[u][b]PERFORMANCE[/b][/u]
• Power: {carinfo.power or 'N/A'}
• Torque: {carinfo.torque or 'N/A'}
• 0-62 mph: {carinfo.zero_to_sixty or 'N/A'}
• Top Speed: {carinfo.top_speed or 'N/A'}

[u][b]CONSUMPTION & EMISSIONS[/b][/u]
• Combined MPG: {carinfo.consumption_combined or 'N/A'}
• City MPG: {carinfo.consumption_city or 'N/A'}
• Extra Urban MPG: {carinfo.consumption_extra_urban or 'N/A'}
• CO2: {carinfo.co2 or 'N/A'}

[u][b]CHASSIS[/b][/u]
• Driven Axle: {carinfo.driven_axle or 'N/A'}
• Kerb Weight: {carinfo.kerb_weight or 'N/A'}
            """)
            Clock.schedule_once(lambda dt: self.set_output(output_text))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.set_output(f"[color=ff0000][b]Error:[/b] {str(e)}[/color]"))

    def set_output(self, text):
        self.output.text = text


if __name__ == '__main__':
    CarInfoApp().run()