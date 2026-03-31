import boto3
import json
from datetime import datetime
from loguru import logger
from agente_bdi import InventoryBDIAgent
from agente_precios import PricingAgentOODA

s3 = boto3.client('s3', 
    endpoint_url='http://localhost:9000', 
    aws_access_key_id='minioadmin', 
    aws_secret_access_key='minioadmin'
)

class RetailOrchestrator:
    def __init__(self):
        self.inventory_agent = InventoryBDIAgent()
        self.pricing_agent = PricingAgentOODA()

    def run_cycle(self):
        logger.info("--- Iniciando Ciclo de Orquestación ---")
        
        # 1. Percepción: Cargar Stock y Precio desde MinIO
        self.inventory_agent.perceive()
        stock_a = self.inventory_agent.beliefs.get("product_a", 0)
        
        # Cargar precio actual desde MinIO
        price_obj = s3.get_object(Bucket='retail-data', Key='price.json')
        current_price_a = json.loads(price_obj['Body'].read())["product_a"]
        self.pricing_agent.current_price = current_price_a
        
        # 2. Lógica de Inventario
        self.inventory_agent.reason()
        self.inventory_agent.act()
        
        # 3. Lógica de Precios (OODA)
        velocity = 15 # Simulación de ventas rápidas
        context = self.pricing_agent.observe(stock_a, velocity)
        self.pricing_agent.orient(context)
        action, new_price = self.pricing_agent.decide()
        self.pricing_agent.act(action, new_price)
        
        # 4. Guardar la nueva realidad del precio en MinIO
        s3.put_object(Bucket='retail-data', Key='price.json', Body=json.dumps({"product_a": new_price}))
        logger.success(f"Nuevo precio ${new_price:.2f} guardado en MinIO.")
        
        logger.info("--- Ciclo Completado ---")

if __name__ == "__main__":
    orchestrator = RetailOrchestrator()
    orchestrator.run_cycle()
