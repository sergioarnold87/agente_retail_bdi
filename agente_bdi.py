import boto3
import json
from loguru import logger

s3 = boto3.client('s3', 
    endpoint_url='http://localhost:9000', 
    aws_access_key_id='minioadmin', 
    aws_secret_access_key='minioadmin'
)

class InventoryBDIAgent:
    def __init__(self):
        self.beliefs = {} 
        self.desires = {"min_stock": 20, "target_stock": 50}
        self.intentions = []

    def perceive(self):
        """Sincroniza creencias con la realidad actual en MinIO"""
        try:
            response = s3.get_object(Bucket='retail-data', Key='inventory.json')
            self.beliefs = json.loads(response['Body'].read())
            logger.info(f"Creencias actualizadas: {self.beliefs}")
        except Exception as e:
            logger.error(f"Error de percepción: {e}")

    def reason(self):
        """Evalúa si la realidad actual cumple con los deseos de stock"""
        for item, qty in self.beliefs.items():
            if qty < self.desires["min_stock"]:
                qty_to_buy = self.desires["target_stock"] - qty
                self.intentions.append({"action": "BUY", "item": item, "amount": qty_to_buy})
                logger.warning(f"Intención formada: Reponer {item}")

    def act(self):
        """Ejecuta acciones y sincroniza la nueva realidad en el almacenamiento"""
        if not self.intentions:
            logger.info("No hay acciones pendientes de inventario.")
            return

        for task in self.intentions:
            logger.warning(f"EJECUTANDO: {task['action']} {task['amount']} de {task['item']}")
            # Actualización de la creencia local
            self.beliefs[task['item']] += task['amount']

        # Sincronización con MinIO (Cierre del bucle)
        try:
            s3.put_object(
                Bucket='retail-data', 
                Key='inventory.json', 
                Body=json.dumps(self.beliefs)
            )
            logger.success("Realidad de inventario sincronizada en MinIO.")
        except Exception as e:
            logger.error(f"Error al actualizar realidad: {e}")
        
        self.intentions = []

if __name__ == "__main__":
    agent = InventoryBDIAgent()
    agent.perceive()
    agent.reason()
    agent.act()
