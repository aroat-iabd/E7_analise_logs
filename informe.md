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

* ****
```bash
beeline !connect jdbc:hive2://c14-19.bd.cluster.cesga.es:10000/default;ssl=true;sslTrustStore=/opt/cesga/cdh61/hiveserver2.jks;trustStorePassword=notsecret
```
```bash
beeline -u jdbc:hive2://<servidor>:10000 -n $USER # ou: hive
```

* ****
```bash
CREATE DATABASE IF NOT EXISTS e7_USUARIO;
USE e7_USUARIO;
```

### Tamaño do ficheiro en HDFS

### Cantos bloques ten?

## C2. Táboa externa e consultas

### Consulta 1. Cantas peticións hai en total?
```bash

```
```text

```

### Consulta 2. Cantas hai de cada código HTTP?
```bash

```
```text

```

### Consulta 3. As 10 URL máis pedidas.
```bash

```
```text

```

### Consulta 4. Tempo de resposta medio e máximo por código HTTP.
```bash

```
```text

```

### Consulta 5. Os 5 días con máis erros 500. Que pasou ese día? En que horas se concentran os erros?
```bash

```
```text

```

## C3. Schema-on-read e táboas externas

### 1. Crea outra táboa externa, *logs_texto*, sobre **o mesmo directorio**, cunha soa columna *linha STRING*. Consulta 3 filas.
```bash

```
```text

```

### 2. Crea unha terceira táboa externa, *logs_mal*, sobre o mesmo directorio, pero cos campos noutra orde (por exemplo, o código HTTP como primeira columna ``INT``). Consulta 3 filas.
```bash

```
```text

```

### 3. Borra *logs_texto* e *logs_mal* con `DROP TABLE` e comproba desde a consola que o ficheiro segue en *e7/logs*.
```bash

```
```text

```

### Preguntas:
#### 1. Que aparece en *logs_mal*? Por que Hive non dá erro?

#### 2. Que é ``schema-on-read``? En que se diferencia dunha base de datos relacional como PostgreSQL?

#### 3. Que pasaría co ficheiro se logs fose unha táboa interna e a borrases?


## C4. Partición e formato

### 1. Crear unha táboa interna *logs_dia*
Particionada por día e gardada en Parquet, e énchea desde logs con partición dinámica (mira os apartados 5 e 6 dos apuntes). Antes do ``INSERT``, activa a compresión con ``SET parquet.compression = SNAPPY;``.
```bash

```
´´´text

´´´

### 2. Mira a partición e os ficheiros:
```bash
SHOW PARTITIONS logs_dia;
DESCRIBE FORMATTED logs_dia;
hdfs dfs -ls <Location que mostrou DESCRIBE FORMATTED>
hdfs dfs -du -s -h e7/logs <Location>
```
```text

```
### 3. Executa a mesma consulta nas dúas táboas e apunta o tempo que mostra Hive. En AAAA-MM-DD pon o día con máis erros que atopaches no C2:
```bash
SELECT url, count(*) FROM logs WHERE substr(data_hora, 1, 10) = 'AAAA-MM-DD' AND codigo = 500
GROUP BY url;
SELECT url, count(*) FROM logs_dia WHERE dia = 'AAAA-MM-DD' AND codigo = 500 GROUP BY url;
```
(Usa os nomes de columna que puxeches.)

### Preguntas:

#### 1. Cantas particións hai e como se chaman os directorios?

#### 2. Canto ocupa o TSV e canto a táboa en Parquet? Por que tanta diferenza?

#### 3. Cal das dúas consultas tarda menos? Que datos le cada unha?

#### 4. Por que particionar por día e non por IP?


## C5. Preguntas

### 1. Que fai Hive cando executas un ``SELECT … GROUP BY``? Onde se executa?

### 2. Para que serve o metastore? Que pasaría coas táboas se se perdese?

### 3. Que vantaxe ten un formato por columnas (como Parquet) para unha consulta que só usa dúas columnas de oito?