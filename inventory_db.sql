CREATE DATABASE inventory_db;
CREATE USER 'inventory_user'@'localhost' IDENTIFIED BY 'Kelbe@123';
GRANT ALL PRIVILEGES ON inventory_db.* TO 'inventory_user'@'localhost';
FLUSH PRIVILEGES;
-- drop database inventory_db;
-- DROP USER IF EXISTS 'inventory_user'@'localhost';
select * from accounts_user;