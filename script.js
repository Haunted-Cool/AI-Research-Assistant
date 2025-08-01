// DOM Elements
const questionInput = document.getElementById('questionInput');
const askBtn = document.getElementById('askBtn');
const explainSlowerBtn = document.getElementById('explainSlowerBtn');
const quizBtn = document.getElementById('quizBtn');
const loadingSection = document.getElementById('loadingSection');
const responseSection = document.getElementById('responseSection');
const summaryText = document.getElementById('summaryText');
const definitionsList = document.getElementById('definitionsList');
const examplesList = document.getElementById('examplesList');
const historyList = document.getElementById('historyList');
const refreshHistoryBtn = document.getElementById('refreshHistoryBtn');

// State
let currentQuestion = '';
let currentResponse = null;

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    loadHistory();
    
    // Ask question on Enter key
    questionInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            askQuestion();
        }
    });
    
    // Ask button click
    askBtn.addEventListener('click', askQuestion);
    
    // Explain slower button
    explainSlowerBtn.addEventListener('click', () => {
        if (currentQuestion) {
            askQuestion('slower');
        }
    });
    
    // Quiz button
    quizBtn.addEventListener('click', () => {
        if (currentQuestion) {
            askQuestion('quiz');
        }
    });
    
    // Refresh history
    refreshHistoryBtn.addEventListener('click', loadHistory);
});

// Main function to ask a question
async function askQuestion(responseType = 'full') {
    const question = questionInput.value.trim();
    
    if (!question) {
        showNotification('Please enter a question!', 'error');
        return;
    }
    
    // Update UI state
    setLoading(true);
    currentQuestion = question;
    
    try {
        const response = await fetch('/ask', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question: question,
                response_type: responseType
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentResponse = data;
            displayResponse(data);
            enableSecondaryButtons();
            loadHistory(); // Refresh history after new question
        } else {
            throw new Error(data.error || 'Failed to get response');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error getting response. Please try again.', 'error');
    } finally {
        setLoading(false);
    }
}

// Display the AI response
function displayResponse(data) {
    // Hide loading, show response
    loadingSection.classList.add('hidden');
    responseSection.classList.remove('hidden');
    
    // Display summary
    summaryText.textContent = data.summary || 'No summary available.';
    
    // Display definitions
    displayDefinitions(data.definitions || {});
    
    // Display examples
    displayExamples(data.examples || []);
    
    // Scroll to response
    responseSection.scrollIntoView({ behavior: 'smooth' });
}

// Display definitions
function displayDefinitions(definitions) {
    definitionsList.innerHTML = '';
    
    if (Object.keys(definitions).length === 0) {
        definitionsList.innerHTML = '<p style="color: #999; font-style: italic;">No key definitions available.</p>';
        return;
    }
    
    Object.entries(definitions).forEach(([term, definition]) => {
        const definitionItem = document.createElement('div');
        definitionItem.className = 'definition-item';
        definitionItem.innerHTML = `
            <div class="definition-term">${term}</div>
            <div class="definition-text">${definition}</div>
        `;
        definitionsList.appendChild(definitionItem);
    });
}

// Display examples
function displayExamples(examples) {
    examplesList.innerHTML = '';
    
    if (examples.length === 0) {
        examplesList.innerHTML = '<p style="color: #999; font-style: italic;">No examples available.</p>';
        return;
    }
    
    examples.forEach(example => {
        const exampleItem = document.createElement('div');
        exampleItem.className = 'example-item';
        
        let exampleHTML = '';
        if (example.type) {
            exampleHTML += `<div class="example-type">${example.type}</div>`;
        }
        
        if (example.content) {
            exampleHTML += `<div class="example-content">${example.content}</div>`;
        }
        
        if (example.solution) {
            exampleHTML += `<div class="example-solution">${example.solution}</div>`;
        }
        
        exampleItem.innerHTML = exampleHTML;
        examplesList.appendChild(exampleItem);
    });
}

// Load and display history
async function loadHistory() {
    try {
        const response = await fetch('/history');
        const history = await response.json();
        
        if (response.ok) {
            displayHistory(history);
        } else {
            console.error('Failed to load history:', history.error);
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Display history items
function displayHistory(history) {
    historyList.innerHTML = '';
    
    if (history.length === 0) {
        historyList.innerHTML = '<p style="color: #999; text-align: center; padding: 20px;">No questions asked yet.</p>';
        return;
    }
    
    history.forEach(item => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        historyItem.innerHTML = `
            <div class="history-question">${item.question}</div>
            <div class="history-summary">${item.summary || 'No summary available.'}</div>
            <div class="history-timestamp">${formatTimestamp(item.timestamp)}</div>
        `;
        
        // Click to reuse the question
        historyItem.addEventListener('click', () => {
            questionInput.value = item.question;
            questionInput.focus();
        });
        
        historyList.appendChild(historyItem);
    });
}

// Format timestamp
function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString();
}

// Set loading state
function setLoading(loading) {
    if (loading) {
        loadingSection.classList.remove('hidden');
        responseSection.classList.add('hidden');
        askBtn.disabled = true;
        explainSlowerBtn.disabled = true;
        quizBtn.disabled = true;
    } else {
        loadingSection.classList.add('hidden');
        askBtn.disabled = false;
    }
}

// Enable secondary buttons after first response
function enableSecondaryButtons() {
    explainSlowerBtn.disabled = false;
    quizBtn.disabled = false;
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    // Style the notification
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 1000;
        animation: slideIn 0.3s ease;
        max-width: 300px;
    `;
    
    // Set background color based on type
    if (type === 'error') {
        notification.style.background = '#f5576c';
    } else if (type === 'success') {
        notification.style.background = '#28a745';
    } else {
        notification.style.background = '#667eea';
    }
    
    // Add to page
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Auto-resize textarea
questionInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = this.scrollHeight + 'px';
});

// Focus on input when page loads
window.addEventListener('load', () => {
    questionInput.focus();
}); 