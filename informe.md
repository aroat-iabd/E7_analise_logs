# E7. Os logs da web en Hive

## C1. Os logs en HDFS

* **Enviar o script ao clúster**
```bash
scp xera_logs.py xuedua077@cdh61-login2.bd.cluster.cesga.es:~/
```
* **Comprobar que se cargou ben no clúster**
```bash
ls -l *.py
```
* **Executar o script e engadir os logs**
```bash
python xera_logs.py --saida logs.tsv
hdfs dfs -mkdir -p e7/logs
hdfs dfs -put logs.tsv e7/logs/
```
```text
logs.tsv: 1200000 peticións en 30 días
```
* **Conectarse a Hive e BD**
```bash
hive
```
```sql
CREATE DATABASE IF NOT EXISTS e7_xuedua077;
USE e7_xuedua077;
```

### Tamaño do ficheiro en HDFS
`hdfs dfs -ls e7/logs`
```text
Found 1 items
-rw-r--r--   3 xuedua077 xunta  117725213 2026-12-01 16:39 e7/logs/logs.tsv
```

### Cantos bloques ten?
Un bloque de 128 MB equivale a $134.217.728$ bytes ($128 \times 1024 \times 1024$). Dado que o ficheiro non supera o tamaño, ten un único bloque.

## C2. Táboa externa e consultas
```sql
CREATE EXTERNAL TABLE logs (
    data_hora STRING,
    ip STRING,
    metodo STRING,
    url STRING,
    codigo INT,
    bytes INT,
    tempo_ms INT,
    axente STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/user/xuedua077/e7/logs';
```

### Consulta 1. Cantas peticións hai en total?
```sql
SELECT COUNT(*) FROM logs;
```
```text
OK
1200000
```

### Consulta 2. Cantas hai de cada código HTTP?
```sql
SELECT codigo, COUNT(*) AS total
FROM logs
GROUP BY codigo
ORDER BY total DESC;
```
| codigo | total |
| :-- | :-- |
|200 | 1095682 |
|304 | 59796 |
|404 | 36092 |
|500 | 8430 |

### Consulta 3. As 10 URL máis pedidas.
```sql
SELECT url, COUNT(*) AS total
FROM logs
GROUP BY url
ORDER BY total DESC
LIMIT 10;
```
| url | total |
| :-- | :-- |
|/ | 299828 |
|/static/app.js | 120212 |
|/reservas | 95910 |
|/camiños/norte | 9617 |
|/camiños/primitivo | 9616 |
|/camiños/ingles | 9541 |
|/camiños/frances | 9521 |
|/camiños/portugues | 9451 |
|/.env | 9122 |
|/login.php | 9079 |

### Consulta 4. Tempo de resposta medio e máximo por código HTTP.
```sql
SELECT codigo, 
    ROUND(AVG(tempo_ms), 2) AS tempo_medio,
    MAX(tempo_ms) AS tempo_maximo
FROM logs
GROUP BY codigo
ORDER BY codigo;
```
| codigo | tempo medio | tempo máximo |
| :-- | :--: | :--: |
|200 | 210.03 | 400 |
|304 | 210.82 | 400 |
|404 | 209.72 | 400 |
|500 | 7666.26 | 30000 |

### Consulta 5. Os 5 días con máis erros 500. Que pasou ese día? En que horas se concentran os erros?
```sql
SELECT substr(data_hora, 1, 10) AS data,
    COUNT(*) AS total_erros
FROM logs
WHERE codigo = 500
GROUP BY substr(data_hora, 1, 10)
ORDER BY total_erros DESC
LIMIT 5;
```
| data | total erros 500 |
| :-- | :--: |
| 2027-03-18 | 4000 |
| 2027-03-15 | 188 |
| 2027-03-17 | 180 |
| 2027-03-28 | 174 |
| 2027-03-27 | 171 |

#### Día 2027-03-18
```sql
SELECT substr(data_hora, 12, 2) AS hora, 
    COUNT(*) AS erros_500,
    ROUND(AVG(tempo_ms), 2) AS tempo_medio
FROM logs
WHERE codigo = 500 
  AND substr(data_hora, 1, 10) = '2027-03-18'
GROUP BY substr(data_hora, 12, 2)
ORDER BY hora;
```
| hora | erros 500 | tempo medio |
| :-- | :-- | :-- |
| 00 | 7 | 143.43 |
| 01 | 10 | 232.8 |
| 02 | 9 | 199.78 |
| 03 | 6 | 206.5 |
| 04 | 7 | 189.86 |
| 05 | 6 | 207.67 |
| 06 | 9 | 162.78 |
| 07 | 6 | 190.5 |
| 08 | 6 | 211.17 |
| 09 | 8 | 194.25 |
| 10 | 954 | 16501.83 |
| 11 | 949 | 16653.86 |
| 12 | 981 | 16172.66 |
| 13 | 979 | 16608.67 |
| 14 | 7 | 201.57 |
| 15 | 5 | 213.2 |
| 16 | 8 | 159.63 |
| 17 | 5 | 201.8 |
| 18 | 4 | 222.75 |
| 19 | 8 | 248.63 |
| 20 | 6 | 296.0 |
| 21 | 4 | 255.0 |
| 22 | 7 | 228.86 |
| 23 | 9 | 162.78 |

* O día **2027-03-18** produciuse unha caída ou sobrecarga grave no servidor entre as **10:00 e as 13:59**, disparándose os erros `500` (arredor de 950–980 erros por hora fronte aos 4–10 habituais).

## C3. Schema-on-read e táboas externas

### 1. Crea outra táboa externa, *logs_texto*, sobre **o mesmo directorio**, cunha soa columna *linha STRING*. Consulta 3 filas.
```sql
CREATE EXTERNAL TABLE logs_texto (
    linha STRING
)
ROW FORMAT DELIMITED
STORED AS TEXTFILE
LOCATION '/user/xuedua077/e7/logs';
```
```sql
SELECT * FROM logs_texto LIMIT 3;
```
```text
2027-03-01 00:00:03     114.150.177.123 GET     /albergues/360     200     24344   339     bingbot/2.0
2027-03-01 00:00:04     5.47.253.44     GET     / 200      18238   129     Mozilla/5.0 (iPhone; iOS 18) Safari/605.1
2027-03-01 00:00:04     15.78.218.247   POST    /reservas  200     887     45      Mozilla/5.0 (X11; Linux) Chrome/131.0
```

### 2. Crea unha terceira táboa externa, *logs_mal*, sobre o mesmo directorio, pero cos campos noutra orde (por exemplo, o código HTTP como primeira columna ``INT``). Consulta 3 filas.
```sql
CREATE EXTERNAL TABLE logs_mal (
    codigo INT,
    ip STRING,
    metodo STRING,
    url STRING,
    data_hora STRING,
    bytes INT,
    tempo_ms INT,
    axente STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/user/xuedua077/e7/logs';
```
```sql
SELECT * FROM logs_mal LIMIT 3;
```
```text
NULL    114.150.177.123 GET     /albergues/360  20024344   339     bingbot/2.0
NULL    5.47.253.44     GET     /       200     18238      129     Mozilla/5.0 (iPhone; iOS 18) Safari/605.1
NULL    15.78.218.247   POST    /reservas       200887     45      Mozilla/5.0 (X11; Linux) Chrome/131.0
```

### 3. Borra *logs_texto* e *logs_mal* con `DROP TABLE` e comproba desde a consola que o ficheiro segue en *e7/logs*.
```sql
DROP TABLE logs_texto;
DROP TABLE logs_mal;
```
```bash
hdfs dfs -ls e7/logs
```
```text
Found 1 items
-rw-r--r--   3 xuedua077 xunta  117725213 2026-12-01 16:39 e7/logs/logs.tsv
```

### Preguntas:
#### 1. Que aparece en *logs_mal*? Por que Hive non dá erro?
* **Que aparece?** Na primeira columna (*codigo*, definida como ``INT``) aparecen valores ``NULL`` en todas as filas, mentres que na columna *data_hora* (definida como ``STRING`` na quinta posición) aparece o código HTTP orixinal (por exemplo, '`200`'). O resto de campos manteñen o seu valor como texto porque coinciden co tipo STRING.
* **Por que non da erro?** Porque Hive aplica a filosofía *schema-on-read* (non valida os datos cando se crea a táboa nin ao deixar os ficheiros en HDFS). Ao executar o ``SELECT``, Hive intenta converter o primeiro campo do ficheiro (a data '2027-03-01 00:00:03') a un número enteiro (``INT``); como non é posible realizar esa conversión, en lugar de abortar a consulta cun erro, simplemente devolve NULL para ese campo.

#### 2. Que é ``schema-on-read``? En que se diferencia dunha base de datos relacional como PostgreSQL?
* **Que é *schema-on-read***: É o modelo no que a estrutura (o esquema de columnas e tipos de datos) non se impón ao gardar os ficheiros, senón que se aplica dinámicamente no momento de lelos ou consultalos. Isto permite almacenar datos en bruto en HDFS e definir múltiples táboas con diferentes esquemas sobre os mesmos ficheiros.

* **Diferenza con PostgreSQL (*schema-on-write*)**: Unha base de datos relacional tradicional como PostgreSQL aplica *schema-on-write*, o que significa que comproba estritamente os tipos de datos, restricións e formato no momento da escritura (``INSERT`` / ``COPY``). Se unha fila está mal formada ou un tipo non coincide (como meter unha data nun ``INT``), a base de datos rexeita a operación e lanza un erro antes de gardar o dato.

#### 3. Que pasaría co ficheiro se logs fose unha táboa interna e a borrases?
Se logs fose unha táboa interna (xestionada), Hive asumiría a propiedade total tanto dos metadatos como dos datos físicos en HDFS (gardados por defecto en /user/hive/warehouse/...). Ao executar ``DROP TABLE logs;``, borraríase tanto a definición da táboa no Metastore como o propio ficheiro logs.tsv do sistema de ficheiros HDFS (enviándoo á papeleira ou eliminándoo definitivamente).

## C4. Partición e formato

### 1. Crear unha táboa interna *logs_dia*
```sql
CREATE TABLE logs_dia (
    data_hora STRING,
    ip STRING,
    metodo STRING,
    url STRING,
    codigo INT,
    bytes INT,
    tempo_ms INT,
    axente STRING
)
PARTITIONED BY (dia STRING)
STORED AS PARQUET;

SET hive.exec.dynamic.partition = true;
SET hive.exec.dynamic.partition.mode = nonstrict;
SET parquet.compression = SNAPPY;

INSERT INTO TABLE logs_dia PARTITION (dia)
SELECT 
    data_hora,
    ip,
    metodo,
    url,
    codigo,
    bytes,
    tempo_ms,
    axente,
    substr(data_hora, 1, 10) AS dia
FROM logs;
```

### 2. Mira a partición e os ficheiros:
```sql
SHOW PARTITIONS logs_dia;
DESCRIBE FORMATTED logs_dia;
```
```bash
hdfs dfs -ls hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia
hdfs dfs -du -s -h e7/logs hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia
```
```text
dia=2027-03-01
dia=2027-03-02
dia=2027-03-03
dia=2027-03-04
dia=2027-03-05
dia=2027-03-06
dia=2027-03-07
dia=2027-03-08
dia=2027-03-09
dia=2027-03-10
dia=2027-03-11
dia=2027-03-12
dia=2027-03-13
dia=2027-03-14
dia=2027-03-15
dia=2027-03-16
dia=2027-03-17
dia=2027-03-18
dia=2027-03-19
dia=2027-03-20
dia=2027-03-21
dia=2027-03-22
dia=2027-03-23
dia=2027-03-24
dia=2027-03-25
dia=2027-03-26
dia=2027-03-27
dia=2027-03-28
dia=2027-03-29
dia=2027-03-30
```
```text
...
# Detailed Table Information
Database:               e7_xuedua077
OwnerType:              USER
Owner:                  xuedua077
CreateTime:             Tue Dec 01 18:32:13 CET 2026
LastAccessTime:         UNKNOWN
Retention:              0
Location:               hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia
Table Type:             MANAGED_TABLE
Table Parameters:
        COLUMN_STATS_ACCURATE   {\"BASIC_STATS\":\"true\"}
        numFiles                30
        numPartitions           30
        numRows                 1200000
        rawDataSize             9600000
        totalSize               25265756
        transient_lastDdlTime   1796146333
...
```
```text
Found 30 items
drwxrwxrwx   - xuedua077 hive          0 2026-12-01 18:33 hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia/dia=2027-03-01
drwxrwxrwx   - xuedua077 hive          0 2026-12-01 18:33 hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia/dia=2027-03-02
...
drwxrwxrwx   - xuedua077 hive          0 2026-12-01 18:33 hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia/dia=2027-03-30
```
```text
112.3 M  336.8 M  e7/logs
24.1 M   72.3 M   hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db
```

### 3. Executa a mesma consulta nas dúas táboas e apunta o tempo que mostra Hive. En AAAA-MM-DD pon o día con máis erros que atopaches no C2:
```sql
SELECT url, count(*) 
FROM logs 
WHERE substr(data_hora, 1, 10) = '2027-03-18' AND codigo = 500 
GROUP BY url;

SELECT url, count(*) 
FROM logs_dia 
WHERE dia = '2027-03-18' AND codigo = 500 
GROUP BY url;
```
```text
Time taken: 20.805 seconds, Fetched: 739 row(s)
Time taken: 19.356 seconds, Fetched: 739 row(s)
```

### Preguntas:

#### 1. Cantas particións hai e como se chaman os directorios?
Hai **30 particións** (`Found 30 items`), unha por cada día do mes de marzo de 2027. Os directorios dentro da ruta da táboa (`hdfs://nameservice1/user/hive/warehouse/e7_xuedua077.db/logs_dia/`) seguen o formato `columna=valor`, chamándose `dia=2027-03-01`, `dia=2027-03-02`, ..., ata `dia=2027-03-30`.

#### 2. Canto ocupa o TSV e canto a táboa en Parquet? Por que tanta diferenza?
O ficheiro orixinal `logs.tsv` ocupa **112,3 MB** (336,8 MB en HDFS contando o factor de replicación x3), mentres que a táboa particionada `logs_dia` en formato Parquet ocupa **24,1 MB** (72,3 MB replicados), o que supón un aforro de case o **79 %** do espazo. Esta diferenza débese a que Parquet almacena os datos por columnas (agrupando valores do mesmo tipo) e aplica técnicas de codificación (como dicionarios para valores moi repetidos nas URL, métodos HTTP ou axentes) combinadas coa compresión **Snappy**.

#### 3. Cal das dúas consultas tarda menos? Que datos le cada unha?
Tarda menos a consulta sobre a táboa particionada en Parquet (**`logs_dia`**, con **19,356 segundos** fronte aos **20,805 segundos** de `logs`; aínda que o arranque do traballo en YARN leva case todo ese tempo fixo en conxuntos pequenos, a lectura real é moito menor):
- **`logs` (TEXTFILE sen particionar):** Fai un escaneo completo (*full scan*), lendo os **112,3 MB completos** do ficheiro (os 30 días e as 8 columnas) para filtrar despois.
- **`logs_dia` (Parquet particionada):** Aplica *partition pruning*, abrindo unicamente o directorio `dia=2027-03-18` (descartando os outros 29 días) e, ao ser columnar, le só as columnas `url` e `codigo`, ignorando as outras 6.

#### 4. Por que particionar por día e non por IP?
Porque o día ten unha cardinalidade baixa e controlada (**30 particións** dun tamaño equilibrado) e coincide co filtro habitual das consultas analíticas. Se particionásemos por `ip`, crearíanse centos de miles de directorios con ficheiros diminutos (*small files problem*), saturando a memoria do NameNode de HDFS e os metadatos do Metastore e degradando gravemente o rendemento das consultas.


## C5. Preguntas

### 1. Que fai Hive cando executas un ``SELECT … GROUP BY``? Onde se executa?
Cando se lanza a consulta desde o cliente (`beeline` ou `hive`), **HiveServer2** consulta o esquema e a ruta dos ficheiros no **Metastore** e traduce a sentenza SQL a un plan de execución distribuído (traballos **MapReduce** ou Tez). Estes traballos envíanse ao clúster e execútanse nos nodos xestionados por **YARN**, que len directamente os bloques de datos almacenados en **HDFS**.

### 2. Para que serve o metastore? Que pasaría coas táboas se se perdese?
O **Metastore** almacena exclusivamente os metadatos das bases de datos e táboas (nomes, columnas, tipos de datos, particións, formato de almacenamento e a ruta `LOCATION` onde están os ficheiros en HDFS), pero nunca garda os datos en si. Se se perdese o Metastore, os ficheiros seguirían intactos en HDFS, pero **Hive perdería toda referencia ás táboas e á súa estrutura** (ao executar `SHOW TABLES` aparecería baleiro), polo que habería que volver executar os `CREATE TABLE` e reconstruír as particións (`MSCK REPAIR TABLE`) para poder volver consultalos.

### 3. Que vantaxe ten un formato por columnas (como Parquet) para unha consulta que só usa dúas columnas de oito?
Un formato orientado a filas (como TSV ou CSV) obriga a ler do disco a liña completa coas oito columnas aínda que a consulta só necesite dúas. Pola contra, un formato columnar como **Parquet** almacena os valores de cada columna de xeito contiguo e independente, permitindo aplicar **proxección de columnas (*column pruning*)**: Hive le unicamente os bloques correspondentes ás dúas columnas consultadas e ignora por completo as outras seis, reducindo drasticamente a entrada/saída (I/O) de disco e rede.

## Ao rematar
```sql
DROP DATABASE e7_xuedua077 CASCADE;
```
```bash
hdfs dfs -rm -r -skipTrash e7
```
```text
Deleted e7
```