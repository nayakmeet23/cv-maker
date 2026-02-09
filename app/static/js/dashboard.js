/**
 * Dashboard JavaScript - Load and display stats
 */

document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    if (!auth.isAuthenticated()) {
        window.location.href = '/login';
        return;
    }

    await loadDashboardStats();
});

async function loadDashboardStats() {
    try {
        // Get user info for welcome message
        const user = await auth.getCurrentUser();
        if (user) {
            const userName = document.getElementById('dashboard-user-name');
            if (userName) {
                const name = user.email.split('@')[0];
                userName.textContent = name.charAt(0).toUpperCase() + name.slice(1);
            }
        }

        // Fetch dashboard stats
        const response = await fetch('/api/v1/dashboard/stats', {
            headers: {
                'Authorization': `Bearer ${auth.getToken()}`,
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            throw new Error('Failed to load dashboard stats');
        }

        const result = await response.json();

        if (result.success && result.data) {
            updateDashboardUI(result.data);
        } else {
            console.error('Error in stats response:', result.error);
        }
    } catch (error) {
        console.error('Error loading dashboard stats:', error);
    }
}

function updateDashboardUI(stats) {
    // Update overall completion
    const overallCompletion = document.getElementById('overall-completion');
    const overallProgressBar = document.getElementById('overall-progress-bar');

    if (overallCompletion && overallProgressBar) {
        overallCompletion.textContent = `${stats.overall_completion}%`;
        overallProgressBar.style.width = `${stats.overall_completion}%`;
    }

    // Update Profile card
    updateStatCard('profile', stats.profile);

    // Update Experience card  
    updateStatCard('experience', stats.experience);

    // Update Skills card
    updateStatCard('skills', stats.skills);

    // Update Education card
    updateStatCard('education', stats.education);
}

function updateStatCard(cardName, data) {
    const countElement = document.getElementById(`${cardName}-count`);
    const completionElement = document.getElementById(`${cardName}-completion`);

    if (countElement) {
        const itemText = data.items_count === 1 ? 'item' : 'items';
        countElement.textContent = `${data.items_count} ${itemText} added`;
    }

    if (completionElement) {
        completionElement.textContent = `${data.completion}%`;

        // Change color based on completion
        if (data.is_complete) {
            completionElement.style.color = '#10b981'; // Green for complete
        } else if (data.completion >= 50) {
            completionElement.style.color = '#f59e0b'; // Orange for in progress
        } else {
            completionElement.style.color = '#64748b'; // Gray for not started
        }
    }
}
