-- Script para criar banco e usuário PostgreSQL
-- Execute como superuser (postgres):
-- sudo -u postgres psql -f setup_database.sql

-- Criar banco de dados
DROP DATABASE IF EXISTS tasks_db;
DROP USER IF EXISTS tasks_user;

CREATE DATABASE tasks_db;
CREATE USER tasks_user WITH PASSWORD 'tasks_password';

-- Conceder privilégios
GRANT ALL PRIVILEGES ON DATABASE tasks_db TO tasks_user;

-- Configurações adicionais (se necessário)
ALTER USER tasks_user CREATEDB;

\echo 'Banco de dados criado com sucesso!'
\echo 'Database: tasks_db'
\echo 'User: tasks_user'  
\echo 'Password: tasks_password'
\echo ''
\echo 'Para conectar:'
\echo 'psql -h localhost -U tasks_user -d tasks_db'
