-- Create separate databases for each product service
CREATE DATABASE shopme_laptop;
CREATE DATABASE shopme_mobile;
CREATE DATABASE shopme_tablet;
CREATE DATABASE shopme_clothes;
CREATE DATABASE shopme_shoes;
CREATE DATABASE shopme_book;
CREATE DATABASE shopme_food;
CREATE DATABASE shopme_beauty;
CREATE DATABASE shopme_furniture;
CREATE DATABASE shopme_sport;

-- Grant access to shopme user
GRANT ALL PRIVILEGES ON DATABASE shopme_laptop TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_mobile TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_tablet TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_clothes TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_shoes TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_book TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_food TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_beauty TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_furniture TO shopme;
GRANT ALL PRIVILEGES ON DATABASE shopme_sport TO shopme;
