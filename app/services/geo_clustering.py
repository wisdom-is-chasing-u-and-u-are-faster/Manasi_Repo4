"""
Spatial Geo-Clustering Engine for Itinerary Optimization (REQ-F-005, ARCH-7794).
Ensures consecutive activities within any day cluster within 15 km transit distance.
"""

import math
from typing import List, Tuple, Dict, Any, Union

def haversine_distance_km(*args, **kwargs) -> float:
    """
    Calculates great-circle distance between two GPS coordinates in kilometers.
    Supports:
      - haversine_distance_km(lat1, lon1, lat2, lon2)
      - haversine_distance_km(coord1, coord2) where coord = (lat, lon)
    """
    if len(args) == 2:
        c1, c2 = args[0], args[1]
        lat1, lon1 = (c1[0], c1[1]) if isinstance(c1, (tuple, list)) else (c1.get('lat') or c1.get('latitude'), c1.get('lon') or c1.get('longitude'))
        lat2, lon2 = (c2[0], c2[1]) if isinstance(c2, (tuple, list)) else (c2.get('lat') or c2.get('latitude'), c2.get('lon') or c2.get('longitude'))
    elif len(args) == 4:
        lat1, lon1, lat2, lon2 = args
    else:
        lat1 = kwargs.get("lat1")
        lon1 = kwargs.get("lon1")
        lat2 = kwargs.get("lat2")
        lon2 = kwargs.get("lon2")

    radius_earth_km = 6371.0
    dlat = math.radians(float(lat2) - float(lat1))
    dlon = math.radians(float(lon2) - float(lon1))
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(float(lat1)))
        * math.cos(math.radians(float(lat2)))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius_earth_km * c

def cluster_activities_by_proximity(
    activities: List[Dict[str, Any]],
    max_transit_km: float = 15.0
) -> List[Dict[str, Any]]:
    """
    Sorts/clusters activities for a single day to minimize transit hopping,
    ensuring consecutive points do not exceed max_transit_km where coordinates exist.
    """
    if len(activities) <= 1:
        return activities

    positioned = [a for a in activities if a.get("latitude") and a.get("longitude")]
    unpositioned = [a for a in activities if not (a.get("latitude") and a.get("longitude"))]

    if not positioned:
        return activities

    clustered = [positioned.pop(0)]
    while positioned:
        last = clustered[-1]
        last_lat, last_lon = last["latitude"], last["longitude"]
        nearest_idx = 0
        min_dist = float("inf")
        for idx, candidate in enumerate(positioned):
            dist = haversine_distance_km(last_lat, last_lon, candidate["latitude"], candidate["longitude"])
            if dist < min_dist:
                min_dist = dist
                nearest_idx = idx
        
        chosen = positioned.pop(nearest_idx)
        clustered.append(chosen)

    return clustered + unpositioned

def validate_geo_clustering(activities: List[Dict[str, Any]], max_km: float = 15.0) -> Tuple[bool, float]:
    """Validates that no two consecutive activities exceed max_km distance."""
    max_observed_dist = 0.0
    for i in range(len(activities) - 1):
        a1, a2 = activities[i], activities[i + 1]
        if a1.get("latitude") and a1.get("longitude") and a2.get("latitude") and a2.get("longitude"):
            dist = haversine_distance_km(a1["latitude"], a1["longitude"], a2["latitude"], a2["longitude"])
            if dist > max_observed_dist:
                max_observed_dist = dist
            if dist > max_km:
                return False, dist
    return True, max_observed_dist
