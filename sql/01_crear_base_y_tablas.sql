/* ============================================================================
   01_crear_base_y_tablas.sql
   Proyecto: envejecimiento y recursos asistenciales en la Comunitat Valenciana
   Fase 1 - Crear la base de datos y las tablas de carga ("raw")

   Ejecutar en SSMS conectado a localhost\SQLEXPRESS (autenticacion de Windows).
   Se puede repetir: vuelve a crear las tablas vacias (despues hay que volver a
   ejecutar el cuaderno Notebooks/01_creacion_tablas.ipynb).
   ============================================================================ */
USE master;
GO
IF DB_ID(N'mayores_cv') IS NULL
    CREATE DATABASE mayores_cv COLLATE Modern_Spanish_CI_AI;
GO
-- SQL Server Express crea las bases con AUTO_CLOSE activado: la cierra cuando nadie la usa,
-- impide leer su configuracion y ralentiza las cargas grandes. Se desactiva.
ALTER DATABASE mayores_cv SET AUTO_CLOSE OFF;
GO
USE mayores_cv;
GO

/* ---- Dimension de municipios (desde el shapefile del ICV) ------------------ */
DROP TABLE IF EXISTS dbo.dim_municipio;
CREATE TABLE dbo.dim_municipio (
    cod_ine    CHAR(5)        NOT NULL PRIMARY KEY,   -- codigo INE de 5 digitos
    nombre     NVARCHAR(100)  NOT NULL,
    comarca    NVARCHAR(100)  NOT NULL,
    provincia  NVARCHAR(50)   NOT NULL,
    cod_prov   CHAR(2)        NOT NULL,
    area_ha    DECIMAL(12,2)  NULL
);
GO

/* ---- Tablas raw: se cargan tal cual vienen (texto); se interpretan en las vistas */
DROP TABLE IF EXISTS dbo.raw_censo;            -- INE, tabla 68535 (poblacion por edad, sexo, nacionalidad)
CREATE TABLE dbo.raw_censo (
    Provincias    NVARCHAR(60)  NULL,
    Municipios    NVARCHAR(120) NOT NULL,          -- "46250 Valencia/Valencia"
    Sexo          NVARCHAR(20)  NOT NULL,
    Edad          NVARCHAR(40)  NOT NULL,
    Nacionalidad  NVARCHAR(20)  NOT NULL,
    Periodo       NVARCHAR(4)   NOT NULL,
    Total         NVARCHAR(30)  NULL               -- "1.234" (punto de millar)
);
GO

DROP TABLE IF EXISTS dbo.raw_renta;            -- INE, ADRH: renta de mayores, solo nivel municipal
CREATE TABLE dbo.raw_renta (
    Municipios    NVARCHAR(120) NOT NULL,
    Sexo          NVARCHAR(20)  NOT NULL,
    Tramos_edad   NVARCHAR(40)  NOT NULL,
    Indicador     NVARCHAR(200) NOT NULL,
    Periodo       NVARCHAR(4)   NOT NULL,
    Total         NVARCHAR(30)  NULL               -- "16,0" (coma decimal) o "." si no hay dato
);
GO

DROP TABLE IF EXISTS dbo.raw_estado_civil;     -- INE, tabla 76306 (estado civil, municipios >= 500 hab.)
CREATE TABLE dbo.raw_estado_civil (
    Municipios    NVARCHAR(120) NOT NULL,
    Edad          NVARCHAR(40)  NOT NULL,
    Sexo          NVARCHAR(20)  NOT NULL,
    Estado_civil  NVARCHAR(40)  NOT NULL,
    Periodo       NVARCHAR(4)   NOT NULL,
    Total         NVARCHAR(30)  NULL
);
GO

DROP TABLE IF EXISTS dbo.raw_centros;          -- Registro de centros de la Generalitat
CREATE TABLE dbo.raw_centros (
    id             NVARCHAR(20)  NULL,
    ni_centro      NVARCHAR(20)  NULL,
    tipo_centro    NVARCHAR(200) NULL,
    nombre         NVARCHAR(300) NULL,
    plazas_max     NVARCHAR(20)  NULL,             -- columna "max" del CSV
    entidad        NVARCHAR(300) NULL,
    domici         NVARCHAR(300) NULL,
    leyenda        NVARCHAR(100) NULL,
    cod_ine_mun    NVARCHAR(10)  NULL,
    provincia      NVARCHAR(60)  NULL,
    comarca        NVARCHAR(100) NULL,
    municipio      NVARCHAR(100) NULL,
    sector         NVARCHAR(200) NULL,
    clasificacion  NVARCHAR(200) NULL,
    pobtotal       NVARCHAR(20)  NULL,
    f_resolu       NVARCHAR(40)  NULL,
    x_25830        NVARCHAR(30)  NULL,
    y_25830        NVARCHAR(30)  NULL
);
GO

SELECT name AS tabla_creada FROM sys.tables ORDER BY name;
GO
