import boto3
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from loguru import logger
from agente_bdi import InventoryBDIAgent
from agente_precios import PricingAgentOODA

# 1. El Velo del Secreto: Cargar dimensiones del entorno
load_dotenv()

class RetailHierophant:
    def __init__(self):
        # El Consejo de Sabios
        self.inventory_agent = InventoryBDIAgent()
        self.pricing_agent = PricingAgentOODA()
        
        # El Sello de Protección (Guardrail)
        self.price_floor = 95.00
        
        # Conexión al Plano de la Memoria (MinIO)
        self.s3 = boto3.client('s3', 
            endpoint_url=os.getenv("MINIO_ENDPOINT"), 
            aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"), 
            aws_secret_access_key=os.getenv("MINIO_SECRET_KEY")
        )
        self.bucket = os.getenv("MINIO_BUCKET")

    def critic_vote(self, real_p, shadow_p, stock):
        """El Juicio: Equilibra el flujo y la escasez"""
        if stock < 25:
            # En escasez, la sabiduría dicta proteger el valor
            chosen = max(real_p, shadow_p)
            logger.warning(f"CRÍTICA: Escasez detectada ({stock}). Se elige protección de margen: ${chosen:.2f}")
        else:
            # En abundancia, la sabiduría dicta fomentar el movimiento
            chosen = min(real_p, shadow_p)
            logger.info(f"CRÍTICA: Abundancia detectada ({stock}). Se elige incentivo de flujo: ${chosen:.2f}")
        return chosen

    def run_cycle(self):
        logger.info("--- 🌌 Iniciando Ciclo del Agente de Retail V1.0 ---")
        
        try:
            # 2. Percepción: Sincronizar con la Realidad
            self.inventory_agent.perceive()
            stock_a = self.inventory_agent.beliefs.get("product_a", 0)
            
            price_obj = self.s3.get_object(Bucket=self.bucket, Key='price.json')
            current_p = json.loads(price_obj['Body'].read())["product_a"]
            self.pricing_agent.current_price = current_p

            # 3. Razonamiento: Consultar los Oráculos (Real vs Shadow)
            context = self.pricing_agent.observe(stock_a, 15)
            self.pricing_agent.orient(context)
            _, real_p = self.pricing_agent.decide()
            shadow_p = self.pricing_agent.shadow_decide(stock_a)

            # 4. Decisión: El Voto del Jerofante
            final_p = self.critic_vote(real_p, shadow_p, stock_a)

            # 5. Acción: Aplicar Sello de Seguridad Final
            if final_p < self.price_floor:
                logger.error(f"PENTAGRAMA: Precio ${final_p:.2f} bloqueado por el Suelo Sagrado (${self.price_floor:.2f})")
                final_p = self.price_floor

            self.pricing_agent.act("CHOSEN_BY_CRITIC", final_p)
            self.inventory_agent.reason()
            self.inventory_agent.act()

            # 6. Persistencia: Grabar en los Registros Akáshicos
            self.s3.put_object(Bucket=self.bucket, Key='price.json', Body=json.dumps({"product_a": final_p}))
            logger.success(f"--- 📜 Ciclo Completado: Realidad Sincronizada a ${final_p:.2f} ---")

        except Exception as e:
            logger.critical(f"CAOS DETECTADO: El ritual ha fallado debido a: {e}")

if __name__ == "__main__":
    orchestrator = RetailHierophant()
    orchestrator.run_cycle()
