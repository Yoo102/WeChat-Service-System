// API基础URL
const API_BASE = window.location.origin;
const apiKey = localStorage.getItem('apiKey');
const username = localStorage.getItem('username');

// 检查登录状态
if (!apiKey) {
    window.location.href = '/static/index.html';
}

// 显示当前用户
document.getElementById('currentUser').textContent = `当前用户: ${username}`;

// 退出登录
function logout() {
    localStorage.removeItem('apiKey');
    localStorage.removeItem('username');
    window.location.href = '/static/index.html';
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

// 加载用户信息
async function loadUserInfo() {
    try {
        const response = await fetch(`${API_BASE}/api/users/me`, {
            headers: {
                'X-API-Key': apiKey
            }
        });

        if (response.ok) {
            const user = await response.json();
            displayUserInfo(user);

            // 如果是管理员，显示管理员功能
            if (user.is_admin) {
                document.getElementById('adminSection').style.display = 'block';
                loadUsers();
                loadRoutes();
            }
        } else {
            logout();
        }
    } catch (error) {
        console.error('加载用户信息失败:', error);
    }
}

// 显示用户信息
function displayUserInfo(user) {
    const userInfo = document.getElementById('userInfo');
    const ipWhitelistStatus = user.enable_ip_whitelist ?
        `<span class="badge badge-primary">已启用</span> ${user.ip_whitelist || '未设置'}` :
        `<span class="badge badge-secondary">未启用</span>`;

    userInfo.innerHTML = `
        <p><strong>用户名:</strong> <span>${user.username}</span></p>
        <p><strong>账户状态:</strong> <span class="badge ${user.is_active ? 'badge-success' : 'badge-danger'}">${user.is_active ? '启用' : '禁用'}</span></p>
        <p><strong>权限:</strong> <span class="badge ${user.is_admin ? 'badge-primary' : 'badge-success'}">${user.is_admin ? '管理员' : '普通用户'}</span></p>
        <p><strong>IP白名单:</strong> ${ipWhitelistStatus}</p>
        <p><strong>注册时间:</strong> <span>${new Date(user.created_at).toLocaleString('zh-CN')}</span></p>
    `;

    document.getElementById('apiKeyDisplay').value = user.api_key;
}

// 复制API Key
function copyApiKey() {
    const apiKeyInput = document.getElementById('apiKeyDisplay');
    apiKeyInput.select();
    document.execCommand('copy');
    alert('API Key已复制到剪贴板');
}

// 创建用户
document.getElementById('createUserForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('newUsername').value;
    const password = document.getElementById('newPassword').value;
    const ip_whitelist = document.getElementById('newIpWhitelist').value || null;
    const enable_ip_whitelist = document.getElementById('newEnableIpWhitelist').checked;
    const is_admin = document.getElementById('newIsAdmin').checked;

    try {
        const response = await fetch(`${API_BASE}/api/users/admin/create`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify({ username, password, ip_whitelist, enable_ip_whitelist, is_admin })
        });

        const data = await response.json();

        if (response.ok) {
            showMessage('createMessage', `用户创建成功！API Key: ${data.api_key}`, false);
            document.getElementById('createUserForm').reset();
            loadUsers();
        } else {
            showMessage('createMessage', data.detail || '创建失败', true);
        }
    } catch (error) {
        showMessage('createMessage', '网络错误，请稍后重试', true);
    }
});

// 加载用户列表
async function loadUsers() {
    try {
        const response = await fetch(`${API_BASE}/api/users/admin/list`, {
            headers: {
                'X-API-Key': apiKey
            }
        });

        if (response.ok) {
            const users = await response.json();
            displayUsers(users);
        }
    } catch (error) {
        console.error('加载用户列表失败:', error);
    }
}

// 显示用户列表
function displayUsers(users) {
    const usersList = document.getElementById('usersList');

    if (users.length === 0) {
        usersList.innerHTML = '<p>暂无用户</p>';
        return;
    }

    let html = `
        <table class="user-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>用户名</th>
                    <th>状态</th>
                    <th>权限</th>
                    <th>IP白名单</th>
                    <th>注册时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    users.forEach(user => {
        const ipWhitelistDisplay = user.enable_ip_whitelist ?
            `<span class="badge badge-primary">启用</span> ${user.ip_whitelist || '-'}` :
            `<span class="badge badge-secondary">未启用</span>`;

        html += `
            <tr>
                <td>${user.id}</td>
                <td>${user.username}</td>
                <td><span class="badge ${user.is_active ? 'badge-success' : 'badge-danger'}">${user.is_active ? '启用' : '禁用'}</span></td>
                <td><span class="badge ${user.is_admin ? 'badge-primary' : 'badge-success'}">${user.is_admin ? '管理员' : '普通用户'}</span></td>
                <td>${ipWhitelistDisplay}</td>
                <td>${new Date(user.created_at).toLocaleString('zh-CN')}</td>
                <td class="user-actions">
                    <button onclick="openEditModal(${user.id})" class="btn btn-small btn-primary">编辑</button>
                    <button onclick="regenerateKey(${user.id})" class="btn btn-small btn-secondary">重置Key</button>
                    <button onclick="deleteUser(${user.id}, '${user.username}')" class="btn btn-small btn-danger">删除</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    usersList.innerHTML = html;
}

// 打开编辑模态框
async function openEditModal(userId) {
    try {
        const response = await fetch(`${API_BASE}/api/users/admin/list`, {
            headers: {
                'X-API-Key': apiKey
            }
        });

        if (response.ok) {
            const users = await response.json();
            const user = users.find(u => u.id === userId);

            if (user) {
                document.getElementById('editUserId').value = user.id;
                document.getElementById('editUsername').value = user.username;
                document.getElementById('editIpWhitelist').value = user.ip_whitelist || '';
                document.getElementById('editEnableIpWhitelist').checked = user.enable_ip_whitelist;
                document.getElementById('editIsActive').checked = user.is_active;
                document.getElementById('editPassword').value = '';

                document.getElementById('editModal').style.display = 'block';
            }
        }
    } catch (error) {
        console.error('加载用户信息失败:', error);
    }
}

// 关闭编辑模态框
function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
}

// 更新用户
document.getElementById('editUserForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const userId = document.getElementById('editUserId').value;
    const password = document.getElementById('editPassword').value || null;
    const ip_whitelist = document.getElementById('editIpWhitelist').value || null;
    const enable_ip_whitelist = document.getElementById('editEnableIpWhitelist').checked;
    const is_active = document.getElementById('editIsActive').checked;

    try {
        const response = await fetch(`${API_BASE}/api/users/admin/update/${userId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify({ password, ip_whitelist, enable_ip_whitelist, is_active })
        });

        if (response.ok) {
            showMessage('editMessage', '更新成功', false);
            setTimeout(() => {
                closeEditModal();
                loadUsers();
            }, 1500);
        } else {
            const data = await response.json();
            showMessage('editMessage', data.detail || '更新失败', true);
        }
    } catch (error) {
        showMessage('editMessage', '网络错误，请稍后重试', true);
    }
});

// 重新生成API Key
async function regenerateKey(userId) {
    if (!confirm('确定要重新生成API Key吗？旧的Key将失效。')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/users/admin/regenerate-key/${userId}`, {
            method: 'POST',
            headers: {
                'X-API-Key': apiKey
            }
        });

        if (response.ok) {
            const data = await response.json();
            alert(`新的API Key: ${data.api_key}\n请妥善保存！`);
            loadUsers();
        } else {
            alert('重新生成失败');
        }
    } catch (error) {
        alert('网络错误，请稍后重试');
    }
}

// 删除用户
async function deleteUser(userId, username) {
    if (!confirm(`确定要删除用户 "${username}" 吗？此操作不可恢复。`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/users/admin/delete/${userId}`, {
            method: 'DELETE',
            headers: {
                'X-API-Key': apiKey
            }
        });

        if (response.ok) {
            alert('删除成功');
            loadUsers();
        } else {
            const data = await response.json();
            alert(data.detail || '删除失败');
        }
    } catch (error) {
        alert('网络错误，请稍后重试');
    }
}

// 页面加载时初始化
loadUserInfo();


// ==================== 网关路由管理 ====================

// 加载路由列表
async function loadRoutes() {
    try {
        const response = await fetch(`${API_BASE}/api/gateway/routes`, {
            headers: { 'X-API-Key': apiKey }
        });
        if (response.ok) {
            const routes = await response.json();
            displayRoutes(routes);
        }
    } catch (error) {
        console.error('加载路由列表失败:', error);
    }
}

// 显示路由列表
function displayRoutes(routes) {
    const routesList = document.getElementById('routesList');

    if (routes.length === 0) {
        routesList.innerHTML = '<p>暂无路由规则，请点击"从后端发现路由"导入。</p>';
        return;
    }

    let html = `
        <table class="user-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>路径</th>
                    <th>方法</th>
                    <th>需要鉴权</th>
                    <th>描述</th>
                    <th>状态</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    routes.forEach(route => {
        html += `
            <tr>
                <td>${route.id}</td>
                <td><code>${route.path_pattern}</code></td>
                <td><span class="badge badge-secondary">${route.method}</span></td>
                <td>
                    <span class="badge ${route.require_auth ? 'badge-danger' : 'badge-success'}" 
                          style="cursor:pointer" 
                          onclick="toggleRouteAuth(${route.id}, ${!route.require_auth})">
                        ${route.require_auth ? '是' : '否'}
                    </span>
                </td>
                <td>${route.description || '-'}</td>
                <td>
                    <span class="badge ${route.is_active ? 'badge-success' : 'badge-danger'}">
                        ${route.is_active ? '启用' : '禁用'}
                    </span>
                </td>
                <td class="user-actions">
                    <button onclick="toggleRouteActive(${route.id}, ${!route.is_active})" 
                            class="btn btn-small ${route.is_active ? 'btn-secondary' : 'btn-primary'}">
                        ${route.is_active ? '禁用' : '启用'}
                    </button>
                    <button onclick="deleteRoute(${route.id})" class="btn btn-small btn-danger">删除</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    routesList.innerHTML = html;
}

// 从后端发现路由
async function discoverRoutes() {
    try {
        showMessage('routeMessage', '正在从后端服务发现路由...', false);
        const response = await fetch(`${API_BASE}/api/gateway/discover`, {
            method: 'POST',
            headers: { 'X-API-Key': apiKey }
        });

        if (response.ok) {
            const data = await response.json();
            showMessage('routeMessage', `发现完成！新导入 ${data.imported} 条，跳过已存在 ${data.skipped} 条`, false);
            displayRoutes(data.routes);
        } else {
            const data = await response.json();
            showMessage('routeMessage', data.detail || '发现路由失败', true);
        }
    } catch (error) {
        showMessage('routeMessage', '网络错误，请检查后端服务是否运行', true);
    }
}

// 切换路由鉴权状态
async function toggleRouteAuth(routeId, requireAuth) {
    try {
        const response = await fetch(`${API_BASE}/api/gateway/routes/${routeId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify({ require_auth: requireAuth })
        });
        if (response.ok) {
            loadRoutes();
        }
    } catch (error) {
        alert('操作失败');
    }
}

// 切换路由启用状态
async function toggleRouteActive(routeId, isActive) {
    try {
        const response = await fetch(`${API_BASE}/api/gateway/routes/${routeId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify({ is_active: isActive })
        });
        if (response.ok) {
            loadRoutes();
        }
    } catch (error) {
        alert('操作失败');
    }
}

// 删除路由
async function deleteRoute(routeId) {
    if (!confirm('确定要删除这条路由规则吗？')) return;

    try {
        const response = await fetch(`${API_BASE}/api/gateway/routes/${routeId}`, {
            method: 'DELETE',
            headers: { 'X-API-Key': apiKey }
        });
        if (response.ok) {
            loadRoutes();
        } else {
            alert('删除失败');
        }
    } catch (error) {
        alert('网络错误');
    }
}

// 手动创建路由
document.getElementById('createRouteForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const path_pattern = document.getElementById('newRoutePath').value;
    const method = document.getElementById('newRouteMethod').value;
    const description = document.getElementById('newRouteDescription').value || null;
    const require_auth = document.getElementById('newRouteRequireAuth').checked;

    try {
        const response = await fetch(`${API_BASE}/api/gateway/routes`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify({ path_pattern, method, description, require_auth })
        });

        const data = await response.json();

        if (response.ok) {
            showMessage('createRouteMessage', '路由规则添加成功', false);
            document.getElementById('createRouteForm').reset();
            document.getElementById('newRouteRequireAuth').checked = true;
            loadRoutes();
        } else {
            showMessage('createRouteMessage', data.detail || '添加失败', true);
        }
    } catch (error) {
        showMessage('createRouteMessage', '网络错误', true);
    }
});
