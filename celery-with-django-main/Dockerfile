# Set base image (host OS)
FROM python:3.9.7

# WORKDI：建立 working directory
WORKDIR /app

# ADD：將檔案加到 images 內
ADD . /app

# Copy the requirements file and install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Django application code
COPY . /app/

# Expose port 8000 for Django app
EXPOSE 8000
ENV PORT 8000
ENV HOST 0.0.0.0

# Set environment variables
ENV DJANGO_SETTINGS_MODULE="django_celery_project.settings"

# Start Django development server
#CMD ["bash", "-c", "python manage.py runserver && celery -A django_celery_project.celery worker --pool=solo -l info && celery -A django_celery_project beat -l info"]

# Run Django migrations
RUN python manage.py migrate

# Start Django development server
CMD ["python", "manage.py", "runserver", "0.0.0.0"]
#ENTRYPOINT ["python", "manage.py"]

#ENTRYPOINT [ "python" "manage.py"]
#CMD [ "runserver", "0.0.0.0:8000" ]

