import math

#CREDIT: Formula student
#Function that calculate velocity and brake temperaturs. the functions in input have only the waypoints of Monza Circuit

def menger_curvature(prev, curr, next):
    # k = fabs(2*((x2-x1)*(y3-y1)-(y2-y1)*(x3-x1))) / sqrt( ((x2-x1)**2+(y2-y1)**2) * ((x3-x2)**2+(y3-y2)**2) * ((x1-x3)**2+(y1-y3)**2) )
    k = abs(2 * ((curr[0] - prev[0]) * (next[1] - prev[1]) - (curr[1] - prev[1]) * (next[0] - prev[0]))) / \
        (math.sqrt((pow(curr[0] - prev[0], 2) + pow(curr[1] - prev[1], 2)) *
                   (pow(next[0] - curr[0], 2) + pow(next[1] - curr[1], 2)) *
                   (pow(prev[0] - next[0], 2) + pow(prev[1] - next[1], 2))) + 1e-6)
    return k


def polyeval_target_velocity(radius, velocity_coeffs):
    result = 0.0
    for i in range(len(velocity_coeffs)):
        result += velocity_coeffs[i] * pow(radius, i)
    return result

velocity_coeffs = [0.5051, 1.063, -0.02495, 0.0003832, -3.251e-6, 1.494e-8, -3.511e-11, 3.32e-14]
def calculate_velocity_targets(waypoints, target_speed_weight=0.5, max_speed=350, min_speed=0,
                               k_smooth=0.1):
    n_waypoints = len(waypoints)
    velocity_targets = []
    smoothed_speed = 0

    for i in range(n_waypoints):
        prev = waypoints[(i - 1) % n_waypoints]
        curr = waypoints[i % n_waypoints]
        next = waypoints[(i + 1) % n_waypoints]

        radius = 1 / menger_curvature(prev, curr, next)
        radius = min(100, radius)
        velocity_target = polyeval_target_velocity(radius, velocity_coeffs) * target_speed_weight
        smoothed_speed = smoothed_speed * (1 - k_smooth) + velocity_target * k_smooth
        velocity_target = smoothed_speed
        velocity_target = min(max_speed, max(min_speed, velocity_target))

        if math.isnan(velocity_target):
            velocity_target = min_speed

        velocity_targets.append(velocity_target)

    return velocity_targets

def map_value(value, original_min, original_max, new_min, new_max):
    # Calcola la nuova posizione del valore nell'intervallo originale
    scaled_value = (value - original_min) / (original_max - original_min)
    # Mappa il valore scalato al nuovo intervallo
    new_value = scaled_value * (new_max - new_min) + new_min
    return new_value
def brake_temps(vel):

    brake_temp = []
    brake = 200
    for j in range(2):
        for i in range(len(vel)):
            prev_vel = vel[i - 1]
            curr_vel = vel[i]
            diff = curr_vel - prev_vel
            if diff < 0:
                brake += -0.35 * diff
                if j == 1:
                    brake_temp.append(brake)
            else:
                brake += -0.1 * diff
                if j == 1:
                    brake_temp.append(brake)
            #print(f'vel diff: {diff} -> brake temp: {brake_temp[-1]}')
    return brake_temp


import gpxpy
import gpxpy.gpx

import os
gpx_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gpxfile", "monza.gpx")
def waypoint_speed():
    try:
        gpx_file = open(gpx_file_path, 'r')
        gpx = gpxpy.parse(gpx_file)
        tracks = gpx.tracks
        waypoints = gpx.waypoints
        w = [(waypoints[i].latitude, waypoints[i].longitude)for i in range(len(waypoints))]

    except Exception as err:
        print(f'Error reading target GPX File: {err}')

    velocity_targets = calculate_velocity_targets(w)
    minimo, maximo = min(velocity_targets), max(velocity_targets)
    vel = []
    for i, velocity in enumerate(velocity_targets):

        v = map_value(velocity, minimo, maximo, 80, 350)
        vel.append(v)
        #print(f"Waypoint {i + 1}: {v} km/h")

    return vel


#brake_temps(test())

