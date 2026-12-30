import flet as ft
import flet_map as map
import requests
import asyncio

HEADERS = {"User-Agent": "muSIum-trip-planner/1.0"}
TYPES = {
    "museum": "Muzeum", "gallery": "Galeria", "viewpoint": "Punkt widokowy",
    "zoo": "Zoo", "theme_park": "Park rozrywki", "attraction": "Atrakcja",
}

def get_city_attractions(city_name: str, limit: int = 10) -> list[dict]:
    """
    Ta funkcja pobiera liste atrakcji turystycznych z OpenStreetMap dla podanego miasta, dodatkowo sortuje
    wedlug popularnosci na wikidata
    """
    nom = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": city_name, "format": "json", "limit": 1},
        headers=HEADERS, timeout=10,
    )
    nom.raise_for_status()
    if not nom.json():
        return []
    lat, lon = nom.json()[0]["lat"], nom.json()[0]["lon"]

    around = f'["wikidata"]["name"](around:10000,{lat},{lon});'
    query = f"""
    [out:json][timeout:25];
    (
      nwr["tourism"~"^(attraction|museum|gallery|viewpoint|zoo|theme_park)$"]{around}
      nwr["historic"~"^(castle|monument|palace|church|city_gate|fort|ruins)$"]{around}
      nwr["building"~"^(cathedral|church|basilica)$"]{around}
    );
    out tags center;
    """
    resp = requests.post("https://overpass-api.de/api/interpreter",
                         data={"data": query}, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    # usuwa duplikaty
    places = {}
    for el in resp.json().get("elements", []):
        qid = el["tags"]["wikidata"].split(";")[0].strip()
        places.setdefault(qid, el)

    # popularność, opis i zdjęcie z Wikidata (max 50 id na zapytanie)
    ids = list(places)[:400]
    ranked = []
    for i in range(0, len(ids), 50):
        wd = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={
                "action": "wbgetentities", "format": "json",
                "ids": "|".join(ids[i:i + 50]),
                "props": "sitelinks|descriptions|claims",
                "languages": "pl|en",
            },
            headers=HEADERS, timeout=15,
        )
        wd.raise_for_status()
        for qid, item in wd.json().get("entities", {}).items():
            if qid in places:
                ranked.append((len(item.get("sitelinks", {})), qid, item))

    ranked.sort(key=lambda x: x[0], reverse=True)

    attractions, seen = [], set()
    for _, qid, item in ranked:
        el = places[qid]
        tags = el["tags"]
        name = tags.get("name:pl") or tags["name"]
        if name in seen:
            continue
        seen.add(name)

        descriptions = item.get("descriptions", {})
        desc = (descriptions.get("pl") or descriptions.get("en") or {}).get("value")

        image_url = None
        photo = item.get("claims", {}).get("P18")
        if photo:
            file_name = photo[0]["mainsnak"].get("datavalue", {}).get("value")
            if file_name:
                image_url = ("https://commons.wikimedia.org/wiki/Special:FilePath/"
                             f"{requests.utils.quote(file_name)}?width=330")

        center = el.get("center", el)
        attractions.append({
            "name": name,
            "description": desc or TYPES.get(tags.get("tourism"), "Zabytek"),
            "lat": center["lat"],
            "lon": center["lon"],
            "image_url": image_url,
        })
        if len(attractions) >= limit:
            break

    return attractions

def get_walking_route(coords: list[tuple[float, float]]):
    """
    coords: lista krotek [(lat, lon), (lat, lon), ...], tutaj zachowanaa kolejności zwiedzania musi być i jest mam nadzieje
    """
    if len(coords) < 2:
        return {"legs": [], "geometry": coords, "total_distance_km": 0, "total_duration_min": 0}

    #format "lon,lat;lon,lat"
    coord_str = ";".join(f"{lon},{lat}" for lat, lon in coords)
    url = f"https://routing.openstreetmap.de/routed-foot/route/v1/foot/{coord_str}"
    params = {
        "overview": "full", # tutaj ze wszysktkie zakrety i pkt w trasie 
        "geometries": "geojson", # trasa to lista par wspolrzednycj
    }

    resp = requests.get(url, params=params, headers=HEADERS, timeout=10) # tu jest zapytanie wysylane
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
    center_lat = sum(a["lat"] for a in attractions) / len(attractions)
    center_lon = sum(a["lon"] for a in attractions) / len(attractions)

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
        initial_zoom=13,
        interaction_configuration=map.InteractionConfiguration(
            flags=(
                map.InteractionFlag.SCROLL_WHEEL_ZOOM   # kółko myszy
                | map.InteractionFlag.PINCH_ZOOM        # dwa palce
                | map.InteractionFlag.DOUBLE_TAP_ZOOM   # podwójne kliknięcie
                | map.InteractionFlag.DOUBLE_TAP_DRAG_ZOOM
            )
        ),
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