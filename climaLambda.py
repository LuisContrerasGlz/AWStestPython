# invocar_lambda.py
# Importa el módulo 'os' para interactuar con variables de entorno del sistema operativo
import os

# Importa el módulo 'json' para trabajar con datos en formato JSON (serializar y deserializar)
import json

# Importa la librería 'boto3', el SDK oficial de AWS para Python
import boto3

# Importa 'ClientError' para manejar excepciones específicas de clientes de AWS
from botocore.exceptions import ClientError

# Importa 'load_dotenv' para cargar variables de entorno desde un archivo .env
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# Crear cliente de Lambda (región desde AWS_REGION)
lambda_client = boto3.client("lambda", region_name=os.getenv("AWS_REGION"))

def invocar_lambda():
    # Nombre de la función Lambda a invocar
    function_name = "getWeather"

    # Payload que enviamos a la Lambda (mismo formato que en tu JS):
    # body es un string JSON con city
    payload = {
        # json.dumps() convierte un objeto de Python (en este caso, un diccionario {"city": "Guadalajara"})
        # a una cadena de texto en formato JSON.
        "body": json.dumps({"city": "Guadalajara"})
    }

    try:
        # Llama a la función Lambda y devuelve un diccionario con metadatos y el cuerpo de la respuesta
        response = lambda_client.invoke(
            # Identifica la Lambda a invocar. Puede ser:
            FunctionName=function_name,
            #   "RequestResponse" → sincrónico: espera a que la Lambda termine y regresa su salida 
            #       en response["Payload"].
            #   "Event" → asíncrono: devuelve 202 de inmediato, no entrega la salida.
            #   "DryRun" → solo valida permisos, no ejecuta la función.
            InvocationType="RequestResponse",
            #   Payload=json.dumps(payload).encode("utf-8")
            #   El cuerpo que se envía a la Lambda.
            #   payload es un dict de Python.
            #       json.dumps(payload) lo serializa a cadena JSON (str).
            #       .encode("utf-8") convierte esa cadena a bytes, que es lo que invoke espera 
            #           (también acepta un stream tipo archivo).
            #   Si no conviertes a bytes, obtendrás un error de tipo.
            Payload=json.dumps(payload).encode("utf-8"),
        )

        # Leer el cuerpo de la respuesta (stream) y convertir a dict
        raw = response["Payload"].read().decode("utf-8")
        #   Python evalúa si raw tiene contenido:
        #   Si raw no está vacío (True), ejecuta lo que está antes del if.
        #   Si raw está vacío (False, None, o ""), ejecuta lo que está después del else, en este caso {} (un diccionario vacío).
        response_payload = json.loads(raw) if raw else {}

        print("Respuesta del lambda:", response_payload)

        # Validación básica de error retornado por la función
        if isinstance(response_payload, dict) and response_payload.get("errorMessage"):
            print("ERROR EN LA RESPUESTA:", response_payload["errorMessage"])
        else:
            print("Todo OK, la Lambda respondió correctamente.")

    except ClientError as e:
        # Errores de AWS (p. ej., AccessDeniedException)
        print("Error al invocar el Lambda (AWS):", e)
    except Exception as e:
        # Errores locales (serialización, red, etc.)
        print("Error al invocar el Lambda, revisemos la configuración:", e)

if __name__ == "__main__":
    invocar_lambda()
