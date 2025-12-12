// WebSocket connection for real-time updates
let ws = null;
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;

// API base URL
const API_BASE = window.location.origin;

// Initialize WebSocket connection
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/monitoring/ws`;
    
    try {
        ws = new WebSocket(wsUrl);
        
        ws.onopen = () => {
            console.log('WebSocket connected');
            updateConnectionStatus(true);
            reconnectAttempts = 0;
        };
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            updateDashboard(data);
        };
        
        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            updateConnectionStatus(false);
        };
        
        ws.onclose = () => {
            console.log('WebSocket disconnected');
            updateConnectionStatus(false);
            attemptReconnect();
        };
    } catch (error) {
        console.error('Failed to connect WebSocket:', error);
        updateConnectionStatus(false);
        attemptReconnect();
    }
}

// Attempt to reconnect WebSocket
function attemptReconnect() {
    if (reconnectAttempts < maxReconnectAttempts) {
        reconnectAttempts++;
        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 30000);
        console.log(`Reconnecting in ${delay}ms... (attempt ${reconnectAttempts})`);
        setTimeout(connectWebSocket, delay);
    } else {
        console.error('Max reconnection attempts reached');
    }
}

// Update connection status indicator
function updateConnectionStatus(connected) {
    const statusDot = document.getElementById('connectionStatus');
    const statusText = document.getElementById('connectionText');
    
    if (connected) {
        statusDot.classList.add('connected');
        statusDot.classList.remove('disconnected');
        statusText.textContent = 'Connected';
    } else {
        statusDot.classList.add('disconnected');
        statusDot.classList.remove('connected');
        statusText.textContent = 'Disconnected';
    }
}

// Update dashboard with real-time data
function updateDashboard(data) {
    // Update stat cards
    document.getElementById('requestsLastMin').textContent = data.requests_last_minute || 0;
    document.getElementById('blockedLastMin').textContent = data.blocked_last_minute || 0;
    document.getElementById('activeBlocks').textContent = data.active_blocked_ips || 0;
    document.getElementById('recentAttacks').textContent = data.recent_attacks || 0;
    
    // Update top attackers
    updateTopAttackers(data.top_attackers || []);
}

// Update top attackers list
function updateTopAttackers(attackers) {
    const container = document.getElementById('topAttackers');
    
    if (attackers.length === 0) {
        container.innerHTML = '<p class="empty-state">No attacks detected</p>';
        return;
    }
    
    container.innerHTML = attackers.map(attacker => `
        <div class="attacker-item">
            <span class="ip-address">${escapeHtml(attacker.ip)}</span>
            <span class="request-count">${attacker.count} requests</span>
        </div>
    `).join('');
}

// Fetch and update 24-hour statistics
async function updateStatistics() {
    try {
        const response = await fetch(`${API_BASE}/api/monitoring/stats`);
        const data = await response.json();
        
        // Update 24-hour stats
        document.getElementById('totalRequests24h').textContent = data.total_requests_24h || 0;
        document.getElementById('blockedRequests24h').textContent = data.blocked_requests_24h || 0;
        document.getElementById('blockRate').textContent = `${data.block_rate || 0}%`;
        
        // Update blocked IPs
        updateBlockedIPs(data.blocked_ips || []);
        
        // Update recent attacks table
        updateRecentAttacksTable(data.recent_attacks || []);
    } catch (error) {
        console.error('Failed to fetch statistics:', error);
    }
}

// Update blocked IPs list
function updateBlockedIPs(blockedIPs) {
    const container = document.getElementById('blockedIPs');
    
    if (blockedIPs.length === 0) {
        container.innerHTML = '<p class="empty-state">No blocked IPs</p>';
        return;
    }
    
    container.innerHTML = blockedIPs.slice(0, 10).map(ip => {
        const unblockTime = new Date(ip.unblock_at);
        const now = new Date();
        const timeRemaining = Math.max(0, Math.floor((unblockTime - now) / 1000 / 60));
        
        return `
            <div class="blocked-item">
                <div>
                    <span class="ip-address">${escapeHtml(ip.ip)}</span>
                    <div style="font-size: 12px; color: #718096; margin-top: 4px;">
                        ${timeRemaining > 0 ? `Unblocks in ${timeRemaining} min` : 'Blocked'}
                    </div>
                </div>
                <span class="request-count">${ip.request_count} requests</span>
            </div>
        `;
    }).join('');
}

// Update recent attacks table
function updateRecentAttacksTable(attacks) {
    const tbody = document.getElementById('attacksTableBody');
    
    if (attacks.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No recent attacks</td></tr>';
        return;
    }
    
    tbody.innerHTML = attacks.map(attack => {
        const detectedAt = new Date(attack.detected_at);
        const timeStr = detectedAt.toLocaleString();
        
        return `
            <tr>
                <td><span class="ip-address">${escapeHtml(attack.ip)}</span></td>
                <td>${escapeHtml(attack.pattern_type)}</td>
                <td>${attack.request_count}</td>
                <td><span class="severity-badge severity-${attack.severity}">${attack.severity}</span></td>
                <td><span class="timestamp">${timeStr}</span></td>
            </tr>
        `;
    }).join('');
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    connectWebSocket();
    updateStatistics();
    
    // Update statistics every 30 seconds
    setInterval(updateStatistics, 30000);
});



