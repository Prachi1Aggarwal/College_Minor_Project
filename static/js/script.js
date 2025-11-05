// static/js/script.js

document.addEventListener('DOMContentLoaded', () => {
    // 1. Get references to the form and the submit button
    const form = document.querySelector('form');
    const submitButton = form ? form.querySelector('button[type="submit"]') : null;

    if (!form || !submitButton) {
        console.error("Required form elements not found.");
        return;
    }

    // 2. Add event listener for form submission
    form.addEventListener('submit', () => {
        // Check if the form passed native validation (is valid) before showing message
        if (form.checkValidity()) {
            showProcessingMessage();
        }
    });

    // 3. Function to provide feedback while the server is processing
    function showProcessingMessage() {
        // DO NOT disable the INPUT fields (Time and Amount)
        // We only disable the submit button for visual feedback and to prevent double-clicks.
        
        // Disable the submit button only
        submitButton.disabled = true;
        
        // Change the text and style for feedback
        submitButton.textContent = 'Processing Transaction...';
        submitButton.style.backgroundColor = '#ffc300'; 
    }
});
