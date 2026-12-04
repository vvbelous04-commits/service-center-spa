-- ============================================================
-- Миграция 001: создание таблиц базы «Сервисный центр»
-- 1) Сначала создать базу (если ещё не создана):
--        CREATE DATABASE service_center;
-- 2) Затем выполнить этот скрипт в базе service_center, после него — seed.sql
--
-- Схема меняется только новыми файлами миграций со следующим номером
-- (002_..., 003_...), которые выполняются по порядку. Уже выполненные
-- файлы не редактируются.
-- ============================================================

-- явная кодировка: защищает от порчи русских текстов
-- при применении через Windows-консоли (SQL Shell и т.п.)
SET client_encoding TO 'UTF8';

-- Сотрудники и администраторы (пользователи системы)
CREATE TABLE users (
    id            SERIAL PRIMARY KEY,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(100) NOT NULL,
    role          VARCHAR(10)  NOT NULL DEFAULT 'employee',
    -- новый сотрудник не может войти, пока администратор его не активирует
    is_active     BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_role CHECK (role IN ('employee', 'admin'))
);

-- Клиенты сервисного центра
CREATE TABLE clients (
    id         SERIAL PRIMARY KEY,
    full_name  VARCHAR(100) NOT NULL,
    phone      VARCHAR(20)  NOT NULL UNIQUE,
    email      VARCHAR(100),
    created_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Справочник типов устройств
CREATE TABLE device_types (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- Справочник услуг с ценами
CREATE TABLE services (
    id    SERIAL PRIMARY KEY,
    name  VARCHAR(100)  NOT NULL UNIQUE,
    price NUMERIC(10,2) NOT NULL,
    CONSTRAINT check_service_price CHECK (price >= 0)
);

-- Заказы на ремонт
CREATE TABLE orders (
    id             SERIAL PRIMARY KEY,
    -- клиента и тип устройства нельзя удалить, пока на них ссылаются заказы
    client_id      INT NOT NULL REFERENCES clients(id) ON DELETE RESTRICT,
    device_type_id INT NOT NULL REFERENCES device_types(id) ON DELETE RESTRICT,
    -- мастер может быть ещё не назначен
    master_id      INT REFERENCES users(id) ON DELETE SET NULL,
    device_model   VARCHAR(100) NOT NULL,
    problem        TEXT         NOT NULL,
    status         VARCHAR(20)  NOT NULL DEFAULT 'принят',
    created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_status CHECK (status IN
        ('принят', 'диагностика', 'в ремонте', 'готов', 'выдан', 'отменён'))
);

-- Услуги, выполненные по заказу (связь «многие-ко-многим» заказов и услуг)
CREATE TABLE order_services (
    -- при удалении заказа его услуги удаляются вместе с ним
    order_id   INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    -- услугу из справочника нельзя удалить, пока она есть в заказах
    service_id INT NOT NULL REFERENCES services(id) ON DELETE RESTRICT,
    quantity   INT NOT NULL DEFAULT 1,
    -- цена на момент добавления: изменение справочника не меняет старые заказы
    price      NUMERIC(10,2) NOT NULL,
    PRIMARY KEY (order_id, service_id),
    CONSTRAINT check_quantity CHECK (quantity > 0),
    CONSTRAINT check_os_price CHECK (price >= 0)
);

-- Индексы для частых запросов: фильтры и связи списка заказов
CREATE INDEX orders_client_id_idx  ON orders(client_id);
CREATE INDEX orders_master_id_idx  ON orders(master_id);
CREATE INDEX orders_status_idx     ON orders(status);
CREATE INDEX orders_created_at_idx ON orders(created_at);
-- поиск клиентов по ФИО
CREATE INDEX clients_full_name_idx ON clients(full_name);
