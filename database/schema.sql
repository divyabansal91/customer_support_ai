-- ============================================================
-- Mectro Company - AI Customer Support System
-- Database: customer_support
-- ============================================================

CREATE DATABASE IF NOT EXISTS customer_support;
USE customer_support;

DROP TABLE IF EXISTS faq;

CREATE TABLE faq (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(100) NOT NULL UNIQUE,
    answer TEXT NOT NULL
);

INSERT INTO faq (category, answer) VALUES
('Order Status',
 'You can track your order status by logging into your Mectro account and visiting the "My Orders" section. Orders are typically processed within 24 hours and shipped within 2-3 business days.'),

('Refund Policy',
 'Mectro offers a full refund for products returned within 7 days of delivery, provided the item is unused and in its original packaging. Refunds are processed within 5-7 business days after we receive the returned item.'),

('Cancel Order',
 'You can cancel your order within 24 hours of placing it, as long as it has not been shipped. To cancel, go to "My Orders", select the order, and click "Cancel Order". If the order has already shipped, you will need to initiate a return instead.'),

('Payment Issue',
 'If you experienced a payment failure or were charged incorrectly, please do not place a duplicate order. Any amount deducted due to a failed transaction is automatically refunded to your original payment method within 5-7 business days.'),

('Shipping Information',
 'Mectro ships to all major cities within 3-5 business days and to remote areas within 7-10 business days. You will receive a tracking link via email and SMS once your order is dispatched.'),

('Return Policy',
 'Products can be returned within 7 days of delivery if they are damaged, defective, or not as described. Please initiate the return request from "My Orders" and our team will arrange a pickup at no extra cost.');

SELECT * FROM faq;
