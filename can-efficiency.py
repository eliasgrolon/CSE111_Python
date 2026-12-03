import math
can_data = [
    {"name": "#1 Picnic","radius_cm": 6.83,"height_cm": 10.16,"cost_usd": 0.28,},
    {"name": "#1 Tall", "radius_cm": 7.78, "height_cm": 11.91, "cost_usd": 0.43},
    {"name": "#2", "radius_cm": 8.73, "height_cm": 11.59, "cost_usd": 0.45},
    {"name": "#2.5", "radius_cm": 10.32, "height_cm": 11.91, "cost_usd": 0.61},
    {"name": "#3 Cylinder","radius_cm": 10.79,"height_cm": 17.78,"cost_usd": 0.86,},
    {"name": "#5", "radius_cm": 13.02, "height_cm": 14.29, "cost_usd": 0.83},
    {"name": "#6Z", "radius_cm": 5.40, "height_cm": 8.89, "cost_usd": 0.22},
    {"name": "#8Z short","radius_cm": 6.83,"height_cm": 7.62,"cost_usd": 0.26,},
    {"name": "#10", "radius_cm": 15.72, "height_cm": 17.78, "cost_usd": 1.53},
    {"name": "#211", "radius_cm": 6.83, "height_cm": 12.38, "cost_usd": 0.34},
    {"name": "#300", "radius_cm": 7.62, "height_cm": 11.27, "cost_usd": 0.38},
    {"name": "#303", "radius_cm": 8.10, "height_cm": 11.11, "cost_usd": 0.42},
]

def main():
    for can in can_data:
        name = can["name"]
        radius = can["radius_cm"]
        height = can["height_cm"]
        
        volume = can_volume(radius, height)
        area = can_area(radius, height)
        eff = volume / area
        
        print(f"{name} Volume= {volume:.2f}, Area= {area:.2f}, Efficiency= {eff:.2f}")
        print("--------------------------------------------------------------")

def can_volume(radius, height):
    volume = math.pi * radius**2 * height
    return volume
    
def can_area(radius, height):
    area = 2 * math.pi * radius * (radius + height)
    return area

main()