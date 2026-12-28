import flet as ft
import flet_map as map
import requests

def get_walking_route(coords: list[tuple[float, float]]):
    """
    coords: lista krotek [(lat, lon), (lat, lon), ...], tutaj zachowanaa kolejności zwiedzania musi być i jest mam nadzieje
    """
    if len(coords) < 2:
        return {"legs": [], "geometry": coords, "total_distance_m": 0, "total_duration_s": 0}

    #format "lon,lat;lon,lat"
    coord_str = ";".join(f"{lon},{lat}" for lat, lon in coords)
    url = f"https://routing.openstreetmap.de/routed-foot/route/v1/foot/{coord_str}"
    params = {
        "overview": "full", # tutaj ze wszysktkie zakrety i pkt w trasie 
        "geometries": "geojson", # trasa to lista par wspolrzednycj
    }

    resp = requests.get(url, params=params, timeout=10) # tu jest zapytanie wysylane
    resp.raise_for_status()
    data = resp.json()

    if data.get("code") != "Ok":
        raise Exception(f"Błąd OSRM: {data.get('code')}")

    route = data["routes"][0]

    # Odcinki między kolejnymi atrakcjami
    legs = []
    for leg in route["legs"]:
        legs.append({
            "distance_m": round(leg["distance"]),          # metry
            "duration_min": round(leg["duration"] / 60),   # minuty pieszo
        })

    # punkty do narysowania
    geometry = [(lat, lon) for lon, lat in route["geometry"]["coordinates"]]

    return {
        "legs": legs,
        "geometry": geometry,
        "total_distance_km": round(route["distance"] / 1000, 2),
        "total_duration_min": round(route["duration"] / 60),
    }


def build_day_map(attractions: list[dict], route_info: dict) -> map.Map:
    #środek mapy (pierwsza atrakcja)
    center_lat = attractions[0]["lat"]
    center_lon = attractions[0]["lon"]

    # punkty trasy (dla pieszej, jak chcemy samochod to trzeba dodac)
    polyline_points = [
        map.MapLatitudeLongitude(lat, lon) for lat, lon in route_info["geometry"]
    ]

    #markery dla atrakcji z numerem w kolejnosci
    markers = []
    for idx, attr in enumerate(attractions, start=1):
        markers.append(
            map.Marker(
                content=ft.Container(
                    content=ft.Text(str(idx), color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                    bgcolor=ft.Colors.BLUE_700,
                    alignment=ft.Alignment.CENTER,
                    border_radius=15,
                    width=30,
                    height=30,
                ),
                coordinates=map.MapLatitudeLongitude(attr["lat"], attr["lon"]),
            )
        )

    return map.Map(
        expand=True,
        initial_center=map.MapLatitudeLongitude(center_lat, center_lon),
        initial_zoom=14,
        layers=[
            map.TileLayer(
                url_template="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}", # tu się mapke deklaruje, mozemy co innego wstawic oczywsice, ta dziala
                user_agent_package_name="com.projektML.musium",  # cos unikalnego tu?
                on_image_error=lambda e: print("BŁĄD KAFELKA:", getattr(e, "data", e)),
            ),
            map.PolylineLayer(
                polylines=[
                    map.PolylineMarker(
                        border_stroke_width=4,
                        border_color=ft.Colors.BLUE,
                        coordinates=polyline_points,
                    )
                ]
            ),
            map.MarkerLayer(markers=markers),
        ],
    )