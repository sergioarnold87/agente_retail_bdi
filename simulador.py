import boto3
import json
import random
from loguru import logger

s3 = boto3.client('s3', 
    endpoint_url='http://localhost:9000', 
    aws_access_key_id='minioadmin', 
    aws_secret_access_key='minioadmin'
)

def simular_venta():
    try:
        # Percibir realidad actual
        response = s3.get_object(Bucket='retail-data', Key='inventory.json')
        inventory = json.loads(response['Body'].read())
        
        # Simular venta de entre 5 y 15 unidades
        venta = random.randint(5, 15)
        inventory["product_a"] = max(0, inventory["product_a"] - venta)
        
        # Guardar nueva realidad
        s3.put_object(Bucket='retail-data', Key='inventory.json', Body=json.dumps(inventory))
        logger.info(f"Venta simulada: -{venta} unidades. Stock actual: {inventory['product_a']}")
        
    except Exception as e:
        logger.error(f"Error en simulación: {e}")

if __name__ == "__main__":
    simular_venta()
