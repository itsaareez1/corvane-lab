#!/bin/sh
# Builds the portal image, pushes it to ECR and updates the ECS
# services. Reads the AWS keys and the app's secrets from prod.env.
set -e
. "$(dirname "$0")/prod.env"
export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION
docker build -t corvane-portal .
aws ecr get-login-password | docker login --username AWS --password-stdin "$ECR"
docker tag corvane-portal "$ECR/corvane-portal:latest"
docker push "$ECR/corvane-portal:latest"
aws ecs update-service --cluster corvane-prod --service portal --force-new-deployment
aws ecs update-service --cluster corvane-prod --service partner-api --force-new-deployment
