# Sistema de Recompensas — Laboratorio 8 (CS3081)

Sistema dirigido por eventos para un programa de lealtad de restaurante.

## Enlaces

- **Repositorio GitHub:** https://github.com/gianw-k/IngSoftware-Laboratorio8
- **Análisis SonarQube:** https://sonarqube.ingsoftware.lat/dashboard?id=Gian_Aedo_t1&codeScope=overall

## Arquitectura

El negocio necesita procesar muchas cenas sin que un servicio lento (como el
envío de notificaciones) frene el registro de las transacciones, y a la vez la
lógica de cálculo de puntos debe poder cambiar sin reescribir la conexión al
broker. Por eso se eligió un enfoque **dirigido por eventos** combinado con el
patrón **Hexagonal (puertos y adaptadores)**.

- **Dirigido por eventos:** el restaurante publica la cena como un mensaje en el
  broker; el microservicio de recompensas la consume de forma asíncrona. Si el
  consumidor está ocupado, los mensajes esperan en la cola sin perder datos.
- **Hexagonal:** el dominio (reglas de negocio) queda aislado de los detalles
  técnicos (RabbitMQ, persistencia). Cambiar de broker o de almacenamiento solo
  toca el adaptador correspondiente, nunca la lógica de negocio.

El proyecto se organiza en tres capas con dependencias **hacia adentro**:

```
infrastructure  -->  application  -->  domain
   (adaptadores)     (casos de uso)    (reglas puras)
```

| Capa | Paquete | Contenido | Depende de |
|------|---------|-----------|------------|
| Dominio | `rewards.domain` | `Money`, `CardNumber`, `Transaction`, `Reward`, `RewardAccount`, `RewardPolicy`, excepciones | Nada (Python puro) |
| Aplicación | `rewards.application` | `ProcessTransaction`, DTOs, puertos (interfaces abstractas) | Solo `domain` |
| Infraestructura | `rewards.infrastructure` | Adaptadores RabbitMQ, serialización, repos/notificador en memoria, `BrokerConfig` | `application` + `pika` |
| Composición | `producer_main`, `consumer_main` | Puntos de entrada que ensamblan todo | Todas |

Propiedades que esto garantiza:

| Atributo | Cómo se cumple |
|----------|----------------|
| Alta cohesión | Cada módulo tiene una sola responsabilidad |
| Bajo acoplamiento | El dominio no conoce RabbitMQ; los adaptadores se inyectan |
| Modularidad | Capas independientes, intercambiables por sus interfaces |
| Testabilidad | La lógica se prueba con dobles en memoria, sin broker real |

`pika` queda confinado a la infraestructura: el dominio y la aplicación no saben
que existe RabbitMQ, así que migrar a otro broker solo afecta a un adaptador.

## Diagrama de casos de uso

Fuente PlantUML: [`docs/use_case.puml`](docs/use_case.puml).

```mermaid
graph LR
    Rest([Restaurante]) --> UC1[Registrar cena]
    UC1 -.include.-> UC2[Publicar transaccion]
    Rewards([Sistema de Recompensas]) --> UC3[Consumir transaccion]
    UC3 -.include.-> UC4[Calcular recompensa]
    UC4 -.include.-> UC5[Actualizar cuenta]
    UC5 -.extend.-> UC6[Notificar al cliente]
    UC6 --> Cliente([Cliente])
```

## Explicación del diagrama

- **Actores:** el *Restaurante* origina las transacciones; el *Sistema de
  Recompensas* es el microservicio que las procesa; el *Cliente* recibe la
  notificación final.
- **Registrar cena** *(include)* **Publicar transacción:** registrar una cena
  siempre implica publicar el mensaje en el broker.
- **Consumir transacción** *(include)* **Calcular recompensa** *(include)*
  **Actualizar cuenta:** consumir un mensaje obliga a calcular puntos/cashback y
  luego a acreditarlos en la cuenta del cliente.
- **Actualizar cuenta** *(extend)* **Notificar al cliente:** la notificación es
  un paso opcional que extiende el flujo cuando hay un notificador configurado.

## Mensajería

1. El restaurante registra una cena: monto, número de tarjeta, código de
   restaurante y timestamp.
2. El **productor** serializa esos datos a JSON (`TransactionMessage`) y los
   publica en la cola de RabbitMQ (mensajes `durable`, entrega garantizada).
3. El **microservicio de recompensas** (consumidor) recibe el mensaje, lo
   convierte al dominio y ejecuta `ProcessTransaction`.
4. Se calcula la recompensa (puntos + cashback), se actualiza la cuenta del
   cliente y, opcionalmente, se publica una notificación.

Las credenciales del broker **no están en el código**: se leen de variables de
entorno `RABBITMQ_*` mediante `python-dotenv`. Plantilla en
[`.env.example`](.env.example); el archivo real `.env` no se versiona.

## Reglas de recompensa

El cálculo vive en [`RewardPolicy`](src/rewards/domain/reward_policy.py) y es
configurable. Por defecto:

| Parámetro | Valor | Significado |
|-----------|-------|-------------|
| `points_per_unit` | `1` | 1 punto por cada unidad monetaria gastada |
| `bonus_threshold` | `100` | a partir de este monto se aplica el bono |
| `bonus_points` | `50` | puntos extra cuando el monto alcanza el umbral |
| `cashback_rate` | `0.02` | 2 % del monto devuelto como cashback |

Fórmula:

```
puntos   = piso(monto) × points_per_unit + (bonus_points si monto ≥ bonus_threshold)
cashback = monto × cashback_rate          (redondeado hacia abajo a 2 decimales)
```

Ejemplo con una cena de **120.50**:

- puntos base: `piso(120.50) × 1 = 120`
- bono: `120.50 ≥ 100` → `+50`
- **total: 170 puntos**
- cashback: `120.50 × 0.02 = 2.41`

Cada tarjeta tiene su propia cuenta: las cenas repetidas con la misma tarjeta
**acumulan** puntos y cashback; tarjetas distintas mantienen cuentas separadas.
Para cambiar las reglas basta con ajustar los cuatro parámetros de
`RewardPolicy`.

## Cómo ejecutar

Instalación:

```bash
python -m venv env
./env/bin/pip install -r requirements.txt
cp .env.example .env        # completar credenciales reales del broker
```

Consumidor (microservicio de recompensas):

```bash
python src/rewards/consumer_main.py
```

Productor (registrar una cena y publicarla):

```bash
python src/rewards/producer_main.py 120.50 4111111111111111 R-001
```

## SonarQube y pruebas

Pruebas con cobertura (genera `coverage.xml`):

```bash
pytest
```

```bash
sonar-scanner
```

Configuración en [`sonar-project.properties`](sonar-project.properties):
`sonar.sources=src`, `sonar.tests=tests`,
`sonar.python.coverage.reportPaths=coverage.xml`.

## Evidencia

### Ejecución de pruebas automatizadas

![alt text](docs/tests.png)

### Análisis en SonarQube

![alt text](docs/sonar.png)!