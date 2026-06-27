import os
import random
import sqlite3
import pandas as pd
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

# =================================================================
# CORE DOMAIN MODELS
# =================================================================

class ClimateArmorCity:
    def __init__(self, name, population, armor_rating, flood_v, drought_v, heat_v, wildfire_v, sea_v, solar_inv, green_infra=0.3, early_warning=0.4, evacuation=0.2, water_policy=0.3):
        self.name = name
        self.population = population
        self.armor_rating = armor_rating  # 0-100
        self.flood_v = flood_v  # 0-1
        self.drought_v = drought_v  # 0-1
        self.heat_v = heat_v  # 0-1
        self.wildfire_v = wildfire_v  # 0-1
        self.sea_v = sea_v  # 0-1
        self.solar_inv = solar_inv
        # New Defense Strategies
        self.green_infra = green_infra
        self.early_warning = early_warning
        self.evacuation = evacuation
        self.water_policy = water_policy

class MonteCarloEngine:
    @staticmethod
    def simulate(city, trials=2000, days=365):
        """
        Vectorized Monte Carlo simulation using NumPy
        """
        # Base event chance: 6% per day
        event_prob = 0.06        
        survival_counts = np.zeros(days)
        total_damage = 0
        hazard_hits = {"flood": 0, "drought": 0, "heatwave": 0, "wildfire": 0, "sea_level": 0}     
        for _ in range(trials):
            current_armor = city.armor_rating
            destroyed = False
            for d in range(days):
                if destroyed:
                    continue
                if random.random() < event_prob:
                    hazard_type = random.random()
                    damage = 0
                    event_name = "flood"
                    if hazard_type < 0.25:
                        damage = random.uniform(5, 20) * city.flood_v
                        hazard_hits["flood"] += 1
                        event_name = "flood"
                    elif hazard_type < 0.45:
                        damage = random.uniform(5, 15) * city.drought_v
                        hazard_hits["drought"] += 1
                        event_name = "drought"
                    elif hazard_type < 0.65:
                        damage = random.uniform(5, 10) * city.heat_v
                        hazard_hits["heatwave"] += 1
                        event_name = "heatwave"
                    elif hazard_type < 0.85:
                        damage = random.uniform(5, 25) * city.wildfire_v
                        hazard_hits["wildfire"] += 1
                        event_name = "wildfire"
                    else:
                        # Sea level rise is cumulative
                        damage = random.uniform(5, 30) * city.sea_v * (d / days)
                        hazard_hits["sea_level"] += 1
                        event_name = "sea_level"
                    # Apply Defense Strategies
                    strategy_mitigation = 0
                    # 1. Early Warning Systems (Global reduction)
                    strategy_mitigation += city.early_warning * 0.15
                    # 2. Specific Strategies
                    if event_name == "flood":
                        strategy_mitigation += city.green_infra * 0.2
                        strategy_mitigation += city.evacuation * 0.1
                    elif event_name == "heatwave":
                        strategy_mitigation += city.green_infra * 0.25
                    elif event_name == "wildfire":
                        strategy_mitigation += city.evacuation * 0.2
                    elif event_name == "drought":
                        strategy_mitigation += city.water_policy * 0.3
                    # Armor mitigation logic
                    armor_mitigation = current_armor / 100
                    total_mitigation = min(0.9, armor_mitigation + strategy_mitigation)
                    mitigated_damage = damage * (1 - total_mitigation)
                    current_armor -= mitigated_damage
                    total_damage += mitigated_damage
                if current_armor <= 0:
                    destroyed = True
                else:
                    survival_counts[d] += 1
        survival_rate = (survival_counts[-1] / trials) * 100
        avg_damage = total_damage / trials
        return {
            "survival_rate": survival_rate,
            "avg_damage": avg_damage,
            "hazard_breakdown": hazard_hits,
            "daily_survival": (survival_counts / trials) * 100
        }
class SolarROIOptimizer:
    @staticmethod
    def calculate(investment):
        multiplier = 3.2
        annual_savings = investment * 0.15
        total_return = investment * multiplier
        payback_period = investment / annual_savings if annual_savings > 0 else 0
        return {
            "multiplier": multiplier,
            "annual_savings": annual_savings,
            "total_return": total_return,
            "payback_period": payback_period
        }

# =================================================================
# PERSISTENCE LAYER
# =================================================================

class CityDatabase:
    def __init__(self, db_name="climate_armor.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_table()
    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                population INTEGER,
                armor_rating REAL,
                flood_v REAL,
                drought_v REAL,
                heat_v REAL,
                wildfire_v REAL,
                sea_v REAL,
                solar_inv REAL,
                green_infra REAL,
                early_warning REAL,
                evacuation REAL,
                water_policy REAL
            )
        ''')
        self.conn.commit()
    def add_city(self, city):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO cities (name, population, armor_rating, flood_v, drought_v, heat_v, wildfire_v, sea_v, solar_inv, green_infra, early_warning, evacuation, water_policy)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (city.name, city.population, city.armor_rating, city.flood_v, city.drought_v, city.heat_v, city.wildfire_v, city.sea_v, city.solar_inv, city.green_infra, city.early_warning, city.evacuation, city.water_policy))
        self.conn.commit()
    def get_all_cities(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM cities')
        return cursor.fetchall()
    def delete_city(self, city_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM cities WHERE id = ?', (city_id,))
        self.conn.commit()

# =================================================================
# GUI IMPLEMENTATION (Tkinter)
# =================================================================

class ClimateArmorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Climate Armor 360 - Multi-Hazard Simulator")
        self.root.geometry("1000x700")
        self.db = CityDatabase()
        self.setup_ui()
    def setup_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        # Tabs
        self.tab_forge = ttk.Frame(self.notebook)
        self.tab_lab = ttk.Frame(self.notebook)
        self.tab_intel = ttk.Frame(self.notebook)
        self.tab_solar = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_forge, text="🏭 City Forge")
        self.notebook.add(self.tab_lab, text="⚔️ Armor Lab")
        self.notebook.add(self.tab_intel, text="📊 Intel Dashboard")
        self.notebook.add(self.tab_solar, text="☀️ Solar Optimizer")
        self.setup_forge()
        self.setup_lab()
        self.setup_intel()
        self.setup_solar()
    def setup_forge(self):
        frame = ttk.LabelFrame(self.tab_forge, text="Create New City")
        frame.pack(padx=20, pady=20, fill='x')
        labels = [
            "City Name:", 
            "Population:", 
            "Armor Rating (0-100):", 
            "Solar Inv ($):",
            "Flood Vulnerability (0-1):",
            "Drought Vulnerability (0-1):",
            "Heatwave Vulnerability (0-1):",
            "Wildfire Vulnerability (0-1):",
            "Sea-Level Vulnerability (0-1):",
            "Green Infrastructure (0-1):",
            "Early Warning Systems (0-1):",
            "Evacuation Plans (0-1):",
            "Water Policy (0-1):"
        ]
        self.entries = {}
        for i, label in enumerate(labels):
            ttk.Label(frame, text=label).grid(row=i, column=0, padx=5, pady=5, sticky='w')
            entry = ttk.Entry(frame)
            # Set default values
            if "Vulnerability" in label:
                entry.insert(0, "0.5")
            elif "Infrastructure" in label:
                entry.insert(0, "0.3")
            elif "Warning" in label:
                entry.insert(0, "0.4")
            elif "Evacuation" in label:
                entry.insert(0, "0.2")
            elif "Water Policy" in label:
                entry.insert(0, "0.3")
            elif "Population" in label:
                entry.insert(0, "1000000")
            elif "Armor" in label:
                entry.insert(0, "50")
            elif "Solar" in label:
                entry.insert(0, "500000")
            entry.grid(row=i, column=1, padx=5, pady=5, sticky='ew')
            self.entries[label] = entry
        ttk.Button(frame, text="Forge City", command=self.save_city).grid(row=len(labels), column=0, columnspan=2, pady=10)
        # City List
        self.tree = ttk.Treeview(self.tab_forge, columns=("ID", "Name", "Pop", "Armor"), show='headings')
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Pop", text="Population")
        self.tree.heading("Armor", text="Armor")
        self.tree.pack(padx=20, pady=10, fill='both', expand=True)
        self.refresh_city_list()
    def save_city(self):
        try:
            name = self.entries["City Name:"].get()
            pop = int(self.entries["Population:"].get())
            armor = float(self.entries["Armor Rating (0-100):"].get())
            solar = float(self.entries["Solar Inv ($):"].get())
            flood = float(self.entries["Flood Vulnerability (0-1):"].get())
            drought = float(self.entries["Drought Vulnerability (0-1):"].get())
            heat = float(self.entries["Heatwave Vulnerability (0-1):"].get())
            wildfire = float(self.entries["Wildfire Vulnerability (0-1):"].get())
            sea = float(self.entries["Sea-Level Vulnerability (0-1):"].get())
            green = float(self.entries["Green Infrastructure (0-1):"].get())
            warning = float(self.entries["Early Warning Systems (0-1):"].get())
            evac = float(self.entries["Evacuation Plans (0-1):"].get())
            water = float(self.entries["Water Policy (0-1):"].get())
            city = ClimateArmorCity(name, pop, armor, flood, drought, heat, wildfire, sea, solar, green, warning, evac, water)
            self.db.add_city(city)
            messagebox.showinfo("Success", f"City {name} forged successfully!")
            self.refresh_city_list()
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
    def refresh_city_list(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in self.db.get_all_cities():
            self.tree.insert("", "end", values=(row[0], row[1], row[2], row[3]))
    def setup_lab(self):
        ttk.Label(self.tab_lab, text="Select a city to run Monte Carlo Simulation", font=("Arial", 12, "bold")).pack(pady=20)
        self.btn_run = ttk.Button(self.tab_lab, text="Run 2,000 Trial Simulation", command=self.run_sim)
        self.btn_run.pack(pady=10)
        self.progress = ttk.Progressbar(self.tab_lab, orient='horizontal', length=400, mode='determinate')
        self.progress.pack(pady=20)
    def run_sim(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a city from the Forge tab first.")
            return
        values = self.tree.item(selected[0])['values']
        # Fetch full city data from DB
        cities = self.db.get_all_cities()
        city_data = next(c for c in cities if c[0] == values[0])
        city = ClimateArmorCity(
            city_data[1], city_data[2], city_data[3], 
            city_data[4], city_data[5], city_data[6], city_data[7], city_data[8], city_data[9],
            city_data[10], city_data[11], city_data[12], city_data[13]
        )
        self.progress['value'] = 0
        self.root.update_idletasks()
        results = MonteCarloEngine.simulate(city)
        self.progress['value'] = 100
        messagebox.showinfo("Simulation Complete", f"Survival Rate: {results['survival_rate']:.1f}%")
        self.last_results = results
        self.update_intel_charts()
    def setup_intel(self):
        self.intel_frame = ttk.Frame(self.tab_intel)
        self.intel_frame.pack(expand=True, fill='both')
        ttk.Label(self.intel_frame, text="Run a simulation to see the Intel Dashboard").pack(pady=50)
    def update_intel_charts(self):
        for widget in self.intel_frame.winfo_children():
            widget.destroy()
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
        # Chart 1: Survival Curve
        ax1.plot(self.last_results['daily_survival'], color='blue')
        ax1.set_title("Survival Probability Over 365 Days")
        ax1.set_ylim(0, 105)
        # Chart 2: Hazard Pie
        labels = self.last_results['hazard_breakdown'].keys()
        sizes = self.last_results['hazard_breakdown'].values()
        ax2.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
        ax2.set_title("Hazard Distribution")
        canvas = FigureCanvasTkAgg(fig, master=self.intel_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)
    def setup_solar(self):
        ttk.Label(self.tab_solar, text="Solar ROI Optimizer", font=("Arial", 16, "bold")).pack(pady=20)
        ttk.Label(self.tab_solar, text="Investment Amount ($):").pack()
        self.solar_entry = ttk.Entry(self.tab_solar)
        self.solar_entry.insert(0, "500000")
        self.solar_entry.pack(pady=5)
        ttk.Button(self.tab_solar, text="Calculate ROI", command=self.calc_solar).pack(pady=10)
        self.solar_res_label = ttk.Label(self.tab_solar, text="", font=("Courier", 10))
        self.solar_res_label.pack(pady=20)
    def calc_solar(self):
        try:
            inv = float(self.solar_entry.get())
            res = SolarROIOptimizer.calculate(inv)
            text = f"ROI Multiplier: {res['multiplier']}x\n"
            text += f"Annual Savings: ${res['annual_savings']:,.2f}\n"
            text += f"Total 15yr Return: ${res['total_return']:,.2f}\n"
            text += f"Payback Period: {res['payback_period']:.1f} years"
            self.solar_res_label.config(text=text)
        except:
            messagebox.showerror("Error", "Invalid investment amount")
if __name__ == "__main__":
    root = tk.Tk()
    app = ClimateArmorApp(root)
    root.mainloop()