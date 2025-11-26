from django.contrib import admin
from .models import Task

# Don't register the Task model with admin to avoid compatibility issues
# The assignment states "No authentication system needed for this assignment"
# so we don't need the admin interface for this model

# If you want to completely disable admin for this app, you can also unregister it:
# admin.site.unregister(Task)
