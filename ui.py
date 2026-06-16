import threading
import datetime
import customtkinter as ctk
from PIL import Image

import api
import utils

# Set CTk appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Weather Forecast App")
        self.geometry("900x600")
        self.minsize(800, 500)

        # Configure grid layout (1x2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Fetch initial user data
        self.user_data = utils.load_user_data()

        self._build_sidebar()
        self._build_main_area()

        # State variable for current viewed city
        self.current_city = None

        # Automatically fetch location on startup
        self.after(500, self._auto_locate)

    def _build_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(2, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Weather App", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Favorites Section
        self.fav_label = ctk.CTkLabel(self.sidebar_frame, text="Favorites:", font=ctk.CTkFont(weight="bold"))
        self.fav_label.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.fav_list_frame = ctk.CTkScrollableFrame(self.sidebar_frame, fg_color="transparent")
        self.fav_list_frame.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")

        # History Section
        self.history_label = ctk.CTkLabel(self.sidebar_frame, text="Recent Searches:", font=ctk.CTkFont(weight="bold"))
        self.history_label.grid(row=3, column=0, padx=20, pady=(10, 0), sticky="w")

        self.history_list_frame = ctk.CTkScrollableFrame(self.sidebar_frame, fg_color="transparent")
        self.history_list_frame.grid(row=4, column=0, padx=10, pady=(5, 20), sticky="nsew")

        self._update_sidebar_lists()

    def _build_main_area(self):
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_rowconfigure(1, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Top search bar
        self.search_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.search_frame.grid(row=0, column=0, sticky="ew")
        self.search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Enter city name...")
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.search_entry.bind("<Return>", lambda event: self._on_search())

        self.search_btn = ctk.CTkButton(self.search_frame, text="Search", width=100, command=self._on_search)
        self.search_btn.grid(row=0, column=1, padx=(0, 10))

        self.locate_btn = ctk.CTkButton(self.search_frame, text="📍 Auto", width=80, command=self._auto_locate)
        self.locate_btn.grid(row=0, column=2)

        # Status/Error Label
        self.status_label = ctk.CTkLabel(self.main_container, text="", text_color="gray")
        self.status_label.grid(row=1, column=0, sticky="new")

        # Weather Display Frame
        self.weather_frame = ctk.CTkFrame(self.main_container)
        self.weather_frame.grid(row=2, column=0, sticky="nsew", pady=10)
        self.weather_frame.grid_columnconfigure(1, weight=1)
        self.weather_frame.grid_rowconfigure(0, weight=1)

        # Hide initially until data arrives
        self.weather_frame.grid_remove()

        # Current weather UI elements
        self.current_icon_label = ctk.CTkLabel(self.weather_frame, text="")
        self.current_icon_label.grid(row=0, column=0, padx=20, pady=20, rowspan=4)

        self.city_label = ctk.CTkLabel(self.weather_frame, text="City Name", font=ctk.CTkFont(size=24, weight="bold"))
        self.city_label.grid(row=0, column=1, sticky="w", padx=10, pady=(20, 0))

        self.fav_btn = ctk.CTkButton(self.weather_frame, text="★ Favorite", width=100, command=self._toggle_favorite_current)
        self.fav_btn.grid(row=0, column=2, padx=20, pady=(20, 0), sticky="e")

        self.temp_label = ctk.CTkLabel(self.weather_frame, text="-- °C", font=ctk.CTkFont(size=40, weight="bold"))
        self.temp_label.grid(row=1, column=1, sticky="w", padx=10)

        self.desc_label = ctk.CTkLabel(self.weather_frame, text="Condition", font=ctk.CTkFont(size=16))
        self.desc_label.grid(row=2, column=1, sticky="w", padx=10)

        self.humidity_label = ctk.CTkLabel(self.weather_frame, text="Humidity: --%", font=ctk.CTkFont(size=14))
        self.humidity_label.grid(row=3, column=1, sticky="w", padx=10, pady=(0, 20))

        # 5-Day Forecast Grid
        self.forecast_label = ctk.CTkLabel(self.main_container, text="5-Day Forecast", font=ctk.CTkFont(size=18, weight="bold"))
        self.forecast_label.grid(row=3, column=0, sticky="w", pady=(10, 5))
        self.forecast_label.grid_remove()

        self.forecast_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.forecast_frame.grid(row=4, column=0, sticky="ew")
        for i in range(5):
            self.forecast_frame.grid_columnconfigure(i, weight=1, uniform="forecast")
        self.forecast_frame.grid_remove()

        self.forecast_cards = []
        for i in range(5):
            card = ctk.CTkFrame(self.forecast_frame)
            card.grid(row=0, column=i, padx=5, sticky="nsew")
            
            day_lbl = ctk.CTkLabel(card, text="Day", font=ctk.CTkFont(weight="bold"))
            day_lbl.pack(pady=(10, 5))
            
            icon_lbl = ctk.CTkLabel(card, text="")
            icon_lbl.pack()
            
            temp_lbl = ctk.CTkLabel(card, text="-- °C")
            temp_lbl.pack(pady=5)
            
            desc_lbl = ctk.CTkLabel(card, text="--")
            desc_lbl.pack(pady=(0, 10))

            self.forecast_cards.append({
                "day": day_lbl, "icon": icon_lbl, "temp": temp_lbl, "desc": desc_lbl
            })


    def _update_sidebar_lists(self):
        # Clear existing
        for widget in self.fav_list_frame.winfo_children():
            widget.destroy()
        for widget in self.history_list_frame.winfo_children():
            widget.destroy()

        # Populate favorites
        for city in self.user_data.get("favorites", []):
            btn = ctk.CTkButton(self.fav_list_frame, text=city, fg_color="transparent", 
                                anchor="w", command=lambda c=city: self._fetch_weather(city=c))
            btn.pack(fill="x", pady=2)

        # Populate history
        for city in self.user_data.get("history", []):
            btn = ctk.CTkButton(self.history_list_frame, text=city, fg_color="transparent", 
                                anchor="w", command=lambda c=city: self._fetch_weather(city=c))
            btn.pack(fill="x", pady=2)


    def set_status(self, message: str, is_error: bool = False):
        self.status_label.configure(text=message, text_color="red" if is_error else "gray")

    def _auto_locate(self):
        self.set_status("Detecting location...")
        # Run in thread
        threading.Thread(target=self._auto_locate_thread, daemon=True).start()

    def _auto_locate_thread(self):
        try:
            loc_data = api.get_auto_location()
            lat, lon = loc_data['lat'], loc_data['lon']
            
            # Fetch weather based on lat/lon
            self._fetch_weather(lat=lat, lon=lon)
        except Exception as e:
            self.after(0, lambda err=str(e): self.set_status(err, True))

    def _on_search(self):
        city = self.search_entry.get().strip()
        if city:
            self._fetch_weather(city=city)
        else:
            self.set_status("Please enter a city.", True)

    def _fetch_weather(self, city=None, lat=None, lon=None):
        self.set_status(f"Fetching weather data...")
        self.weather_frame.grid_remove()
        self.forecast_label.grid_remove()
        self.forecast_frame.grid_remove()
        
        threading.Thread(target=self._fetch_weather_thread, args=(city, lat, lon), daemon=True).start()

    def _fetch_weather_thread(self, city, lat, lon):
        try:
            current = api.get_current_weather(city=city, lat=lat, lon=lon)
            forecast_raw = api.get_forecast(city=city, lat=lat, lon=lon)
            forecast = utils.process_forecast_data(forecast_raw)

            # Get actual city name strictly from API to ensure correctness
            actual_city_name = current["name"]

            # Download icons (Current)
            icon_id = current["weather"][0]["icon"]
            pil_img = api.get_weather_icon(icon_id)
            current_ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(100, 100))

            # Download icons (Forecast)
            forecast_images = []
            for f in forecast:
                f_icon_id = f["weather"][0]["icon"]
                f_pil_img = api.get_weather_icon(f_icon_id)
                f_ctk_img = ctk.CTkImage(light_image=f_pil_img, dark_image=f_pil_img, size=(50, 50))
                forecast_images.append(f_ctk_img)

            # Update UI on main thread
            self.after(0, lambda: self._update_ui_success(
                actual_city_name, current, forecast, current_ctk_img, forecast_images))
                
        except ValueError as e:
            self.after(0, lambda err=str(e): self.set_status(err, True))
        except Exception as e:
            self.after(0, lambda: self.set_status(f"Error connecting to API.", True))


    def _update_ui_success(self, city_name, current, forecast, current_img, forecast_images):
        self.set_status("")
        self.current_city = city_name

        # Update History
        self.user_data = utils.add_to_history(city_name)
        self._update_sidebar_lists()

        # Update Current Frame
        self.weather_frame.grid()
        self.city_label.configure(text=city_name)
        self.temp_label.configure(text=f"{current['main']['temp']:.1f} °C")
        
        desc = current['weather'][0]['description'].title()
        self.desc_label.configure(text=desc)
        self.humidity_label.configure(text=f"Humidity: {current['main']['humidity']}%")
        
        self.current_icon_label.configure(image=current_img)
        self.current_icon_label.image = current_img  # Keep reference

        # Check if Favorite
        if city_name in self.user_data.get("favorites", []):
            self.fav_btn.configure(text="★ Favorited", fg_color="orange", text_color="black")
        else:
            self.fav_btn.configure(text="☆ Favorite", fg_color=["#3B8ED0", "#1F6AA5"], text_color=["gray10", "#DCE4EE"])

        # Update Forecast Frame
        self.forecast_label.grid()
        self.forecast_frame.grid()

        for idx, fData in enumerate(forecast):
            if idx >= 5:
                break
                
            card = self.forecast_cards[idx]
            dt_txt = fData["dt_txt"]
            # dt_txt format 'YYYY-MM-DD HH:MM:SS'
            date_obj = datetime.datetime.strptime(dt_txt.split(" ")[0], "%Y-%m-%d")
            day_name = date_obj.strftime("%A")

            temp = fData["main"]["temp"]
            desc = fData["weather"][0]["main"]

            card["day"].configure(text=day_name)
            card["temp"].configure(text=f"{temp:.1f} °C")
            card["desc"].configure(text=desc)
            
            f_img = forecast_images[idx]
            card["icon"].configure(image=f_img)
            card["icon"].image = f_img

    def _toggle_favorite_current(self):
        if not self.current_city:
            return
            
        self.user_data = utils.toggle_favorite(self.current_city)
        self._update_sidebar_lists()

        # Update button visual
        if self.current_city in self.user_data.get("favorites", []):
            self.fav_btn.configure(text="★ Favorited", fg_color="orange", text_color="black")
        else:
            self.fav_btn.configure(text="☆ Favorite", fg_color=["#3B8ED0", "#1F6AA5"], text_color=["gray10", "#DCE4EE"])
