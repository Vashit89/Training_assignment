import boto3
import csv
import io
import logging

# Set up logging to see errors in CloudWatch
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    s3 = boto3.client('s3')
    
    # 1. Configuration (Strip spaces to avoid ParamValidationError)
    src_bucket = 'vashit-src-bucket'.strip()
    dest_bucket = 'vashit-dest-bucket'.strip()
    
    summary_results = []
    errors = []

    try:
        paginator = s3.get_paginator('list_objects_v2')
        for page in paginator.paginate(Bucket=src_bucket):
            for obj in page.get('Contents', []):
                key = obj['Key']
                
                if not key.endswith('.csv'):
                    continue

                try:
                    # 2. Extract: Get the object
                    response = s3.get_object(Bucket=src_bucket, Key=key)
                    
                    # 3. Transform: Process lines with error handling for corruption
                    # We use 'errors="replace"' to handle encoding issues
                    lines = (line.decode('utf-8', errors='replace') for line in response['Body'].iter_lines())
                    reader = csv.DictReader(lines)
                    
                    high_value_count = 0
                    total_amt = 0
                    
                    for row in reader:
                        try:
                            # Basic validation: ensure 'amount' exists and is a number
                            if 'amount' not in row:
                                raise KeyError("Missing 'amount' column")
                                
                            amt = float(row['amount'])
                            if amt > 1000:
                                high_value_count += 1
                                total_amt += amt
                        except (ValueError, KeyError) as e:
                            # This handles corruption at the ROW level
                            continue
                    
                    summary_results.append({
                        'file': key,
                        'count': high_value_count,
                        'total': total_amt,
                        'status': 'Processed'
                    })

                except Exception as e:
                    # 4. Handle Corrupted FILES
                    # This catches files that can't be opened or read as CSVs
                    logger.error(f"Error processing file {key}: {str(e)}")
                    summary_results.append({
                        'file': key,
                        'count': 0,
                        'total': 0,
                        'status': f'Error: {str(e)}'
                    })

        # 5. Load: Generate and Upload Summary
        if summary_results:
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=['file', 'count', 'total', 'status'])
            writer.writeheader()
            writer.writerows(summary_results)
            
            s3.put_object(
                Bucket=dest_bucket, 
                Key='transaction_summary_report.csv', 
                Body=output.getvalue()
            )
            
            return {"status": "Complete", "processed": len(summary_results)}
            
    except Exception as e:
        logger.error(f"Critical failure: {str(e)}")
        return {"status": "Failed", "error": str(e)}