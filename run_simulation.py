#import traci
import libsumo as traci



def run_simulation(EB_edges, WB_edges, cfg_file,
                   first_det_ids, last_det_ids,
                   dist_data_sorted, visibility_table,
                   EB, seed):

    if EB:
        edges = EB_edges
    else:
        edges = WB_edges

    """if 'SUMO_HOME' in os.environ:
        tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
        sys.path.append(tools)
    else:
        sys.exit("please declare environment variable 'SUMO_HOME'")"""
    

    #sumoCmd = ["sumo", "-c", cfg_file, "--start", "--seed", str(seed)]
    sumoCmd = ["sumo", "-c", cfg_file, "--seed", str(seed)]


    traci.start(sumoCmd)

  

    step = 0
    veh_list = []

    while step <= 86400:

        # TL program logic
        if step > 57600:
            try:
                traci.trafficlight.setProgram('SV_4', 'off')
            except traci.TraCIEdgeNotFound:
                pass

        # Detectors to detect vehicles entering the low visiblity zone
        for detector in first_det_ids:
            new_veh_list = traci.inductionloop.getIntervalVehicleIDs(detector)

            if new_veh_list:
                if isinstance(new_veh_list, tuple):
                    new_veh_list = list(new_veh_list)
                for veh in new_veh_list:
                    veh_list.append(veh)

        for detector in last_det_ids:
            exited_veh_list = traci.inductionloop.getIntervalVehicleIDs(detector)

            if exited_veh_list:
                if isinstance(exited_veh_list, tuple):
                    exited_veh_list = list(exited_veh_list)

                for vehicle in exited_veh_list:
                    traci.vehicle.setParameter(vehicle, "carFollowModel.ignoreIDs", "")
                veh_list = [veh for veh in veh_list if veh not in exited_veh_list]

        colided_veh = traci.simulation.getCollidingVehiclesIDList()
        veh_list = [veh for veh in veh_list if veh not in colided_veh]

        for vehicle in veh_list:
            if EB:
                vehicle_pos = abs(traci.vehicle.getDrivingDistance(vehicle, edges.split()[1], 0, laneIndex=0))
                vis_ref_after = dist_data_sorted.loc[dist_data_sorted['cumulative'] >= vehicle_pos, 'OID_TARGET'].iloc[0]
                vis_ref = vis_ref_after - 1
            else:
                vehicle_pos = abs(traci.vehicle.getDrivingDistance(vehicle, edges.split()[-1], 0, laneIndex=0))
                vis_ref = dist_data_sorted.loc[dist_data_sorted['cumulative'] >= vehicle_pos, 'OID_TARGET'].iloc[0]
                vis_ref_after = vis_ref - 1

            if (EB and vis_ref != 0) or (not EB and vis_ref != 'NaN'):
                vis_ref_pos = dist_data_sorted.loc[dist_data_sorted['OID_TARGET'] == vis_ref, 'cumulative'].iloc[0]
                vis_ref_vis = visibility_table.loc[visibility_table['point'] == vis_ref, 'max_visibility_distance'].iloc[0]

                try:
                    vis_ref_after_vis = visibility_table.loc[visibility_table['point'] == vis_ref_after,
                                                             'max_visibility_distance'].iloc[0]
                    vis_ref_after_pos = dist_data_sorted.loc[dist_data_sorted['OID_TARGET'] == vis_ref_after,
                                                             'cumulative'].iloc[0]
                except Exception:
                    vis_ref_after_vis = 'NaN'
                    vis_ref_after_pos = 'NaN'

                if vis_ref_vis != 'NaN':
                    try:
                        veh_vis = (
                            abs(vehicle_pos - vis_ref_pos) * vis_ref_after_vis +
                            abs(vehicle_pos - vis_ref_after_pos) * vis_ref_vis
                        ) / abs(vis_ref_after_pos - vis_ref_pos)
                    except Exception:
                        veh_vis = vis_ref_vis

                    traci.vehicle.setParameter(vehicle, "carFollowModel.ignoreIDs", "")
                    lead = traci.vehicle.getLeader(vehID=vehicle)

                    if lead:
                        leader = lead[0]
                        dist_leader = lead[1]

                        if dist_leader > veh_vis:
                            traci.vehicle.setParameter(vehicle, "carFollowModel.ignoreIDs", leader)

        traci.simulationStep()
        step += 1

    traci.close()
