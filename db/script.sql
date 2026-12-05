-- ============================================================================
-- PIXEL-GEAR — Script SQL de Base de Datos y Datos de Prueba (Seed)
-- Motor: MySQL 8.0+ / MariaDB
-- ============================================================================

CREATE DATABASE IF NOT EXISTS pixel_gear_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE pixel_gear_db;

CREATE TABLE IF NOT EXISTS inventario_plataforma (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  fabricante VARCHAR(100) NOT NULL DEFAULT 'General',
  CONSTRAINT uq_inventario_plataforma_nombre UNIQUE (nombre)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS inventario_producto (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  sku VARCHAR(40) NOT NULL,
  titulo VARCHAR(180) NOT NULL,
  categoria VARCHAR(30) NOT NULL DEFAULT 'VIDEOJUEGO',
  formato VARCHAR(30) NOT NULL DEFAULT '',
  plataforma_id BIGINT NOT NULL,
  stock_actual INT NOT NULL DEFAULT 0,
  precio_clp INT NOT NULL DEFAULT 0,
  condicion VARCHAR(40) NOT NULL DEFAULT 'Nuevo',
  edicion_especial VARCHAR(140) NOT NULL DEFAULT '',
  imagen VARCHAR(255) NOT NULL DEFAULT '',
  creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  actualizado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT uq_inventario_producto_sku UNIQUE (sku),
  CONSTRAINT chk_producto_stock_no_negativo CHECK (stock_actual >= 0),
  CONSTRAINT chk_producto_precio_no_negativo CHECK (precio_clp >= 0),
  CONSTRAINT fk_producto_plataforma
    FOREIGN KEY (plataforma_id)
    REFERENCES inventario_plataforma (id)
    ON DELETE RESTRICT
    ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE INDEX idx_producto_titulo ON inventario_producto (titulo);
CREATE INDEX idx_producto_categoria ON inventario_producto (categoria);
CREATE INDEX idx_producto_stock ON inventario_producto (stock_actual);

-- Datos semilla (Seed): Plataformas
INSERT IGNORE INTO inventario_plataforma (nombre, fabricante) VALUES
  ('Nintendo Switch', 'Nintendo'),
  ('Nintendo Switch 2', 'Nintendo'),
  ('PlayStation 5', 'Sony'),
  ('Xbox Series X|S', 'Microsoft'),
  ('PC', 'Valve / Varios');

-- Datos semilla (Seed): Productos (cubriendo stock 0, 1-5, 6-12 y 13+)
INSERT IGNORE INTO inventario_producto (
  sku, titulo, categoria, formato, plataforma_id,
  stock_actual, precio_clp, condicion, edicion_especial, imagen
)
SELECT
  'PG-ZELD-0001',
  'The Legend of Zelda: Tears of the Kingdom',
  'VIDEOJUEGO',
  'FISICO',
  p.id,
  18,
  59990,
  'Nuevo',
  'Edición Estándar',
  ''
FROM inventario_plataforma p WHERE p.nombre = 'Nintendo Switch';

INSERT IGNORE INTO inventario_producto (
  sku, titulo, categoria, formato, plataforma_id,
  stock_actual, precio_clp, condicion, edicion_especial, imagen
)
SELECT
  'PG-MAJO-0002',
  'The Legend of Zelda: Majora''s Mask (Colección)',
  'VIDEOJUEGO',
  'FISICO',
  p.id,
  3,
  54990,
  'Nuevo',
  'Collector''s Edition',
  ''
FROM inventario_plataforma p WHERE p.nombre = 'Nintendo Switch';

INSERT IGNORE INTO inventario_producto (
  sku, titulo, categoria, formato, plataforma_id,
  stock_actual, precio_clp, condicion, edicion_especial, imagen
)
SELECT
  'PG-DUAL-0003',
  'Control Inalámbrico DualSense Matte Black',
  'ACCESORIO',
  '',
  p.id,
  8,
  74990,
  'Nuevo',
  'Midnight Black',
  ''
FROM inventario_plataforma p WHERE p.nombre = 'PlayStation 5';

INSERT IGNORE INTO inventario_producto (
  sku, titulo, categoria, formato, plataforma_id,
  stock_actual, precio_clp, condicion, edicion_especial, imagen
)
SELECT
  'PG-HALO-0004',
  'Halo Infinite Campaign Code',
  'VIDEOJUEGO',
  'CODIGO_DESCARGA',
  p.id,
  0,
  44990,
  'Nuevo',
  'Digital Code',
  ''
FROM inventario_plataforma p WHERE p.nombre = 'Xbox Series X|S';

INSERT IGNORE INTO inventario_producto (
  sku, titulo, categoria, formato, plataforma_id,
  stock_actual, precio_clp, condicion, edicion_especial, imagen
)
SELECT
  'PG-SW2K-0005',
  'Mario Kart World Game-Key Card',
  'VIDEOJUEGO',
  'GAME_KEY_CARD',
  p.id,
  14,
  69990,
  'Nuevo',
  'Lanzamiento',
  ''
FROM inventario_plataforma p WHERE p.nombre = 'Nintendo Switch 2';