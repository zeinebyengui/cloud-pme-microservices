
const API = {
    catalogue: "/api/catalogue/products",
    commandes: "/api/commandes/orders",
    notifications: "/api/notifications/notifications"
};

let products = [];


const productImages = {
    "huile essentielle de lavande":
        "/image/huile.jfif",
        

    "savon naturel":
        "/image/savon.jfif",
        

    "creme naturelle":
        "/image/creme.jfif",

  
    "shampoing naturel":
        "/image/shampo.jfif"
};



function normalizeName(name) {
    return name
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .trim();
}

// ===============================
// 1. CHARGER LES PRODUITS
// ===============================

async function loadProducts() {
    const container = document.getElementById("products");
    const select = document.getElementById("product");

    try {
        const response = await fetch(API.catalogue);

        if (!response.ok) {
            throw new Error("Erreur Catalogue");
        }

        products = await response.json();

        container.innerHTML = "";
        select.innerHTML = "";

        products.forEach(product => {
            const card = document.createElement("article");
            card.className = "product";

            // Image du produit
            const img = document.createElement("img");
            img.className = "product-image";
            img.src = productImages[normalizeName(product.name)]
                || "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?auto=format&fit=crop&w=800&q=85";
            img.alt = product.name;
            img.loading = "lazy";

            // Nom
            const name = document.createElement("h3");
            name.textContent = product.name;

            // Prix
            const price = document.createElement("p");
            price.className = "price";
            price.textContent = product.price + " DT";

            card.append(img, name, price);
            container.appendChild(card);

            // Ajouter le produit dans le formulaire
            const option = document.createElement("option");
            option.value = product.name;
            option.textContent =
                product.name + " - " + product.price + " DT";

            select.appendChild(option);
        });

    } catch (error) {
        console.error("Erreur produits :", error);
        container.textContent =
            "Impossible de charger les produits.";
    }
}

// ===============================
// 2. CREER UNE COMMANDE
// ===============================

document.getElementById("orderForm")
    .addEventListener("submit", async event => {

        event.preventDefault();

        const result = document.getElementById("orderResult");

        const body = {
            product: document.getElementById("product").value,
            quantity: Number(
                document.getElementById("quantity").value
            )
        };

        try {
            const response = await fetch(API.commandes, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(body)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Erreur lors de la commande"
                );
            }

            result.className = "notice";

            result.textContent =
                `Commande #${data.order.id} créée avec succès. ` +
                `Notification : ${data.notification_status}`;

            // Actualiser les notifications
            await loadNotifications();

        } catch (error) {
            console.error("Erreur commande :", error);

            result.className = "error";
            result.textContent = error.message;
        }
    });

// ===============================
// 3. CHARGER LES NOTIFICATIONS
// ===============================

async function loadNotifications() {
    const container = document.getElementById("notifications");

    try {
        const response = await fetch(API.notifications);

        if (!response.ok) {
            throw new Error("Erreur Notifications");
        }

        const notifications = await response.json();

        container.innerHTML = "";

        if (notifications.length === 0) {
            container.textContent = "Aucune notification pour le moment.";
            return;
        }

        notifications.forEach(item => {
            const div = document.createElement("div");

            div.className = "notice";

            div.textContent =
                `${item.message} — ${item.status}`;

            container.appendChild(div);
        });

    } catch (error) {
        console.error("Erreur notifications :", error);

        container.textContent =
            "Impossible de charger les notifications.";
    }
}

// ===============================
// 4. BOUTON ACTUALISER
// ===============================

document.getElementById("refreshNotifications")
    .addEventListener("click", loadNotifications);

// ===============================
// 5. INITIALISATION
// ===============================

loadProducts();
loadNotifications();

