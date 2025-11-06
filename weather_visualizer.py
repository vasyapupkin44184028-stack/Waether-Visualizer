import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import requests
import json
from datetime import datetime, timedelta
import pandas as pd
import random
import math

class WeatherVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Визуализатор погоды - Real API + Demo")
        self.root.geometry("1000x700")
        
        # API ключ 
        self.api_key = "your_api_key" # можно получить на для OpenWeatherMap
        self.use_real_api = True
        
        # Словарь стран для демо-данных
        self.country_mapping = {
            'moscow': 'RU', 'москва': 'RU', 'санкт-петербург': 'RU', 'saint petersburg': 'RU',
            'london': 'GB', 'лондон': 'GB', 'paris': 'FR', 'париж': 'FR', 
            'berlin': 'DE', 'берлин': 'DE', 'tokyo': 'JP', 'токио': 'JP',
            'new york': 'US', 'нью-йорк': 'US', 'beijing': 'CN', 'пекин': 'CN',
            'rome': 'IT', 'рим': 'IT', 'madrid': 'ES', 'мадрид': 'ES',
            'kyiv': 'UA', 'киев': 'UA', 'warsaw': 'PL', 'варшава': 'PL'
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Верхняя панель с информацией о режиме
        self.mode_label = ttk.Label(main_frame, text="Режим: Загрузка...", foreground="blue")
        self.mode_label.grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        # Поле ввода города
        ttk.Label(main_frame, text="Город:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.city_entry = ttk.Entry(main_frame, width=30)
        self.city_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        self.city_entry.insert(0, "Moscow")
        
        # Подсказка для ввода
        ttk.Label(main_frame, text="Для реальных данных вводите на английском: Moscow, London, Paris", 
                 foreground="gray", font=('Arial', 8)).grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        # Кнопка получения данных
        self.get_data_btn = ttk.Button(main_frame, text="Получить реальные данные", command=self.get_weather_data)
        self.get_data_btn.grid(row=1, column=2, padx=(10, 0), pady=5)
        
        # Кнопка для демо-режима
        self.demo_btn = ttk.Button(main_frame, text="Демо-данные", command=self.get_demo_data)
        self.demo_btn.grid(row=3, column=2, padx=(10, 0), pady=5)
        
        # Выбор типа графика
        ttk.Label(main_frame, text="Тип графика:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.chart_type = ttk.Combobox(main_frame, values=["Температура", "Влажность", "Давление", "Скорость ветра", "Все данные"])
        self.chart_type.set("Температура")
        self.chart_type.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        # Кнопка построения графика
        self.plot_btn = ttk.Button(main_frame, text="Построить график", command=self.plot_data, state=tk.DISABLED)
        self.plot_btn.grid(row=4, column=2, padx=(10, 0), pady=5)
        
        # Фрейм для отображения текущей погоды
        self.weather_frame = ttk.LabelFrame(main_frame, text="Текущая погода", padding="10")
        self.weather_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        self.weather_frame.columnconfigure(1, weight=1)
        
        # Фрейм для графика
        self.chart_frame = ttk.LabelFrame(main_frame, text="График", padding="10")
        self.chart_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        self.chart_frame.columnconfigure(0, weight=1)
        self.chart_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        # Инициализация переменных для данных
        self.current_weather = None
        self.forecast_data = None
        
        # Проверяем доступность API при запуске
        self.check_api_availability()
        
    def get_country_code(self, city_name):
        """Определяет код страны для города в демо-режиме"""
        city_lower = city_name.lower().strip()
        return self.country_mapping.get(city_lower, '??')  # '??' если город не найден
        
    def check_api_availability(self):
        """Проверяет доступность API"""
        try:
            test_url = f"http://api.openweathermap.org/data/2.5/weather?q=London&appid={self.api_key}"
            response = requests.get(test_url, timeout=5)
            
            if response.status_code == 200:
                self.mode_label.config(text="Режим: Real API (OpenWeatherMap)", foreground="green")
                self.use_real_api = True
            else:
                self.mode_label.config(text="Режим: Demo Data (API недоступен)", foreground="orange")
                self.use_real_api = False
                
        except:
            self.mode_label.config(text="Режим: Demo Data (Нет подключения)", foreground="red")
            self.use_real_api = False
    
    def get_weather_data(self):
        """Получает данные через реальное API"""
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showerror("Ошибка", "Введите название города")
            return
            
        # Показываем индикатор загрузки
        self.get_data_btn.config(state=tk.DISABLED, text="Загрузка...")
        self.root.update()
            
        try:
            # Получаем текущую погоду
            current_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.api_key}&units=metric&lang=ru"
            response = requests.get(current_url, timeout=10)
            
            if response.status_code == 200:
                self.current_weather = response.json()
                
                # Получаем прогноз на 5 дней
                forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={self.api_key}&units=metric&lang=ru"
                response_forecast = requests.get(forecast_url, timeout=10)
                
                if response_forecast.status_code == 200:
                    self.forecast_data = response_forecast.json()
                    messagebox.showinfo("Успех", "Реальные данные успешно загружены!")
                else:
                    self.forecast_data = None
                    messagebox.showwarning("Предупреждение", "Текущая погода загружена, но прогноз недоступен")
                
                self.display_current_weather()
                self.plot_btn.config(state=tk.NORMAL)
                self.mode_label.config(text=f"Режим: Real API - {city}", foreground="green")
                
            else:
                # Если API не работает, переключаемся на демо-данные
                messagebox.showwarning("API недоступен", "Используются демо-данные")
                self.get_demo_data()
                
        except requests.exceptions.RequestException as e:
            messagebox.showwarning("Ошибка подключения", "Используются демо-данные")
            self.get_demo_data()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {e}")
        finally:
            # Восстанавливаем кнопку
            self.get_data_btn.config(state=tk.NORMAL, text="Получить реальные данные")
    
    def get_demo_data(self):
        """Генерирует демо-данные"""
        city = self.city_entry.get().strip() or "DemoCity"
        
        # Показываем индикатор загрузки
        self.demo_btn.config(state=tk.DISABLED, text="Генерация...")
        self.root.update()
            
        try:
            self.generate_realistic_weather_data(city)
            self.display_current_weather()
            self.plot_btn.config(state=tk.NORMAL)
            self.mode_label.config(text=f"Режим: Demo Data - {city}", foreground="blue")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка генерации данных: {e}")
        finally:
            # Восстанавливаем кнопку
            self.demo_btn.config(state=tk.NORMAL, text="Демо-данные")
    
    def generate_realistic_weather_data(self, city_name):
        """Генерирует реалистичные демо-данные о погоде"""
        # Определяем страну для города
        country_code = self.get_country_code(city_name)
        
        # Базовые параметры в зависимости от "географического положения"
        if country_code in ['RU', 'UA', 'PL']:  # Восточная Европа
            base_temp = random.uniform(10, 20)
            weather_options = ['ясно', 'облачно', 'пасмурно', 'небольшой дождь', 'снег']
        elif country_code in ['GB', 'FR', 'DE', 'IT', 'ES']:  # Западная Европа
            base_temp = random.uniform(15, 25)
            weather_options = ['ясно', 'облачно', 'пасмурно', 'небольшой дождь', 'ливень']
        elif country_code in ['US']:  # Северная Америка
            base_temp = random.uniform(20, 30)
            weather_options = ['ясно', 'облачно', 'гроза', 'ливень', 'туман']
        elif country_code in ['JP', 'CN']:  # Азия
            base_temp = random.uniform(18, 28)
            weather_options = ['ясно', 'облачно', 'дождь', 'туман', 'влажно']
        else:  # По умолчанию
            base_temp = random.uniform(15, 25)
            weather_options = ['ясно', 'облачно', 'пасмурно', 'небольшой дождь']
        
        base_humidity = random.uniform(40, 80)
        base_pressure = random.uniform(1000, 1020)
        base_wind = random.uniform(1, 10)
        
        # Текущая погода
        current_time = datetime.now()
        current_hour = current_time.hour
        
        # Температура с суточными колебаниями
        temp_variation = 8 * math.sin(2 * math.pi * current_hour / 24)
        current_temp = base_temp + temp_variation
        
        self.current_weather = {
            'name': city_name,
            'main': {
                'temp': round(current_temp, 1),
                'feels_like': round(current_temp - random.uniform(1, 3), 1),
                'humidity': round(base_humidity),
                'pressure': round(base_pressure)
            },
            'weather': [{
                'description': random.choice(weather_options)
            }],
            'wind': {'speed': round(base_wind, 1)},
            'sys': {'country': country_code}
        }
        
        # Прогноз на 5 дней
        self.forecast_data = {'list': []}
        
        for i in range(40):  # 5 дней * 8 измерений в день
            forecast_time = current_time + timedelta(hours=3*i)
            hour = forecast_time.hour
            
            # Реалистичные колебания температуры
            temp_var = 8 * math.sin(2 * math.pi * hour / 24)
            temp = base_temp + temp_var + random.uniform(-2, 2) + math.sin(i/10) * 3
            
            self.forecast_data['list'].append({
                'dt': forecast_time.timestamp(),
                'main': {
                    'temp': round(temp, 1),
                    'humidity': round(max(30, min(95, base_humidity - temp_var/2 + random.uniform(-10, 10)))),
                    'pressure': round(base_pressure + random.uniform(-5, 5))
                },
                'wind': {'speed': round(max(0, base_wind + random.uniform(-3, 3)), 1)}
            })
        
    def display_current_weather(self):
        # Очищаем предыдущие данные
        for widget in self.weather_frame.winfo_children():
            widget.destroy()
            
        if not self.current_weather:
            return
            
        weather = self.current_weather
        main = weather['main']
        weather_desc = weather['weather'][0]
        
        # Получаем полное название страны
        country_code = weather.get('sys', {}).get('country', '??')
        country_names = {
            'RU': 'Россия', 'GB': 'Великобритания', 'FR': 'Франция', 'DE': 'Германия',
            'JP': 'Япония', 'US': 'США', 'CN': 'Китай', 'IT': 'Италия', 
            'ES': 'Испания', 'UA': 'Украина', 'PL': 'Польша', '??': 'Неизвестно'
        }
        country_name = country_names.get(country_code, country_code)
        
        # Отображаем информацию о погоде
        info_text = (f"📍 Город: {weather['name']}, {country_name}\n"
                    f"🌡️ Температура: {main['temp']}°C\n"
                    f"🤔 Ощущается как: {main['feels_like']}°C\n"
                    f"💧 Влажность: {main['humidity']}%\n"
                    f"📊 Давление: {main['pressure']} hPa\n"
                    f"💨 Скорость ветра: {weather.get('wind', {}).get('speed', 0)} м/с\n"
                    f"☁️ Описание: {weather_desc['description'].capitalize()}")
        
        weather_label = ttk.Label(self.weather_frame, text=info_text, justify=tk.LEFT, font=('Arial', 10))
        weather_label.grid(row=0, column=0, sticky=tk.W)
        
    def plot_data(self):
        if not self.forecast_data:
            messagebox.showwarning("Предупреждение", "Нет данных прогноза для построения графика")
            return
            
        # Очищаем предыдущий график
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        # Создаем фигуру matplotlib
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Подготавливаем данные
        dates = []
        temperatures = []
        humidities = []
        pressures = []
        wind_speeds = []
        
        for forecast in self.forecast_data['list']:
            date = datetime.fromtimestamp(forecast['dt'])
            dates.append(date)
            temperatures.append(forecast['main']['temp'])
            humidities.append(forecast['main']['humidity'])
            pressures.append(forecast['main']['pressure'])
            wind_speeds.append(forecast['wind']['speed'])
        
        chart_type = self.chart_type.get()
        city_name = self.current_weather["name"]
        
        if chart_type == "Температура":
            ax.plot(dates, temperatures, 'o-', linewidth=2, markersize=4, color='red', label='Температура')
            ax.set_ylabel('Температура (°C)', fontsize=12)
            ax.set_title(f'Прогноз температуры для {city_name}', fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        elif chart_type == "Влажность":
            ax.plot(dates, humidities, 'o-', linewidth=2, markersize=4, color='blue', label='Влажность')
            ax.set_ylabel('Влажность (%)', fontsize=12)
            ax.set_title(f'Прогноз влажности для {city_name}', fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        elif chart_type == "Давление":
            ax.plot(dates, pressures, 'o-', linewidth=2, markersize=4, color='green', label='Давление')
            ax.set_ylabel('Давление (hPa)', fontsize=12)
            ax.set_title(f'Прогноз давления для {city_name}', fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        elif chart_type == "Скорость ветра":
            ax.plot(dates, wind_speeds, 'o-', linewidth=2, markersize=4, color='orange', label='Скорость ветра')
            ax.set_ylabel('Скорость ветра (м/с)', fontsize=12)
            ax.set_title(f'Прогноз скорости ветра для {city_name}', fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        elif chart_type == "Все данные":
            # Создаем subplots для всех данных
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
            
            # Температура
            ax1.plot(dates, temperatures, 'r-', linewidth=2)
            ax1.set_ylabel('Температура (°C)')
            ax1.set_title('Температура')
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='x', rotation=45)
            
            # Влажность
            ax2.plot(dates, humidities, 'b-', linewidth=2)
            ax2.set_ylabel('Влажность (%)')
            ax2.set_title('Влажность')
            ax2.grid(True, alpha=0.3)
            ax2.tick_params(axis='x', rotation=45)
            
            # Давление
            ax3.plot(dates, pressures, 'g-', linewidth=2)
            ax3.set_ylabel('Давление (hPa)')
            ax3.set_title('Давление')
            ax3.grid(True, alpha=0.3)
            ax3.tick_params(axis='x', rotation=45)
            
            # Скорость ветра
            ax4.plot(dates, wind_speeds, 'orange', linewidth=2)
            ax4.set_ylabel('Скорость ветра (м/с)')
            ax4.set_title('Скорость ветра')
            ax4.grid(True, alpha=0.3)
            ax4.tick_params(axis='x', rotation=45)
            
            plt.suptitle(f'Прогноз погоды для {city_name}', fontsize=16, fontweight='bold')
        
        # Форматирование графика
        if chart_type != "Все данные":
            ax.set_xlabel('Дата и время', fontsize=12)
            plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        # Встраиваем график в Tkinter
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Добавляем панель навигации
        toolbar_frame = ttk.Frame(self.chart_frame)
        toolbar_frame.grid(row=1, column=0, sticky=tk.W)
        
        ttk.Button(toolbar_frame, text="Сохранить график", 
                  command=lambda: self.save_plot(fig)).pack(side=tk.LEFT, padx=5)
        
    def save_plot(self, fig):
        city_name = self.current_weather["name"]
        filename = f"weather_{city_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        fig.savefig(filename, dpi=300, bbox_inches='tight')
        messagebox.showinfo("Успех", f"График сохранен как {filename}")

def main():
    root = tk.Tk()
    app = WeatherVisualizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()