import datetime
from collections import defaultdict, deque
from typing import List, Dict, Tuple, Any, Set

def calculate_urgency_score(due_date: datetime.date) -> float:
    """
    Calculate urgency score based on due date.
    Higher score means more urgent.
    Using the theoretical design approach:
    - Overdue tasks: 15
    - Due today: 12
    - Due in 1-3 days: 10
    - Due in 4-7 days: 7
    - Due later: 3
    """
    today = datetime.date.today()
    delta = due_date - today
    
    if delta.days < 0:
        # Past due tasks get highest urgency
        return 15.0
    elif delta.days == 0:
        # Due today
        return 12.0
    elif delta.days <= 3:
        # Due in 1-3 days
        return 10.0
    elif delta.days <= 7:
        # Due in 4-7 days
        return 7.0
    else:
        # Due in more than a week
        return 3.0

def calculate_importance_score(importance: int) -> float:
    """
    Direct mapping from user input (1-10 scale) as per theoretical design.
    """
    return float(importance)

def calculate_effort_score(estimated_hours: int) -> float:
    """
    Calculate effort score - lower effort tasks get higher scores.
    Using the theoretical design approach:
    - 1 hour or less: 8
    - 2-3 hours: 5
    - More than 3 hours: 2
    """
    if estimated_hours <= 1:
        return 8.0
    elif estimated_hours <= 3:
        return 5.0
    else:
        return 2.0

def calculate_dependency_score(task_id: int, dependency_counts: Dict[int, int]) -> float:
    """
    Calculate dependency score based on how many tasks depend on this task.
    Direct count as per theoretical design.
    """
    return float(dependency_counts.get(task_id, 0))

def build_dependency_graph(tasks: List[Dict[str, Any]]) -> Dict[int, List[int]]:
    """
    Build a dependency graph from tasks.
    Returns a dictionary mapping task IDs to lists of tasks they depend on.
    """
    graph = defaultdict(list)
    for task in tasks:
        task_id = task.get('id')
        dependencies = task.get('dependencies', [])
        if task_id is not None:
            # Filter out self-dependencies to prevent circular references
            filtered_dependencies = [dep for dep in dependencies if dep != task_id]
            graph[task_id] = filtered_dependencies
    return graph

def find_circular_dependencies(graph: Dict[int, List[int]]) -> List[List[int]]:
    """
    Find all circular dependencies in the graph using DFS.
    Returns a list of cycles, where each cycle is a list of task IDs.
    """
    visiting = set()
    visited = set()
    cycles = []
    
    def dfs(node, path):
        if node in visiting:
            # Found a cycle
            cycle_start = path.index(node)
            cycle = path[cycle_start:] + [node]
            cycles.append(cycle)
            return
        if node in visited:
            return
        
        visiting.add(node)
        path.append(node)
        
        for neighbor in graph.get(node, []):
            dfs(neighbor, path)
        
        path.pop()
        visiting.remove(node)
        visited.add(node)
    
    for node in graph:
        if node not in visited:
            dfs(node, [])
    
    return cycles

def detect_circular_dependencies(graph: Dict[int, List[int]]) -> bool:
    """
    Detect circular dependencies using DFS.
    Returns True if circular dependencies exist.
    """
    visiting = set()
    visited = set()
    
    def dfs(node):
        if node in visiting:
            return True  # Circular dependency detected
        if node in visited:
            return False
        
        visiting.add(node)
        for neighbor in graph.get(node, []):
            if dfs(neighbor):
                return True
        visiting.remove(node)
        visited.add(node)
        return False
    
    for node in graph:
        if node not in visited:
            if dfs(node):
                return True
    return False

def visualize_dependency_graph(graph: Dict[int, List[int]], task_titles: Dict[int, str]) -> str:
    """
    Create a text-based visualization of the dependency graph.
    
    Args:
        graph: Dictionary mapping task IDs to their dependencies
        task_titles: Dictionary mapping task IDs to task titles
    
    Returns:
        String representation of the dependency graph
    """
    if not graph:
        return "No dependencies found."
    
    lines = ["Dependency Graph Visualization:"]
    lines.append("=" * 30)
    
    # Show each task and its dependencies
    for task_id in sorted(graph.keys()):
        task_name = task_titles.get(task_id, f"Task {task_id}")
        dependencies = graph[task_id]
        
        if dependencies:
            dep_names = [task_titles.get(dep_id, f"Task {dep_id}") for dep_id in dependencies]
            lines.append(f"{task_name} -> {', '.join(dep_names)}")
        else:
            lines.append(f"{task_name} -> (no dependencies)")
    
    return "\n".join(lines)

def count_dependencies(dependency_graph: Dict[int, List[int]]) -> Dict[int, int]:
    """
    Count how many tasks depend on each task.
    Returns a dictionary mapping task IDs to dependency counts.
    """
    dependency_counts = defaultdict(int)
    for task_id, dependencies in dependency_graph.items():
        for dep_id in dependencies:
            dependency_counts[dep_id] += 1
    return dependency_counts

def calculate_priority_score(
    task: Dict[str, Any], 
    dependency_counts: Dict[int, int],
    weights: Dict[str, float] = None,
    strategy: str = "smart"
) -> float:
    """
    Calculate the priority score for a task based on multiple factors.
    
    Args:
        task: Dictionary containing task information
        dependency_counts: Dictionary mapping task IDs to how many tasks depend on them
        weights: Optional dictionary of factor weights
        strategy: Sorting strategy to use ("smart", "fastest", "high-impact", "deadline")
    
    Returns:
        Priority score as a float
    """
    # Strategy-based weights
    if strategy == "fastest":
        # Prioritize low-effort tasks
        weights = {
            'urgency': 0.2,
            'importance': 0.2,
            'effort': 0.5,  # High weight for effort (inverted in scoring)
            'dependencies': 0.1
        }
    elif strategy == "high-impact":
        # Prioritize importance over everything
        weights = {
            'urgency': 0.1,
            'importance': 0.7,  # High weight for importance
            'effort': 0.1,
            'dependencies': 0.1
        }
    elif strategy == "deadline":
        # Prioritize based on due date
        weights = {
            'urgency': 0.8,  # High weight for urgency
            'importance': 0.1,
            'effort': 0.05,
            'dependencies': 0.05
        }
    else:
        # Smart Balance (default)
        if weights is None:
            weights = {
                'urgency': 0.4,
                'importance': 0.3,
                'effort': 0.2,
                'dependencies': 0.1
            }
    
    # Extract task attributes
    due_date = task.get('due_date')
    importance = task.get('importance', 1)
    estimated_hours = task.get('estimated_hours', 1)
    task_id = task.get('id')
    
    # Validate required fields
    if due_date is None:
        # Assign a default date far in the future if missing
        due_date = datetime.date.today() + datetime.timedelta(days=365)
    
    # Calculate individual scores
    urgency_score = calculate_urgency_score(due_date)
    importance_score = calculate_importance_score(importance)
    effort_score = calculate_effort_score(estimated_hours)
    dependency_score = calculate_dependency_score(task_id, dependency_counts)
    
    # For "fastest wins" strategy, we want to prioritize low-effort tasks
    # So we'll invert the effort score (higher score for lower effort)
    if strategy == "fastest":
        # Invert effort score for fastest wins strategy
        effort_score = 10.0 - effort_score  # Invert so low effort gets high score
    
    # Calculate weighted final score
    final_score = (
        weights['urgency'] * urgency_score +
        weights['importance'] * importance_score +
        weights['effort'] * effort_score +
        weights['dependencies'] * dependency_score
    )
    
    return final_score

def analyze_tasks(tasks: List[Dict[str, Any]], strategy: str = "smart") -> List[Dict[str, Any]]:
    """
    Analyze a list of tasks and return them sorted by priority score.
    
    Args:
        tasks: List of task dictionaries
        strategy: Sorting strategy to use ("smart", "fastest", "high-impact", "deadline")
        
    Returns:
        List of tasks with priority scores, sorted by priority (highest first)
    """
    # Build dependency graph (filtering out self-dependencies)
    dependency_graph = build_dependency_graph(tasks)
    
    # Check for circular dependencies (excluding self-dependencies)
    has_circular_deps = detect_circular_dependencies(dependency_graph)
    circular_deps_details = []
    
    if has_circular_deps:
        # Find detailed circular dependencies for visualization
        circular_deps_details = find_circular_dependencies(dependency_graph)
    
    # Count dependencies for each task
    dependency_counts = count_dependencies(dependency_graph)
    
    # Create task titles mapping for visualization
    task_titles = {task['id']: task['title'] for task in tasks if 'id' in task and 'title' in task}
    
    # Calculate scores for each task
    scored_tasks = []
    for task in tasks:
        score = calculate_priority_score(task, dependency_counts, strategy=strategy)
        task_with_score = task.copy()
        task_with_score['priority_score'] = round(score, 4)
        task_with_score['has_circular_dependencies'] = has_circular_deps and len(circular_deps_details) > 0
        if circular_deps_details:
            task_with_score['circular_dependencies'] = circular_deps_details
        # Add graph visualization
        task_with_score['dependency_graph_visualization'] = visualize_dependency_graph(dependency_graph, task_titles)
        scored_tasks.append(task_with_score)
    
    # Sort by priority score (highest first)
    scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
    
    return scored_tasks

def suggest_top_tasks(tasks: List[Dict[str, Any]], count: int = 3) -> List[Dict[str, Any]]:
    """
    Suggest the top N tasks to work on today with explanations.
    
    Args:
        tasks: List of task dictionaries
        count: Number of top tasks to return (default: 3)
        
    Returns:
        List of top tasks with explanations
    """
    # First analyze all tasks
    scored_tasks = analyze_tasks(tasks)
    
    # Take top N tasks
    top_tasks = scored_tasks[:count]
    
    # Add explanations for each top task
    explained_tasks = []
    for task in top_tasks:
        explanation = generate_explanation(task, scored_tasks)
        task_with_explanation = task.copy()
        task_with_explanation['explanation'] = explanation
        explained_tasks.append(task_with_explanation)
    
    return explained_tasks

def generate_explanation(task: Dict[str, Any], all_tasks: List[Dict[str, Any]]) -> str:
    """
    Generate an explanation for why a task was prioritized.
    """
    explanations = []
    
    # Get scores for comparison
    urgency_score = calculate_urgency_score(task.get('due_date', datetime.date.today() + datetime.timedelta(days=365)))
    importance_score = calculate_importance_score(task.get('importance', 1))
    effort_score = calculate_effort_score(task.get('estimated_hours', 1))
    
    # Urgency explanation
    if urgency_score >= 12.0:
        explanations.append("This task is urgent (due today or past due)")
    elif urgency_score >= 10.0:
        explanations.append("This task is due soon (within 3 days)")
    elif urgency_score >= 7.0:
        explanations.append("This task is due this week")
    
    # Importance explanation
    if task.get('importance', 1) >= 8:
        explanations.append("This task is highly important")
    elif task.get('importance', 1) >= 5:
        explanations.append("This task has moderate importance")
    
    # Effort explanation
    if effort_score >= 8.0:
        explanations.append("This task can be completed quickly")
    elif effort_score <= 2.0:
        explanations.append("This task requires significant effort")
    
    # Dependency explanation
    dependency_count = len(task.get('dependencies', []))
    if dependency_count > 0:
        explanations.append(f"This task blocks {dependency_count} other tasks")
    
    # Combine explanations
    if explanations:
        return "; ".join(explanations) + "."
    else:
        return "This task was selected based on balanced priority factors."