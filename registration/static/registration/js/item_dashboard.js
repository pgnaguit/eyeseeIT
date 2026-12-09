let allItems = [];

const searchInput = document.getElementById("item-search");
const categoryFilter = document.getElementById("category-filter");
const statusFilter = document.getElementById("status-filter");
const clearButton = document.getElementById("clear-filters");
const refreshButton = document.getElementById("refresh-items");
const resultCount = document.getElementById("result-count");
const loadingMessage = document.getElementById("loading-message");
const errorMessage = document.getElementById("error-message");
const totalCount = document.getElementById("total-count");
const unclaimedCount = document.getElementById("unclaimed-count");
const claimedCount = document.getElementById("claimed-count");
const tableBody = document.getElementById("item-table-body");

function getCsrfToken() {
    const cookieValue = document.cookie
        .split("; ")
        .find(row => row.startsWith("csrftoken="));
    if (cookieValue) {
        return decodeURIComponent(cookieValue.split("=")[1]);
    }
    const csrfInput = document.querySelector("input[name='csrfmiddlewaretoken']");
    return csrfInput ? csrfInput.value : "";
}

function updateCounts(data) {
    totalCount.textContent = data.total_count ?? allItems.length;
    unclaimedCount.textContent = data.unclaimed_count ?? allItems.filter(item => item.status === "Unclaimed").length;
    claimedCount.textContent = data.claimed_count ?? allItems.filter(item => item.status === "Claimed").length;
}

async function loadItems() {
    loadingMessage.textContent = "Loading items...";
    errorMessage.textContent = "";
    refreshButton.disabled = true;

    try {
        const response = await fetch("/api/items/");

        if (!response.ok) {
            if (response.status === 401) {
                throw new Error("Authentication required. Please log in.");
            }
            throw new Error(`HTTP error: ${response.status}`);
        }

        const data = await response.json();
        allItems = data.items;
        updateCounts(data);

        populateCategoryFilter();
        renderItems();

        loadingMessage.textContent = "";
    } catch (error) {
        loadingMessage.textContent = "";
        errorMessage.textContent = error.message;
        console.error("Item loading error:", error);
    } finally {
        refreshButton.disabled = false;
    }
}

async function markAsClaimed(itemId, button) {
    errorMessage.textContent = "";
    button.disabled = true;
    button.textContent = "Updating...";

    try {
        const response = await fetch(`/api/items/${itemId}/claim/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCsrfToken(),
            },
            body: JSON.stringify({}),
        });

        if (!response.ok) {
            if (response.status === 401) {
                throw new Error("Authentication required. Please log in.");
            }
            throw new Error(`HTTP error: ${response.status}`);
        }

        const data = await response.json();
        const index = allItems.findIndex(item => item.id === itemId);
        if (index !== -1) {
            allItems[index] = data.item;
        }
        updateCounts(data);
        renderItems();
    } catch (error) {
        errorMessage.textContent = error.message;
        button.disabled = false;
        button.textContent = "Mark as Claimed";
        console.error("Mark as claimed error:", error);
    }
}

function populateCategoryFilter() {
    const selectedCategory = categoryFilter.value;
    const categories = [...new Set(
        allItems.map(item => item.category).filter(Boolean)
    )].sort();

    categoryFilter.replaceChildren();

    const allOption = document.createElement("option");
    allOption.value = "";
    allOption.textContent = "All categories";
    categoryFilter.appendChild(allOption);

    categories.forEach(category => {
        const option = document.createElement("option");
        option.value = category;
        option.textContent = category;
        categoryFilter.appendChild(option);
    });

    if (categories.includes(selectedCategory)) {
        categoryFilter.value = selectedCategory;
    }
}

function renderItems() {
    const searchTerm = searchInput.value.trim().toLowerCase();
    const selectedCategory = categoryFilter.value;
    const selectedStatus = statusFilter.value;

    const filteredItems = allItems.filter(item => {
        const name = (item.item_name || "").toLowerCase();
        const location = (item.location_found || "").toLowerCase();
        const reporter = (item.reported_by || "").toLowerCase();
        const matchesSearch =
            name.includes(searchTerm) ||
            location.includes(searchTerm) ||
            reporter.includes(searchTerm);
        const matchesCategory = selectedCategory === "" || item.category === selectedCategory;
        const matchesStatus = selectedStatus === "" || item.status === selectedStatus;
        return matchesSearch && matchesCategory && matchesStatus;
    });

    tableBody.replaceChildren();

    if (filteredItems.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = 7;
        cell.className = "text-center text-muted py-4";
        cell.textContent = "No matching found items.";
        row.appendChild(cell);
        tableBody.appendChild(row);
    } else {
        filteredItems.forEach(item => {
            const row = document.createElement("tr");

            [
                item.id,
                item.item_name,
                item.category,
                item.location_found,
                item.date_found,
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            const statusCell = document.createElement("td");
            const badge = document.createElement("span");
            badge.className = item.status === "Claimed"
                ? "badge bg-success"
                : "badge bg-warning text-dark";
            badge.textContent = item.status;
            statusCell.appendChild(badge);
            row.appendChild(statusCell);

            const actionCell = document.createElement("td");
            if (item.status === "Unclaimed") {
                const button = document.createElement("button");
                button.type = "button";
                button.className = "btn btn-sm btn-success mark-claimed-btn";
                button.textContent = "Mark as Claimed";
                button.addEventListener("click", () => markAsClaimed(item.id, button));
                actionCell.appendChild(button);
            } else {
                const doneText = document.createElement("span");
                doneText.className = "text-muted small";
                doneText.textContent = "Claimed";
                actionCell.appendChild(doneText);
            }
            row.appendChild(actionCell);

            tableBody.appendChild(row);
        });
    }

    resultCount.textContent = `Showing ${filteredItems.length} of ${allItems.length} items`;
}

searchInput.addEventListener("input", renderItems);
categoryFilter.addEventListener("change", renderItems);
statusFilter.addEventListener("change", renderItems);
clearButton.addEventListener("click", () => {
    searchInput.value = "";
    categoryFilter.value = "";
    statusFilter.value = "";
    renderItems();
});
refreshButton.addEventListener("click", loadItems);

loadItems();
