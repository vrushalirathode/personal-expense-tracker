/**
 * Shared frontend helpers for Personal Expense Tracker.
 */

// Toggle category dropdown choices cleanly when user switches Income vs Expense
function setupCategorySwitcher(typeSelectId, categorySelectId, expenseCats, incomeCats) {
    const typeSelect = document.getElementById(typeSelectId);
    const categorySelect = document.getElementById(categorySelectId);
    if (!typeSelect || !categorySelect) return;

    function updateOptions() {
        const selectedType = typeSelect.value;
        const currentValue = categorySelect.value;
        const allowed = selectedType === 'income' ? incomeCats : expenseCats;

        categorySelect.innerHTML = '';
        allowed.forEach((cat) => {
            const opt = document.createElement('option');
            opt.value = cat;
            opt.textContent = cat;
            if (cat === currentValue) {
                opt.selected = true;
            }
            categorySelect.appendChild(opt);
        });
    }

    typeSelect.addEventListener('change', updateOptions);
    updateOptions();
}

// Render Category Doughnut Chart (used in Phase 9 Dashboard)
function renderCategoryChart(canvasId, labels, amounts) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof Chart === 'undefined' || labels.length === 0) return;

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: amounts,
                backgroundColor: [
                    '#0f766e', '#2563eb', '#f59e0b', '#ef4444',
                    '#8b5cf6', '#ec4899', '#64748b', '#10b981'
                ],
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

// Render Monthly Income vs Expense Bar Chart (used in Phase 9 Dashboard)
function renderMonthlyTrendChart(canvasId, labels, incomes, expenses) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof Chart === 'undefined') return;

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Income (Rs.)',
                    data: incomes,
                    backgroundColor: 'rgba(16, 185, 129, 0.8)',
                    borderRadius: 6
                },
                {
                    label: 'Expense (Rs.)',
                    data: expenses,
                    backgroundColor: 'rgba(239, 68, 68, 0.8)',
                    borderRadius: 6
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                y: { beginAtZero: true }
            },
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}