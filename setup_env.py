import boto3
import json
from botocore.exceptions import ClientError

s3 = boto3.client('s3', 
    endpoint_url='http://localhost:9000', 
    aws_access_key_id='minioadmin', 
    aws_secret_access_key='minioadmin'
)

def init_setup():
    inventory = {"product_a": 15, "product_b": 60}
    price = {"product_a": 100.0}
    
    try:
        s3.create_bucket(Bucket='retail-data')
    except ClientError as e:
        if e.response['Error']['Code'] not in ['BucketAlreadyOwnedByYou', 'BucketAlreadyExists']:
            raise e

    s3.put_object(Bucket='retail-data', Key='inventory.json', Body=json.dumps(inventory))
    s3.put_object(Bucket='retail-data', Key='price.json', Body=json.dumps(price))
    print("Éxito: Archivos de Inventario y Precio actualizados en MinIO.")

if __name__ == "__main__":
    init_setup()
