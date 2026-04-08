#!/bin/bash

REGION="us-east-1"

echo "Creating DynamoDB tables..."

# Create alerts table
echo "Creating sre-alerts table..."
aws dynamodb create-table \
    --table-name sre-alerts \
    --attribute-definitions \
        AttributeName=alert_id,AttributeType=S \
        AttributeName=timestamp,AttributeType=S \
    --key-schema \
        AttributeName=alert_id,KeyType=HASH \
        AttributeName=timestamp,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST \
    --region $REGION

echo "✅ sre-alerts table created"

# Create metrics table
echo "Creating sre-metrics table..."
aws dynamodb create-table \
    --table-name sre-metrics \
    --attribute-definitions \
        AttributeName=service,AttributeType=S \
        AttributeName=timestamp,AttributeType=S \
    --key-schema \
        AttributeName=service,KeyType=HASH \
        AttributeName=timestamp,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST \
    --region $REGION

echo "✅ sre-metrics table created"

echo ""
echo "=========================================="
echo "✅ DynamoDB Tables Setup Complete!"
echo "=========================================="
