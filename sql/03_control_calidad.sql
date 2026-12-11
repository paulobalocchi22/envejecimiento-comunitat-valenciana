/* ============================================================================
   03_control_calidad.sql
   Fase 1 - Puerta de salida: los 27 controles deben salir en OK.
   Ejecutar en SSMS despues de 02_vistas.sql.
   "esperado" son las cifras de la auditoria de la Fase 0.
   ============================================================================ */
USE mayores_cv;
GO

SELECT control, esperado, obtenido,
       CASE WHEN esperado = obtenido THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM (
    /* --- 1. Filas cargadas --- */
    SELECT 1 AS orden, 'dim_municipio: filas' AS control, CAST(542 AS bigint) AS esperado,
           (SELECT CAST(COUNT(*) AS bigint) FROM dbo.dim_municipio) AS obtenido
    UNION ALL SELECT 2, 'raw_censo: filas', 643896, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.raw_censo)
    UNION ALL SELECT 3, 'raw_renta: filas (nivel municipal)', 292680, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.raw_renta)
    UNION ALL SELECT 4, 'raw_estado_civil: filas', 179550, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.raw_estado_civil)
    UNION ALL SELECT 5, 'raw_centros: filas', 1704, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.raw_centros)

    /* --- 2. Claves huerfanas: codigos que no existen en dim_municipio --- */
    UNION ALL SELECT 6, 'censo: municipios fuera de dim_municipio', 0,
           (SELECT CAST(COUNT(DISTINCT LEFT(Municipios, 5)) AS bigint) FROM dbo.raw_censo
             WHERE LEFT(Municipios, 5) NOT IN (SELECT cod_ine FROM dbo.dim_municipio))
    UNION ALL SELECT 7, 'renta: municipios fuera de dim_municipio', 0,
           (SELECT CAST(COUNT(DISTINCT LEFT(Municipios, 5)) AS bigint) FROM dbo.raw_renta
             WHERE LEFT(Municipios, 5) NOT IN (SELECT cod_ine FROM dbo.dim_municipio))
    UNION ALL SELECT 8, 'estado civil: municipios fuera de dim_municipio', 0,
           (SELECT CAST(COUNT(DISTINCT LEFT(Municipios, 5)) AS bigint) FROM dbo.raw_estado_civil
             WHERE LEFT(Municipios, 5) NOT IN (SELECT cod_ine FROM dbo.dim_municipio))
    UNION ALL SELECT 9, 'centros: municipios fuera de dim_municipio', 0,
           (SELECT CAST(COUNT(DISTINCT cod_ine_mun) AS bigint) FROM dbo.raw_centros
             WHERE cod_ine_mun NOT IN (SELECT cod_ine FROM dbo.dim_municipio))

    /* --- 3. Totales de poblacion 2024 (Censo) --- */
    UNION ALL SELECT 10, 'poblacion total CV 2024', 5319285,
           (SELECT CAST(SUM(pob_total) AS bigint) FROM dbo.v_poblacion WHERE anio = 2024)
    UNION ALL SELECT 11, 'poblacion 65+ CV 2024', 1074039,
           (SELECT CAST(SUM(pob_65) AS bigint) FROM dbo.v_poblacion WHERE anio = 2024)
    UNION ALL SELECT 12, 'poblacion 80+ CV 2024', 300851,
           (SELECT CAST(SUM(pob_80) AS bigint) FROM dbo.v_poblacion WHERE anio = 2024)

    /* --- 4. Tabla de variables y universo --- */
    UNION ALL SELECT 13, 'v_features: una fila por municipio', 542, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_features)
    UNION ALL SELECT 14, 'municipios con renta 65+ 2024 (universo)', 336,
           (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_features WHERE pct_65_renta_baja IS NOT NULL)
    UNION ALL SELECT 15, 'municipios con estado civil 75+', 399,
           (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_features WHERE n_75 IS NOT NULL)
    UNION ALL SELECT 16, 'v_modelo_kmeans: filas', 336, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_modelo_kmeans)
    UNION ALL SELECT 17, 'v_modelo_kmeans: filas con alguna variable nula', 0,
           (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_modelo_kmeans
             WHERE pct_65_mas IS NULL OR ratio_80_65 IS NULL OR pct_65_renta_baja IS NULL OR pct_75_sin_pareja IS NULL)
    UNION ALL SELECT 18, 'renta: duplicados (municipio, ano) en v_renta_65', 0,
           (SELECT CAST(COUNT(*) AS bigint) FROM (SELECT cod_ine, anio FROM dbo.v_renta_65 GROUP BY cod_ine, anio HAVING COUNT(*) > 1) d)
    UNION ALL SELECT 19, 'banderas: municipios con menos de 300 mayores (universo)', 37,
           (SELECT CAST(SUM(flag_65_menos_300) AS bigint) FROM dbo.v_modelo_kmeans)
    UNION ALL SELECT 20, 'banderas: municipios con menos de 100 de 75+ (universo)', 12,
           (SELECT CAST(SUM(flag_75_menos_100) AS bigint) FROM dbo.v_modelo_kmeans)

    /* --- 5. Oferta asistencial --- */
    UNION ALL SELECT 21, 'plazas residenciales', 30164, (SELECT CAST(SUM(plazas_residenciales) AS bigint) FROM dbo.v_features)
    UNION ALL SELECT 22, 'plazas de centros de dia', 5890, (SELECT CAST(SUM(plazas_dia) AS bigint) FROM dbo.v_features)
    UNION ALL SELECT 23, 'plazas en centros de categoria "otros" (debe ser 0)', 0,
           (SELECT CAST(ISNULL(SUM(plazas), 0) AS bigint) FROM dbo.v_centros_mayores WHERE categoria = N'otros')
    UNION ALL SELECT 24, 'municipios sin residencia ni centro de dia', 364,
           (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_features WHERE plazas_residenciales = 0 AND plazas_dia = 0)
    UNION ALL SELECT 25, 'comarcas', 33, (SELECT CAST(COUNT(*) AS bigint) FROM dbo.v_cobertura_comarca)
    UNION ALL SELECT 26, 'comarcas con cobertura inestable (menos de 5.000 mayores)', 8,
           (SELECT CAST(SUM(flag_inestable) AS bigint) FROM dbo.v_cobertura_comarca)

    /* --- 6. Texto: caracteres perdidos al exportar (p. ej. "l?Alt Vinalopó") --- */
    UNION ALL SELECT 27, 'dim_municipio: nombres o comarcas con "?" (debe ser 0)', 0,
           (SELECT CAST(COUNT(*) AS bigint) FROM dbo.dim_municipio
             WHERE nombre LIKE N'%?%' OR comarca LIKE N'%?%')
) q
ORDER BY orden;
GO

/* Muestra para comprobar a ojo: Valencia, Alicante y Castellon de la Plana */
SELECT cod_ine, nombre, comarca,
       ROUND(pct_65_mas, 1) AS pct_65_mas, ROUND(ratio_80_65, 1) AS ratio_80_65,
       pct_65_renta_baja, ROUND(pct_75_sin_pareja, 1) AS pct_75_sin_pareja,
       plazas_residenciales, plazas_dia
FROM dbo.v_features
WHERE cod_ine IN ('46250', '03014', '12040');
GO
