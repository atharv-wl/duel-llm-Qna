// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';

// Global variable to store latest results
let latestResults = null;

// DOM Elements
const form = document.getElementById('qaForm');
const generateBtn = document.getElementById('generateBtn');
const loadingIndicator = document.getElementById('loadingIndicator');
const errorMessage = document.getElementById('errorMessage');
const resultsSection = document.getElementById('resultsSection');
const qaResults = document.getElementById('qaResults');
const resultSubject = document.getElementById('resultSubject');
const resultCount = document.getElementById('resultCount');
const downloadBtn = document.getElementById('downloadBtn');

// Event Listeners
form.addEventListener('submit', handleFormSubmit);
downloadBtn.addEventListener('click', downloadResults);

// Form Submit Handler
async function handleFormSubmit(e) {
    e.preventDefault();
    
    // Get form data
    const formData = new FormData(form);
    const data = {
        subject: formData.get('subject'),
        num_pairs: parseInt(formData.get('num_pairs')),
        difficulty: formData.get('difficulty')
    };
    
    // Validate input
    if (!data.subject.trim()) {
        showError('Please enter a subject topic');
        return;
    }
    
    if (data.num_pairs < 1 || data.num_pairs > 50) {
        showError('Number of pairs must be between 1 and 50');
        return;
    }
    
    // Show loading state
    showLoading();
    hideError();
    hideResults();
    
    try {
        // Call API
        const response = await fetch(`${API_BASE_URL}/run-session`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to generate Q&A pairs');
        }
        
        const result = await response.json();
        
        // Store results
        latestResults = result;
        
        // Display results
        displayResults(result);
        
    } catch (error) {
        console.error('Error:', error);
        showError(error.message || 'An error occurred. Please try again.');
    } finally {
        hideLoading();
    }
}

// Display Results
function displayResults(data) {
    // Update metadata
    resultSubject.textContent = `Subject: ${data.subject}`;
    resultCount.textContent = `${data.num_pairs} Q&A pairs generated`;
    
    // Clear previous results
    qaResults.innerHTML = '';
    
    // Create Q&A items
    data.pairs.forEach(pair => {
        const qaItem = document.createElement('div');
        qaItem.className = 'qa-item';
        
        qaItem.innerHTML = `
            <div class="qa-number">Pair #${pair.id}</div>
            <div class="question">
                <span class="question-icon">❓</span>
                <span>${escapeHtml(pair.question)}</span>
            </div>
            <div class="answer">${escapeHtml(pair.answer)}</div>
        `;
        
        qaResults.appendChild(qaItem);
    });
    
    // Show results section
    showResults();
}

// Download Results as JSON
function downloadResults() {
    if (!latestResults) return;
    
    const dataStr = JSON.stringify(latestResults, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `qa-pairs-${latestResults.subject.replace(/\s+/g, '-')}-${Date.now()}.json`;
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    URL.revokeObjectURL(url);
}

// UI Helper Functions
function showLoading() {
    loadingIndicator.classList.remove('hidden');
    generateBtn.disabled = true;
    generateBtn.querySelector('.btn-text').textContent = 'Generating...';
}

function hideLoading() {
    loadingIndicator.classList.add('hidden');
    generateBtn.disabled = false;
    generateBtn.querySelector('.btn-text').textContent = 'Generate Q&A Pairs';
}

function showError(message) {
    errorMessage.textContent = `❌ ${message}`;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

function showResults() {
    resultsSection.classList.remove('hidden');
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideResults() {
    resultsSection.classList.add('hidden');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Test examples on page load (optional)
window.addEventListener('load', () => {
    console.log('Dual-LLM Q&A Agents UI loaded');
    console.log('API Base URL:', API_BASE_URL);
});
