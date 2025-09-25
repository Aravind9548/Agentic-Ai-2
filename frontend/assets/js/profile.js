document.addEventListener('DOMContentLoaded', async () => {
    const token = localStorage.getItem('accessToken');
    if (!token) {
        window.location.href = './login.html';
        return; // Stop the script if not logged in
    }

    const profileDetails = document.getElementById('profile-details');

    try {
        const response = await fetch('http://localhost:8000/users/me/profile', {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (!response.ok) {
            throw new Error('Failed to fetch profile.');
        }

        const profile = await response.json();
        
        // Clear loading text and display profile data
        profileDetails.innerHTML = `
            <div>
                <p class="font-semibold text-indigo-400">Email:</p>
                <p class="text-lg">${profile.email || 'Not provided'}</p>
            </div>
             <div>
                <p class="font-semibold text-indigo-400">Address:</p>
                <p class="text-lg">${profile.address || 'Not provided'}</p>
            </div>
        `;

    } catch (error) {
        profileDetails.innerHTML = `<p class="text-red-400">${error.message}</p>`;
    }

    // Logout functionality
    document.getElementById('logout-button').addEventListener('click', () => {
        localStorage.removeItem('accessToken');
        window.location.href = './login.html';
    });
});