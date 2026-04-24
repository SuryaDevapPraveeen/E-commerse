// WebSocket connection for real-time updates
class RealtimeManager {
    constructor() {
        this.cartSocket = null;
        this.notificationSocket = null;
        this.isConnected = false;
    }

    connect(userId) {
        if (!userId) return;

        // Connect to cart WebSocket
        this.cartSocket = new WebSocket(`ws://127.0.0.1:8000/ws/cart/${userId}/`);

        this.cartSocket.onopen = (e) => {
            console.log('Cart WebSocket connected');
            this.isConnected = true;
        };

        this.cartSocket.onmessage = (e) => {
            const data = JSON.parse(e.data);
            this.handleCartUpdate(data);
        };

        this.cartSocket.onclose = (e) => {
            console.log('Cart WebSocket disconnected');
            this.isConnected = false;
        };

        // Connect to notifications WebSocket
        this.notificationSocket = new WebSocket(`ws://127.0.0.1:8000/ws/notifications/${userId}/`);

        this.notificationSocket.onopen = (e) => {
            console.log('Notification WebSocket connected');
        };

        this.notificationSocket.onmessage = (e) => {
            const data = JSON.parse(e.data);
            this.handleNotification(data);
        };

        this.notificationSocket.onclose = (e) => {
            console.log('Notification WebSocket disconnected');
        };
    }

    handleCartUpdate(data) {
        if (data.type === 'cart_update') {
            // Update cart count in header
            const cartCount = data.data.item_count || 0;
            const cartLink = document.querySelector('nav a[href*="cart_detail"]');
            if (cartLink) {
                const existingText = cartLink.textContent.replace(/\(\d+\)/, '').trim();
                cartLink.textContent = cartCount > 0 ? `${existingText} (${cartCount})` : existingText;
            }

            // Show notification
            this.showNotification(`Cart updated: ${data.data.last_updated}`, 'info');
        }
    }

    handleNotification(data) {
        if (data.type === 'order_update') {
            const orderData = data.data;
            this.showNotification(`Order #${orderData.id} ${orderData.status}!`, 'success');
        } else if (data.type === 'inventory_update') {
            const productData = data.data;
            if (!productData.available) {
                this.showNotification(`${productData.name} is out of stock!`, 'warning');
            }
        }
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;

        // Add to page
        document.body.appendChild(notification);

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }

    disconnect() {
        if (this.cartSocket) {
            this.cartSocket.close();
        }
        if (this.notificationSocket) {
            this.notificationSocket.close();
        }
        this.isConnected = false;
    }
}

// Initialize real-time manager when page loads
document.addEventListener('DOMContentLoaded', function() {
    const userId = document.body.dataset.userId;
    if (userId) {
        window.realtimeManager = new RealtimeManager();
        window.realtimeManager.connect(userId);
    }
});