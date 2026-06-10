import os
SECRET_KEY = os.environ.get('SECRET_KEY', 'order-dev-secret')
DEBUG = os.environ.get('DEBUG', '0') == '1'
ALLOWED_HOSTS = ['*']
INSTALLED_APPS = ['django.contrib.contenttypes','django.contrib.auth','rest_framework','corsheaders','orders']
MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware','django.middleware.common.CommonMiddleware']
ROOT_URLCONF = 'config.urls'
DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql',
    'NAME': os.environ.get('DB_NAME','shopme_orders'),
    'USER': os.environ.get('DB_USER','shopme'),
    'PASSWORD': os.environ.get('DB_PASS','shopme123'),
    'HOST': os.environ.get('DB_HOST','localhost'), 'PORT': '5432'}}
REST_FRAMEWORK = {'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny']}
CORS_ALLOW_ALL_ORIGINS = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
PAYMENT_SERVICE_URL = os.environ.get('PAYMENT_SERVICE_URL','http://payment-service:8003')
SHIPPING_SERVICE_URL = os.environ.get('SHIPPING_SERVICE_URL','http://shipping-service:8004')
