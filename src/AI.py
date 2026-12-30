import os
import json
from dotenv import load_dotenv
from google import genai

MODEL = 'gemini-3.5-flash-lite'
SYSTEM_INSTRUCTIONS ='Rola: Asystent planowania podróży. Jeśli coś jest podane jako input ma byc traktowane jako źródło prawny i nie należy szukać dodatkowo tych samych informacji.'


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
                                                                        'required': ['attraction_name', 'attraction_location', 'attraction_description'],
                                                                        'properties' : {
                                                                            'attraction_name': {'type': 'string', 'description': 'Only one monument name'},
                                                                            'attraction_id': {'type': 'integer', 'description': 'Attraction id from the list'},
                                                                            'attraction_location': {'type': 'string', 'description': 'Adress or instructions how to get there'},
                                                                            'attraction_description' : {'type': 'string', 'description' : 'Short description of the monument, e.g. history'},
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
        raise Exception("Niepoprawna konfiguracja. Dodaj do pliku .env zmienną GEMINI_API_KEY") 
    return genai.Client(api_key = key)

def generate_input( city, suggest_attractions, attractions_list,city_attractions, days, mainly_on_foot, preferences, intensity, additional_info):
    prompt = "Zadanie: utworzenie planu zwiedzania dopasowanego do preferencji użytkownika\n"
    prompt += "Należy używać wyłącznie atrakcji z sekcji 'DOSTĘPNE ATRAKCJE' i zwracać nazwy oraz odpowiadające im identyfikatory IDENTYCZNE jak te przesłane w sekcji 'DOSTĘPNE ATRAKCJE'.\n"
    prompt += "Plan musi być optymalny - atrakcje położone blisko powinny być zgrupowane w ramach jednego dnia.\n"
    prompt += "Należy uwzględnić wszystkie zabytki z sekcji 'ATRAKCJE, KTÓRE KONIECZNIE TRZEBA UWZGLĘDNIĆ'."
    prompt += "Jeśli jest ich za dużo, trzeba ograniczyć je do najpopularniejszych, i uzasadnić wybór w sekji trip_tips\n"
    prompt += "Jeśli wybranych atrakcji jest za mało na dany dzień i wybraną intensywność,"
    prompt += "plan powinien być uzupełniony o nowe z listy 'DOSTĘPNE ATRAKCJE', a informacja ta powinna zostać uwzględniona w trip_tips \n" 
    prompt += "Jeśli atrakcji na liście 'DOSTĘPNE ATRAKCJE' jest za mało należy skrócić długość trwania wycieczki, tak aby zgadzała się intensywność, a fakt ten należy uwzględnić w sekcji trip_tips.\n"
    prompt += f"MIASTO: {city}\nLICZBA DNI: {days}\nINTENSYWNOŚĆ ZWIEDZANIA: {intensity}\n"

    if not suggest_attractions:
        prompt += f"ATRAKCJE, KTÓRE KONIECZNIE TRZEBA UWZGLĘDNIĆ: {', '.join(attractions_list)}\n"

    format = ", ".join(f"{id}:{name}" for name, id in city_attractions)
    prompt += f"DOSTĘPNE ATRAKCJE Z INDEKSAMI: {format}\n"


    if mainly_on_foot:
        prompt += "PORUSZAM SIĘ GŁÓWNIE PIESZO\n"
    if preferences:
        prompt += f"PREFERENCJE ODNOŚNIE ZWIEDZANIA: {', '.join(preferences)}\n"
    if additional_info:
        prompt += f"DODATKOWE UWAGI: {additional_info}"

    return prompt


def control_tokens_usage( u ):
    return f'--TOKEN USAGE--\nINPUT: {u.total_input_tokens}\nOUTPUT: {u.total_output_tokens}\nTHOUGHT: {u.total_thought_tokens}\nTOTAL: {u.total_tokens}\n\n'

def generate_trip_plan( client, city, suggest_attractions, attractions_list, city_attractions, days, mainly_on_foot, preferences, intensity, additional_info ):

    response = client.interactions.create(
        model = MODEL,
        input = generate_input(city, suggest_attractions, attractions_list,city_attractions, days, mainly_on_foot, preferences, intensity, additional_info),
        response_format={'type':'text',
                        'mime_type': 'application/json',
                        'schema': resp_schema },
        system_instruction=SYSTEM_INSTRUCTIONS
    )

    #only for diagnostic purpose:
    print(control_tokens_usage(response.usage))
    print(response.output_text)
    return json.loads(response.output_text)

if __name__=="__main__":
    client = environment_preparation()
    response = generate_trip_plan(client, "Warszawa", False, ["Pomnik Syrenki", "Schodki przy rzece"], 3, True, ['muzea', 'na świeżym powietrzu'], 'intensywnie', 'Zwiedzam we dwoje, lubie dobrze zjeść')

    print(response)