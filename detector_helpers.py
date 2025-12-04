import xml.etree.ElementTree as ET

import pandas as pd




def edge_length(network_file, edges, EB):
    tree = ET.parse(network_file)
    root = tree.getroot()

    edge_list = edges.split()
    edges_data = {'edge_id': [], 'length': [], 'num_lanes': []}

    for edge in root.findall('edge'):
        edge_id = edge.get('id')
        if edge_id in edge_list:
            length = float(edge.find('lane').get('length'))
            num_lanes = len(edge.findall('lane'))
            edges_data['edge_id'].append(edge_id)
            edges_data['length'].append(length)
            edges_data['num_lanes'].append(num_lanes)

    edges_df = pd.DataFrame(edges_data)
    edges_df = edges_df.set_index('edge_id').reindex(edge_list).reset_index()

    if not EB:
        edges_df = edges_df[::-1]

    edges_df['cumulative_length'] = edges_df['length'].cumsum()
    return edges_df


def place_detectors(edge_length_EB, edge_length_WB, dist_data_sorted, EB):
    if EB:
        first_row = dist_data_sorted.iloc[0]
        last_row = dist_data_sorted.iloc[-1]
        edge_length_df = edge_length_EB
    else:
        first_row = dist_data_sorted.iloc[-1]
        last_row = dist_data_sorted.iloc[0]
        edge_length_df = edge_length_WB

    first_distance = first_row['cumulative']
    last_distance  = last_row['cumulative']

    prev__first_index = None
    for index, row in edge_length_df.iterrows():
        if row['cumulative_length'] >= first_distance:
            first_edge_id = row['edge_id']
            first_edge_index = index
            break
        prev__first_index = index

    prev__last_index = None
    for index, row in edge_length_df.iterrows():
        if row['cumulative_length'] >= last_distance:
            last_edge_id = row['edge_id']
            last_edge_index = index
            break
        prev__last_index = index

    if EB:
        first_detector_pos = first_distance - edge_length_df.loc[prev__first_index, 'cumulative_length']
        last_detector_pos  = last_distance  - edge_length_df.loc[prev__last_index,  'cumulative_length']
    else:
        first_detector_pos = edge_length_df.loc[first_edge_index, 'cumulative_length'] - first_distance
        last_detector_pos  = edge_length_df.loc[last_edge_index,  'cumulative_length'] - last_distance

    return first_edge_id, first_detector_pos, last_edge_id, last_detector_pos


def add_detectors(additional_file_path, first_detector_pos, first_edge_id,
                  last_detector_pos, last_edge_id, edge_length_EB,
                  edge_length_WB, EB):
    detectors = []
    first_det_ids = []
    last_det_ids  = []

    if EB:
        edge_length_df = edge_length_EB
    else:
        edge_length_df = edge_length_WB

    for edge_id in [first_edge_id, last_edge_id]:
        num_lanes = edge_length_df.loc[edge_length_df['edge_id'] == edge_id, 'num_lanes'].values[0]

        for lane_index in range(num_lanes):
            lane_id = f"{edge_id}_{lane_index}"
            if edge_id == first_edge_id:
                pos = first_detector_pos
                first_det_ids.append(lane_id)
            else:
                pos = last_detector_pos
                last_det_ids.append(lane_id)

            detector = f'<inductionLoop id="{lane_id}" lane="{lane_id}" pos="{pos}" period="1" file="detector_results.xml"/>'
            detectors.append(detector)

    detectors_str = '\n'.join(detectors)

    with open(additional_file_path, 'w') as f:
        f.write('<additional>\n')
        f.write(detectors_str)
        f.write('\n</additional>')

    return first_det_ids, last_det_ids

