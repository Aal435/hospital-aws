import boto3
import os
from datetime import timedelta
from werkzeug.utils import secure_filename

# Initialize S3 client
s3_client = boto3.client(
    's3',
    region_name=os.getenv('AWS_REGION', 'us-east-1'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'hospital-files-bucket')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png', 'gif', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def upload_file_to_s3(file, folder='medical-reports'):
    """
    Upload file to S3 bucket
    
    Args:
        file: Flask file object
        folder: S3 folder path (medical-reports, patient-docs, exports)
    
    Returns:
        dict: {'success': bool, 'file_url': str, 'error': str}
    """
    try:
        if not file or file.filename == '':
            return {'success': False, 'error': 'No file provided'}
        
        if not allowed_file(file.filename):
            return {'success': False, 'error': 'File type not allowed'}
        
        filename = secure_filename(file.filename)
        timestamp = __import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S_')
        file_key = f"{folder}/{timestamp}{filename}"
        
        s3_client.upload_fileobj(
            file,
            BUCKET_NAME,
            file_key,
            ExtraArgs={'ContentType': file.content_type}
        )
        
        file_url = f"s3://{BUCKET_NAME}/{file_key}"
        return {'success': True, 'file_url': file_url}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}

def get_presigned_url(file_url, expiration=3600):
    """
    Generate presigned URL for S3 file download
    
    Args:
        file_url: S3 file URL (s3://bucket/key)
        expiration: URL expiration time in seconds (default: 1 hour)
    
    Returns:
        str: Presigned URL
    """
    try:
        # Parse S3 URL
        if file_url.startswith('s3://'):
            file_key = file_url.replace(f's3://{BUCKET_NAME}/', '')
        else:
            file_key = file_url
        
        presigned_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': BUCKET_NAME, 'Key': file_key},
            ExpiresIn=expiration
        )
        return presigned_url
    
    except Exception as e:
        return None

def delete_file_from_s3(file_url):
    """
    Delete file from S3 bucket
    
    Args:
        file_url: S3 file URL (s3://bucket/key)
    
    Returns:
        dict: {'success': bool, 'error': str}
    """
    try:
        if file_url.startswith('s3://'):
            file_key = file_url.replace(f's3://{BUCKET_NAME}/', '')
        else:
            file_key = file_url
        
        s3_client.delete_object(Bucket=BUCKET_NAME, Key=file_key)
        return {'success': True}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}
