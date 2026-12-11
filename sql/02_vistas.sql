/* ============================================================================
   02_vistas.sql
   Fase 1 - Vistas que interpretan las tablas raw y construyen la tabla de
   variables por municipio (v_features) y el conjunto de entrada del K-Means.

   Ejecutar en SSMS DESPUES de cargar las tablas con Notebooks/01_creacion_tablas.ipynb.
   Cada vista va en su propio lote (GO), como exige T-SQL.
   ============================================================================ */
USE mayores_cv;
GO

/* ---- Poblacion por municipio y ano (Censo) --------------------------------- */
CREATE OR ALTER VIEW dbo.v_poblacion AS
WITH c AS (
    SELECT LEFT(Municipios, 5)                               AS cod_ine,
           CAST(Periodo AS int)                              AS anio,
           Sexo, Edad, Nacionalidad,
           TRY_CAST(REPLACE(Total, N'.', N'') AS int)        AS n
    FROM dbo.raw_censo
)
SELECT cod_ine, anio,
       SUM(CASE WHEN Sexo = N'Total' AND Nacionalidad = N'Total' AND Edad = N'Todas las edades' THEN n END) AS pob_total,
       SUM(CASE WHEN Sexo = N'Total' AND Nacionalidad = N'Total' AND Edad IN
            (N'De 65 a 69 años', N'De 70 a 74 años', N'De 75 a 79 años', N'De 80 a 84 años',
             N'De 85 a 89 años', N'De 90 a 94 años', N'De 95 a 99 años', N'100 y más años') THEN n END)        AS pob_65,
       SUM(CASE WHEN Sexo = N'Total' AND Nacionalidad = N'Total' AND Edad IN
            (N'De 80 a 84 años', N'De 85 a 89 años', N'De 90 a 94 años', N'De 95 a 99 años',
             N'100 y más años') THEN n END)                                                                      AS pob_80,
       SUM(CASE WHEN Sexo = N'Total' AND Nacionalidad = N'Extranjera' AND Edad IN
            (N'De 65 a 69 años', N'De 70 a 74 años', N'De 75 a 79 años', N'De 80 a 84 años',
             N'De 85 a 89 años', N'De 90 a 94 años', N'De 95 a 99 años', N'100 y más años') THEN n END)        AS pob_65_ext,
       SUM(CASE WHEN Sexo = N'Mujeres' AND Nacionalidad = N'Total' AND Edad IN
            (N'De 65 a 69 años', N'De 70 a 74 años', N'De 75 a 79 años', N'De 80 a 84 años',
             N'De 85 a 89 años', N'De 90 a 94 años', N'De 95 a 99 años', N'100 y más años') THEN n END)        AS pob_65_mujeres
FROM c
GROUP BY cod_ine, anio;
GO

/* ---- Renta de los 65+: % por debajo del 60% de la mediana, por sexo -------- */
CREATE OR ALTER VIEW dbo.v_renta_65 AS
WITH r AS (
    SELECT LEFT(Municipios, 5) AS cod_ine,
           CAST(Periodo AS int) AS anio,
           Sexo,
           TRY_CAST(REPLACE(NULLIF(NULLIF(LTRIM(RTRIM(Total)), N'.'), N''), N',', N'.') AS decimal(9,2)) AS v
    FROM dbo.raw_renta
    WHERE Tramos_edad = N'65 y más años'
      AND Indicador LIKE N'%debajo 60\%%' ESCAPE N'\'
)
SELECT cod_ine, anio,
       MAX(CASE WHEN Sexo = N'Total'   THEN v END) AS pct_renta_baja,
       MAX(CASE WHEN Sexo = N'Hombres' THEN v END) AS pct_renta_baja_h,
       MAX(CASE WHEN Sexo = N'Mujeres' THEN v END) AS pct_renta_baja_m
FROM r
GROUP BY cod_ine, anio;
GO

/* ---- Estado civil de los 75+ (la tabla 76306 no tiene tramo 65+) ----------- */
CREATE OR ALTER VIEW dbo.v_estado_civil_75 AS
WITH e AS (
    SELECT LEFT(Municipios, 5) AS cod_ine,
           CAST(Periodo AS int) AS anio,
           Sexo, Estado_civil,
           TRY_CAST(REPLACE(Total, N'.', N'') AS int) AS n
    FROM dbo.raw_estado_civil
    WHERE Edad = N'75 y más años'
),
a AS (
    SELECT cod_ine, anio,
           SUM(CASE WHEN Sexo = N'Total'   AND Estado_civil = N'Total'                        THEN n END) AS n_75,
           SUM(CASE WHEN Sexo = N'Total'   AND Estado_civil = N'Viudo/a'                      THEN n END) AS viudos,
           SUM(CASE WHEN Sexo = N'Total'   AND Estado_civil = N'Soltero/a'                    THEN n END) AS solteros,
           SUM(CASE WHEN Sexo = N'Total'   AND Estado_civil = N'Divorciado/a o separado/a'    THEN n END) AS div_sep,
           SUM(CASE WHEN Sexo = N'Total'   AND Estado_civil = N'Casado/a'                     THEN n END) AS casados,
           SUM(CASE WHEN Sexo = N'Hombres' AND Estado_civil = N'Total'                        THEN n END) AS n_75_h,
           SUM(CASE WHEN Sexo = N'Hombres' AND Estado_civil IN (N'Viudo/a', N'Soltero/a', N'Divorciado/a o separado/a') THEN n END) AS sin_pareja_h,
           SUM(CASE WHEN Sexo = N'Mujeres' AND Estado_civil = N'Total'                        THEN n END) AS n_75_m,
           SUM(CASE WHEN Sexo = N'Mujeres' AND Estado_civil IN (N'Viudo/a', N'Soltero/a', N'Divorciado/a o separado/a') THEN n END) AS sin_pareja_m
    FROM e
    GROUP BY cod_ine, anio
)
SELECT cod_ine, anio, n_75, viudos, solteros, div_sep, casados,
       viudos + solteros + div_sep                                          AS sin_pareja,
       100.0 * (viudos + solteros + div_sep) / NULLIF(n_75, 0)              AS pct_75_sin_pareja,
       n_75_h, sin_pareja_h, n_75_m, sin_pareja_m
FROM a;
GO

/* ---- Centros de mayores, limpios y clasificados ---------------------------- */
CREATE OR ALTER VIEW dbo.v_centros_mayores AS
SELECT TRY_CAST(id AS int)            AS id,
       cod_ine_mun                    AS cod_ine,
       tipo_centro,
       nombre,
       TRY_CAST(plazas_max AS int)    AS plazas,
       CASE
         WHEN tipo_centro IN (N'RESIDENCIAS PARA PERSONAS MAYORES DEPENDIENTES',
                              N'CENTROS RESIDENCIALES PARA PERSONAS MAYORES',
                              N'RESIDENCIA PARA PERSONAS MAYORES')                          THEN N'residencial'
         WHEN tipo_centro IN (N'CENTROS DE DÍA DE PERSONAS MAYORES DEPENDIENTES',
                              N'CENTRO DE DÍA PARA PERSONAS MAYORES EN SITUACIÓN DE DEPENDENCIA O CON NECESIDADES AFINES',
                              N'CENTROS DE DÍA PARA PERSONAS MAYORES DEPENDIENTES ANEXO A RESIDENCIA') THEN N'dia'
         WHEN tipo_centro = N'VIVIENDAS TUTELADAS PARA MAYORES'                              THEN N'vivienda_tutelada'
         WHEN tipo_centro LIKE N'CENTROS INTEGRALES DE MAYORES%'                             THEN N'cim'
         ELSE N'otros'
       END AS categoria
FROM dbo.raw_centros
WHERE sector = N'PERSONAS MAYORES'
  AND clasificacion <> N'SIN RESOLUCIÓN';
GO

/* ---- Oferta por municipio -------------------------------------------------- */
CREATE OR ALTER VIEW dbo.v_oferta_municipio AS
SELECT cod_ine,
       SUM(CASE WHEN categoria = N'residencial' THEN 1 ELSE 0 END)                       AS n_residencias,
       SUM(CASE WHEN categoria = N'residencial' THEN ISNULL(plazas, 0) ELSE 0 END)       AS plazas_residenciales,
       SUM(CASE WHEN categoria = N'dia'         THEN 1 ELSE 0 END)                       AS n_centros_dia,
       SUM(CASE WHEN categoria = N'dia'         THEN ISNULL(plazas, 0) ELSE 0 END)       AS plazas_dia
FROM dbo.v_centros_mayores
GROUP BY cod_ine;
GO

/* ---- Una fila por municipio: variables del modelo, descriptivas y oferta --- */
CREATE OR ALTER VIEW dbo.v_features AS
SELECT d.cod_ine, d.nombre, d.comarca, d.provincia,
       /* poblacion 2024 */
       p.pob_total, p.pob_65, p.pob_80,
       /* --- VARIABLES DE ENTRADA DEL K-MEANS (2024) --- */
       100.0 * p.pob_65 / NULLIF(p.pob_total, 0)             AS pct_65_mas,
       100.0 * p.pob_80 / NULLIF(p.pob_65, 0)                AS ratio_80_65,
       r.pct_renta_baja                                      AS pct_65_renta_baja,
       e.pct_75_sin_pareja                                   AS pct_75_sin_pareja,
       /* --- DESCRIPTIVAS (no entran en el modelo) --- */
       100.0 * p.pob_65_ext     / NULLIF(p.pob_65, 0)        AS pct_65_extranjeros,
       100.0 * p.pob_65_mujeres / NULLIF(p.pob_65, 0)        AS pct_65_mujeres,
       r.pct_renta_baja_h,
       r.pct_renta_baja_m,
       r.pct_renta_baja_m - r.pct_renta_baja_h               AS brecha_renta_baja,
       e.n_75, e.viudos, e.solteros, e.div_sep, e.casados,
       e.n_75_h, e.sin_pareja_h, e.n_75_m, e.sin_pareja_m,
       /* --- POBLACION 2025 (denominador de la cobertura) --- */
       p25.pob_65                                            AS pob_65_2025,
       /* --- OFERTA (registro de centros) --- */
       ISNULL(o.n_residencias, 0)        AS n_residencias,
       ISNULL(o.plazas_residenciales, 0) AS plazas_residenciales,
       ISNULL(o.n_centros_dia, 0)        AS n_centros_dia,
       ISNULL(o.plazas_dia, 0)           AS plazas_dia,
       /* --- BANDERAS --- */
       CASE WHEN r.pct_renta_baja IS NOT NULL AND e.pct_75_sin_pareja IS NOT NULL THEN 1 ELSE 0 END AS en_universo,
       CASE WHEN p.pob_65 < 300 THEN 1 ELSE 0 END            AS flag_65_menos_300,
       CASE WHEN e.n_75 < 100   THEN 1 ELSE 0 END            AS flag_75_menos_100
FROM dbo.dim_municipio d
LEFT JOIN dbo.v_poblacion       p   ON p.cod_ine   = d.cod_ine AND p.anio   = 2024
LEFT JOIN dbo.v_poblacion       p25 ON p25.cod_ine = d.cod_ine AND p25.anio = 2025
LEFT JOIN dbo.v_renta_65        r   ON r.cod_ine   = d.cod_ine AND r.anio   = 2024
LEFT JOIN dbo.v_estado_civil_75 e   ON e.cod_ine   = d.cod_ine AND e.anio   = 2024
LEFT JOIN dbo.v_oferta_municipio o  ON o.cod_ine   = d.cod_ine;
GO

/* ---- Conjunto de entrada del K-Means: solo el universo (municipios con dato) */
CREATE OR ALTER VIEW dbo.v_modelo_kmeans AS
SELECT cod_ine, nombre, comarca, provincia,
       pct_65_mas, ratio_80_65, pct_65_renta_baja, pct_75_sin_pareja,
       pob_total, pob_65, n_75, flag_65_menos_300, flag_75_menos_100
FROM dbo.v_features
WHERE en_universo = 1;
GO

/* ---- Cobertura por comarca (plazas por 100 personas de 65+, poblacion 2025) - */
CREATE OR ALTER VIEW dbo.v_cobertura_comarca AS
SELECT comarca,
       COUNT(*)                                                         AS n_municipios,
       SUM(pob_65_2025)                                                 AS pob_65_2025,
       SUM(plazas_residenciales)                                        AS plazas_residenciales,
       SUM(plazas_dia)                                                  AS plazas_dia,
       100.0 * SUM(plazas_residenciales)               / NULLIF(SUM(pob_65_2025), 0) AS plazas_res_x100,
       100.0 * SUM(plazas_dia)                         / NULLIF(SUM(pob_65_2025), 0) AS plazas_dia_x100,
       100.0 * SUM(plazas_residenciales + plazas_dia)  / NULLIF(SUM(pob_65_2025), 0) AS plazas_total_x100,
       CASE WHEN SUM(pob_65_2025) < 5000 THEN 1 ELSE 0 END              AS flag_inestable
FROM dbo.v_features
GROUP BY comarca;
GO

SELECT name AS vista_creada FROM sys.views ORDER BY name;
GO
