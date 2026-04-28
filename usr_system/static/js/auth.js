// API基础URL
const API_BASE = window.location.origin;

// 切换标签页
function switchTab(tab) {
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    const tabs = document.querySelectorAll('.tab-btn');

    tabs.forEach(t => t.classList.remove('active'));

    if (tab === 'login') {
        loginForm.style.display = 'block';
        registerForm.style.display = 'none';
        tabs[0].classList.add('active');
    } else {
        loginForm.style.display = 'none';
        registerForm.style.display = 'block';
        tabs[1].classList.add('active');
    }
}

// 显示消息
function showMessage(elementId, message, isError = false) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.className = isError ? 'message error' : 'message success';
    element.style.display = 'block';

    setTimeout(() => {
        element.style.display = 'none';
    }, 5000);
}

// 登录
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const response = await fetch(`${API_BASE}/api/users/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (response.ok) {
            localStorage.setItem('apiKey', data.api_key);
            localStorage.setItem('username', data.username);
            window.location.href = '/static/dashboard.html';
        } else {
            showMessage('loginMessage', data.detail || '登录失败', true);
        }
    } catch (error) {
        showMessage('loginMessage', '网络错误，请稍后重试', true);
    }
});

// 注册
document.getElementById('registerForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('registerUsername').value;
    const password = document.getElementById('registerPassword').value;
    const ip_whitelist = document.getElementById('registerIpWhitelist').value || null;

    try {
        const response = await fetch(`${API_BASE}/api/users/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password, ip_whitelist })
        });

        const data = await response.json();

        if (response.ok) {
            showMessage('registerMessage', '注册成功！正在跳转...', false);
            localStorage.setItem('apiKey', data.api_key);
            localStorage.setItem('username', data.username);
            setTimeout(() => {
                window.location.href = '/static/dashboard.html';
            }, 1500);
        } else {
            showMessage('registerMessage', data.detail || '注册失败', true);
        }
    } catch (error) {
        showMessage('registerMessage', '网络错误，请稍后重试', true);
    }
});
