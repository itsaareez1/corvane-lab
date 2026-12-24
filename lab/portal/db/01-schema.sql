-- Corvane customer portal database (MariaDB 11.4).
-- Tables from Priya's design note v1.0. LAB ONLY.

CREATE TABLE customers (
  id           INT UNSIGNED PRIMARY KEY,
  name         VARCHAR(120) NOT NULL,
  country      CHAR(2) NOT NULL,
  created_at   DATETIME NOT NULL
);

CREATE TABLE users (
  id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  email         VARCHAR(190) NOT NULL UNIQUE,
  name          VARCHAR(120) NOT NULL,
  role          VARCHAR(20) NOT NULL,     -- user, admin or support
  customer_id   INT UNSIGNED NULL,        -- NULL for Corvane staff
  auth          VARCHAR(10) NOT NULL,     -- password or sso
  password_hash VARCHAR(100) NULL,        -- bcrypt, cost 12
  totp_secret   VARCHAR(64) NULL,
  active        TINYINT(1) NOT NULL DEFAULT 1,
  created_at    DATETIME NOT NULL,
  last_login    DATETIME NULL,
  FOREIGN KEY (customer_id) REFERENCES customers (id)
);

CREATE TABLE shipments (
  ref          VARCHAR(20) PRIMARY KEY,
  customer_id  INT UNSIGNED NOT NULL,
  origin       VARCHAR(80) NOT NULL,
  destination  VARCHAR(80) NOT NULL,
  carrier      VARCHAR(80) NOT NULL,
  status       VARCHAR(20) NOT NULL,
  note         TEXT NULL,                 -- written by carriers
  updated_at   DATETIME NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers (id)
);

CREATE TABLE invoices (
  id           INT UNSIGNED PRIMARY KEY,
  customer_id  INT UNSIGNED NOT NULL,
  number       VARCHAR(20) NOT NULL UNIQUE,
  issued_on    DATE NOT NULL,
  amount_cents INT UNSIGNED NOT NULL,
  currency     CHAR(3) NOT NULL,
  status       VARCHAR(10) NOT NULL,
  s3_key       VARCHAR(200) NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers (id)
);

CREATE TABLE sessions (
  id          VARCHAR(64) PRIMARY KEY,
  user_id     INT UNSIGNED NOT NULL,
  created_at  DATETIME NOT NULL,
  expires_at  DATETIME NOT NULL,
  ip          VARCHAR(45) NULL,
  user_agent  VARCHAR(200) NULL,
  FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE password_resets (
  token       VARCHAR(64) PRIMARY KEY,
  user_id     INT UNSIGNED NOT NULL,
  created_at  DATETIME NOT NULL,
  expires_at  DATETIME NOT NULL,
  used_at     DATETIME NULL,
  FOREIGN KEY (user_id) REFERENCES users (id)
);
