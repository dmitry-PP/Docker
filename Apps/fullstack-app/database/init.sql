-- Инициализация базы данных Time DB
-- Этот файл выполняется автоматически при первом запуске контейнера PostgreSQL

-- Создание таблицы клиентов
CREATE TABLE IF NOT EXISTS clients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Создание таблицы записей времени
CREATE TABLE IF NOT EXISTS time_records (
    id SERIAL PRIMARY KEY,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    action_type VARCHAR(50) DEFAULT 'record',
    details TEXT
);

-- Создание индексов для оптимизации запросов
CREATE INDEX IF NOT EXISTS idx_time_records_timestamp ON time_records(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_time_records_client_id ON time_records(client_id);
CREATE INDEX IF NOT EXISTS idx_time_records_action_type ON time_records(action_type);

-- Вставка тестовых данных
INSERT INTO clients (name) VALUES 
('Web Client'),
('Mobile App'),
('Admin Panel'),
('External API'),
('Test Client'),
('Demo Application')
ON CONFLICT (name) DO NOTHING;

-- Вставка тестовых записей времени
INSERT INTO time_records (client_id, action_type, details) 
SELECT 
    c.id,
    CASE (random() * 4)::int
        WHEN 0 THEN 'record'
        WHEN 1 THEN 'login'
        WHEN 2 THEN 'logout'
        WHEN 3 THEN 'error'
        ELSE 'info'
    END as action_type,
    CASE 
        WHEN random() > 0.7 THEN 'Test event details'
        WHEN random() > 0.5 THEN 'User interaction'
        ELSE ''
    END as details
FROM clients c
CROSS JOIN generate_series(1, 20) as n;

-- Создание представления для удобного доступа к данным
CREATE OR REPLACE VIEW recent_time_records AS
SELECT 
    tr.id,
    tr.timestamp,
    c.name as client_name,
    tr.action_type,
    tr.details
FROM time_records tr
JOIN clients c ON tr.client_id = c.id
ORDER BY tr.timestamp DESC;

-- Комментарии к таблицам для документации
COMMENT ON TABLE clients IS 'Таблица клиентов/приложений, использующих систему времени';
COMMENT ON TABLE time_records IS 'Таблица записей временных событий';
COMMENT ON COLUMN time_records.action_type IS 'Тип действия: record, login, logout, error, info';
COMMENT ON COLUMN time_records.details IS 'Дополнительная информация о событии';

-- Статистика для проверки
SELECT 
    (SELECT COUNT(*) FROM clients) as total_clients,
    (SELECT COUNT(*) FROM time_records) as total_records,
    (SELECT COUNT(DISTINCT action_type) FROM time_records) as unique_action_types;