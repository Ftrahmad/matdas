// URL Backend (sesuaikan dengan server Flask Anda)
const API_URL = 'http://localhost:5000';

// Elemen DOM
const form = document.getElementById('derivativeForm');
const functionInput = document.getElementById('functionInput');
const resultSection = document.getElementById('resultSection');
const errorSection = document.getElementById('errorSection');
const historySection = document.getElementById('historySection');
const originalFunction = document.getElementById('originalFunction');
const derivativeResult = document.getElementById('derivativeResult');
const stepSection = document.getElementById('stepSection');
const steps = document.getElementById('steps');
const errorMessage = document.getElementById('errorMessage');
const historyList = document.getElementById('historyList');
const clearHistoryBtn = document.getElementById('clearHistory');

// Modal elements
const errorModal = document.getElementById('errorModal');
const modalErrorMessage = document.getElementById('modalErrorMessage');
const closeErrorModal = document.getElementById('closeErrorModal');

// Load history saat halaman dimuat
window.addEventListener('load', loadHistory);

// Event listener untuk close modal
closeErrorModal.addEventListener('click', () => {
    errorModal.style.display = 'none';
});

// Close modal jika klik di luar modal
window.addEventListener('click', (e) => {
    if (e.target === errorModal) {
        errorModal.style.display = 'none';
    }
});

// Handle form submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const functionStr = functionInput.value.trim();
    
    if (!functionStr) {
        showError('Mohon masukkan fungsi terlebih dahulu!');
        return;
    }
    
    // Sembunyikan hasil sebelumnya dan modal error
    hideResults();
    errorModal.style.display = 'none';
    
    try {
        // Kirim request ke backend
        const response = await fetch(`${API_URL}/calculate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ function: functionStr })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showResult(data);
            saveToHistory(functionStr, data);
        } else {
            showError(data.error || 'Terjadi kesalahan pada server');
        }
        
    } catch (error) {
        showError('Tidak dapat terhubung ke server. Pastikan backend Flask sudah berjalan!');
        console.error('Error:', error);
    }
});

// Clear history button
clearHistoryBtn.addEventListener('click', () => {
    if (confirm('Yakin ingin menghapus semua riwayat?')) {
        localStorage.removeItem('derivativeHistory');
        historyList.innerHTML = '';
        historySection.style.display = 'none';
    }
});

// Fungsi untuk menampilkan hasil
function showResult(data) {
    errorSection.style.display = 'none';
    resultSection.style.display = 'block';
    
    originalFunction.textContent = `f(x) = ${data.original}`;
    derivativeResult.textContent = `f'(x) = ${data.derivative}`;
    
    // Tampilkan langkah jika ada
    if (data.steps && data.steps.length > 0) {
        stepSection.style.display = 'block';
        steps.innerHTML = '<ol>' + 
            data.steps.map(step => `<li>${step}</li>`).join('') + 
            '</ol>';
    } else {
        stepSection.style.display = 'none';
    }
    
    // Scroll ke hasil
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Fungsi untuk menampilkan error (sekarang menggunakan modal)
function showError(message) {
    modalErrorMessage.textContent = message;
    errorModal.style.display = 'block';
    
    // Fokus ke tombol OK
    closeErrorModal.focus();
}

// Fungsi untuk menyembunyikan hasil
function hideResults() {
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';
}

// Simpan ke riwayat (localStorage)
function saveToHistory(functionStr, result) {
    let history = JSON.parse(localStorage.getItem('derivativeHistory') || '[]');
    
    const historyItem = {
        function: functionStr,
        original: result.original,
        derivative: result.derivative,
        timestamp: new Date().toISOString()
    };
    
    // Tambahkan di awal array (terbaru di atas)
    history.unshift(historyItem);
    
    // Batasi maksimal 10 riwayat
    if (history.length > 10) {
        history = history.slice(0, 10);
    }
    
    localStorage.setItem('derivativeHistory', JSON.stringify(history));
    loadHistory();
}

// Load riwayat dari localStorage
function loadHistory() {
    const history = JSON.parse(localStorage.getItem('derivativeHistory') || '[]');
    
    if (history.length === 0) {
        historySection.style.display = 'none';
        return;
    }
    
    historySection.style.display = 'block';
    historyList.innerHTML = '';
    
    history.forEach((item, index) => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        
        const date = new Date(item.timestamp);
        const timeStr = date.toLocaleString('id-ID');
        
        historyItem.innerHTML = `
            <strong>Perhitungan ${history.length - index}</strong>
            <p><strong>f(x) =</strong> ${item.original}</p>
            <p><strong>f'(x) =</strong> ${item.derivative}</p>
            <p class="history-time">${timeStr}</p>
        `;
        
        historyList.appendChild(historyItem);
    });
}

// Contoh fungsi untuk mengisi input dengan contoh
function fillExample(exampleFunc) {
    functionInput.value = exampleFunc;
}