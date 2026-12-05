USE pixel_gear_db;

DELIMITER $$

DROP PROCEDURE IF EXISTS sp_obtener_catalogo_clp $$
CREATE PROCEDURE sp_obtener_catalogo_clp(
    IN p_plataforma_id INT,
    IN p_categoria VARCHAR(20)
)
BEGIN
    SELECT
        p.id,
        p.sku,
        p.titulo,
        p.categoria,
        pl.nombre AS plataforma,
        p.formato,
        p.edicion_especial,
        p.condicion,
        p.precio_clp,
        CONCAT('$', FORMAT(p.precio_clp, 0, 'de_DE'), ' CLP') AS precio_formato_clp,
        p.stock_actual,
        p.stock_minimo,
        CASE WHEN p.stock_actual <= p.stock_minimo THEN 1 ELSE 0 END AS es_stock_critico
    FROM inventario_producto p
    INNER JOIN inventario_plataforma pl ON pl.id = p.plataforma_id
    WHERE (p_plataforma_id IS NULL OR p.plataforma_id = p_plataforma_id)
      AND (p_categoria IS NULL OR p.categoria = '' OR p.categoria = p_categoria)
    ORDER BY p.titulo ASC;
END $$

DROP PROCEDURE IF EXISTS sp_registrar_venta_atomica $$
CREATE PROCEDURE sp_registrar_venta_atomica(
    IN p_producto_id INT,
    IN p_vendedor_id INT,
    IN p_cantidad INT
)
BEGIN
    DECLARE v_stock INT;
    DECLARE v_precio INT;
    DECLARE v_total INT;

    START TRANSACTION;

    SELECT stock_actual, precio_clp
      INTO v_stock, v_precio
      FROM inventario_producto
     WHERE id = p_producto_id
     FOR UPDATE;

    IF v_stock IS NULL THEN
        ROLLBACK;
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Producto inexistente.';
    ELSEIF p_cantidad <= 0 OR v_stock < p_cantidad THEN
        ROLLBACK;
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Stock insuficiente.';
    END IF;

    SET v_total = v_precio * p_cantidad;

    UPDATE inventario_producto
       SET stock_actual = stock_actual - p_cantidad
     WHERE id = p_producto_id;

    INSERT INTO inventario_venta (producto_id, vendedor_id, cantidad, precio_unitario_clp, total_clp, fecha_venta)
    VALUES (p_producto_id, p_vendedor_id, p_cantidad, v_precio, v_total, NOW());

    COMMIT;

    SELECT LAST_INSERT_ID() AS venta_id, v_total AS total_clp, (v_stock - p_cantidad) AS nuevo_stock;
END $$

DROP PROCEDURE IF EXISTS sp_reporte_ventas_clp $$
CREATE PROCEDURE sp_reporte_ventas_clp(
    IN p_fecha_inicio DATETIME,
    IN p_fecha_fin DATETIME
)
BEGIN
    SELECT
        pr.titulo,
        pl.nombre AS plataforma,
        SUM(v.cantidad) AS unidades_vendidas,
        SUM(v.total_clp) AS total_facturado_clp,
        CONCAT('$', FORMAT(SUM(v.total_clp), 0, 'de_DE'), ' CLP') AS total_formato_clp
    FROM inventario_venta v
    INNER JOIN inventario_producto pr ON pr.id = v.producto_id
    INNER JOIN inventario_plataforma pl ON pl.id = pr.plataforma_id
    WHERE v.fecha_venta BETWEEN p_fecha_inicio AND p_fecha_fin
    GROUP BY pr.id, pr.titulo, pl.nombre
    ORDER BY total_facturado_clp DESC;
END $$

DELIMITER ;