---
name: iniciar
description: "Arranque guiado de un proyecto con el arnés: define con el usuario el Norte (qué es, para quién, qué no es, cómo se sabe que salió bien), el alcance, los requisitos y las capas, y crea el esqueleto (Docs/contexto.md, requisitos, plan, pruebas, decisiones, investigación, CLAUDE.md y .gitignore) sin sobrescribir nada. Úsalo cuando el usuario escriba /arnes:iniciar, acepte arrancar el proyecto cuando el arnés lo ofrece, o pida definir o arrancar un proyecto nuevo."
---

# /arnes:iniciar: arranque guiado del proyecto

Responde siempre en español. `ARNES` significa `python3 "<carpeta de este skill>/../capas/arnes.py"`: el script está en la carpeta hermana `capas`. Ejecútalo desde la carpeta raíz del proyecto.

**Todo archivo lo escribe `arnes.py`.** No crees ni edites a mano `Docs/`, `CLAUDE.md`, `.gitignore` ni `.claude/settings.json`. Si `ARNES estado` termina con error (`✗`), muestra el mensaje tal cual y **detente**.

El objetivo es un **Norte firme**: corto, concreto y verificable. No inventes datos del usuario ni de su cliente: lo que no dijo queda como pendiente (`...`), no se rellena con suposiciones.

## 1. Estado
Ejecuta `ARNES estado`.
- Si **ya existe `Docs/contexto.md`**, el proyecto ya arrancó: dilo, ofrece revisar su Norte con el usuario y **detente**. Cambiar el contexto es otra conversación y necesita su OK.
- Si existe `Docs/vision.md` (esqueleto anterior), léelo: su contenido es material para el borrador. Al final, `arnes.py` avisará que se puede borrar; bórralo solo si el usuario lo dice.
- Si el proyecto ya tiene código o `README`, léelo por encima para no preguntar lo que ya está escrito.

## 2. ¿Lo tiene claro?
Haz **una** pregunta (AskUserQuestion, selección única):
- **Lo tengo claro**: "Te cuento el proyecto y tú lo ordenas."
- **No lo tengo claro**: "Ayúdame a definirlo paso a paso."
- **Ahora no**: no hagas nada más y atiende lo que pida.

## 3a. "Lo tengo claro"
Pídele que cuente el proyecto en un mensaje, como le salga. Repártelo en los campos del borrador (sección 6) y después pregunta **solo lo que falta o es ambiguo**, en pocas preguntas agrupadas. Siempre hace falta saber:
- el **tipo**: para un cliente, producto para vender o propio;
- los cuatro campos del **Norte**: para quién, qué problema resuelve, qué **no** es y cuándo sale bien.

## 3b. "No lo tengo claro"
Defínelo por etapas, **una a la vez**, proponiendo opciones a partir de lo que ya dijo (no preguntas en blanco):
1. **Problema:** qué pasa hoy, a quién le duele, cómo se resuelve hoy.
2. **Usuario:** quién lo usa, quién paga, quién decide.
3. **Valor:** por qué esto y no la alternativa de hoy.
4. **Alcance:** qué entra en la primera versión y qué **no** (lo segundo es la defensa contra el desvío).
5. **Restricciones:** presupuesto, plazos, hardware disponible, normas, tecnología obligada.
6. **Éxito:** criterios medibles (E-01…), con cómo se miden y la meta.

En cada etapa resume en una línea lo acordado antes de pasar a la siguiente. Si algo choca con lo anterior, dilo. Cuando el Norte se pueda escribir en cuatro líneas concretas, sigue.

## 4. Requisitos, fases y capas
- **Requisitos** (R-01…): sácalos de los criterios de éxito y del alcance; cada uno con tipo, prioridad, origen (`E-01`, alcance o `A-01` del cliente) y **cómo se verifica**. Un requisito sin verificación no está listo: pregunta cómo se comprobaría.
- **Preguntas abiertas:** lo que todavía no se sabe y hace falta (un componente por elegir, una norma por confirmar, los límites de una API, una medida por tomar) va en `preguntas`, con qué bloquea y cómo se resuelve. No lo respondas de memoria ni lo escondas en un requisito. Los documentos que el usuario ya tiene (datasheet, norma, contrato) van en `fuentes`, con su versión; si no sabe la versión, queda pendiente.
- **Fases:** dos o tres, cada una con un hito comprobable y los requisitos que cubre.
- **Capas:** recomienda las que el proyecto necesita, en una línea cada una, y deja que el usuario decida: `firmware` (código de microcontrolador), `hardware` (esquemático y PCB en KiCad), `software` (programas de host, servicios, optimización), `ia` (modelos, MCP, evals) o `sistema` (todas, más el contrato entre capas). Ninguna capa también vale.
- **Cliente:** solo roles ("jefe de operaciones"), nunca nombres de personas, correos ni teléfonos. `arnes.py` rechaza correos y teléfonos en todo el borrador; los nombres no los puede detectar: es tu responsabilidad.

## 5. Borrador, validación y escritura
1. Crea un archivo temporal con `mktemp --suffix=.json` (fuera del proyecto) y escribe ahí el borrador (sección 6). Puede llevar datos del cliente: **bórralo siempre al terminar**, también si no hay OK o el usuario cancela.
2. Ejecuta `ARNES iniciar --datos <archivo>`. **No escribe nada:** valida y muestra qué crearía y qué queda pendiente.
   - Si termina con `✗ el borrador tiene problemas`, son errores **tuyos al armar el JSON**: corrígelos y repite. Si falta un dato del usuario, pregúntaselo.
3. Muestra el borrador al usuario de forma legible: el **Norte** completo, el alcance (entra y no entra), los requisitos, las preguntas abiertas y las capas, más la lista de pendientes. Pide el OK explícito.
4. Con el OK, ejecuta `ARNES iniciar --datos <archivo> --escribir` y muestra el resultado. Borra el archivo temporal.
   - Si informa `Ya existía (no se tocó)`, dilo: esos archivos no recibieron el borrador.
   - Si informa líneas `Falta:` (secciones de capa o líneas de `.gitignore` que les faltan a archivos que ya existían), pregunta si se agregan; solo con el OK ejecuta `ARNES completar <capas activas>`.

## 6. Formato del borrador
Obligatorio: `nombre`, `descripcion` (una línea), `tipo` (`cliente`, `producto` o `propio`) y los cuatro campos de `norte`. Lo demás es opcional; lo que falte queda como `...` y se informa como pendiente. `cliente` solo va con tipo `cliente` y `producto` solo con tipo `producto`. Las referencias (`E-01`, `R-01`, `A-01`, `H-01`) tienen que existir en el mismo borrador; los IDs los numera `arnes.py` en el orden de las listas.

```json
{
  "nombre": "Riego",
  "descripcion": "Controlador de riego por humedad del suelo",
  "tipo": "propio",
  "norte": {"para_quien": "...", "problema": "...", "no_es": "...", "sale_bien_si": "..."},
  "capas": ["firmware", "hardware"],
  "problema": "texto", "usuarios": "texto", "propuesta_valor": "texto",
  "alcance": {"entra": ["..."], "no_entra": ["..."]},
  "restricciones": ["..."], "principios": ["..."],
  "criterios_exito": [{"criterio": "...", "como_se_mide": "...", "meta": "..."}],
  "requisitos": [{"requisito": "...", "tipo": "Funcional|No funcional|Restricción",
                  "prioridad": "Debe|Debería|Puede", "origen": "E-01", "verificacion": "..."}],
  "fases": [{"objetivo": "...", "hito": "...", "requisitos": ["R-01"]}],
  "fuentes": [{"documento": "...", "version": "...", "seccion": "...", "para_que": "..."}],
  "preguntas": [{"pregunta": "...", "bloquea": "R-01", "como_se_resuelve": "..."}],
  "cliente": {"cliente": "...", "aprueba": "rol", "alcance_contratado": "...", "fechas": "...",
              "entregables": [{"entregable": "...", "fecha": "...", "aceptacion": "A-01"}],
              "aceptacion": [{"criterio": "...", "verificacion": "..."}]},
  "producto": {"mercado": "...", "quien_paga": "...", "modelo_ingresos": "...", "competencia": "...",
               "canal": "...", "hipotesis": [{"hipotesis": "...", "como_se_valida": "..."}]}
}
```

## 7. Cierre
Resumen corto:
- archivos creados y pendientes que quedaron en `...`;
- capas activas; si cambiaron: **"Abre una conversación nueva para que las capas carguen."**
- preguntas abiertas que bloquean la primera fase, si las hay (están en `Docs/investigacion.md`);
- siguiente paso: llenar los **Comandos** del `CLAUDE.md` (compilar, pruebas, lint) y los niveles de `Docs/pruebas.md`, y planear la primera tarea en `Docs/plan.md` citando su requisito.
