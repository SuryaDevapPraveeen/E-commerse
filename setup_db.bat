@echo off
echo Setting up PostgreSQL database and Redis for real-time e-commerce...

REM Install PostgreSQL if not already installed
REM Note: You may need to download and install PostgreSQL from https://www.postgresql.org/download/

REM Create database and user
echo Creating PostgreSQL database...
psql -U postgres -c "CREATE DATABASE ecommerce_db;" 2>nul || echo Database might already exist
psql -U postgres -c "CREATE USER ecommerce_user WITH PASSWORD 'ecommerce_pass';" 2>nul || echo User might already exist
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE ecommerce_db TO ecommerce_user;" 2>nul || echo Privileges might already be granted

REM Install Redis if not already installed
REM Note: You may need to download and install Redis from https://redis.io/download

echo Starting Redis server...
REM redis-server --daemonize yes

echo Setup complete! Please ensure PostgreSQL and Redis are running.
echo PostgreSQL should be running on localhost:5432
echo Redis should be running on localhost:6379

pause