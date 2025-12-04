import os
import xml.etree.ElementTree as ET




BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def to_xml_path(path: str) -> str:
  
    return os.path.abspath(path).replace("\\", "/")



def make_run_cfg(base_cfg_file,
                 output_cfg_file,
                 net_file_path,
                 route_file_path,
                 additional_files_value,
                 collision_output_path,
                 ssm_output_path,
                 seed=None):
    
    #Creates a cfg for one run (scenario + seed)
    tree = ET.parse(base_cfg_file)
    root = tree.getroot()


    net_xml  = to_xml_path(net_file_path)
    rou_xml  = to_xml_path(route_file_path)
    coll_xml = to_xml_path(collision_output_path)
    ssm_xml  = to_xml_path(ssm_output_path)

    
    add_parts = [p.strip() for p in additional_files_value.split(",") if p.strip()]
    add_xml   = ",".join(to_xml_path(p) for p in add_parts)

    # input
    input_elem = root.find("input")
    if input_elem is None:
        input_elem = ET.SubElement(root, "input")

    net_elem = input_elem.find("net-file")
    if net_elem is None:
        net_elem = ET.SubElement(input_elem, "net-file")
    net_elem.set("value", net_xml)

    route_elem = input_elem.find("route-files")
    if route_elem is None:
        route_elem = ET.SubElement(input_elem, "route-files")
    route_elem.set("value", rou_xml)

    add_elem = input_elem.find("additional-files")
    if add_elem is None:
        add_elem = ET.SubElement(input_elem, "additional-files")
    add_elem.set("value", add_xml)

    # output
    out_elem = root.find("output")
    if out_elem is None:
        out_elem = ET.SubElement(root, "output")

    coll_elem = out_elem.find("collision-output")
    if coll_elem is None:
        coll_elem = ET.SubElement(out_elem, "collision-output")
    coll_elem.set("value", coll_xml)

    # ssmdevice
    ssm_elem = root.find("ssmdevice")
    if ssm_elem is None:
        ssm_elem = ET.SubElement(root, "ssmdevice")

    ssm_file_elem = ssm_elem.find("device.ssm.file")
    if ssm_file_elem is None:
        ssm_file_elem = ET.SubElement(ssm_elem, "device.ssm.file")
    ssm_file_elem.set("value", ssm_xml)

    # random seed 
    if seed is not None:
        rand_elem = root.find("random_number")
        if rand_elem is None:
            rand_elem = ET.SubElement(root, "random_number")
        seed_elem = rand_elem.find("seed")
        if seed_elem is None:
            seed_elem = ET.SubElement(rand_elem, "seed")
        seed_elem.set("value", str(seed))

    tree.write(output_cfg_file, encoding="UTF-8", xml_declaration=True)
