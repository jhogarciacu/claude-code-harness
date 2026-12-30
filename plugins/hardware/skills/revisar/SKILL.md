---
name: revisar
description: Revisa una placa de KiCad contra una lista por riesgo antes de fabricarla o de darla por buena. Crea la ficha de la placa (Docs/placa.md) si falta, corre ERC y DRC, da a cada punto un estado con su evidencia y una severidad S0–S4, y escribe un informe que el responsable aprueba. Úsalo cuando el usuario escriba /hardware:revisar o pida revisar o auditar una placa, un esquemático o un PCB, saber si está lista para fabricar, o qué normas le aplican.
---

# /hardware:revisar: revisión de la placa por riesgo

Responde siempre en español. Aquí solo se **revisa**: no cambies el esquemático, el PCB ni las reglas. Lo único que se escribe es la ficha y el informe.

**Evaluado no es certificado.** Nunca digas que la placa "cumple" una norma, ni que es conforme con CE, FCC, UL o IPC. Se dice qué se evaluó, con qué evidencia y qué falta.

## 1. Ficha de la placa
1. Busca `Docs/placa.md` en el proyecto. Si no existe, créala a partir de [ficha.md](ficha.md).
2. Llena solo lo que esté en el proyecto (esquemático, PCB, `Docs/`, datasheets) y anota de dónde salió. Un nombre de red como `+5V` es una pista, no un dato: confírmalo.
3. Lo demás queda en `pendiente`. **No lo inventes ni lo supongas**: pregúntalo junto, en una sola vez, empezando por tensiones, conexión a la red eléctrica, corrientes y uso. Si no hay respuesta, sigue con la revisión: lo que dependa de esos datos sale `NOT_VERIFIABLE`.

## 2. Qué bloques aplican
Lee [lista.md](lista.md). El bloque **Base** va siempre. Los demás se activan con la ficha. Un bloque descartado se anota con su razón; si la ficha no permite descartarlo, no se descarta: sus puntos salen `NOT_VERIFIABLE`. Lee también el informe anterior de `Docs/revisiones/`, si hay: sus hallazgos abiertos se vuelven a comprobar.

Si el usuario pregunta qué normas aplican, o hay que citar una, usa [normas.md](normas.md). No cites cláusulas, tablas ni límites que no tengas delante: di qué norma habría que consultar.

## 3. Revisar
- Trabaja sobre una **copia del proyecto en una carpeta temporal**: `kicad-cli` deja archivos locales (`.kicad_prl`) al correr el DRC. Ahí corre ERC y DRC con los comandos del `CLAUDE.md` del proyecto (o los de las reglas de la capa) y deja los informes. Si `kicad-cli` no está, esos puntos salen `NOT_VERIFIABLE`.
- **Chequeos desactivados:** están en `ignored_checks` de los JSON del ERC y del DRC, que no los cuentan como violaciones. Varios vienen apagados de fábrica: para separarlos, repite ERC y DRC en otra copia **sin el `.kicad_pro`** y usa solo su `ignored_checks`. Lo que no esté en esa segunda lista lo apagó el proyecto y pide justificación. Lo de fábrica se lista, pero no es un hallazgo. Las exclusiones se leen del `.kicad_pro`.
- Lee el esquemático y el PCB por sus archivos o con exportaciones de `kicad-cli` (netlist, BOM, posiciones, estadísticas), también en la copia.
- El ancho de pista por corriente se calcula con el script de `/hardware:reglas`, no de memoria.
- **Cada punto de los bloques activos aparece una sola vez y con un solo estado**, el peor de los que le tocan (`FAIL`, luego `NOT_VERIFIABLE`, luego `REVIEW_REQUIRED`, luego `PASS`). Un punto comprobado a medias no va en la tabla de `PASS`: lo que sí se comprobó se cuenta en la evidencia de su hallazgo.
- Los estados:

| Estado | Cuándo |
|---|---|
| `PASS` | Se comprobó y hay evidencia: archivo y objeto, comando con su resultado, o documento con su sección |
| `FAIL` | Se demostró el incumplimiento |
| `REVIEW_REQUIRED` | Hay datos, pero hace falta el juicio de una persona |
| `NOT_VERIFIABLE` | Falta un dato, un documento o una medición. Di cuál |
| `NOT_APPLICABLE` | No aplica, con la razón |
| `WAIVED` | Excepción aprobada por el responsable, con motivo y riesgo, escrita en la ficha. **Nunca la pones por tu cuenta** |

- Sin evidencia no hay `PASS`. "No vi problemas" es `REVIEW_REQUIRED`. ERC y DRC en verde solo dan `PASS` a los puntos de ERC y DRC.
- Todo `FAIL`, `REVIEW_REQUIRED` y `NOT_VERIFIABLE` es un hallazgo abierto y lleva severidad, según lo que pasaría si el problema es real:

| Severidad | Consecuencia | Qué hace |
|---|---|---|
| S0 | Choque eléctrico, incendio, aislamiento inadecuado, daño a personas | Bloquea |
| S1 | La placa no funciona o se daña: corriente insuficiente, huella equivocada, corto probable | Bloquea, salvo excepción del responsable |
| S2 | Falla de fabricación, de prueba o de confiabilidad | Se corrige o el responsable acepta la excepción |
| S3 | Serigrafía, documentación, mantenimiento | Se anota |
| S4 | Mejora opcional | Se informa |

- **La severidad de la lista solo se baja con un dato confirmado en la ficha**, citándolo. Si ese dato está en `pendiente`, se queda como está. Un S0 no lo bajas tú. Subirla sí puedes, diciendo por qué.
- Un S0 no admite `WAIVED`: se corrige, o lo cierra la evidencia de un profesional competente.
- Las excepciones y los juicios del responsable se leen de la sección "Decisiones del responsable" de la ficha. Un `REVIEW_REQUIRED` con su juicio escrito ahí pasa a `PASS` o `FAIL`, y se cita. Si la placa cambió en lo que esa decisión cubre, hay que volver a preguntarla. Un permiso general ("apruébala") no es una excepción: hace falta el punto, el motivo y el riesgo.
- Con red eléctrica, tensión peligrosa, uso médico, automotriz o de seguridad, di que hace falta un profesional competente, aunque no haya hallazgos.

## 4. Informe
Escribe `Docs/revisiones/placa-<commit corto>.md`. Si el esquemático, el PCB, sus librerías o sus reglas tienen cambios sin commit, agrega `-sin-commit` al nombre y dilo en el informe (la ficha y los informes no cuentan). Si ya existe, pregunta antes de reemplazarlo.

```
# Revisión de la placa <nombre>
- Commit, fecha, KiCad, versión del plugin hardware
- **Dictamen: BLOQUEADA** o **PENDIENTE DE APROBACIÓN DEL RESPONSABLE**
- Bloques revisados y bloques descartados (con su razón)

## Hallazgos abiertos
| ID (HZ-01…) | Punto | Severidad | Estado | Dónde | Evidencia o dato que falta | Qué hacer |

## Puntos en PASS
| Punto | Evidencia |

## No aplica y excepciones

## Chequeos de KiCad desactivados o excluidos
Los que apagó el proyecto, con su justificación o "sin justificar". Los de fábrica, en una línea.

## No verificado en placa
Lo que solo se comprueba con mediciones.

## Aprobación
- Responsable: ____  Fecha: ____
```

- **Antes del dictamen, cuenta los puntos** de cada bloque activo en la lista y en el informe. Tienen que ser los mismos; escribe el conteo en el informe.
- **BLOQUEADA** si queda abierto algún S0 o S1, también cuando es por falta de datos. En cualquier otro caso, **PENDIENTE DE APROBACIÓN DEL RESPONSABLE**. No hay un tercer dictamen: Claude no aprueba, y la firma queda en blanco.
- Los hallazgos van de S0 a S4. Los puntos de un mismo dato faltante se juntan en un hallazgo que los nombra a todos, con la severidad más alta y el estado de cada uno.

## 5. Cierre
En pocas líneas: dictamen, cuántos hallazgos hay por severidad, los que bloquean y qué dato o decisión necesitas. Recuerda que `/hardware:fabricar` **no comprueba** esta revisión: respetar el dictamen depende del responsable. No corrijas nada sin una tarea aprobada.
