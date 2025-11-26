from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    dependencies = serializers.PrimaryKeyRelatedField(
        queryset=Task.objects.all(), 
        many=True, 
        required=False
    )
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'due_date', 'estimated_hours', 'importance', 'dependencies']
        
    def validate_importance(self, value):
        """Validate that importance is between 1 and 10"""
        if not 1 <= value <= 10:
            raise serializers.ValidationError("Importance must be between 1 and 10")
        return value
    
    def validate_estimated_hours(self, value):
        """Validate that estimated hours is positive"""
        if value <= 0:
            raise serializers.ValidationError("Estimated hours must be greater than 0")
        return value

class TaskInputSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    title = serializers.CharField(max_length=200)
    due_date = serializers.DateField()
    estimated_hours = serializers.IntegerField()
    importance = serializers.IntegerField()
    dependencies = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=[]
    )
    
    def validate_importance(self, value):
        """Validate that importance is between 1 and 10"""
        if not 1 <= value <= 10:
            raise serializers.ValidationError("Importance must be between 1 and 10")
        return value
    
    def validate_estimated_hours(self, value):
        """Validate that estimated hours is positive"""
        if value <= 0:
            raise serializers.ValidationError("Estimated hours must be greater than 0")
        return value