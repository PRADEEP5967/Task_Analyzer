document.addEventListener('DOMContentLoaded', function() {
    const addTaskBtn = document.getElementById('add-task-btn');
    const analyzeBtn = document.getElementById('analyze-btn');
    const suggestBtn = document.getElementById('suggest-btn');
    const taskList = document.getElementById('task-list');
    const resultsContainer = document.getElementById('results-container');
    const errorMessage = document.getElementById('error-message');
    const successMessage = document.getElementById('success-message');
    const loadingMessage = document.getElementById('loading-message');
    const taskForm = document.getElementById('task-form');
    
    // Add task button event listener
    addTaskBtn.addEventListener('click', function() {
        addNewTask();
    });
    
    // Analyze tasks button event listener
    analyzeBtn.addEventListener('click', function() {
        collectTasksAndAnalyze(false);
    });
    
    // Suggest tasks button event listener
    suggestBtn.addEventListener('click', function() {
        collectTasksAndAnalyze(true);
    });
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl+Enter to analyze tasks
        if (e.ctrlKey && e.key === 'Enter') {
            collectTasksAndAnalyze(false);
        }
        // Ctrl+Shift+Enter to get suggestions
        if (e.ctrlKey && e.shiftKey && e.key === 'Enter') {
            collectTasksAndAnalyze(true);
        }
    });
    
    // Function to show loading state
    function showLoading() {
        loadingMessage.classList.remove('hidden');
        errorMessage.classList.add('hidden');
        successMessage.classList.add('hidden');
        analyzeBtn.disabled = true;
        suggestBtn.disabled = true;
    }
    
    // Function to hide loading state
    function hideLoading() {
        loadingMessage.classList.add('hidden');
        analyzeBtn.disabled = false;
        suggestBtn.disabled = false;
    }
    
    // Function to clear field errors
    function clearFieldErrors() {
        const errorElements = document.querySelectorAll('.field-error');
        errorElements.forEach(element => {
            element.classList.add('hidden');
            element.textContent = '';
        });
    }
    
    // Function to show field error
    function showFieldError(fieldId, message) {
        const errorElement = document.getElementById(`${fieldId}-error`);
        if (errorElement) {
            errorElement.textContent = message;
            errorElement.classList.remove('hidden');
        }
    }
    
    // Function to collect tasks from form and send to API
    function collectTasksAndAnalyze(isSuggestion) {
        // Clear previous messages and field errors
        hideMessages();
        clearFieldErrors();
        // Remove hideLoading() call here as it was hiding the loading spinner immediately
        
        // Collect tasks from form
        const taskForms = document.querySelectorAll('.task-form-group');
        const tasks = [];
        let hasErrors = false;
        
        // Validate that there are tasks
        if (taskForms.length === 0) {
            showError('Please add at least one task.');
            return;
        }
        
        // Validate each task form
        for (let i = 0; i < taskForms.length; i++) {
            const formGroup = taskForms[i];
            const title = formGroup.querySelector(`input[name="title"]`).value.trim();
            const dueDate = formGroup.querySelector(`input[name="due_date"]`).value;
            const estimatedHours = formGroup.querySelector(`input[name="estimated_hours"]`).value;
            const importance = formGroup.querySelector(`input[name="importance"]`).value;
            const dependenciesStr = formGroup.querySelector(`input[name="dependencies"]`).value;
            
            let taskHasErrors = false;
            
            // Validate required fields
            if (!title) {
                showFieldError(`title-${i}`, 'Title is required');
                taskHasErrors = true;
                hasErrors = true;
            }
            
            if (!dueDate) {
                showFieldError(`due_date-${i}`, 'Due date is required');
                taskHasErrors = true;
                hasErrors = true;
            }
            
            if (!estimatedHours) {
                showFieldError(`hours-${i}`, 'Estimated hours is required');
                taskHasErrors = true;
                hasErrors = true;
            }
            
            if (!importance) {
                showFieldError(`importance-${i}`, 'Importance is required');
                taskHasErrors = true;
                hasErrors = true;
            }
            
            // If required fields are missing, skip further validation for this task
            if (!title || !dueDate || !estimatedHours || !importance) {
                continue;
            }
            
            // Validate numeric fields
            const hours = parseInt(estimatedHours);
            const imp = parseInt(importance);
            
            if (isNaN(hours) || hours < 1) {
                showFieldError(`hours-${i}`, 'Estimated hours must be a positive number');
                taskHasErrors = true;
                hasErrors = true;
            }
            
            if (isNaN(imp) || imp < 1 || imp > 10) {
                showFieldError(`importance-${i}`, 'Importance must be between 1 and 10');
                taskHasErrors = true;
                hasErrors = true;
            }
            
            // Parse dependencies
            let dependencies = [];
            if (dependenciesStr) {
                const deps = dependenciesStr.split(',');
                for (let j = 0; j < deps.length; j++) {
                    const dep = deps[j].trim();
                    if (dep !== '') {
                        const depNum = parseInt(dep);
                        if (isNaN(depNum)) {
                            showFieldError(`dependencies-${i}`, `Invalid dependency format: ${dep}`);
                            taskHasErrors = true;
                            hasErrors = true;
                        } else {
                            dependencies.push(depNum);
                        }
                    }
                }
            }
            
            // Only add task if this task has no errors
            if (!taskHasErrors) {
                tasks.push({
                    id: i + 1,
                    title: title,
                    due_date: dueDate,
                    estimated_hours: hours,
                    importance: imp,
                    dependencies: dependencies
                });
            }
        }
        
        // Check if we have any valid tasks
        if (tasks.length === 0 && !hasErrors) {
            showError('Please fill in all required fields for at least one task.');
            return;
        }
        
        if (hasErrors) {
            showError('Please fix the errors in the form before submitting.');
            return;
        }
        
        // Show loading state
        showLoading();
        
        if (isSuggestion) {
            // For suggestions, first analyze tasks with selected strategy, then get suggestions
            // Get selected strategy
            const strategy = document.getElementById('strategy').value;
            
            // Prepare data to send to analyze API
            const apiData = {
                tasks: tasks,
                strategy: strategy
            };
            
            // First, send tasks to analyze endpoint
            fetch('/api/tasks/analyze/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify(apiData)
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data.error) {
                    throw new Error(data.error);
                }
                // Then, get suggestions from suggest endpoint
                return fetch('/api/tasks/suggest/', {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    }
                });
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data.error) {
                    throw new Error(data.error);
                }
                displayResults(data, true, document.getElementById('strategy').value);
                showSuccess('Top task suggestions generated!');
            })
            .catch(error => {
                console.error('Error:', error);
                showError('Error: ' + error.message);
            })
            .finally(() => {
                hideLoading();
            });
        } else {
            // For analysis, send tasks to analyze endpoint
            // Get selected strategy
            const strategy = document.getElementById('strategy').value;
            
            // Prepare data to send to API
            const apiData = {
                tasks: tasks,
                strategy: strategy
            };
            
            // Send to analyze API
            fetch('/api/tasks/analyze/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify(apiData)
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data.error) {
                    throw new Error(data.error);
                }
                displayResults(data, false, strategy);
                showSuccess('Tasks analyzed and sorted by priority!');
            })
            .catch(error => {
                console.error('Error:', error);
                showError('Error: ' + error.message);
            })
            .finally(() => {
                hideLoading();
            });
        }
    }
    
    // Function to display results
    function displayResults(results, isSuggestion, strategy) {
        const resultsDiv = document.getElementById('results');
        resultsDiv.innerHTML = '';
        
        if (isSuggestion) {
            // Handle suggestion results
            const title = document.createElement('h2');
            title.textContent = 'Top Task Suggestions';
            resultsDiv.appendChild(title);
            
            // Show metadata if available
            if (results.total_analyzed_tasks) {
                const metadataDiv = document.createElement('div');
                metadataDiv.className = 'task-metadata';
                metadataDiv.innerHTML = `<strong>Total Tasks Analyzed:</strong> ${results.total_analyzed_tasks} | <strong>Analysis Time:</strong> ${new Date(results.analysis_timestamp).toLocaleString()}`;
                resultsDiv.appendChild(metadataDiv);
            }
            
            if (results.top_tasks && results.top_tasks.length > 0) {
                results.top_tasks.forEach((task, index) => {
                    const taskDiv = document.createElement('div');
                    taskDiv.className = 'task-item';
                    
                    // Add priority class based on rank
                    if (task.rank === 1) {
                        taskDiv.classList.add('high-priority');
                    } else if (task.rank === 2) {
                        taskDiv.classList.add('medium-priority');
                    } else {
                        taskDiv.classList.add('low-priority');
                    }
                    
                    const headerDiv = document.createElement('div');
                    headerDiv.className = 'task-header';
                    
                    const titleDiv = document.createElement('div');
                    titleDiv.className = 'task-title';
                    titleDiv.textContent = `${task.rank}. ${task.title}`;
                    
                    const scoreDiv = document.createElement('div');
                    scoreDiv.className = 'task-score';
                    scoreDiv.textContent = `Score: ${task.priority_score}`;
                    
                    headerDiv.appendChild(titleDiv);
                    headerDiv.appendChild(scoreDiv);
                    
                    const detailsDiv = document.createElement('div');
                    detailsDiv.className = 'task-details';
                    
                    // Create a modern grid layout for task details
                    const detailsGrid = document.createElement('div');
                    detailsGrid.className = 'task-details-grid';
                    
                    // Show enhanced task details in a structured format
                    const detailsSection = document.createElement('div');
                    detailsSection.className = 'details-section';
                    detailsSection.innerHTML = `
                        <h4>Task Details</h4>
                        <div class="detail-item">
                            <span class="detail-label">Due Date:</span>
                            <span class="detail-value">${task.due_date || 'Not specified'}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">Est. Hours:</span>
                            <span class="detail-value">${task.estimated_hours || 'Not specified'}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">Importance:</span>
                            <span class="detail-value">${task.importance || 'Not specified'}/10</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">Dependencies:</span>
                            <span class="detail-value">${task.dependencies && task.dependencies.length > 0 ? task.dependencies.join(', ') : 'None'}</span>
                        </div>
                    `;
                    detailsGrid.appendChild(detailsSection);
                    
                    // Show task attributes with visual indicators
                    const attributesSection = document.createElement('div');
                    attributesSection.className = 'factors-section';
                    attributesSection.innerHTML = `
                        <h4>Task Attributes</h4>
                        <div class="factor-item">
                            <span class="factor-label">Urgency:</span>
                            <span class="attribute urgency-${task.urgency_level.toLowerCase().replace(' ', '-')}">${task.urgency_level}</span>
                        </div>
                        <div class="factor-item">
                            <span class="factor-label">Importance:</span>
                            <span class="attribute importance-${task.importance_level.toLowerCase()}">${task.importance_level}</span>
                        </div>
                        <div class="factor-item">
                            <span class="factor-label">Effort:</span>
                            <span class="attribute effort-${task.effort_level.toLowerCase().replace(' ', '-')}">${task.effort_level}</span>
                        </div>
                    `;
                    detailsGrid.appendChild(attributesSection);
                    
                    // Show why this task was selected
                    const reasonSection = document.createElement('div');
                    reasonSection.className = 'scoring-section';
                    reasonSection.innerHTML = `
                        <h4>Why This Task?</h4>
                        <div class="score-item">
                            <span class="detail-value">${task.reason}</span>
                        </div>
                        <div class="score-item">
                            <span class="detail-label">Estimated Completion Time:</span>
                            <span class="detail-value">${task.estimated_completion_time}</span>
                        </div>
                    `;
                    detailsGrid.appendChild(reasonSection);
                    
                    detailsDiv.appendChild(detailsGrid);
                    
                    taskDiv.appendChild(headerDiv);
                    taskDiv.appendChild(detailsDiv);
                    
                    resultsDiv.appendChild(taskDiv);
                });
                
                // Show warning if present
                if (results.warning) {
                    const warningDiv = document.createElement('div');
                    warningDiv.className = 'error';
                    warningDiv.textContent = results.warning;
                    resultsDiv.appendChild(warningDiv);
                }
            } else {
                resultsDiv.innerHTML = '<p>No suggestions available.</p>';
            }
        } else {
            // Handle analysis results
            const title = document.createElement('h2');
            title.textContent = `All Tasks Sorted by Priority (${getStrategyName(strategy)})`;
            resultsDiv.appendChild(title);
            
            if (results && results.length > 0) {
                results.forEach((task, index) => {
                    const taskDiv = document.createElement('div');
                    taskDiv.className = 'task-item';
                    
                    // Add priority class based on score
                    const score = task.score;
                    if (score >= 8) {
                        taskDiv.classList.add('high-priority');
                    } else if (score >= 5) {
                        taskDiv.classList.add('medium-priority');
                    } else {
                        taskDiv.classList.add('low-priority');
                    }
                    
                    const headerDiv = document.createElement('div');
                    headerDiv.className = 'task-header';
                    
                    const titleDiv = document.createElement('div');
                    titleDiv.className = 'task-title';
                    titleDiv.textContent = `${index + 1}. ${task.title}`;
                    
                    const scoreDiv = document.createElement('div');
                    scoreDiv.className = 'task-score';
                    scoreDiv.textContent = `Priority: ${task.score}`;
                    
                    headerDiv.appendChild(titleDiv);
                    headerDiv.appendChild(scoreDiv);
                    
                    const detailsDiv = document.createElement('div');
                    detailsDiv.className = 'task-details';
                    
                    // Create a modern grid layout for task details
                    const detailsGrid = document.createElement('div');
                    detailsGrid.className = 'task-details-grid';
                    
                    // Show task details in a structured format
                    const detailsSection = document.createElement('div');
                    detailsSection.className = 'details-section';
                    detailsSection.innerHTML = `
                        <h4>Task Details</h4>
                        <div class="detail-item">
                            <span class="detail-label">Due Date:</span>
                            <span class="detail-value">${task.due_date || 'Not specified'}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">Est. Hours:</span>
                            <span class="detail-value">${task.estimated_hours || 'Not specified'}</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">Importance:</span>
                            <span class="detail-value">${task.importance || 'Not specified'}/10</span>
                        </div>
                        <div class="detail-item">
                            <span class="detail-label">Dependencies:</span>
                            <span class="detail-value">${task.dependencies && task.dependencies.length > 0 ? task.dependencies.join(', ') : 'None'}</span>
                        </div>
                    `;
                    detailsGrid.appendChild(detailsSection);
                    
                    // Show priority factors with visual indicators
                    if (task.priority_factors) {
                        const factorsSection = document.createElement('div');
                        factorsSection.className = 'factors-section';
                        factorsSection.innerHTML = `
                            <h4>Priority Factors</h4>
                            <div class="factor-item">
                                <span class="factor-label">Urgency:</span>
                                <span class="attribute urgency-${task.priority_factors.urgency_level.toLowerCase().replace(' ', '-')}">${task.priority_factors.urgency_level}</span>
                            </div>
                            <div class="factor-item">
                                <span class="factor-label">Importance:</span>
                                <span class="attribute importance-${task.priority_factors.importance_level.toLowerCase()}">${task.priority_factors.importance_level}</span>
                            </div>
                            <div class="factor-item">
                                <span class="factor-label">Effort:</span>
                                <span class="attribute effort-${task.priority_factors.effort_level.toLowerCase().replace(' ', '-')}">${task.priority_factors.effort_level}</span>
                            </div>
                        `;
                        detailsGrid.appendChild(factorsSection);
                    }
                    
                    // Show detailed scoring breakdown
                    if (task.reasons) {
                        const scoringSection = document.createElement('div');
                        scoringSection.className = 'scoring-section';
                        scoringSection.innerHTML = `
                            <h4>Scoring Breakdown</h4>
                            <div class="score-item">
                                <span class="score-label">Urgency:</span>
                                <span class="score-value">${task.urgency_score || task.reasons.urgency}</span>
                            </div>
                            <div class="score-item">
                                <span class="score-label">Importance:</span>
                                <span class="score-value">${task.importance_score || task.reasons.importance}</span>
                            </div>
                            <div class="score-item">
                                <span class="score-label">Effort:</span>
                                <span class="score-value">${task.effort_score || task.reasons.effort}</span>
                            </div>
                            <div class="score-item">
                                <span class="score-label">Dependencies:</span>
                                <span class="score-value">${task.dependency_score || task.reasons.dependencies}</span>
                            </div>
                        `;
                        detailsGrid.appendChild(scoringSection);
                    }
                    
                    detailsDiv.appendChild(detailsGrid);
                    
                    taskDiv.appendChild(headerDiv);
                    taskDiv.appendChild(detailsDiv);
                    
                    // Show warning if present
                    if (task.warning) {
                        const warningDiv = document.createElement('div');
                        warningDiv.className = 'error';
                        warningDiv.textContent = task.warning;
                        taskDiv.appendChild(warningDiv);
                    }
                    
                    // Show dependency graph if present
                    if (task.dependency_graph) {
                        const graphDiv = document.createElement('div');
                        graphDiv.className = 'task-explanation';
                        const graphTitle = document.createElement('strong');
                        graphTitle.textContent = 'Dependency Graph:';
                        graphDiv.appendChild(graphTitle);
                        const pre = document.createElement('pre');
                        pre.textContent = task.dependency_graph;
                        graphDiv.appendChild(pre);
                        taskDiv.appendChild(graphDiv);
                    }
                    
                    resultsDiv.appendChild(taskDiv);
                });
            } else {
                resultsDiv.innerHTML = '<p>No tasks to display.</p>';
            }
        }
        
        resultsContainer.classList.remove('hidden');
        
        // Scroll to results
        resultsContainer.scrollIntoView({ behavior: 'smooth' });
    }
    
    // Function to get strategy name
    function getStrategyName(strategy) {
        const strategies = {
            'smart': 'Smart Balance',
            'fastest': 'Fastest Wins',
            'high-impact': 'High Impact',
            'deadline': 'Deadline Driven'
        };
        return strategies[strategy] || 'Smart Balance';
    }
    
    // Function to show error message
    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.classList.remove('hidden');
        successMessage.classList.add('hidden');
    }
    
    // Function to show success message
    function showSuccess(message) {
        successMessage.textContent = message;
        successMessage.classList.remove('hidden');
        errorMessage.classList.add('hidden');
    }
    
    // Function to hide all messages
    function hideMessages() {
        errorMessage.classList.add('hidden');
        successMessage.classList.add('hidden');
    }
    
    // Function to get CSRF token
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    // Function to add a new task form
    function addNewTask() {
        const taskList = document.getElementById('task-list');
        const taskCount = taskList.children.length;
        
        const taskDiv = document.createElement('div');
        taskDiv.className = 'task-form-group';
        taskDiv.innerHTML = `
            <div class="task-header">
                <h3>Task ${taskCount + 1}</h3>
                <button type="button" class="remove-task-btn" onclick="removeTask(this)" aria-label="Remove Task ${taskCount + 1}">
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
                        <path d="M5.5 5.5A.5.5 0 0 1 6 6v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5zm2.5 0a.5.5 0 0 1 .5.5v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5zm3 .5a.5.5 0 0 0-1 0v6a.5.5 0 0 0 1 0V6z"/>
                        <path fill-rule="evenodd" d="M14.5 3a1 1 0 0 1-1 1H13v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4h-.5a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1H6a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1h3.5a1 1 0 0 1 1 1v1zM4.118 4 4 4.059V13a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1V4.059L11.882 4H4.118zM2.5 3V2h11v1h-11z"/>
                    </svg>
                </button>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="title-${taskCount}">Title <span class="required">*</span></label>
                    <input type="text" id="title-${taskCount}" name="title" required aria-describedby="title-error-${taskCount}" placeholder="Enter task title">
                    <div id="title-error-${taskCount}" class="field-error hidden"></div>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="due_date-${taskCount}">Due Date <span class="required">*</span></label>
                    <input type="date" id="due_date-${taskCount}" name="due_date" required aria-describedby="due_date-error-${taskCount}">
                    <div id="due_date-error-${taskCount}" class="field-error hidden"></div>
                </div>
                
                <div class="form-group">
                    <label for="estimated_hours-${taskCount}">Estimated Hours <span class="required">*</span></label>
                    <input type="number" id="estimated_hours-${taskCount}" name="estimated_hours" min="1" required aria-describedby="hours-error-${taskCount}" placeholder="Hours">
                    <div id="hours-error-${taskCount}" class="field-error hidden"></div>
                </div>
            </div>
            
            <div class="form-row">
                <div class="form-group">
                    <label for="importance-${taskCount}">Importance (1-10) <span class="required">*</span></label>
                    <input type="number" id="importance-${taskCount}" name="importance" min="1" max="10" required aria-describedby="importance-error-${taskCount}" placeholder="1-10">
                    <div id="importance-error-${taskCount}" class="field-error hidden"></div>
                </div>
                
                <div class="form-group">
                    <label for="dependencies-${taskCount}">Dependencies</label>
                    <input type="text" id="dependencies-${taskCount}" name="dependencies" placeholder="e.g., 1, 2" aria-describedby="dependencies-error-${taskCount}">
                    <div id="dependencies-error-${taskCount}" class="field-error hidden"></div>
                    <small class="help-text">Enter comma-separated task numbers</small>
                </div>
            </div>
        `;
        taskList.appendChild(taskDiv);
    }

    // Function to remove a task form
    function removeTask(button) {
        const taskGroup = button.closest('.task-form-group');
        const taskGroups = document.querySelectorAll('.task-form-group');
        
        // Don't remove the last task form, just clear it instead
        if (taskGroups.length <= 1) {
            // Clear all input fields in the task form
            const inputs = taskGroup.querySelectorAll('input');
            inputs.forEach(input => {
                if (input.type === 'text' || input.type === 'date' || input.type === 'number') {
                    input.value = '';
                }
            });
            
            // Clear error messages
            const errorDivs = taskGroup.querySelectorAll('.field-error');
            errorDivs.forEach(div => {
                div.textContent = '';
                div.classList.add('hidden');
            });
            
            return;
        }
        
        // Remove the task group if there are multiple tasks
        taskGroup.remove();
        
        // Update task numbers
        const remainingTaskGroups = document.querySelectorAll('.task-form-group');
        remainingTaskGroups.forEach((group, index) => {
            const heading = group.querySelector('h3');
            heading.textContent = `Task ${index + 1}`;
            
            // Update input IDs and labels
            const inputs = group.querySelectorAll('input');
            inputs.forEach(input => {
                const name = input.name;
                const oldId = input.id;
                input.id = `${name}-${index}`;
                
                // Update aria-describedby
                const errorDiv = group.querySelector(`#${oldId.replace(name, name + '-error')}`);
                if (errorDiv) {
                    errorDiv.id = `${name}-error-${index}`;
                    input.setAttribute('aria-describedby', `${name}-error-${index}`);
                }
            });
            
            // Update remove button aria-label
            const removeButton = group.querySelector('.remove-task-btn');
            if (removeButton) {
                removeButton.setAttribute('aria-label', `Remove Task ${index + 1}`);
            }
        });
    }
});