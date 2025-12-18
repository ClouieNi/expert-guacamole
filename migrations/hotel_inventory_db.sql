-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 18, 2025 at 12:10 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `hotel_inventory_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `admin_code`
--

CREATE TABLE `admin_code` (
  `admin_code_id` int(11) NOT NULL,
  `admin_code_hash` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `admin_code`
--

INSERT INTO `admin_code` (`admin_code_id`, `admin_code_hash`) VALUES
(1, '$2b$12$qudlq7ZGf0ZPhuBv0wXo1Oq/xbnnXf.zGXNlp0zhFukQ9BEbUgdqO'),
(2, '$2b$12$qudlq7ZGf0ZPhuBv0wXo1Oq/xbnnXf.zGXNlp0zhFukQ9BEbUgdqO'),
(3, '$2b$12$qudlq7ZGf0ZPhuBv0wXo1Oq/xbnnXf.zGXNlp0zhFukQ9BEbUgdqO'),
(4, '$2b$12$qudlq7ZGf0ZPhuBv0wXo1Oq/xbnnXf.zGXNlp0zhFukQ9BEbUgdqO');

-- --------------------------------------------------------

--
-- Table structure for table `category`
--

CREATE TABLE `category` (
  `category_id` int(11) NOT NULL,
  `category_name` varchar(100) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `category`
--

INSERT INTO `category` (`category_id`, `category_name`, `description`, `created_at`) VALUES
(6, 'Housekeeping', 'Cleaning and housekeeping items', '2025-12-17 12:09:20'),
(7, 'Kitchen', 'Kitchen utensils, tools, and supplies', '2025-12-17 12:09:20'),
(8, 'Maintenance', 'Maintenance tools and repair items', '2025-12-17 12:09:20'),
(9, 'Front Desk', 'Front desk and guest service items', '2025-12-17 12:09:20'),
(10, 'Office', 'Office and administrative supplies', '2025-12-17 12:09:20');

-- --------------------------------------------------------

--
-- Table structure for table `invoice`
--

CREATE TABLE `invoice` (
  `invoice_id` int(11) NOT NULL,
  `invoice_number` varchar(100) NOT NULL,
  `invoice_type` enum('STOCK_IN','STOCK_OUT','DAMAGED','EXPIRED','RETURN') NOT NULL,
  `created_by` int(11) NOT NULL,
  `invoice_date` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `invoice`
--

INSERT INTO `invoice` (`invoice_id`, `invoice_number`, `invoice_type`, `created_by`, `invoice_date`) VALUES
(1, 'INV-20251217055030', 'STOCK_IN', 3, '2025-12-17'),
(2, 'INV-20251218012710', 'STOCK_IN', 3, '2025-12-18'),
(3, 'INV-20251218022413', 'STOCK_IN', 3, '2025-12-18'),
(4, 'INV-20251218022627', 'STOCK_OUT', 3, '2025-12-18'),
(5, 'INV-20251218065735', 'STOCK_IN', 3, '2025-12-18'),
(6, 'INV-20251218065932', 'RETURN', 3, '2025-12-18'),
(8, 'INV-20251218070939-R0', 'RETURN', 3, '2025-12-18'),
(9, 'INV-20251218070939-R0-3X8', 'RETURN', 3, '2025-12-18');

-- --------------------------------------------------------

--
-- Table structure for table `item`
--

CREATE TABLE `item` (
  `item_id` int(11) NOT NULL,
  `item_name` varchar(150) NOT NULL,
  `category_id` int(11) NOT NULL,
  `supplier_id` int(11) NOT NULL,
  `quantity` int(11) NOT NULL DEFAULT 0,
  `min_stock` int(11) NOT NULL DEFAULT 0,
  `is_returnable` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ;

--
-- Dumping data for table `item`
--

INSERT INTO `item` (`item_id`, `item_name`, `category_id`, `supplier_id`, `quantity`, `min_stock`, `is_returnable`, `created_at`) VALUES
(1, 'Linens', 6, 1, 145, 10, 0, '2025-12-17 12:09:20'),
(2, 'Tools', 8, 2, 57, 10, 0, '2025-12-17 17:29:05'),
(3, 'Plates', 7, 3, 67, 20, 0, '2025-12-17 18:25:25'),
(4, 'Papers', 9, 4, 100, 50, 0, '2025-12-17 22:59:13');

-- --------------------------------------------------------

--
-- Table structure for table `staff`
--

CREATE TABLE `staff` (
  `staff_id` int(11) NOT NULL,
  `first_name` varchar(100) NOT NULL,
  `last_name` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `username` varchar(100) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('ADMIN','INVENTORY') NOT NULL,
  `is_active` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `staff`
--

INSERT INTO `staff` (`staff_id`, `first_name`, `last_name`, `email`, `phone`, `username`, `password_hash`, `role`, `is_active`, `created_at`) VALUES
(3, 'Carl Louise', 'Lasap', 'carllouise135@gmail.com', '09958554279', 'keirle', '$2b$12$ONO.zElLbIvRfmr1Z5prGee3vMNoPULDo/zJtJgys3M5RQ/bIAT4e', 'ADMIN', 1, '2025-12-15 00:19:49');

-- --------------------------------------------------------

--
-- Table structure for table `supplier`
--

CREATE TABLE `supplier` (
  `supplier_id` int(11) NOT NULL,
  `supplier_name` varchar(150) NOT NULL,
  `contact_info` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `supplier_email` varchar(150) DEFAULT NULL,
  `supplier_phone` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `supplier`
--

INSERT INTO `supplier` (`supplier_id`, `supplier_name`, `contact_info`, `created_at`, `supplier_email`, `supplier_phone`) VALUES
(1, 'House&Co', 'housenow123@gmail.com', '2025-12-17 12:09:20', NULL, NULL),
(2, 'Handy Manny Co.', NULL, '2025-12-17 17:27:57', 'HMC@gmail.com', NULL),
(3, 'Kitchenette', NULL, '2025-12-17 18:24:49', 'Kitch@gmail.com', NULL),
(4, 'Lalamo', NULL, '2025-12-17 22:58:36', 'lala@gmail.com', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `transactions`
--

CREATE TABLE `transactions` (
  `transaction_id` int(11) NOT NULL,
  `invoice_id` int(11) NOT NULL,
  `item_id` int(11) NOT NULL,
  `staff_id` int(11) NOT NULL,
  `transaction_type` enum('STOCK_IN','STOCK_OUT','DAMAGED','EXPIRED','RETURN') NOT NULL,
  `quantity` int(11) NOT NULL,
  `remarks` varchar(255) DEFAULT NULL,
  `transaction_date` datetime DEFAULT current_timestamp()
) ;

--
-- Dumping data for table `transactions`
--

INSERT INTO `transactions` (`transaction_id`, `invoice_id`, `item_id`, `staff_id`, `transaction_type`, `quantity`, `remarks`, `transaction_date`) VALUES
(2, 2, 2, 3, 'STOCK_IN', 12, '', '2025-12-18 01:30:11'),
(3, 3, 3, 3, 'STOCK_IN', 67, '', '2025-12-18 02:25:56'),
(6, 5, 4, 3, 'STOCK_IN', 100, '', '2025-12-18 06:59:29');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admin_code`
--
ALTER TABLE `admin_code`
  ADD PRIMARY KEY (`admin_code_id`);

--
-- Indexes for table `category`
--
ALTER TABLE `category`
  ADD PRIMARY KEY (`category_id`);

--
-- Indexes for table `invoice`
--
ALTER TABLE `invoice`
  ADD PRIMARY KEY (`invoice_id`),
  ADD UNIQUE KEY `invoice_number` (`invoice_number`),
  ADD KEY `fk_invoice_staff` (`created_by`);

--
-- Indexes for table `item`
--
ALTER TABLE `item`
  ADD PRIMARY KEY (`item_id`),
  ADD KEY `idx_item_name` (`item_name`(50)),
  ADD KEY `fk_item_category` (`category_id`),
  ADD KEY `fk_item_supplier` (`supplier_id`);

--
-- Indexes for table `staff`
--
ALTER TABLE `staff`
  ADD PRIMARY KEY (`staff_id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indexes for table `supplier`
--
ALTER TABLE `supplier`
  ADD PRIMARY KEY (`supplier_id`);

--
-- Indexes for table `transactions`
--
ALTER TABLE `transactions`
  ADD PRIMARY KEY (`transaction_id`),
  ADD KEY `fk_transactions_invoice` (`invoice_id`),
  ADD KEY `fk_transactions_item` (`item_id`),
  ADD KEY `fk_transactions_staff` (`staff_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admin_code`
--
ALTER TABLE `admin_code`
  MODIFY `admin_code_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `category`
--
ALTER TABLE `category`
  MODIFY `category_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `invoice`
--
ALTER TABLE `invoice`
  MODIFY `invoice_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT for table `item`
--
ALTER TABLE `item`
  MODIFY `item_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `staff`
--
ALTER TABLE `staff`
  MODIFY `staff_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `supplier`
--
ALTER TABLE `supplier`
  MODIFY `supplier_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `transactions`
--
ALTER TABLE `transactions`
  MODIFY `transaction_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `invoice`
--
ALTER TABLE `invoice`
  ADD CONSTRAINT `fk_invoice_staff` FOREIGN KEY (`created_by`) REFERENCES `staff` (`staff_id`) ON UPDATE CASCADE;

--
-- Constraints for table `item`
--
ALTER TABLE `item`
  ADD CONSTRAINT `fk_item_category` FOREIGN KEY (`category_id`) REFERENCES `category` (`category_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_item_supplier` FOREIGN KEY (`supplier_id`) REFERENCES `supplier` (`supplier_id`) ON UPDATE CASCADE;

--
-- Constraints for table `transactions`
--
ALTER TABLE `transactions`
  ADD CONSTRAINT `fk_transactions_invoice` FOREIGN KEY (`invoice_id`) REFERENCES `invoice` (`invoice_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_transactions_item` FOREIGN KEY (`item_id`) REFERENCES `item` (`item_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_transactions_staff` FOREIGN KEY (`staff_id`) REFERENCES `staff` (`staff_id`) ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
