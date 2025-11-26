from django.test import TestCase
from django.utils import timezone
from .models import Task
from .scoring import (
    calculate_urgency_score,
    calculate_importance_score,
    calculate_effort_score,
    calculate_dependency_score,
    build_dependency_graph,
    find_circular_dependencies,
    detect_circular_dependencies,
    visualize_dependency_graph,
    count_dependencies,
    calculate_priority_score,
    analyze_tasks,
    suggest_top_tasks,
    generate_explanation
)
from .views import get_urgency_level, get_importance_level, get_effort_level
import datetime


class ScoringAlgorithmTest(TestCase):
    """Test cases for the task scoring algorithm components."""

    def setUp(self):
        """Set up test data."""
        self.today = datetime.date.today()
        self.tomorrow = self.today + datetime.timedelta(days=1)
        self.next_week = self.today + datetime.timedelta(days=7)
        self.past_due = self.today - datetime.timedelta(days=3)

    def test_calculate_urgency_score(self):
        """Test urgency score calculation."""
        # Past due tasks
        self.assertEqual(calculate_urgency_score(self.past_due), 15.0)
        
        # Due today
        self.assertEqual(calculate_urgency_score(self.today), 12.0)
        
        # Due in 1-3 days
        self.assertEqual(calculate_urgency_score(self.tomorrow), 10.0)
        
        # Due in 4-7 days
        self.assertEqual(calculate_urgency_score(self.next_week), 7.0)
        
        # Due in more than a week
        future_date = self.today + datetime.timedelta(days=10)
        self.assertEqual(calculate_urgency_score(future_date), 3.0)

    def test_calculate_importance_score(self):
        """Test importance score calculation."""
        # Direct mapping from 1-10 scale
        self.assertEqual(calculate_importance_score(1), 1.0)
        self.assertEqual(calculate_importance_score(5), 5.0)
        self.assertEqual(calculate_importance_score(10), 10.0)

    def test_calculate_effort_score(self):
        """Test effort score calculation."""
        # 1 hour or less
        self.assertEqual(calculate_effort_score(1), 8.0)
        
        # 2-3 hours
        self.assertEqual(calculate_effort_score(2), 5.0)
        self.assertEqual(calculate_effort_score(3), 5.0)
        
        # More than 3 hours
        self.assertEqual(calculate_effort_score(4), 2.0)
        self.assertEqual(calculate_effort_score(10), 2.0)

    def test_build_dependency_graph(self):
        """Test dependency graph building."""
        tasks = [
            {'id': 1, 'dependencies': [2, 3]},
            {'id': 2, 'dependencies': [3]},
            {'id': 3, 'dependencies': []}
        ]
        
        graph = build_dependency_graph(tasks)
        expected = {1: [2, 3], 2: [3], 3: []}
        self.assertEqual(graph, expected)

    def test_find_circular_dependencies(self):
        """Test circular dependency detection."""
        # Graph with circular dependency: 1 -> 2 -> 3 -> 1
        graph = {1: [2], 2: [3], 3: [1]}
        cycles = find_circular_dependencies(graph)
        self.assertTrue(len(cycles) > 0)
        
        # Graph without circular dependencies
        graph = {1: [2], 2: [3], 3: []}
        cycles = find_circular_dependencies(graph)
        self.assertEqual(cycles, [])

    def test_detect_circular_dependencies(self):
        """Test circular dependency detection boolean function."""
        # Graph with circular dependency
        graph = {1: [2], 2: [3], 3: [1]}
        self.assertTrue(detect_circular_dependencies(graph))
        
        # Graph without circular dependencies
        graph = {1: [2], 2: [3], 3: []}
        self.assertFalse(detect_circular_dependencies(graph))

    def test_visualize_dependency_graph(self):
        """Test dependency graph visualization."""
        graph = {1: [2, 3], 2: [3], 3: []}
        task_titles = {1: "Task 1", 2: "Task 2", 3: "Task 3"}
        
        visualization = visualize_dependency_graph(graph, task_titles)
        self.assertIn("Task 1 -> Task 2, Task 3", visualization)
        self.assertIn("Task 2 -> Task 3", visualization)
        self.assertIn("Task 3 -> (no dependencies)", visualization)

    def test_count_dependencies(self):
        """Test dependency counting."""
        # Task 3 is depended on by tasks 1 and 2
        dependency_graph = {1: [3], 2: [3], 3: []}
        counts = count_dependencies(dependency_graph)
        self.assertEqual(counts[3], 2)
        self.assertEqual(counts.get(1, 0), 0)

    def test_calculate_priority_score(self):
        """Test priority score calculation."""
        task = {
            'due_date': self.tomorrow,
            'importance': 8,
            'estimated_hours': 2
        }
        dependency_counts = {1: 2}  # Task 1 blocks 2 other tasks
        
        # Test smart balance strategy
        score = calculate_priority_score(task, dependency_counts, strategy="smart")
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)
        
        # Test fastest wins strategy
        score = calculate_priority_score(task, dependency_counts, strategy="fastest")
        self.assertIsInstance(score, float)
        
        # Test high impact strategy
        score = calculate_priority_score(task, dependency_counts, strategy="high-impact")
        self.assertIsInstance(score, float)
        
        # Test deadline strategy
        score = calculate_priority_score(task, dependency_counts, strategy="deadline")
        self.assertIsInstance(score, float)

    def test_analyze_tasks(self):
        """Test task analysis function."""
        tasks = [
            {
                'id': 1,
                'title': 'Urgent Task',
                'due_date': self.tomorrow,
                'estimated_hours': 2,
                'importance': 9,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Less Urgent Task',
                'due_date': self.next_week,
                'estimated_hours': 5,
                'importance': 6,
                'dependencies': [1]
            }
        ]
        
        scored_tasks = analyze_tasks(tasks)
        self.assertEqual(len(scored_tasks), 2)
        self.assertIn('priority_score', scored_tasks[0])
        self.assertIn('priority_score', scored_tasks[1])
        
        # First task should have higher priority due to urgency and importance
        self.assertGreater(scored_tasks[0]['priority_score'], scored_tasks[1]['priority_score'])

    def test_suggest_top_tasks(self):
        """Test top task suggestion function."""
        tasks = [
            {
                'id': 1,
                'title': 'High Priority Task',
                'due_date': self.tomorrow,
                'estimated_hours': 2,
                'importance': 9,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Medium Priority Task',
                'due_date': self.next_week,
                'estimated_hours': 3,
                'importance': 6,
                'dependencies': []
            },
            {
                'id': 3,
                'title': 'Low Priority Task',
                'due_date': self.today + datetime.timedelta(days=30),
                'estimated_hours': 8,
                'importance': 3,
                'dependencies': []
            }
        ]
        
        suggestions = suggest_top_tasks(tasks, count=2)
        self.assertEqual(len(suggestions), 2)
        self.assertIn('explanation', suggestions[0])
        self.assertIn('explanation', suggestions[1])

    def test_generate_explanation(self):
        """Test explanation generation."""
        task = {
            'title': 'Test Task',
            'due_date': self.tomorrow,
            'estimated_hours': 2,
            'importance': 8,
            'dependencies': [2, 3]
        }
        all_tasks = [task]
        
        explanation = generate_explanation(task, all_tasks)
        self.assertIsInstance(explanation, str)
        self.assertIn("due soon", explanation)
        self.assertIn("highly important", explanation)
        self.assertIn("blocks 2 other tasks", explanation)


class ViewHelpersTest(TestCase):
    """Test cases for view helper functions."""

    def setUp(self):
        """Set up test data."""
        self.today = datetime.date.today()
        self.tomorrow = self.today + datetime.timedelta(days=1)
        self.past_due = self.today - datetime.timedelta(days=3)

    def test_get_urgency_level(self):
        """Test urgency level determination."""
        # Critical (past due)
        self.assertEqual(get_urgency_level(self.past_due), "Critical")
        
        # High (due today or tomorrow)
        self.assertEqual(get_urgency_level(self.today), "High")
        self.assertEqual(get_urgency_level(self.tomorrow), "High")
        
        # Medium (due in 2-3 days)
        due_in_3_days = self.today + datetime.timedelta(days=3)
        self.assertEqual(get_urgency_level(due_in_3_days), "Medium")
        
        # Low (due in 4-7 days)
        due_in_5_days = self.today + datetime.timedelta(days=5)
        self.assertEqual(get_urgency_level(due_in_5_days), "Low")
        
        # Very Low (due in more than 7 days)
        due_in_10_days = self.today + datetime.timedelta(days=10)
        self.assertEqual(get_urgency_level(due_in_10_days), "Very Low")

    def test_get_importance_level(self):
        """Test importance level determination."""
        # High (8-10)
        self.assertEqual(get_importance_level(8), "High")
        self.assertEqual(get_importance_level(10), "High")
        
        # Medium (5-7)
        self.assertEqual(get_importance_level(5), "Medium")
        self.assertEqual(get_importance_level(7), "Medium")
        
        # Low (1-4)
        self.assertEqual(get_importance_level(1), "Low")
        self.assertEqual(get_importance_level(4), "Low")

    def test_get_effort_level(self):
        """Test effort level determination."""
        # Low (1 hour)
        self.assertEqual(get_effort_level(1), "Low")
        
        # Medium (2-3 hours)
        self.assertEqual(get_effort_level(2), "Medium")
        self.assertEqual(get_effort_level(3), "Medium")
        
        # High (4-8 hours)
        self.assertEqual(get_effort_level(4), "High")
        self.assertEqual(get_effort_level(8), "High")
        
        # Very High (more than 8 hours)
        self.assertEqual(get_effort_level(9), "Very High")
        self.assertEqual(get_effort_level(20), "Very High")


class TaskModelTest(TestCase):
    """Test cases for the Task model."""

    def test_task_creation(self):
        """Test task model creation."""
        task = Task.objects.create(
            title="Test Task",
            due_date=datetime.date.today() + datetime.timedelta(days=5),
            estimated_hours=3,
            importance=7
        )
        
        self.assertEqual(task.title, "Test Task")
        self.assertEqual(task.estimated_hours, 3)
        self.assertEqual(task.importance, 7)
        self.assertIsNotNone(task.id)

    def test_task_string_representation(self):
        """Test task string representation."""
        task = Task.objects.create(
            title="Sample Task",
            due_date=datetime.date.today(),
            estimated_hours=2,
            importance=8
        )
        
        self.assertEqual(str(task), "Sample Task")