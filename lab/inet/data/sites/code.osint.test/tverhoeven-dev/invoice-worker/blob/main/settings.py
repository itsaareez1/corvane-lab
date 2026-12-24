import os

AWS_REGION = "eu-north-1"
AWS_ACCESS_KEY_ID = os.environ["AWS_ACCESS_KEY_ID"]
AWS_SECRET_ACCESS_KEY = os.environ["AWS_SECRET_ACCESS_KEY"]
S3_BUCKET = "corvane-portal-invoices"

DB_HOST = "portal-db.cq8xk2v7.eu-north-1.rds.amazonaws.com"
DB_USER = "invoiceworker"
DB_NAME = "portal"
