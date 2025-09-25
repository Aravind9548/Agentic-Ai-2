document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('accessToken');
    if (!token) {
        window.location.href = './login.html';
        return; // Stop the script if not logged in
    }

    const agentForm = document.getElementById('agent-form');
    const promptInput = document.getElementById('prompt');
    const responseContainer = document.getElementById('response-container');
    const responseOutput = document.getElementById('response-output');
    const logoutButton = document.getElementById('logout-button');

    agentForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        responseContainer.classList.add('hidden');
        
        const prompt = promptInput.value;
        if (!prompt) return;

        // Get the value from the dry-run toggle switch
        const dryRun = document.getElementById('dry-run-toggle').checked;

        try {
            const response = await fetch('http://localhost:8000/agent/run', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                // Use the prompt and dryRun values in the request
                body: JSON.stringify({ prompt: prompt, dry_run: dryRun })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Agent request failed');
            }

            const data = await response.json();
            responseOutput.textContent = JSON.stringify(data.out, null, 2);
            responseContainer.classList.remove('hidden');

        } catch (error) {
            alert(error.message);
            if (error.message.includes('Invalid token')) {
                 localStorage.removeItem('accessToken');
                 window.location.href = './login.html';
            }
        }
    });

    logoutButton.addEventListener('click', () => {
        localStorage.removeItem('accessToken');
        window.location.href = './login.html';
    });
});