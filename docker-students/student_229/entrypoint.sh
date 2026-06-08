#!/bin/bash
echo "=== Starting container ==="

# Initialize MariaDB data directory if needed
if [ ! -d "/var/lib/mysql/mysql" ]; then
    mysql_install_db --user=mysql --datadir=/var/lib/mysql >/dev/null 2>&1
fi

# Start MariaDB
mysqld_safe --datadir=/var/lib/mysql --skip-grant-tables >/dev/null 2>&1 &
sleep 4

mysql -u root -e "USE nctf" 2>/dev/null || {
    echo "Initializing database..."
    mysql -u root -e "CREATE DATABASE IF NOT EXISTS nctf CHARACTER SET utf8 COLLATE utf8_unicode_ci;"
    mysql -u root nctf < /init.sql
    echo "Database initialized."
}

echo "=== Container ready ==="
exec apachectl -D FOREGROUND
