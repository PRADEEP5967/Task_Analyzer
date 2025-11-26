from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskInputSerializer
from .scoring import analyze_tasks, suggest_top_tasks
import datetime

# Global variable to store analyzed tasks (in a real app, this would be in a database)
analyzed_tasks_storage = []

@api_view(['GET'])
def api_root(request):
    """
    API root endpoint that lists available endpoints.
    """
    return Response({
        "message": "Smart Task Analyzer API",
        "version": "1.0",
        "description": "A smart task prioritization system that analyzes tasks based on urgency, importance, effort, and dependencies.",
        "documentation": "For detailed API documentation, visit: /api-docs/",
        "endpoints": {
            "root": {
                "url": "/api/tasks/",
                "method": "GET",
                "description": "API root endpoint with information about all available endpoints"
            },
            "analyze": {
                "url": "/api/tasks/analyze/",
                "method": "POST",
                "description": "Analyze tasks and calculate priority scores with detailed breakdowns",
                "request_body": {
                    "tasks": [
                        {
                            "id": 1,
                            "title": "Task Title",
                            "due_date": "YYYY-MM-DD",
                            "estimated_hours": 5,
                            "importance": 8,
                            "dependencies": [2, 3]
                        }
                    ],
                    "strategy": "smart"  # Options: "smart", "fastest", "high-impact", "deadline"
                },
                "response": [
                    {
                        "title": "Task Title",
                        "score": 7.5,
                        "due_date": "YYYY-MM-DD",
                        "estimated_hours": 5,
                        "importance": 8,
                        "dependencies": [2, 3],
                        "reasons": {
                            "urgency": "Score: 8.0",
                            "importance": "Rating: 8.0",
                            "effort": "Hours: 5",
                            "dependencies": "Blocking: 2 tasks"
                        },
                        "priority_factors": {
                            "urgency_level": "High",
                            "importance_level": "High",
                            "effort_level": "Medium"
                        }
                    }
                ]
            },
            "suggest": {
                "url": "/api/tasks/suggest/",
                "method": "GET",
                "description": "Get top task suggestions with explanations for today's priorities",
                "response": {
                    "top_tasks": [
                        {
                            "title": "Task Title",
                            "reason": "Due in 3 days, High importance (8/10), Blocks 2 other tasks",
                            "priority_score": 8.5,
                            "rank": 1,
                            "estimated_completion_time": "5 hours",
                            "urgency_level": "Medium",
                            "importance_level": "High",
                            "effort_level": "Medium",
                            "due_date": "YYYY-MM-DD",
                            "estimated_hours": 5,
                            "importance": 8,
                            "dependencies": [2, 3]
                        }
                    ],
                    "total_analyzed_tasks": 5,
                    "analysis_timestamp": "2025-11-26T10:30:00Z"
                }
            }
        },
        "sorting_strategies": {
            "smart": "Balanced algorithm considering all factors",
            "fastest": "Prioritize low-effort tasks",
            "high-impact": "Prioritize importance over everything",
            "deadline": "Prioritize based on due date"
        },
        "features": [
            "Priority Scoring Algorithm",
            "Circular Dependency Detection",
            "Dependency Graph Visualization",
            "Task Suggestions with Explanations",
            "Multiple Sorting Strategies"
        ]
    })

@api_view(['POST'])
def analyze_tasks_view(request):
    """
    Accept a list of tasks and return them sorted by priority score.
    Each task includes its calculated score and reasons.
    """
    global analyzed_tasks_storage
    
    # Check if request data is a dict with tasks and strategy, or just a list of tasks
    if isinstance(request.data, dict):
        tasks_data = request.data.get('tasks', [])
        strategy = request.data.get('strategy', 'smart')
    elif isinstance(request.data, list):
        tasks_data = request.data
        strategy = request.data[0].get('strategy', 'smart') if len(request.data) > 0 and isinstance(request.data[0], dict) and 'strategy' in request.data[0] else 'smart'
        # Remove strategy from individual tasks if present
        for task in tasks_data:
            if isinstance(task, dict) and 'strategy' in task:
                del task['strategy']
    else:
        return Response(
            {"error": "Expected a list of tasks or a dictionary with tasks and strategy"}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not isinstance(tasks_data, list):
        return Response(
            {"error": "Expected a list of tasks"}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate each task
    validated_tasks = []
    for i, task_data in enumerate(tasks_data):
        serializer = TaskInputSerializer(data=task_data)
        if serializer.is_valid():
            validated_tasks.append(serializer.validated_data)
        else:
            return Response(
                {"error": f"Invalid task at index {i}", "details": serializer.errors}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # Analyze tasks
    try:
        scored_tasks = analyze_tasks(validated_tasks, strategy)
        # Store for later use by suggest endpoint
        analyzed_tasks_storage = scored_tasks
        
        # Convert to the format specified in the theoretical design
        result = []
        for task in scored_tasks:
            # Calculate individual component scores for detailed breakdown
            from .scoring import calculate_urgency_score, calculate_importance_score, calculate_effort_score, calculate_dependency_score, count_dependencies, build_dependency_graph
            
            # Build dependency counts for this task
            dependency_graph = build_dependency_graph(validated_tasks)
            dependency_counts = count_dependencies(dependency_graph)
            
            # Calculate individual scores
            urgency_score = calculate_urgency_score(task.get("due_date", datetime.date.today() + datetime.timedelta(days=365)))
            importance_score = calculate_importance_score(task.get('importance', 1))
            effort_score = calculate_effort_score(task.get('estimated_hours', 1))
            dependency_score = calculate_dependency_score(task.get('id'), dependency_counts)
            
            # Prepare task result with enhanced information
            task_result = {
                "title": task["title"],
                "score": round(task["priority_score"], 1),
                "due_date": task.get("due_date"),
                "estimated_hours": task.get("estimated_hours"),
                "importance": task.get("importance"),
                "dependencies": task.get("dependencies", []),
                "urgency_score": urgency_score,
                "importance_score": importance_score,
                "effort_score": effort_score,
                "dependency_score": dependency_score,
                "reasons": {
                    "urgency": f"Score: {urgency_score}",
                    "importance": f"Rating: {importance_score}",
                    "effort": f"Hours: {task.get('estimated_hours', 1)}",
                    "dependencies": f"Blocking: {dependency_score} tasks"
                },
                "priority_factors": {
                    "urgency_level": get_urgency_level(task.get("due_date")),
                    "importance_level": get_importance_level(task.get('importance', 1)),
                    "effort_level": get_effort_level(task.get('estimated_hours', 1))
                }
            }
            
            # Add circular dependency information if present
            if task.get("has_circular_dependencies", False):
                task_result["warning"] = "Circular dependencies detected in task dependencies"
                if "circular_dependencies" in task:
                    task_result["circular_dependencies"] = task["circular_dependencies"]
            
            # Add dependency graph visualization if present
            if "dependency_graph_visualization" in task:
                task_result["dependency_graph"] = task["dependency_graph_visualization"]
            
            result.append(task_result)
        
        return Response(result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {"error": f"Error analyzing tasks: {str(e)}"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def suggest_tasks_view(request):
    """
    Return the top 3 tasks the user should work on today, with 
    explanations for why each was chosen.
    """
    global analyzed_tasks_storage
    
    # If no tasks have been analyzed yet, return empty result
    if not analyzed_tasks_storage:
        return Response({
            "top_tasks": [],
            "message": "No tasks have been analyzed yet. Please use POST /api/tasks/analyze/ first."
        }, status=status.HTTP_200_OK)
    
    try:
        # Get top 3 tasks with detailed explanations
        top_tasks = suggest_top_tasks(analyzed_tasks_storage, count=3)
        
        # Convert to the format specified in the theoretical design
        result_tasks = []
        for i, task in enumerate(top_tasks):
            # Generate explanation based on key factors
            explanation_parts = []
            
            # Urgency explanation
            if task.get("due_date"):
                from datetime import date
                days_left = (task["due_date"] - date.today()).days
                if days_left < 0:
                    explanation_parts.append(f"Overdue by {abs(days_left)} days")
                elif days_left == 0:
                    explanation_parts.append("Due today")
                elif days_left <= 3:
                    explanation_parts.append(f"Due in {days_left} days")
                else:
                    explanation_parts.append(f"Due in {days_left} days")
            
            # Importance explanation
            importance = task.get("importance", 1)
            if importance >= 8:
                explanation_parts.append(f"High importance ({importance}/10)")
            elif importance >= 5:
                explanation_parts.append(f"Medium importance ({importance}/10)")
            
            # Quick win check
            effort = task.get("estimated_hours", 1)
            if effort <= 3:
                explanation_parts.append("Quick to complete")
            
            # Dependency explanation
            dependency_count = len(task.get("dependencies", []))
            if dependency_count > 0:
                explanation_parts.append(f"Blocks {dependency_count} other tasks")
            
            # Circular dependency warning
            if task.get("has_circular_dependencies", False):
                explanation_parts.append("WARNING: Circular dependencies detected")
            
            # Create final explanation
            if explanation_parts:
                explanation = ", ".join(explanation_parts)
            else:
                explanation = "Well-balanced priority factors"
            
            # Enhanced task suggestion with modern features
            result_tasks.append({
                "title": task["title"],
                "reason": explanation,
                "priority_score": round(task.get("priority_score", 0), 1),
                "rank": i + 1,
                "estimated_completion_time": f"{task.get('estimated_hours', 1)} hours",
                "urgency_level": get_urgency_level(task.get("due_date")),
                "importance_level": get_importance_level(importance),
                "effort_level": get_effort_level(effort),
                # Add task details
                "due_date": task.get("due_date").strftime("%Y-%m-%d") if task.get("due_date") else None,
                "estimated_hours": task.get("estimated_hours"),
                "importance": task.get("importance"),
                "dependencies": task.get("dependencies", [])
            })
        
        # Check if there are circular dependencies in any tasks
        has_circular_deps = any(task.get("has_circular_dependencies", False) for task in analyzed_tasks_storage)
        response_data = {
            "top_tasks": result_tasks,
            "total_analyzed_tasks": len(analyzed_tasks_storage),
            "analysis_timestamp": datetime.datetime.now().isoformat()
        }
        
        if has_circular_deps:
            response_data["warning"] = "Circular dependencies detected in task dependencies. Please review the task dependencies."
        
        return Response(response_data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {"error": f"Error suggesting tasks: {str(e)}"}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

def get_urgency_level(due_date):
    """Get urgency level based on due date."""
    if not due_date:
        return "Low"
    
    from datetime import date
    days_left = (due_date - date.today()).days
    
    if days_left < 0:
        return "Critical"
    elif days_left <= 1:
        return "High"
    elif days_left <= 3:
        return "Medium"
    elif days_left <= 7:
        return "Low"
    else:
        return "Very Low"

def get_importance_level(importance):
    """Get importance level based on importance score."""
    if importance >= 8:
        return "High"
    elif importance >= 5:
        return "Medium"
    else:
        return "Low"

def get_effort_level(estimated_hours):
    """Get effort level based on estimated hours."""
    if estimated_hours <= 1:
        return "Low"
    elif estimated_hours <= 3:
        return "Medium"
    elif estimated_hours <= 8:
        return "High"
    else:
        return "Very High"
