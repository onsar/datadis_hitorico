# 📌 SISTEMA DE PERFILES PORUNO 8760 - DOCUMENTACIÓN COMPLETA

## 🎯 Propósito del sistema

Este software procesa datos de consumo eléctrico y calcula coeficientes horarios `poruno` para comunidades energéticas españolas. Incluye:
- consulta automática de consumos desde DATADIS,
- generación de perfiles diarios `weekday/weekend`,
- cálculo de perfiles comunitarios,
- conversión de perfiles mensuales a vectores de 8760 horas,
- validación de suma de coeficientes,
- corrección del último usuario y creación de un archivo combinado.

---

## 🧩 Componentes principales

1. `api36.py`
   - Servidor FastAPI que expone la funcionalidad del sistema.
   - Autenticación básica para todos los endpoints.

2. `consulta_baisca_v30.py`
   - Consultas a la API de DATADIS.
   - Gestión de `registers/reading_register.txt` y `registers/temporal_key.txt`.
   - Guardado de respuestas JSON en `responses/`.

3. `perfil_diario_v9.py`
   - Carga de consumos desde JSON.
   - Generación de perfiles mensuales `weekday/weekend`.
   - Cálculo y exportación de archivos `*_8760_poruno_{year}.txt`.
   - Validación y corrección de sumas horarias.

4. `perfil_comunidad_v1.py`
   - Agregación de perfiles de usuarios en perfiles comunitarios.
   - Guardado de resultados en CSV.

5. `calculo_autoconsumida_v0.py`
  - Cálculo de energía autoconsumida por usuario y mes a partir de los JSON de `responses/`.
  - Genera informes CSV `energia_autoconsumida_...csv` con totales por usuario y mes.

6. `PVGIS_consulta_horaria_v03.py`
  - Consulta a PVGIS para generar perfil horario de energía disponible.
  - Ajuste horario a horario de España y exportación a `pvgis_indextime_spain.txt`.

---

## 📁 Estructura de archivos y directorios

- `api36.py`
- `consulta_baisca_v30.py`
- `perfil_diario_v9.py`
- `perfil_comunidad_v1.py`
- `config_datadis.ini`
- `registers/reading_register.txt`
- `registers/temporal_key.txt`
- `responses/`
- `community_profiles/`

---

## 🔐 Autenticación de la API

- Credenciales: leer desde `config_api.ini` o variables de entorno `API_USERNAME` / `API_PASSWORD`.

Todos los endpoints usan HTTP Basic Authentication.

---

## 🧠 Funcionalidades clave

### 1. Lectura y guardado de registros DATADIS

#### `generar_y_guardar_reading_register(linea_datos)`
- Convierte líneas simplificadas en `registers/reading_register.txt`.
- Recibe formato:
  `CUPS,CIF,distributorCode,pointType,year_ultima,month_ultima,year_final,month_final`
- Genera estructura JSON con `ultima.day = 1` y `final.day = último día del mes`.

#### `procesar_consumos()`
- Lee `registers/reading_register.txt`.
- Solicita token DATADIS si es necesario (`obtener_key()` y `pedir_nuevo_key()`).
- Construye URL de consulta con `cups`, `cif`, `distributorCode`, `pointType`, `startDate` y `endDate`.
- Guarda respuestas en `responses/` como JSON.

#### `guardar_response(cups, response_text, start_date, end_date)`
- Guarda la respuesta en:
  `responses/{CUPS}_{YYYY_MM}_{YYYY_MM}.json`
- Si no hay fechas, usa timestamp.

---

## 📡 Endpoints disponibles en `api36.py`

### `GET /reading_register/{linea}`
- Genera `registers/reading_register.txt` a partir de una cadena simplificada.
- Ejemplo de línea:
  `ES0021000011297631SM,09404423E,8,5,2025,10,2025,10`

### `GET /ejecutar`
- Ejecuta la descarga de consumos DATADIS para todos los registros del `reading_register`.
- Guarda respuestas en `responses/`.

### `GET /generate_daily_profile?file_path=<filename>`
- Genera archivos de perfil `weekday` y `weekend` a partir de un JSON de consumo en `responses/`.

### `POST /perfiles/comunidad`
- Genera el perfil comunitario `weekday/weekend` a partir de archivos `*_profile.csv`.
- Parámetro:
  - `directorio`: ruta del directorio con los perfiles (por defecto `responses`).

### `POST /perfiles/poruno_batch`
- Genera archivos `*_weekday_poruno.csv` y `*_weekend_poruno.csv` para cada usuario.
- Requiere:
  - `directorio`
  - `num_users_ce`: número de usuarios de la comunidad energética.

### `POST /perfiles/poruno_8760`
- Genera archivos `*_8760_poruno_{year}.txt` a partir de perfiles `weekday/weekend`.
- Requiere `directorio` y `year`.

### `GET /ver`
- Lista los archivos disponibles en `responses/`.

### `GET /descargar/{nombre_fichero}`
- Devuelve el archivo solicitado del directorio `responses/`.

### `POST /validar/suma_poruno`
- Valida que la suma horaria de los archivos `*_8760_poruno_{year}.txt` sea 1.

### `POST /corregir/suma_poruno_y_combinar`
- Corrige el último usuario para que la suma total sea 1 y crea un archivo combinado.

---

### Mapeo Endpoints ↔ Ficheros/Funciones
- `/reading_register/{linea}` : `consulta_baisca_v30.py` → `generar_y_guardar_reading_register`
- `/ejecutar` : `consulta_baisca_v30.py` → `procesar_consumos`
- `/generate_daily_profile` : `perfil_diario_v9.py` → `generate_daily_profile`
- `/perfiles/comunidad` : `perfil_comunidad_v1.py` → `generar_perfil_comunitario`, `guardar_perfil_comunitario`
- `/perfiles/poruno_batch` : `perfil_diario_v9.py` → `generate_poruno_profiles_batch`
- `/perfiles/poruno_8760` : `perfil_diario_v9.py` → `generate_poruno_8760_batch`
- `/validar/suma_poruno` : `perfil_diario_v9.py` → `validar_suma_poruno_8760`
- `/corregir/suma_poruno_y_combinar` : `perfil_diario_v9.py` → `corregir_y_combinar_poruno_8760`
- `/pvgis/consulta_horaria` : `PVGIS_consulta_horaria_v03.py` → `generar_pvgis_horario`
- `/ejecutar/calculo_autoconsumida` : `calculo_autoconsumida_v0.py` → `calcular_energia_autoconsumida`
- `/reparto/cups_list` : `perfil_diario_v9.py` → `calcular_reparto_kwh_poruno`


## 📥 Formatos de entrada

### `reading_register.txt`
- JSON array de objetos por CUPS.
- Cada elemento contiene:
  - `cif`
  - `distributorCode`
  - `pointType`
  - `ultima` (fecha inicial)
  - `final` (fecha final)

Ejemplo:
```json
[
  {
    "ES0021000011297631SM": {
      "cif": "09404423E",
      "distributorCode": "8",
      "pointType": "5",
      "ultima": {"year": 2025, "month": 10, "day": 1},
      "final": {"year": 2025, "month": 10, "day": 31}
    }
  }
]
```

### `cups_list.csv`
- Formato: `CUPS,CIF`
- Se usa para mapear ids de usuario a CUPS completos.

### CSV mensuales 12×24
- Columnas: `month,0,1,...,23`
- Filas: meses `1..12`
- Archivos típicos:
  - `4856XB_weekday_profile.csv`
  - `4856XB_weekend_profile.csv`

---

## 📤 Formatos de salida

### Respuestas DATADIS
- Guardadas en `responses/`
- Nombre: `CUPS_{YYYY_MM}_{YYYY_MM}.json` o `CUPS_{TIMESTAMP}.json`

### Perfiles diarios
- Rutas generadas:
  - `{cups_last_5}_weekday_profile.csv`
  - `{cups_last_5}_weekend_profile.csv`

### Perfiles comunitarios
- `perfil_comunitario_weekday.csv`
- `perfil_comunitario_weekend.csv`

### Archivos `poruno` 8760
- `CUPS_8760_poruno_{year}.txt`
- Formato:
  `CUPS;hora(0001-8760);coeficiente(6 decimales)`

### Archivo combinado
- `todos_usuarios_8760_poruno_{year}.txt`

### Validación de suma
- `validacion_suma_poruno_{year}.txt`
- Formato:
  `hora(0001-8760);diferencia_con_1(6 decimales)`

---

## 🔧 Lógica de perfil diario y poruno

### `perfil_diario_v9.py`

#### `generate_daily_profile(input_file)`
- Carga un JSON de consumo desde `responses/`.
- Normaliza tiempos `24:00` como el siguiente día `00:00`.
- Calcula `total_consumption` como `consumptionKWh + selfConsumptionEnergyKWh` cuando existe.
- Genera promedios mensuales horarios para:
  - `weekday`
  - `weekend`
- Guarda archivos `*_weekday_profile.csv` y `*_weekend_profile.csv`.

#### `generate_poruno_profiles_batch(directory, num_users_ce)`
- Requiere:
  - `perfil_comunitario_weekday.csv`
  - `perfil_comunitario_weekend.csv`
  - archivos `{user}_weekday_profile.csv` y `{user}_weekend_profile.csv`
- Calcula `poruno = perfil_usuario / perfil_comunitario_total`.
- Guarda:
  - `{user}_weekday_poruno.csv`
  - `{user}_weekend_poruno.csv`

#### `generate_poruno_8760_batch(directory, year)`
- Toma `*_weekday_poruno.csv` y `*_weekend_poruno.csv`.
- Usa `cups_list.csv` para obtener el CUPS completo.
- Usa calendario anual de 8760 horas sin 29 de febrero.
- Considera festivos nacionales como `weekend`.
- Genera archivos `CUPS_8760_poruno_{year}.txt`.

#### `validar_suma_poruno_8760(directory, year)`
- Suma coeficientes por hora para todos los usuarios.
- Genera archivo de diferencias y estadísticas.

#### `corregir_y_combinar_poruno_8760(directory, year)`
- Ajusta el último usuario para corregir la suma.
- Valida que el ajuste por hora esté en `[-0.0001, 0.0001]`.
- Reescribe el archivo del último usuario si es correcto.
- Crea un archivo combinado con todos los datos.

---

## 🗓️ Calendario y horario

### Festivos nacionales considerados
- 01/01 - Año Nuevo
- 06/01 - Reyes
- Viernes Santo
- 01/05 - Día del Trabajador
- 15/08 - Asunción
- 12/10 - Día de la Hispanidad
- 01/11 - Todos los Santos
- 06/12 - Constitución
- 08/12 - Inmaculada Concepción
- 25/12 - Navidad

### Tratamiento de bisiestos
- El año se normaliza a 8760 horas.
- El 29 de febrero se excluye del cálculo.
- El resultado siempre es exactamente 8760 registros.

### Clasificación día laborable vs fin de semana
- `weekday`: lunes a viernes que no son festivos nacionales.
- `weekend`: sábados, domingos y festivos nacionales.

---

## 🧪 Flujos de trabajo recomendados

### Flujo A: obtener datos de consumo
1. Generar `reading_register.txt` vía `GET /reading_register/{linea}`.
2. Ejecutar `GET /ejecutar`.
3. Listar con `GET /ver`.
4. Descargar archivos con `GET /descargar/{nombre_fichero}`.

### Flujo B: crear perfiles y perfilar la comunidad
1. Generar perfiles diarios `weekday/weekend` desde JSON con `GET /generate_daily_profile`.
2. Crear el perfil comunitario con `POST /perfiles/comunidad`.
3. Generar `poruno` relativo de cada usuario con `POST /perfiles/poruno_batch`.

### Flujo C: extender a 8760 y validar
1. Generar los archivos 8760 con `POST /perfiles/poruno_8760`.
2. Validar la suma con `POST /validar/suma_poruno`.
3. Corregir y combinar con `POST /corregir/suma_poruno_y_combinar`.

---

## ✅ Resumen general

Este software integra:
- acceso a DATADIS,
- generación de perfiles horarios desde datos de consumo,
- agregación comunitaria,
- cálculo de coeficientes `poruno`,
- exportación a 8760 horas,
- verificación de suma horaria,
- corrección controlada del último usuario,
- API REST autenticada.

La documentación aquí descrita refleja toda la funcionalidad actual contenida en los módulos del proyecto.

### Paso 3: Corregir y Combinar (Opcional)
Si la validación muestra desviaciones pequeñas, corregir último usuario:
```
POST /corregir/suma_poruno_y_combinar
Request: {"directorio": "responses", "year": 2027}
Output: MODIFICADO: ES...SE_8760_poruno_2027.txt (coeficientes ajustados)
        NUEVO: todos_usuarios_8760_poruno_2027.txt (combinado)
        JSON con resultado y validación final
```

---

## ⚙️ VALIDACIONES DEL SISTEMA

### En Generación (generate_poruno_8760_batch)
- ✅ Directorio existe y es accesible
- ✅ Archivos poruno weekday/weekend presentes
- ✅ `cups_list.csv` existe y es válido
- ✅ Formato CSV correcto (12 meses, 24 horas)
- ✅ CUPS en cups_list contiene ID de archivo
- ✅ 8760 horas exactas sin 29 febrero

### En Validación (validar_suma_poruno_8760)
- ✅ Archivos 8760 existen y son válidos
- ✅ Formato TXT correcto (CUPS;hora;coeficiente)
- ✅ Horas en rango 1-8760
- ✅ Coeficientes son flotantes válidos
- ✅ CUPS consistente dentro de archivo
- ✅ Calcula desviaciones exactas

### En Corrección (corregir_y_combinar_poruno_8760)
- ✅ Al menos 2 usuarios presentes
- ✅ Ajuste por hora en rango `[-0.0001, 0.0001]`
- ✅ Si ajuste fuera de rango: **ERROR, no modifica nada**
- ✅ Verificación final: suma = 1 para todas las horas
- ✅ Fichero combinado contiene todos los usuarios ordenados

---

## 💾 ARCHIVOS GENERADOS

| Proceso | Archivo de Salida | Descripción |
|---------|------------------|-------------|
| Generación 8760 | `{CUPS}_8760_poruno_{year}.txt` | Perfil anual individual |
| Validación | `validacion_suma_poruno_{year}.txt` | Diferencias con 1 por hora |
| Corrección | `todos_usuarios_8760_poruno_{year}.txt` | Combinado de todos usuarios |
| Corrección | `{CUPS_ultimo}_8760_poruno_{year}.txt` | **MODIFICADO** con ajustes |

---

## 🔄 PRÓXIMAS MEJORAS POTENCIALES

1. Normalización automática proporcional de coeficientes
2. API de consulta por usuario/hora individual
3. Exportación a JSON/Parquet
4. Dashboard de visualización de perfiles
5. Comparación interanual automática
6. Integración con datos reales de consumo
7. Logging detallado de todas las operaciones
8. Tests unitarios y de integración

---

## 📝 NOTAS IMPORTANTES

- **Modularidad**: Lógica separada en `perfil_diario_v9.py`, endpoints en `api36.py`
- **Tolerancia numérica**: Usar 1e-6 para comparaciones de igualdad aproximada
- **Rango crítico**: Validación de corrección usa `[-0.0001, 0.0001]`
- **Orden alfabético**: Identificación de "último usuario" por fichero ordenado
- **Combinado único**: Un solo fichero para todos los usuarios evita procesamiento múltiple

---

## 🚀 CÓMO CONTINUAR DESARROLLANDO

1. Este prompt contiene toda la funcionalidad actual
2. Referencia a `perfil_diario_v9.py` para lógica
3. Referencia a `api36.py` para endpoints
4. Usar este documento para nuevas sesiones y nuevas funcionalidades
5. Actualizar este prompt cuando se añadan nuevas características

