import os
import xml.etree.ElementTree as ET



def count_collisions(collision_xml_path):
    if not os.path.exists(collision_xml_path):
        return 0
    tree = ET.parse(collision_xml_path)
    root = tree.getroot()
    return len(root.findall(".//collision"))


def count_conflicts(ssm_xml_path):
    if not os.path.exists(ssm_xml_path):
        return 0

    tree = ET.parse(ssm_xml_path)
    root = tree.getroot()


    conflicts = root.findall(".//conflict")
    if conflicts:
        return len(conflicts)

    events = root.findall(".//event")
    return len(events)


def compute_deltas(ref_val, att_val):
    delta = att_val - ref_val
    if ref_val > 0:
        delta_pct = 100.0 * delta / ref_val
    else:
        delta_pct = None
    return delta, delta_pct