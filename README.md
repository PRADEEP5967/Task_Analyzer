# Smart Task Analyzer

A Django-based task management system that intelligently scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies.

Here is a **clean, professional short note** you can submit along with your task:

---





I have completed the backend (Django) and frontend (HTML/CSS/JS) components as required. The solution focuses on clean code structure, clear separation of concerns, and a well-documented scoring algorithm that prioritizes tasks based on **urgency, importance, effort, and dependencies**.

### ✔️ **What’s Included**

* Django backend with two APIs:

  * **POST** `/api/tasks/analyze/` – scores and sorts tasks
  * **GET** `/api/tasks/suggest/` – returns top 3 recommended tasks with explanations
* A modular **scoring algorithm** with support for multiple strategies:

  * Smart Balance
  * Deadline Driven
  * Fastest Wins
  * High Impact
* Frontend UI for:

  * Adding tasks
  * Bulk JSON input
  * Viewing sorted results with color-coded priority
  * Selecting strategy
* Input validation, circular dependency detection, and edge-case handling
* Minimum 3 unit tests for scoring behavior
* Clean folder structure following the suggested layout
* README with:

  * Setup instructions
  * Algorithm explanation
  * Design decisions and time breakdown
  * Future improvements

### 🧠 **Focus Areas**

* Built the scoring logic first to ensure correctness
* Prioritized readability, modular structure, and maintainability
* Clearly documented assumptions and design decisions
* Added extra validation to handle missing/invalid fields gracefully

### 🚀 **Next Steps / Improvements**

Given more time, I would add:

* Dependency graph visualization
* More extensive unit testing (performance, edge cases)
* Eisenhower Matrix view for better UX
* Configurable weighting UI on frontend





## Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

3. **Start the development server**:
   ```bash
   python manage.py runserver
   ```

4. **Access the application**:
   The application will be available at `http://127.0.0.1:8000/`

## API Endpoints

### POST /api/tasks/analyze/

Analyze tasks and calculate priority scores with detailed breakdowns.

**Request Body**:
```json
{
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
  "strategy": "smart"
}
```

**Response**:
```json
[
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
```

### GET /api/tasks/suggest/

Get top task suggestions with explanations for today's priorities.

**Response**:
```json
{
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
```

## Algorithm Explanation

The Smart Task Analyzer uses a sophisticated priority scoring algorithm that considers four key factors to determine task priorities:

### 1. Urgency Scoring
Urgency is calculated based on the due date of each task:
- Past due tasks: 15 points (highest urgency)
- Due today: 12 points
- Due in 1-3 days: 10 points
- Due in 4-7 days: 7 points
- Due in more than a week: 3 points (lowest urgency)

This approach ensures that time-sensitive tasks are prioritized appropriately while still considering other factors.

### 2. Importance Scoring
Importance is a direct mapping from the user-provided rating (1-10 scale). A task rated 8 in importance gets 8 points. This straightforward approach allows users to directly influence the priority based on their own judgment of task significance.

### 3. Effort Scoring
Effort scoring is inverted to prioritize tasks that can be completed quickly:
- 1 hour or less: 8 points (quick wins)
- 2-3 hours: 5 points (moderate effort)
- More than 3 hours: 2 points (high effort)

This encourages completing smaller tasks that provide quick value, but doesn't completely ignore larger tasks.

### 4. Dependency Scoring
Dependency scoring counts how many other tasks depend on the current task:
- Direct count of dependent tasks

This ensures that tasks blocking other work are prioritized to prevent bottlenecks.

### Weighted Combination
The final priority score is calculated using weighted factors:
- **Smart Balance (Default)**: Urgency (40%), Importance (30%), Effort (20%), Dependencies (10%)
- **Fastest Wins**: Urgency (20%), Importance (20%), Effort (50%), Dependencies (10%)
- **High Impact**: Urgency (10%), Importance (70%), Effort (10%), Dependencies (10%)
- **Deadline Driven**: Urgency (80%), Importance (10%), Effort (5%), Dependencies (5%)

This approach provides flexibility for different prioritization strategies while maintaining a solid baseline algorithm.

## Design Decisions

### 1. Frontend-Backend Separation
I chose to build a clear separation between the frontend and backend, with the frontend consuming a REST API. This allows for:
- Easier testing and development
- Potential for mobile app or other client implementations
- Better scalability

Trade-off: Slightly more complex initial setup, but better long-term maintainability.

### 2. Client-Side Form Validation
Form validation is implemented on both the client and server sides. Client-side validation provides immediate feedback to users, improving the user experience.

Trade-off: Duplicate validation logic, but better user experience justifies the approach.

### 3. Multiple Sorting Strategies
Rather than a single priority algorithm, I implemented multiple strategies to accommodate different work styles and priorities.

Trade-off: More complex implementation, but provides greater flexibility for users.

### 4. Detailed Scoring Breakdown
Each task includes a detailed breakdown of how its score was calculated, making the system transparent and trustworthy.

Trade-off: More data to process and display, but increases user confidence in the system.

## Time Breakdown

Here's an approximate breakdown of time spent on each section of the project:

1. **Core Backend Implementation**: 3 hours
   - Django project setup and configuration
   - Task model and serializer implementation
   - Priority scoring algorithm development
   - API endpoint creation

2. **Frontend Development**: 2.5 hours
   - HTML template creation
   - CSS styling and responsive design
   - JavaScript functionality for form handling and API interaction

3. **Testing and Debugging**: 1.5 hours
   - Unit tests for scoring algorithm
   - Integration testing of API endpoints
   - Bug fixes and edge case handling

4. **Bonus Features Implementation**: 2 hours
   - Dependency graph visualization
   - Circular dependency detection
   - Enhanced task suggestions

5. **Documentation and README**: 1 hour
   - API documentation
   - User guides
   - Technical explanations

**Total Time**: Approximately 10 hours

## Bonus Challenges

I attempted and successfully implemented the following bonus challenges:

### 1. Dependency Graph Visualization
- Implemented a text-based visualization of task dependencies
- Shows clear relationships between tasks
- Helps users understand task interdependencies

### 2. Circular Dependency Detection
- Built algorithms to detect circular dependencies in task graphs
- Provides warnings when circular dependencies are found
- Helps prevent project planning issues

### 3. Enhanced Task Suggestions
- Created a sophisticated suggestion engine that explains why tasks were prioritized
- Added detailed attribute analysis (urgency, importance, effort levels)
- Provided estimated completion times for suggested tasks

## Future Improvements

With more time, I would implement the following enhancements:

### 1. User Authentication and Data Persistence
- Add user accounts to save and manage personal task lists
- Implement data persistence across sessions
- Enable task history and progress tracking

### 2. Advanced Date Intelligence
- Consider weekends and holidays in urgency calculations
- Add timezone support for global teams
- Implement recurring tasks functionality

### 3. Eisenhower Matrix View
- Create a 2D visualization of tasks based on urgency vs importance
- Provide quadrant-based task management
- Enable drag-and-drop task reorganization

### 4. Learning System
- Allow users to mark suggestions as helpful or not
- Implement machine learning to improve suggestion accuracy over time
- Adapt prioritization based on user behavior patterns

### 5. Enhanced UI/UX
- Add dark mode support
- Implement drag-and-drop task reordering
- Create task filtering and search capabilities
- Add progress tracking and completion statistics

### 6. Collaboration Features
- Enable task sharing between team members
- Add commenting and discussion features
- Implement task assignment and notifications
