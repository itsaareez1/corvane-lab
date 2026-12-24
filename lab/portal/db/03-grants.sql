-- Database users. LAB ONLY: passwords are published.
CREATE USER 'portal'@'%' IDENTIFIED BY 'portal-lab-db-2027';
GRANT SELECT, INSERT, UPDATE, DELETE ON portal.* TO 'portal'@'%';
-- The Partner API needs to update shipment status and notes.
CREATE USER 'partnerapi'@'%' IDENTIFIED BY 'partnerapi-lab-db-2027';
GRANT SELECT, INSERT, UPDATE, DELETE ON portal.* TO 'partnerapi'@'%';
CREATE USER 'wmssync'@'%' IDENTIFIED BY 'wmssync-dev';
GRANT SELECT, UPDATE ON portal.shipments TO 'wmssync'@'%';
-- Read-only account for the testers' walkthrough (Chapter 14).
CREATE USER 'review'@'%' IDENTIFIED BY 'review-lab-only';
GRANT SELECT ON portal.* TO 'review'@'%';
