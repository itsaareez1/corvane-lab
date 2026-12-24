import boto3

import settings

s3 = boto3.client(
    "s3", region_name=settings.AWS_REGION,
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY)


def upload(invoice_id, pdf_bytes):
    s3.put_object(Bucket=settings.S3_BUCKET,
                  Key=f"invoices/{invoice_id}.pdf", Body=pdf_bytes)
