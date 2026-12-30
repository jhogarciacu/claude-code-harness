# Lista de revisión por riesgo

Es un criterio de revisión del arnés, no una norma: sale de las reglas de la capa y de un borrador del responsable, y no se cita como fuente técnica. No trae límites: cada número sale del datasheet, del fabricante o del cálculo citado. La severidad es la habitual; cuándo se puede cambiar está en `SKILL.md`.

## Base (siempre)
| Punto | Qué se comprueba | Sev. |
|---|---|---|
| B-01 ERC | Sin violaciones, advertencias incluidas, o cada una justificada por escrito; igual con las exclusiones y los chequeos que apagó el proyecto (los que KiCad trae apagados de fábrica no cuentan). Si queda algo sin justificar, `FAIL` | S1 |
| B-02 DRC | Con paridad de esquemático. Mismo criterio que B-01: algo sin justificar es `FAIL`, haya o no reglas del fabricante. Sin violaciones pero sin esas reglas en el `.kicad_dru`, `NOT_VERIFIABLE`: nunca `PASS` | S1 |
| B-03 Límites de componentes | Tensión, corriente, potencia y temperatura dentro de las condiciones recomendadas del datasheet, con el margen del proyecto | S1 |
| B-04 Huellas | Número de parte exacto; pin 1, paso, pad expuesto y vista comparados con el dibujo mecánico; símbolo, huella y BOM coinciden | S1 |
| B-05 Ruta de corriente | Para cada riel de la ficha, la ruta **completa**: pistas, vías, pads, conectores y fusible. No basta la pista más ancha. Incluye pico y caída de tensión | S1 |
| B-06 Entrada de alimentación | Polaridad inversa, sobrecorriente, sobretensión y corriente de arranque: hay protección, o se justifica que no | S1 |
| B-07 Reguladores | Corriente, disipación, estabilidad y condensadores según el datasheet; secuencia si algún componente la pide | S1 |
| B-08 Desacople | Por cada pin de alimentación, valor y cercanía según el datasheet; retorno corto al plano | S2 |
| B-09 Retornos | Plano de referencia continuo bajo las señales rápidas; las corrientes de potencia no pasan por el retorno de las señales sensibles. No se separan tierras sin una razón | S2 |
| B-10 Pines de arranque, reset y buses | Pull-ups y pull-downs según el datasheet; ningún pin de entrada flotando | S1 |
| B-11 Borde y mecánica | Cobre al borde, tornillos, separadores y chasis sin riesgo de corto; agujeros y altura de componentes; sujeción de piezas pesadas si hay vibración | S1 |
| B-12 Capacidad del fabricante | Mínimos cargados y con fuente; lo que el fabricante no publica está anotado; clase IPC acordada con él, si se pidió | S2 |
| B-13 Ensamblaje | Fiduciales si se monta con máquina, polaridad visible, espacio para soldar e inspeccionar, pasta en pads térmicos | S2 |
| B-14 Prueba | Puntos de prueba en rieles y señales críticas; acceso a programación, reset y arranque | S2 |
| B-15 BOM | Fabricante y MPN; DNP marcado; alternativa para piezas de una sola fuente | S2 |
| B-16 Serigrafía | Nombre y revisión de la placa; conectores y tensiones identificados; nada sobre pads | S3 |
| B-17 Plan de prueba | Cómo se enciende y qué se mide la primera vez, con criterio de aceptación y fuente limitada en corriente | S2 |

## Tensión peligrosa y aislamiento
**Se activa** si algo de la placa se conecta a la red eléctrica (también por relé, optoacoplador o transformador), si la ficha pide aislamiento o si la ficha dice que la tensión más alta es peligrosa.

**Para descartarlo** hacen falta las tres respuestas en la ficha. Con alguna en `pendiente` no se descarta, aunque la placa parezca de baja tensión: un elevador puede sacar una tensión alta desde una batería. Una fuente externa cerrada no lo activa si la ficha trae su modelo y su certificado de aislamiento; sin eso, queda `NOT_VERIFIABLE`.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| A-01 Norma del producto | Está identificada, con su edición. Sin ella, los demás puntos no se pueden cerrar | S0 |
| A-02 Clearance y creepage | Valor requerido **dado por el responsable con su fuente**, según tensión, transitorios, contaminación, material y altitud. El mínimo del fabricante no es una distancia de seguridad | S0 |
| A-03 Barrera | Nada la cruza salvo componentes con aislamiento certificado; se revisan todas las capas, ranuras, tornillos y chasis | S0 |
| A-04 Protección | Fusible, varistor y tierra de protección según la norma del producto | S0 |
| A-05 Profesional competente | Revisión por un profesional antes de energizar | S0 |
| A-06 Energía almacenada | Los condensadores a tensión peligrosa se descargan al apagar (resistencia u otro camino), en el tiempo que pide la norma del producto | S0 |

## Baterías
**Se activa** si hay batería o supercondensador.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| L-01 Carga | Tensión, corriente y temperatura de carga según el datasheet de la celda | S0 |
| L-02 Protección | Sobrecarga, sobredescarga, cortocircuito e inversión | S0 |

## Motores y cargas inductivas
**Se activa** si hay motores, servos, relés o solenoides.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| M-01 Corriente de arranque y bloqueo | Driver, pistas, vías, conectores y fuente la soportan. La corriente nominal no basta | S1 |
| M-02 Energía inductiva | Hay camino para la energía al apagar (diodo, snubber o el propio driver) | S1 |
| M-03 Caída y ruido | Condensadores de reserva; el transitorio no reinicia el micro; retorno separado del de las señales | S2 |

## Térmica
**Se activa** si un componente disipa lo bastante para que su datasheet pida cobre, vías o disipador, o si el ambiente es exigente.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| TE-01 Temperatura de unión | Cálculo con pérdidas, resistencia térmica del datasheet y ambiente máximo | S1 |
| TE-02 Cobre y vías térmicas | Lo que pide el datasheet | S2 |

## Señales rápidas
**Se activa** con USB, Ethernet, HDMI, memorias en paralelo o de alta velocidad (no una EEPROM I2C) o cualquier interfaz cuyo datasheet pida impedancia o longitud.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| H-01 Impedancia | Geometría calculada con el stackup **confirmado por el fabricante** | S1 |
| H-02 Pares y longitudes | Solo donde lo pide el fabricante del chip; plano de referencia sin cortes | S2 |

## Radio y antenas
**Se activa** si hay un módulo o circuito de radio.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| RF-01 Zona libre de la antena | Dimensiones de la guía de hardware **del módulo exacto**, en todas las capas. No se usa una medida genérica | S1 |
| RF-02 Alimentación de RF | Impedancia, red de adaptación y plano según la guía | S1 |
| RF-03 Entorno | Carcasa, batería, tornillos y cables cerca de la antena | S2 |
| RF-04 Reglas de radio | Mercado de venta y reglas que aplican, por confirmar con un laboratorio | S2 |

## Conectores externos y EMC
**Se activa** si algún cable o conector sale del equipo, o si el producto se va a vender.

| Punto | Qué se comprueba | Sev. |
|---|---|---|
| EX-01 ESD | Protección en cada interfaz expuesta, junto al conector y con retorno corto | S2 |
| EX-02 Filtros y lazos | Convertidores conmutados con lazos cortos; filtrado a la entrada; chasis y blindajes | S2 |
| EX-03 Ensayos | Cuáles pide la norma del producto. La revisión del diseño no los sustituye | S2 |
