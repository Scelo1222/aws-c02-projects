import json
import boto3
import uuid

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('project1-orders')
s3 = boto3.client('s3')
BUCKET = 'project1-assets-561520727870-us-east-1'

def lambda_handler(event, context):
    for record in event.get('Records', []):
        body = record.get('body', '{}')
        order_id = str(uuid.uuid4())
        
        table.put_item(Item={
            'orderId': order_id,
            'payload': body
        })
        
        s3.put_object(
            Bucket=BUCKET,
            Key=f'order/{order_id}.json',
            Body=json.dumps({'orderId': order_id, 'payload': body})
        )
        
    return {
        'statusCode': 200,
        'body': json.dumps('Order processed')
    }
