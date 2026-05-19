
import requests, math

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def haversine_km(a_lat, a_lng, b_lat, b_lng):
    R = 6371.0
    dlat = math.radians(b_lat - a_lat)
    dlng = math.radians(b_lng - a_lng)
    aa = math.sin(dlat/2)**2 + math.cos(math.radians(a_lat)) * math.cos(math.radians(b_lat)) * math.sin(dlng/2)**2
    return 2 * R * math.asin(math.sqrt(aa))

def find_nearest_spot_osm(lat, lng, radius=5000, timeout=8):
    """
    Query Overpass API for nearby safe pull-over spots within `radius` meters.
    Amenity filters: fuel, parking, services (if tagged as highway=services).
    Returns: dict | None -> {name, lat, lng, dist_km, kind}
    """
    if lat is None or lng is None:
        return None

    query = f"""
    [out:json][timeout:10];
    (
      node["amenity"~"fuel|parking"](around:{radius},{lat},{lng});
      way["amenity"~"fuel|parking"](around:{radius},{lat},{lng});
      relation["amenity"~"fuel|parking"](around:{radius},{lat},{lng});
      node["highway"="services"](around:{radius},{lat},{lng});
      way["highway"="services"](around:{radius},{lat},{lng});
      relation["highway"="services"](around:{radius},{lat},{lng});
    );
    out center 40;
    """
    try:
        resp = requests.post(OVERPASS_URL, data={"data": query}, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return None

    best = None
    for el in data.get("elements", []):
        tags = el.get("tags", {})
        name = tags.get("name", "Unnamed spot")
        kind = tags.get("amenity") or tags.get("highway") or "poi"
        if "lat" in el:
            p_lat, p_lng = el["lat"], el["lon"]
        else:
            c = el.get("center") or {}
            p_lat, p_lng = c.get("lat"), c.get("lon")
        if p_lat is None or p_lng is None:
            continue
        dist = haversine_km(lat, lng, p_lat, p_lng)
        cand = {"name": name, "lat": p_lat, "lng": p_lng, "dist_km": dist, "kind": kind}
        if (best is None) or (cand["dist_km"] < best["dist_km"]):
            best = cand
    return best
