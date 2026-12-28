import os
import json
from dotenv import load_dotenv
from google import genai

MODEL = 'gemini-3.5-flash-lite'
SYSTEM_INSTRUCTIONS ='Rola: Asystent planowania podróży. Jeśli coś jest podane jako input nie szukaj dodatkowo informacji '


resp_schema = {
    'type' : 'object', 
    'additionalProperties' : False,
    'required': ['city_description', 'trip_tips', 'trip_plan'],
    'properties' : {
                    "city_description": {'type' : 'string', 'description': 'Short city description with regional food etc.'},
                    "trip_tips" : {'type': 'string', 'description' : 'Short tips connected with visited city and planned trip'},
                    "trip_plan": { 'type' : 'array', 'description': 'Sightseeing plan for specified number of days',
                                'items' : {'type': 'object',
                                            'additionalProperties' : False,
                                            'required': ['trip_day', 'attractions'] ,
                                            'properties' : {
                                                            'trip_day' : {'type': 'integer', 'description' : 'trip day number'},
                                                            'attractions' : {'type': 'array', 'description': 'List of attractions planned for the day and in correct order',
                                                            'items' : {'type': 'object',
                                                                        'additionalProperties' : False,
                                                                        'required': ['attraction_name', 'attraction_location', 'attraction_description', 'lat', 'lon'],
                                                                        'properties' : {
                                                                            'attraction_name': {'type': 'string', 'description': 'Only one monument name'},
                                                                            'attraction_location': {'type': 'string', 'description': 'Adress or instructions how to get there'},
                                                                            'attraction_description' : {'type': 'string', 'description' : 'Short description of the monument, e.g. history'},
                                                                            'lat': {'type': 'number', 'description': 'Latitude coordinate of the attraction'},
                                                                            'lon': {'type': 'number', 'description': 'Longitude coordinate of the attraction'},
                                                                            }
                                                                        }
                                                                    }
                                                            }
                                            }
                                    }
                    }
                }




def environment_preparation():
    # paste your API key in .env file.
    #loading environment variables:
    load_dotenv()
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise Exception("Niepoprawna konfiguracja. Dodaj do pliku .env zmienną GEMINI API KEY") 
    return genai.Client(api_key = key)

def generate_input( city, suggest_attractions, attractions_list, days, mainly_on_foot, preferences, intensity, additional_info):
    input = "Stwórz plan zwiedzania dopasowany do preferencji użytkownika.\n "
    input += "Plan musi byc ułożony z uwzględnienim optymalnych i możliwych do zrealizowania w określonym czasie tras. \n"
    input += "Jeśli wybranych atrakcji jest za mało na dany dzień, plan powinien być uzupełniony o nowe, a informacja ta powinna być uwzględniona w tips \n" 
    input += f"MIASTO: {city}\nLICZBA DNI: {days}\nINTENSYWNOŚĆ ZWIEDZANIA: {intensity}\n"

    if not suggest_attractions:
        input += f"ATRAKCJE, KTÓRE TRZEBA UWZGLĘDNIĆ: {', '.join(attractions_list)}\n"

    if mainly_on_foot:
        input += "PORUSZAM SIĘ GŁÓWNIE PIESZO\n"

    input += f"PREFERENCJE ODNOŚNIE ZWIEDZANIA: {', '.join(preferences)}\n"
    input += f"DODATKOWE UWAGI: {additional_info}"
    return input


def control_tokens_usage( u ):
    return f'--TOKEN USAGE--\nINPUT: {u.total_input_tokens}\nOUTPUT: {u.total_output_tokens}\nTHOUGHT: {u.total_thought_tokens}\nTOTAL: {u.total_tokens}\n\n'

def generate_trip_plan( client, city, suggest_attractions, attractions_list, days, mainly_on_foot, preferences, intensity, additional_info ):

    response = client.interactions.create(
        model = MODEL,
        input = generate_input(city, suggest_attractions, attractions_list, days, mainly_on_foot, preferences, intensity, additional_info),
        response_format={'type':'text',
                        'mime_type': 'application/json',
                        'schema': resp_schema },
        system_instruction=SYSTEM_INSTRUCTIONS
    )

    #only for diagnostic purpose:
    print(control_tokens_usage(response.usage))
    return json.loads(response.output_text)

if __name__=="__main__":
    client = environment_preparation()
    response = generate_trip_plan(client, "Warszawa", False, ["Pomnik Syrenki", "Schodki przy rzece"], 3, True, ['muzea', 'na świeżym powietrzu'], 'intensywnie', 'Zwiedzam we dwoje, lubie dobrze zjeść')

    print(response)