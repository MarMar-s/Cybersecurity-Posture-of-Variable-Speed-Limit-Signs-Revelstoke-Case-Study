import os
import random
import csv
import xml.etree.ElementTree as ET
from xml.dom import minidom

# ==============================
# 1. DRIVER BEHAVIOR ASSIGNMENT
# ==============================

VEHICLE_TYPE_DISTRIBUTION = [
    ("aggresive", 0.2),  
    ("normal",    0.4),
    ("cautious",  0.4),
]




def assign_vehicle_type():
    rand_val = random.random()
    cumulative_prob = 0.0
    for vtype, prob in VEHICLE_TYPE_DISTRIBUTION:
        cumulative_prob += prob
        if rand_val <= cumulative_prob:
            return vtype
    return VEHICLE_TYPE_DISTRIBUTION[-1][0]

def create_typed_route_file(base_route_file, output_route_file, csv_file, rng_seed=None):
    
    if rng_seed is not None:
        random.seed(rng_seed)

  
    if not os.path.exists(base_route_file):
        raise FileNotFoundError(f"Base route file not found: {base_route_file}")

    
    route_dir = os.path.dirname(output_route_file)
    if route_dir:
        os.makedirs(route_dir, exist_ok=True)

    csv_dir = os.path.dirname(csv_file)
    if csv_dir:
        os.makedirs(csv_dir, exist_ok=True)

    tree = ET.parse(base_route_file)
    root = tree.getroot()

    vehicle_type_assignments = []

    for vehicle in root.findall("vehicle"):
        assigned_type = assign_vehicle_type()
        vehicle.set("type", assigned_type)
        vehicle_type_assignments.append((vehicle.get("id"), assigned_type))

    
    xml_string = ET.tostring(root, encoding="utf-8")
    try:
        pretty_xml = minidom.parseString(xml_string).toprettyxml(indent="  ")
        with open(output_route_file, "w", encoding="utf-8") as f:
            f.write(pretty_xml)
    except Exception as e:
        print("Pretty print failed, falling back to raw write:", e)
        tree.write(output_route_file, encoding="UTF-8", xml_declaration=True)

    # Save mapping to CSV
    with open(csv_file, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["VehicleID", "VehicleType"])
        writer.writerows(vehicle_type_assignments)

    print(f"[driver_type_assignment] Route with types written to: {os.path.abspath(output_route_file)}")
    print(f"[driver_type_assignment] Vehicle-type mapping written to: {os.path.abspath(csv_file)}")
