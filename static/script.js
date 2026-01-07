// Enhanced function with detailed debugging
async function loadPartNumbers() {
    try {
        console.log('🚀 Starting to load part numbers...');
        
        // Show loading state
        const partNoSelect = document.getElementById('partNo');
        if (partNoSelect) {
            partNoSelect.innerHTML = '<option value="">Loading TR items...</option>';
        }

        console.log('📡 Making request to /api/get_tr_item_codes...');
        const response = await fetch('/api/get_tr_item_codes');
        
        console.log('📨 Response received:', response);
        console.log('📊 Response status:', response.status);
        console.log('📋 Response headers:', response.headers);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status} - ${response.statusText}`);
        }
        
        const contentType = response.headers.get('content-type');
        console.log('📄 Content-Type:', contentType);
        
        if (!contentType || !contentType.includes('application/json')) {
            const text = await response.text();
            console.error('❌ Expected JSON but got:', text);
            throw new Error(`Expected JSON but got: ${contentType}`);
        }
        
        const itemCodes = await response.json();
        console.log('✅ Received item codes:', itemCodes);
        console.log('📊 Type of itemCodes:', typeof itemCodes);
        console.log('🔢 Number of items:', itemCodes.length);

        if (!partNoSelect) {
            console.error('❌ partNo select element not found!');
            return;
        }
        
        // Clear and populate dropdown
        partNoSelect.innerHTML = '<option value="">Select Part No</option>';

        if (itemCodes && Array.isArray(itemCodes) && itemCodes.length > 0) {
            itemCodes.forEach(row => {
            // Handle all formats: string, object, tuple, etc.
            let code;

            if (typeof row === "string") {
                code = row;
            } else if (row && typeof row === "object") {
                // For pyodbc Row object or JSON object like {ItemCode: "TR-001"}
                code = row.ItemCode || row.itemcode || row.itemCode || row.code || Object.values(row)[0];
            } else if (Array.isArray(row)) {
                // Tuple / list case: ('TR-001',)
                code = row[0];
            }

            if (!code) {
                console.warn("⚠️ Skipping unexpected row format:", row);
                return;
            }

            code = String(code).trim();
                const option = document.createElement('option');
                option.value = code;
                option.textContent = code;
                partNoSelect.appendChild(option);
            });
            console.log(`✅ Successfully loaded ${itemCodes.length} item codes into dropdown`);
            showMessage(`Loaded ${itemCodes.length} TR items from database`, 'success');
        } else {
            console.warn('⚠️ No item codes received from server or empty array');
            
            // Add sample data for testing
            const sampleCodes = ['TR-001', 'TR-002', 'TR-003', 'TR-004', 'TR-005'];
            sampleCodes.forEach(code => {
                const option = document.createElement('option');
                option.value = code;
                option.textContent = code;
                partNoSelect.appendChild(option);
            });
            console.log('📋 Added sample item codes for testing');
            showMessage('Using sample data - No TR items found in database', 'error');
        }
        
    } catch (error) {
        console.error('❌ Error loading part numbers:', error);
        
        // Fallback to sample data
        const partNoSelect = document.getElementById('partNo');
        if (partNoSelect) {
            const sampleCodes = ['TR-001', 'TR-002', 'TR-003', 'TR-004', 'TR-005'];
            sampleCodes.forEach(code => {
                const option = document.createElement('option');
                option.value = code;
                option.textContent = code;
                partNoSelect.appendChild(option);
            });
            console.log('🔄 Fallback: Added sample item codes due to error');
            showMessage('Database connection failed - Using sample data', 'error');
        }
    }
}

// Test the endpoint directly
async function testEndpoint() {
    try {
        console.log('🧪 Testing endpoint directly...');
        const response = await fetch('/api/get_tr_item_codes');
        const data = await response.text();
        console.log('🧪 Raw response:', data);
        
        // Try to parse as JSON
        try {
            const jsonData = JSON.parse(data);
            console.log('🧪 Parsed JSON:', jsonData);
        } catch (e) {
            console.error('🧪 Failed to parse as JSON:', e);
        }
    } catch (error) {
        console.error('🧪 Endpoint test failed:', error);
    }
}

// Show selected item code when user changes selection
function setupPartNumberListener() {
    const partNoSelect = document.getElementById('partNo');
    if (!partNoSelect) {
        console.error('❌ partNo select element not found for event listener!');
        return;
    }
    
    partNoSelect.addEventListener('change', function () {
        const selectedCode = this.value;
        console.log('🎯 Selected ItemCode:', selectedCode);
        if (selectedCode) {
            showMessage(`Selected Part No: ${selectedCode}`, 'success');
        }
    });
}

// Message display function
function showMessage(message, type) {
    const messageArea = document.getElementById('messageArea');
    if (messageArea) {
        messageArea.innerHTML = `<div class="message ${type}">${message}</div>`;
        setTimeout(() => {
            if (messageArea.innerHTML.includes(message)) {
                messageArea.innerHTML = '';
            }
        }, 5000);
    } else {
        // Create a temporary message area if it doesn't exist
        console.log(`${type.toUpperCase()}: ${message}`);
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function () {
    console.log('🏠 DOM loaded, initializing application...');
    
    // Test the endpoint first
    testEndpoint().then(() => {
        // Then load the part numbers
        loadPartNumbers();
    });
    
    setupPartNumberListener();
    
    // Add a manual reload button for testing
    const reloadButton = document.createElement('button');
    reloadButton.textContent = '🔄 Reload Items';
    reloadButton.style.margin = '10px';
    reloadButton.style.padding = '5px 10px';
    reloadButton.onclick = function() {
        console.log('🔄 Manual reload triggered');
        loadPartNumbers();
        testEndpoint();
    };
    
});

// Make functions globally available for browser console testing
window.debugPartNumbers = {
    load: loadPartNumbers,
    test: testEndpoint,
    showMessage: showMessage
};

//line name
async function loadLineNames() {
    try {
        console.log('🚀 Starting to load line names...');

        const lineSelect = document.getElementById('line');
        if (!lineSelect) {
            console.error('❌ line <select> element not found!');
            return;
        }

        // Show loading state
        lineSelect.innerHTML = '<option value="">Loading lines...</option>';

        console.log('📡 Fetching /api/get_line_name...');
        const response = await fetch('/api/get_line_name');
        console.log('📨 Response:', response);

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const contentType = response.headers.get('content-type');
        if (!contentType || !contentType.includes('application/json')) {
            const text = await response.text();
            console.error('❌ Expected JSON but got:', text);
            throw new Error('Expected JSON response');
        }

        const lineNames = await response.json();
        console.log('✅ Received line names:', lineNames);

        // Clear and populate dropdown
        lineSelect.innerHTML = '<option value="">Select Line</option>';

        if (lineNames && Array.isArray(lineNames) && lineNames.length > 0) {
            lineNames.forEach(line => {
                let name;
                if (typeof line === "string") {
                    name = line;
                } else if (line && typeof line === "object") {
                    name = line.LineName || line.linename || Object.values(line)[0];
                } else if (Array.isArray(line)) {
                    name = line[0];
                }

                if (!name) {
                    console.warn('⚠️ Skipping unexpected format:', line);
                    return;
                }

                name = String(name).trim();

                const option = document.createElement('option');
                option.value = name;
                option.textContent = name;
                lineSelect.appendChild(option);
            });

            console.log(`✅ Successfully loaded ${lineNames.length} line names`);
            showMessage(`Loaded ${lineNames.length} TR lines from database`, 'success');
        } else {
            console.warn('⚠️ No line names received from server');

            // Fallback for testing
            const sampleLines = ['TR-Line-1', 'TR-Line-2', 'TR-Line-3'];
            sampleLines.forEach(name => {
                const option = document.createElement('option');
                option.value = name;
                option.textContent = name;
                lineSelect.appendChild(option);
            });
            showMessage('No line names found — using sample data', 'error');
        }

    } catch (error) {
        console.error('❌ Error loading line names:', error);

        // Fallback to sample data
        const lineSelect = document.getElementById('line');
        if (lineSelect) {
            const sampleLines = ['TR-Line-1', 'TR-Line-2', 'TR-Line-3'];
            lineSelect.innerHTML = '<option value="">Select Line</option>';
            sampleLines.forEach(name => {
                const option = document.createElement('option');
                option.value = name;
                option.textContent = name;
                lineSelect.appendChild(option);
            });
            showMessage('Database connection failed — using sample data', 'error');
        }
    }
}

document.addEventListener('DOMContentLoaded', function () {
    console.log('🏠 DOM loaded, initializing application...');
    
    // Test part number route first
    testEndpoint().then(() => {
        loadPartNumbers();  // Load part numbers
        loadLineNames();    // 🔹 Load line names
    });
    
    setupPartNumberListener();
});

//operation name

async function loadOperationNames() {
    const dropdown = document.getElementById('operationName');
    if (!dropdown) {
        console.error("❌ Dropdown element with id 'operationName' not found.");
        return;
    }

    // Show loading state
    dropdown.innerHTML = '<option value="">Loading operations...</option>';

    try {
        console.log("📡 Fetching operation names from /api/get_operation_name...");
        const response = await fetch('/api/get_operation_name');

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const operationNames = await response.json();
        console.log(`✅ Received ${operationNames.length} operation names.`);

        // Clear and populate dropdown
        dropdown.innerHTML = '<option value="">Select Operation Name</option>';

        if (operationNames.length === 0) {
            dropdown.innerHTML = '<option value="">No operations found</option>';
            console.warn("⚠️ No operation names returned from backend.");
            return;
        }

        // Append each operation name as <option>
        operationNames.forEach(name => {
            const option = document.createElement('option');
            option.value = name;
            option.textContent = name;
            dropdown.appendChild(option);
        });

        console.log("🎉 Operation names successfully loaded.");

    } catch (error) {
        console.error("🔥 Error loading operation names:", error);
        dropdown.innerHTML = '<option value="">Error loading operations</option>';
    }
}

// Call function on page load
document.addEventListener('DOMContentLoaded', loadOperationNames);

//employee name

document.addEventListener("DOMContentLoaded", loadEmployeeNames);

document.addEventListener("DOMContentLoaded", function () {
    loadEmployeeNames();
    setupRowAddOnSelection();
});

async function loadEmployeeNames() {
    try {
        console.log("📡 Fetching employee names...");
        const response = await fetch("/api/get_employee_name");

        if (!response.ok) throw new Error(`HTTP ${response.status}`);

        const employees = await response.json();
        console.log("✅ Employees fetched:", employees);

        const employeeSelect = document.getElementById("employeeName");
        const employeeCodeInput = document.getElementById("employeeCode");

        employeeSelect.innerHTML = '<option value="">Select Employee Name</option>';

        // Populate dropdown
        employees.forEach(emp => {
            const option = document.createElement("option");
            option.value = emp.EmpCode;
            option.textContent = emp.EmpName;
            employeeSelect.appendChild(option);
        });

        // Auto-fill employee code
        employeeSelect.addEventListener("change", function () {
            const selectedCode = this.value;
            const selectedEmp = employees.find(e => e.EmpCode === selectedCode);
            employeeCodeInput.value = selectedEmp ? selectedEmp.EmpCode : "";
        });

        // Store employees globally for lookup
        window.employeeData = employees;

    } catch (err) {
        console.error("❌ Error loading employees:", err);
        showMessage("Error loading employee names", "error");
    }
}

function setupRowAddOnSelection() {
    const operationSelect = document.getElementById("operationName");
    const employeeSelect = document.getElementById("employeeName");
    const employeeCodeInput = document.getElementById("employeeCode");
    const tableBody = document.getElementById("employeeTableBody");

    // Add row whenever employee is selected
    employeeSelect.addEventListener("change", function () {
        const selectedOperation = operationSelect.value.trim();
        const selectedEmpName = employeeSelect.options[employeeSelect.selectedIndex].text;
        const selectedEmpCode = employeeCodeInput.value.trim();

       if (!selectedOperation && (!selectedEmpName || !selectedEmpCode)) {
            showMessage("⚠️ Please select at least one — Operation or Employee", "error");
            return;
        }

        // Prevent duplicates
        const existingRow = Array.from(tableBody.querySelectorAll("tr")).find(
            row => row.children[1].textContent === selectedEmpName
        );
        if (existingRow) {
            showMessage("⚠️ Employee already added", "error");
            return;
        }

        // Add new row
        const newRow = document.createElement("tr");
        newRow.innerHTML = `
            <td>${selectedOperation}</td>
            <td>${selectedEmpName}</td>
            <td>${selectedEmpCode}</td>
        `;
        tableBody.appendChild(newRow);

        showMessage(`✅ Added ${selectedEmpName} (${selectedOperation})`, "success");
    });
}

// Message display helper
function showMessage(message, type = "info") {
    const messageArea = document.getElementById("messageArea") || document.createElement("div");
    messageArea.id = "messageArea";
    messageArea.className = `message ${type}`;
    messageArea.textContent = message;
    document.body.appendChild(messageArea);
    setTimeout(() => messageArea.remove(), 3000);
}

document.addEventListener("DOMContentLoaded", async () => {
    const operationSelect = document.getElementById("operationName");
    const employeeSelect = document.getElementById("employeeName");
    const tableBody = document.getElementById("employeeTableBody");

    let employeeData = []; // To store employee name-code pairs
    let slNo = 1;

    // 🔹 Fetch Operation Names
    async function loadOperations() {
        try {
            const response = await fetch("/api/get_tr_item_codes"); // Your existing API for operations
            const data = await response.json();

            operationSelect.innerHTML = '<option value="">Select Operation Name</option>';
            data.forEach(item => {
                const option = document.createElement("option");
                option.value = item.ItemCode || item.ItemName || item; // adjust based on your API structure
                option.textContent = item.ItemCode || item.ItemName || item;
                operationSelect.appendChild(option);
            });
        } catch (error) {
            console.error("❌ Failed to load operations:", error);
        }
    }

    // 🔹 Fetch Employee Names & Codes
    async function loadEmployees() {
        try {
            const response = await fetch("/api/get_employee_name");
            employeeData = await response.json();

            employeeSelect.innerHTML = '<option value="">Select Employee Name</option>';
            employeeData.forEach(emp => {
                const option = document.createElement("option");
                option.value = emp.EmpName;
                option.textContent = emp.EmpName;
                employeeSelect.appendChild(option);
            });
        } catch (error) {
            console.error("❌ Failed to load employees:", error);
        }
    }

    // 🔹 Add Row to Table
    function addRow(operationName, employeeName, employeeCode) {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${slNo++}</td>
            <td>${operationName}</td>
            <td>${employeeName}</td>
            <td>${employeeCode}</td>
        `;
        tableBody.appendChild(row);
    }

    // 🔹 On Employee Selection → Fetch Employee Code Automatically
    employeeSelect.addEventListener("change", () => {
        const selectedEmp = employeeSelect.value;
        const emp = employeeData.find(e => e.EmpName === selectedEmp);
        if (emp) {
            employeeSelect.dataset.empCode = emp.EmpCode; // Store temporarily
        }
    });

    // 🔹 On Both Dropdowns Selected → Add to Table
    function handleAddRow() {
        const selectedOperation = operationSelect.value;
        const selectedEmployee = employeeSelect.value;
        const employeeCode = employeeSelect.dataset.empCode;

        if (!selectedOperation || !selectedEmployee) {
            alert("⚠️ Please select both Operation and Employee!");
            return;
        }

        addRow(selectedOperation, selectedEmployee, employeeCode);
        operationSelect.value = "";
        employeeSelect.value = "";
        delete employeeSelect.dataset.empCode;
    }

    // 🔹 Trigger adding when both selected
    [operationSelect, employeeSelect].forEach(select =>
        select.addEventListener("change", () => {
            const selectedOperation = operationSelect.value;
            const selectedEmployee = employeeSelect.value;
            if (selectedOperation && selectedEmployee) handleAddRow();
        })
    );

    // Load all dropdown data on page load
    await loadOperations();
    await loadEmployees();
});

//scan

document.addEventListener("DOMContentLoaded", () => {
  const scanBtn = document.getElementById("scanBtn");
  const qrReaderDiv = document.getElementById("qr-reader");
  const tableBody = document.querySelector("#scanResultTable tbody");

  let html5QrCode;

  scanBtn.addEventListener("click", () => {
    // Initialize or reuse the scanner
    if (!html5QrCode) {
      html5QrCode = new Html5Qrcode("qr-reader");
    }

    qrReaderDiv.style.display = "block";
    scanBtn.disabled = true;

    html5QrCode
      .start(
        { facingMode: "environment" },
        { fps: 10, qrbox: { width: 250, height: 250 } },
        (decodedText) => {
          addToTable(decodedText);
          html5QrCode
            .stop()
            .then(() => {
              qrReaderDiv.style.display = "none";
              scanBtn.disabled = false;
            })
            .catch(console.error);
        },
        (errorMessage) => {
          // Ignore scan errors (normal behavior while scanning)
        }
      )
      .catch((err) => {
        console.error("Failed to start scanner:", err);
        qrReaderDiv.style.display = "none";
        scanBtn.disabled = false;
      });
  });

  function addToTable(scannedValue) {
    const row = document.createElement("tr");
    const slNo = tableBody.rows.length + 1;
    row.innerHTML = `<td>${slNo}</td><td>${scannedValue}</td>`;
    tableBody.appendChild(row);
  }
});

