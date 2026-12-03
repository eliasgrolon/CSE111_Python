"""
Author: Rolón Elías

Purpose: Develop a program where the user input the width of a tire, the system calculate the volume and save the data in a file text.
"""

import math
import datetime

current_date = datetime.date.today()

tire_width = float(input("Enter the width of the tire in mm: "))
tire_ratio = float(input("Enter the aspect ratio of the tire: "))
tire_diameter = float(input("Enter the diameter of the wheel in inches: "))

tire_volume = math.pi * tire_width**2 * tire_ratio * (tire_width * tire_ratio + 2540 * tire_diameter) / 10000000000


print(f"The approximate volume is {tire_volume:.2f} liters")

with open("volumes.txt", "a") as file:
    file.write(f"{current_date}, Tire width: {tire_width}, Tire ratio: {tire_ratio}, Tire diameter: {tire_diameter}, Tire volume: {tire_volume:.2f} \n")