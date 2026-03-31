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
        self.last_stock = None

    def get_last_state(self):
        """Recupera el último estado de stock conocido para calcular ventas"""
        try:
            obj = s3.get_object(Bucket='retail-data', Key='inventory_last_state.json')
            return json.loads(obj['Body'].read())
        except:
            return None

    def save_current_state(self, stock_dict):
        """Guarda el stock actual para la comparación del próximo ciclo"""
        s3.put_object(Bucket='retail-data', Key='inventory_last_state.json', Body=json.dumps(stock_dict))

    def update_revenue(self, revenue):
        """Fase Learn: Acumula las ganancias en MinIO"""
        try:
            try:
                obj = s3.get_object(Bucket='retail-data', Key='ganancias.json')
                total = json.loads(obj['Body'].read())["total_revenue"]
            except:
                total = 0.0
            
            total += revenue
            s3.put_object(Bucket='retail-data', Key='ganancias.json', Body=json.dumps({"total_revenue": total}))
            logger.success(f"💰 GANANCIA DEL CICLO: ${revenue:.2f} | TOTAL ACUMULADO: ${total:.2f}")
        except Exception as e:
            logger.error(f"Error al actualizar ganancias: {e}")

    def run_cycle(self):
        logger.info("--- Iniciando Ciclo de Orquestación con Métricas ---")
        
        # 1. Percepción y Cálculo de Ventas Reales
        last_state = self.get_last_state()
        self.inventory_agent.perceive()
        current_stock = self.inventory_agent.beliefs.get("product_a", 0)
        
        # Cargar precio para el cálculo
        price_obj = s3.get_object(Bucket='retail-data', Key='price.json')
        current_price = json.loads(price_obj['Body'].read())["product_a"]
        self.pricing_agent.current_price = current_price

        # Calcular ventas si tenemos un estado previo
        if last_state:
            prev_stock = last_state.get("product_a", current_stock)
            units_sold = max(0, prev_stock - current_stock)
            if units_sold > 0:
                revenue = units_sold * current_price
                self.update_revenue(revenue)

        # 2. Lógica de Inventario
        self.inventory_agent.reason()
        self.inventory_agent.act()
        
        # 3. Lógica de Precios (OODA)
        velocity = 15 
        context = self.pricing_agent.observe(current_stock, velocity)
        self.pricing_agent.orient(context)
        action, new_price = self.pricing_agent.decide()
        self.pricing_agent.act(action, new_price)
        
        # 4. Persistencia Final
        s3.put_object(Bucket='retail-data', Key='price.json', Body=json.dumps({"product_a": new_price}))
        self.save_current_state(self.inventory_agent.beliefs)
        
        logger.info("--- Ciclo Completado ---")

if __name__ == "__main__":
    orchestrator = RetailOrchestrator()
    orchestrator.run_cycle()
