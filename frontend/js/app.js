// Sathish AI Playground - Frontend Application

const App = {
    token: null,
    user: null,

    init() {
        // Check for token in URL (after OAuth redirect)
        const urlParams = new URLSearchParams(window.location.search);
        const tokenFromUrl = urlParams.get('token');

        if (tokenFromUrl) {
            this.token = tokenFromUrl;
            localStorage.setItem('access_token', tokenFromUrl);
            // Clean URL
            window.history.replaceState({}, document.title, window.location.pathname);
        } else {
            // Check localStorage
            this.token = localStorage.getItem('access_token');
        }

        if (this.token) {
            this.parseToken();
            this.showDashboard();
        } else {
            this.showLogin();
        }
    },

    parseToken() {
        try {
            const payload = JSON.parse(atob(this.token.split('.')[1]));
            this.user = {
                id: payload.sub,
                name: payload.name || 'User',
                email: payload.email || ''
            };
        } catch (e) {
            console.error('Failed to parse token:', e);
            this.logout();
        }
    },

    showLogin() {
        document.getElementById('loginPage').style.display = 'block';
        document.getElementById('dashboardPage').style.display = 'none';
    },

    showDashboard() {
        document.getElementById('loginPage').style.display = 'none';
        document.getElementById('dashboardPage').style.display = 'block';

        if (this.user) {
            // Update UI with user info
            document.getElementById('welcomeUsername').textContent = this.user.name;
            document.getElementById('navUserName').textContent = this.user.name;
            document.getElementById('userInitial').textContent = this.user.name.charAt(0).toUpperCase();
        }
    },

    async testApi() {
        const responseDiv = document.getElementById('apiResponse');
        const responseContent = document.getElementById('responseContent');

        try {
            const response = await fetch('/api/hello', {
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            });

            const data = await response.json();
            
            responseDiv.classList.add('visible');
            responseContent.textContent = JSON.stringify(data, null, 2);

        } catch (error) {
            responseDiv.classList.add('visible');
            responseContent.textContent = `Error: ${error.message}`;
        }
    },

    logout() {
        localStorage.removeItem('access_token');
        this.token = null;
        this.user = null;

        fetch('/auth/logout', { method: 'POST' })
            .finally(() => {
                window.location.href = '/';
            });
    }
};

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => App.init());
