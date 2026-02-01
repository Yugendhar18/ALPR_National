// --- SECTION SWITCHING ---
function switchSection(sectionId, bgClass) {
    document.getElementById('login-section').classList.add('hidden-section');
    document.getElementById('admin-section').classList.add('hidden-section');
    document.getElementById('public-section').classList.add('hidden-section');
    
    const target = document.getElementById(sectionId);
    target.classList.remove('hidden-section');
    
    document.body.className = bgClass;
}

// --- LOGIN LOGIC ---
async function adminLogin() {
    const user = document.getElementById('admin-user').value;
    const pass = document.getElementById('admin-pass').value;

    console.log("Attempting login with:", user, pass);

    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username: user, password: pass})
        });

        const data = await response.json();
        console.log("Server Response:", data);

        if (data.status === 'success') {
            switchSection('admin-section', 'bg-admin');
        } else {
            alert("Login Failed: " + (data.message || "Invalid Credentials"));
        }
    } catch (error) {
        console.error("Network Error:", error);
        alert("Cannot connect to server. Is python server.py running?");
    }
}

function publicLogin() {
    switchSection('public-section', 'bg-public');
}

function logout() {
    stopCamera();
    switchSection('login-section', 'bg-login');
}

// --- MULTI-CAMERA LOGIC ---
let currentCamera = "CAM_HYD_01";

function switchCamera() {
    const selectedCamera = document.getElementById('camera-select').value;
    currentCamera = selectedCamera;
    document.getElementById('video-stream').src = "/video_feed?camera=" + selectedCamera;
    console.log("Switched to camera:", selectedCamera);
}

function startCamera() {
    document.getElementById('video-stream').src = "/video_feed?camera=" + currentCamera;
}

function stopCamera() {
    document.getElementById('video-stream').src = "";
}

// --- ADMIN TAB SWITCHING ---
function showAdminTab(tabName) {
    document.getElementById('tab-live').classList.add('hidden');
    document.getElementById('tab-db').classList.add('hidden');
    document.getElementById('tab-tracking').classList.add('hidden');
    document.getElementById('tab-stats').classList.add('hidden');

    if(tabName === 'live') {
        document.getElementById('tab-live').classList.remove('hidden');
    } else if (tabName === 'db') {
        document.getElementById('tab-db').classList.remove('hidden');
        fetchChallans();
    } else if (tabName === 'tracking') {
        document.getElementById('tab-tracking').classList.remove('hidden');
        loadVehiclesByState();
    } else if (tabName === 'stats') {
        document.getElementById('tab-stats').classList.remove('hidden');
        loadAnalytics();
    }
}

// --- FETCH CHALLANS ---
async function fetchChallans() {
    const state = document.getElementById('state-filter').value;
    const res = await fetch(`/api/get_all_challans?state=${state}`);
    const data = await res.json();
    
    const container = document.getElementById('admin-results');
    container.innerHTML = '';

    if(data.length === 0) {
        container.innerHTML = '<p style="text-align:center; color:#aaa;">No records found</p>';
        return;
    }

    data.forEach(item => {
        const card = `
            <div class="card">
                <h3>${item.plate_number}</h3>
                <p><strong>State:</strong> ${item.state}</p>
                <p><strong>Violation:</strong> ${item.violation_type}</p>
                <p><strong>Fine:</strong> ₹${item.fine_amount}</p>
                <p><strong>Status:</strong> <span style="color:${item.status === 'Paid' ? '#00C851' : '#ff4444'}">${item.status}</span></p>
                <p><strong>Camera:</strong> ${item.camera_id}</p>
                <img src="/${item.proof_image_path}" class="proof-img" alt="Proof">
                ${item.status === 'Pending' ? `<button class="pay-btn-small" onclick="openPaymentModal(${item.id}, ${item.fine_amount}, '${item.state}')">Pay Now</button>` : '<p style="color:#00C851;">✓ Paid</p>'}
            </div>
        `;
        container.innerHTML += card;
    });
}

// --- VEHICLE TRACKING ---
async function loadVehiclesByState() {
    const state = document.getElementById('tracking-state-filter').value;
    const res = await fetch(`/api/get_vehicles_by_state?state=${state}`);
    const vehicles = await res.json();
    
    const container = document.getElementById('vehicles-list');
    container.innerHTML = '';

    if(vehicles.length === 0) {
        container.innerHTML = '<p style="text-align:center; color:#aaa;">No vehicles found</p>';
        return;
    }

    vehicles.forEach(v => {
        const card = `
            <div class="vehicle-card" onclick="openTrackingModal('${v.plate_number}')">
                <h3>🚗 ${v.plate_number}</h3>
                <p><strong>Owner:</strong> ${v.owner_name}</p>
                <p><strong>State:</strong> ${v.state}</p>
                <p><strong>Model:</strong> ${v.model}</p>
                <p><strong>📍 Location:</strong> ${v.current_location}</p>
                <button class="track-btn">Track Details →</button>
            </div>
        `;
        container.innerHTML += card;
    });
}

async function openTrackingModal(plate) {
    try {
        const res = await fetch('/api/track_vehicle', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({plate: plate})
        });
        const data = await res.json();
        
        if(data.found) {
            const v = data.vehicle;
            const challans = data.challans || [];
            
            let html = `
                <div class="rc-card">
                    <div class="rc-header">
                        <h2>${v.plate_number}</h2>
                        <span class="badge">${v.vehicle_type}</span>
                    </div>
                    
                    <div class="live-location">
                        <span class="blink">🔴 LIVE</span> 
                        <strong>Current Location:</strong> ${v.current_location}
                    </div>

                    <div class="rc-details-grid">
                        <div class="detail-item">
                            <label>Owner Name</label>
                            <p>${v.owner_name}</p>
                        </div>
                        <div class="detail-item">
                            <label>Phone</label>
                            <p>${v.phone || 'N/A'}</p>
                        </div>
                        <div class="detail-item">
                            <label>Email</label>
                            <p>${v.email || 'N/A'}</p>
                        </div>
                        <div class="detail-item">
                            <label>State</label>
                            <p>${v.state}</p>
                        </div>
                        <div class="detail-item">
                            <label>Model / Color</label>
                            <p>${v.model} (${v.color})</p>
                        </div>
                        <div class="detail-item">
                            <label>Registration Date</label>
                            <p>${v.reg_date}</p>
                        </div>
                        <div class="detail-item">
                            <label>Engine No</label>
                            <p>${v.engine_no}</p>
                        </div>
                        <div class="detail-item">
                            <label>Chassis No</label>
                            <p>${v.chassis_no}</p>
                        </div>
                    </div>

                    <div class="fine-summary">
                        <div class="fine-item">
                            <strong>Total Fines:</strong> ₹${data.total_fines}
                        </div>
                        <div class="fine-item">
                            <strong>Pending:</strong> ₹${data.pending_fines}
                        </div>
                    </div>
                </div>

                <h3>📜 Violation History (${challans.length})</h3>
            `;
            
            if (challans.length > 0) {
                challans.forEach(c => {
                    html += `
                        <div class="card" style="border-left-color: ${c.status === 'Pending' ? '#ff4444' : '#00C851'}">
                            <div style="display:flex; justify-content:space-between;">
                                <strong>${c.violation_type}</strong>
                                <span style="color:${c.status === 'Pending' ? 'red' : 'green'}">${c.status}</span>
                            </div>
                            <p>📍 ${c.location} | 📅 ${c.timestamp}</p>
                            <p>📹 Camera: ${c.camera_name || c.camera_id}</p>
                            <p>💰 Fine: ₹${c.fine_amount}</p>
                            ${c.proof_image_path ? `<img src="/${c.proof_image_path}" class="proof-img">` : ''}
                            ${c.status === 'Pending' ? `<button class="pay-btn-small" onclick="openPaymentModal(${c.id}, ${c.fine_amount}, '${c.state}')">Pay Now</button>` : '<p style="color:#00C851;">✓ Paid</p>'}
                        </div>
                    `;
                });
            } else {
                html += '<p class="success-msg">🎉 No Violations. Clean Record!</p>';
            }

            document.getElementById('tracking-detail-content').innerHTML = html;
            document.getElementById('tracking-modal').classList.remove('hidden');
        }
    } catch(err) {
        console.error(err);
        alert("Error loading vehicle details");
    }
}

function closeTrackingModal() {
    document.getElementById('tracking-modal').classList.add('hidden');
}

async function trackVehicleByPlate() {
    const plate = document.getElementById('tracking-plate-input').value.toUpperCase();
    if(!plate) {
        alert("Please enter a plate number");
        return;
    }
    openTrackingModal(plate);
}

// --- CITIZEN SEARCH ---
async function searchVehicle() {
    const plate = document.getElementById('public-plate').value;
    if(!plate) return;

    const container = document.getElementById('public-results');
    container.innerHTML = '<p>Loading details...</p>';

    try {
        const res = await fetch('/api/search_vehicle', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({plate: plate})
        });
        const data = await res.json();
        
        if(data.found) {
            const v = data.vehicle;
            
            let html = `
                <div class="rc-card">
                    <div class="rc-header">
                        <h2>${v.plate_number}</h2>
                        <span class="badge">${v.vehicle_type}</span>
                    </div>
                    
                    <div class="live-location">
                        <span class="blink">🔴 LIVE</span> 
                        <strong>Current Location:</strong> ${v.current_location}
                    </div>

                    <div class="rc-details-grid">
                        <div class="detail-item">
                            <label>Owner Name</label>
                            <p>${v.owner_name}</p>
                        </div>
                        <div class="detail-item">
                            <label>Model / Color</label>
                            <p>${v.model} (${v.color})</p>
                        </div>
                        <div class="detail-item">
                            <label>Registration Date</label>
                            <p>${v.reg_date}</p>
                        </div>
                        <div class="detail-item">
                            <label>Engine No</label>
                            <p>${v.engine_no}</p>
                        </div>
                        <div class="detail-item">
                            <label>Chassis No</label>
                            <p>${v.chassis_no}</p>
                        </div>
                    </div>
                </div>

                <h3>📜 Violation History</h3>
            `;
            
            if (data.challans.length > 0) {
                data.challans.forEach(c => {
                    html += `
                        <div class="card" style="border-left-color: ${c.status === 'Pending' ? '#ff4444' : '#00C851'}">
                            <div style="display:flex; justify-content:space-between;">
                                <strong>${c.violation_type}</strong>
                                <span style="color:${c.status === 'Pending' ? 'red' : 'green'}">${c.status}</span>
                            </div>
                            <p>📍 ${c.location} | 📅 ${c.timestamp}</p>
                            <p>💰 Fine: ₹${c.fine_amount}</p>
                            ${c.proof_image_path ? `<img src="/${c.proof_image_path}" class="proof-img">` : ''}
                            ${c.status === 'Pending' ? `<button class="pay-btn-small" onclick="openPaymentModal(${c.id}, ${c.fine_amount}, '${c.state}')">Pay Now</button>` : '<p style="color:#00C851;">✓ Paid</p>'}
                        </div>
                    `;
                });
            } else {
                html += '<p class="success-msg">🎉 No Pending Challans. Clean Record!</p>';
            }

            container.innerHTML = html;
        } else {
            container.innerHTML = '<p style="color:red; margin-top:20px;">❌ Vehicle Not Found in Database.</p>';
        }
    } catch(err) {
        console.error(err);
        container.innerHTML = '<p style="color:red;">Server Error.</p>';
    }
}

// Initialize background on load
document.body.className = 'bg-login';

// --- ANALYTICS LOGIC ---
let stateChart = null;
let typeChart = null;
let statusChart = null;

async function loadAnalytics() {
    const res = await fetch('/api/analytics');
    const data = await res.json();
    
    // Draw State Chart
    const ctx1 = document.getElementById('stateChart').getContext('2d');
    if(stateChart) stateChart.destroy();
    
    stateChart = new Chart(ctx1, {
        type: 'bar',
        data: {
            labels: Object.keys(data.states),
            datasets: [{
                label: 'Number of Challans',
                data: Object.values(data.states),
                backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#FF9F40', '#9966FF']
            }]
        },
        options: { 
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
        }
    });

    // Draw Type Chart
    const ctx2 = document.getElementById('typeChart').getContext('2d');
    if(typeChart) typeChart.destroy();
    
    typeChart = new Chart(ctx2, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data.types),
            datasets: [{
                data: Object.values(data.types),
                backgroundColor: ['#ff4444', '#00C851', '#33b5e5', '#ffbb33']
            }]
        },
        options: { responsive: true }
    });

    // Draw Status Chart
    const ctx3 = document.getElementById('statusChart').getContext('2d');
    if(statusChart) statusChart.destroy();
    
    statusChart = new Chart(ctx3, {
        type: 'pie',
        data: {
            labels: Object.keys(data.status),
            datasets: [{
                data: Object.values(data.status),
                backgroundColor: ['#ff4444', '#00C851']
            }]
        },
        options: { responsive: true }
    });
}

// --- PAYMENT MODAL LOGIC ---
let currentChallanId = null;
let currentChallanState = null;

function openPaymentModal(id, amount, state) {
    currentChallanId = id;
    currentChallanState = state;
    document.getElementById('pay-id').innerText = "#" + id;
    document.getElementById('pay-amount').innerText = "₹" + amount;
    document.getElementById('pay-state').innerText = state;
    document.getElementById('payment-modal').classList.remove('hidden');
}

function closePaymentModal() {
    document.getElementById('payment-modal').classList.add('hidden');
}

async function processPayment() {
    if(!currentChallanId) return;
    
    const res = await fetch('/api/pay_challan', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id: currentChallanId})
    });
    
    const data = await res.json();
    if(data.status === 'success') {
        alert(`✅ Payment Successful for ${currentChallanState}! Receipt Sent.`);
        closePaymentModal();
        // Refresh the current view
        const activeTab = document.querySelector('.tab-content:not(.hidden)');
        if(activeTab.id === 'tab-db') fetchChallans();
        if(activeTab.id === 'tab-tracking') loadVehiclesByState();
    } else {
        alert("Payment failed. Please try again.");
    }
}