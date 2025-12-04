import os
import xml.etree.ElementTree as ET

import pandas as pd

from detector_helpers import edge_length, add_detectors, place_detectors
from driver_type_assignement import create_typed_route_file
from make_cfg import make_run_cfg
from run_simulation import run_simulation
from conflict_counting import count_collisions, compute_deltas, count_conflicts



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# SUMO inputs 
INPUTS_DIR = os.path.join(BASE_DIR, "inputs")

# Base input files
BASE_NET_FILE   = os.path.join(INPUTS_DIR, "revelstoke-v4_with_light.net.xml")
BASE_ROUTE_FILE = os.path.join(INPUTS_DIR, "Traffic_1_Sep2023_v2_wv4.rou.xml")
BASE_CFG_FILE   = os.path.join(INPUTS_DIR, "Scenario.sumocfg")

BASE_VSL_REF    = os.path.join(INPUTS_DIR, "VS_synthetic_v2_wv2_sorted.add.xml")
BASE_VSL_ATTACK = os.path.join(INPUTS_DIR, "VS_synthetic_v2_wv2_sorted_attack.add.xml")

VISIBILITY_TABLE_CSV = os.path.join(INPUTS_DIR, "visibility_table.csv")
DIST_DATA_CSV        = os.path.join(INPUTS_DIR, "dist_data.csv")

DETECTORS_ADD_GLOBAL = os.path.join(INPUTS_DIR, "detectors.add.xml")

# Number of repetitions
N_ASSIGNMENTS = 1
N_SEEDS       = 10

RESULTS_CSV   = os.path.join(BASE_DIR, "robustness_results.csv")

SUMO_BINARY = "sumo"



# Read visibility & distance data
visibility_table = pd.read_csv(VISIBILITY_TABLE_CSV)
dist_data        = pd.read_csv(DIST_DATA_CSV)
dist_data_sorted = dist_data.sort_values(by='cumulative')

# EB / WB routes 
EB_edges = "184961611#0 184961611#1 364401150 364401129 -626834470 135670433 135670433.1176 135670418 135670408 548066837 548066840 548066838 135670427 135670414 231133081 231133153 231133153.372 231133096 231133146 135670419 135670429 135670429.280 135670435 135670425 135670425.695 367891741 367891773 135670412 135670413 808135753 808135753.46 479502663 479502662 479502662.176 165410697 165410706 165410694 165410694.1175 122573803 122573801 122574741 501467194 501467194.169 122574742 122574735 183335775 269760725 582491556 582491555 5824915550 501467187 582491546 582491548 626858418"
WB_edges = "-626858418 -582491548 -582491546 -501467187 -582491555 -582491555.641 -582491556 -269760725 122574739 501467188 122574743 122574736 122574736.113 501467191 -122573801 -122573803 -165410694 -1654106940 -165410706 -165410697 -479502662 -4795026620 -479502663 -808135753 -8081357530 -135670413 -135670412 -367891773 -367891741 -135670425 -1356704250 -135670435 -135670429 -1356704290 -135670419 -231133146 -231133096 -231133153 -2311331530 -231133081 -135670414 -135670427 -548066838 -548066840 -548066837 -135670408 -135670418 -135670433 -1356704330 626834470 852581953#0 852581953#1 852581953#2 135670436 852252714#0 852252714#1 852252714#3"




def main():
   
    detectors_add_global = DETECTORS_ADD_GLOBAL  

    edge_length_EB = edge_length(BASE_NET_FILE, EB_edges, EB=True)
    edge_length_WB = edge_length(BASE_NET_FILE, WB_edges, EB=False)

    first_edge_id, first_detector_pos, last_edge_id, last_detector_pos = place_detectors(
        edge_length_EB, edge_length_WB, dist_data_sorted, EB=False  
    )

    first_det_ids, last_det_ids = add_detectors(
        detectors_add_global,
        first_detector_pos,
        first_edge_id,
        last_detector_pos,
        last_edge_id,
        edge_length_EB,
        edge_length_WB,
        EB=False
    )

    all_results = []

    for assignment_idx in range(1, N_ASSIGNMENTS + 1):
        # Driver-assignment scenario folder
        scenario_folder = os.path.join(INPUTS_DIR, f"assignment_{assignment_idx:02d}")
        os.makedirs(scenario_folder, exist_ok=True)

        # CREATE TYPED ROUTE FILE
        typed_route_file = os.path.join(scenario_folder, "Traffic_1_Sep2023_v2_wv4_types.rou.xml")
        types_csv        = os.path.join(scenario_folder, "vehicle_types_assignment.csv")

        create_typed_route_file(
            base_route_file=BASE_ROUTE_FILE,
            output_route_file=typed_route_file,
            csv_file=types_csv,
            rng_seed=assignment_idx  
        )

        # Loop over seeds 
        for seed in range(1000, 1000+ N_SEEDS + 1):
            ref_cfg_file = os.path.join(scenario_folder, f"ref_seed{seed:03d}.sumocfg")
            att_cfg_file = os.path.join(scenario_folder, f"att_seed{seed:03d}.sumocfg")

            ref_collision_xml = os.path.join(scenario_folder, f"collision_ref_seed{seed:03d}.xml")
            att_collision_xml = os.path.join(scenario_folder, f"collision_att_seed{seed:03d}.xml")
            ref_ssm_xml       = os.path.join(scenario_folder, f"ssm_ref_seed{seed:03d}.xml")
            att_ssm_xml       = os.path.join(scenario_folder, f"ssm_att_seed{seed:03d}.xml")

            # additional files: VSL + detectors
            add_files_ref    = f"{BASE_VSL_REF},{DETECTORS_ADD_GLOBAL}"
            add_files_attack = f"{BASE_VSL_ATTACK},{DETECTORS_ADD_GLOBAL}"

            # Create cfgs for reference & attack
            make_run_cfg(
                base_cfg_file=BASE_CFG_FILE,
                output_cfg_file=ref_cfg_file,
                net_file_path=BASE_NET_FILE,
                route_file_path=typed_route_file,
                additional_files_value=add_files_ref,
                collision_output_path=ref_collision_xml,
                ssm_output_path=ref_ssm_xml,
                seed=seed
            )

            make_run_cfg(
                base_cfg_file=BASE_CFG_FILE,
                output_cfg_file=att_cfg_file,
                net_file_path=BASE_NET_FILE,
                route_file_path=typed_route_file,
                additional_files_value=add_files_attack,
                collision_output_path=att_collision_xml,
                ssm_output_path=att_ssm_xml,
                seed=seed
            )

            # RUN REFERENCE
            run_simulation(
                EB_edges=EB_edges,
                WB_edges=WB_edges,
                cfg_file=ref_cfg_file,
                first_det_ids=first_det_ids,
                last_det_ids=last_det_ids,
                dist_data_sorted=dist_data_sorted,
                visibility_table=visibility_table,
                EB=False,
                seed=seed
            )

            # RUN ATTACK
            run_simulation(
                EB_edges=EB_edges,
                WB_edges=WB_edges,
                cfg_file=att_cfg_file,
                first_det_ids=first_det_ids,
                last_det_ids=last_det_ids,
                dist_data_sorted=dist_data_sorted,
                visibility_table=visibility_table,
                EB=False,
                seed=seed
            )

            # ANALYSE RESULTS 
            ref_collisions = count_collisions(ref_collision_xml)
            att_collisions = count_collisions(att_collision_xml)

            ref_conflicts  = count_conflicts(ref_ssm_xml)
            att_conflicts  = count_conflicts(att_ssm_xml)

            conf_delta, conf_delta_pct = compute_deltas(ref_conflicts, att_conflicts)
            coll_delta, coll_delta_pct = compute_deltas(ref_collisions, att_collisions)

            row = {
                "assignment": assignment_idx,
                "seed": seed,
                "ref_conflicts": ref_conflicts,
                "att_conflicts": att_conflicts,
                "conflict_delta": conf_delta,
                "conflict_delta_pct": conf_delta_pct,
                "ref_collisions": ref_collisions,
                "att_collisions": att_collisions,
                "collision_delta": coll_delta,
                "collision_delta_pct": coll_delta_pct,
            }
            all_results.append(row)

           
            pd.DataFrame(all_results).to_csv(RESULTS_CSV, index=False)
            print(f"Finished assignment {assignment_idx}, seed {seed}")


    pd.DataFrame(all_results).to_csv(RESULTS_CSV, index=False)
    print("Finished. Results saved to:", RESULTS_CSV)


if __name__ == "__main__":
    main()
