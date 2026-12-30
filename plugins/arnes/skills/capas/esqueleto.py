"""Esqueleto de proyecto del arnés: valida el borrador de /arnes:iniciar y calcula el texto de cada marcador.

Las plantillas de `plantillas/docs/` y `plantillas/fragmentos/` usan marcadores `$nombre`. `preparar` las
llena con `valores_por_defecto` (los "..." de siempre) e `iniciar` con `valores_de_borrador`, así hay una
sola forma de llenarlas.

El borrador es un JSON que arma Claude con lo que contó el responsable. Obligatorio: `nombre`,
`descripcion`, `tipo` y los cuatro campos de `norte`. Lo demás es opcional: lo que falte queda como "..."
y se informa como pendiente. Claves desconocidas, tipos equivocados y referencias a IDs que no existen
(E-xx, A-xx, H-xx, R-xx) son error, para que un borrador mal armado no llegue a los archivos.

Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import re

TIPOS = {
    "cliente": "Para un cliente",
    "producto": "Producto para vender",
    "propio": "Propio, en construcción",
}
TIPOS_REQUISITO = ("Funcional", "No funcional", "Restricción")
PRIORIDADES = ("Debe", "Debería", "Puede")
FALTA = "..."

NORTE = {
    "para_quien": "Para quién",
    "problema": "Problema que resuelve",
    "no_es": "Qué NO es",
    "sale_bien_si": "Sale bien si",
}
# Campos opcionales: clave -> (tipo, etiqueta para "pendiente"). "texto", "lista" (de textos), una tabla
# (tupla con las columnas de cada fila) u "objeto" (se valida aparte, con su propio esquema).
OPCIONALES = {
    "capas": ("lista", "Capas"),
    "problema": ("texto", "Problema"),
    "usuarios": ("texto", "Usuarios"),
    "propuesta_valor": ("texto", "Propuesta de valor"),
    "alcance": ("objeto", "Alcance"),
    "restricciones": ("lista", "Restricciones"),
    "criterios_exito": (("criterio", "como_se_mide", "meta"), "Criterios de éxito"),
    "principios": ("lista", "Principios no negociables"),
    "requisitos": (("requisito", "tipo", "prioridad", "origen", "verificacion"), "Requisitos"),
    "fases": (("objetivo", "hito", "requisitos"), "Fases"),
    "fuentes": (("documento", "version", "seccion", "para_que"), "Fuentes"),
    "preguntas": (("pregunta", "bloquea", "como_se_resuelve"), "Preguntas abiertas"),
    "cliente": ("objeto", "Cliente"),
    "producto": ("objeto", "Producto y mercado"),
}
# Si faltan no son un pendiente: las capas pueden ser ninguna, y la investigación empieza vacía.
SIN_PENDIENTE = {"capas", "fuentes", "preguntas"}
ALCANCE = {"entra": "Alcance: entra", "no_entra": "Alcance: no entra"}
CLIENTE = {
    "cliente": ("texto", "Cliente"),
    "aprueba": ("texto", "Cliente: quién aprueba"),
    "alcance_contratado": ("texto", "Cliente: alcance contratado"),
    "fechas": ("texto", "Cliente: fechas acordadas"),
    "entregables": (("entregable", "fecha", "aceptacion"), "Cliente: entregables"),
    "aceptacion": (("criterio", "verificacion"), "Cliente: criterios de aceptación"),
}
PRODUCTO = {
    "mercado": ("texto", "Producto: mercado"),
    "quien_paga": ("texto", "Producto: quién paga"),
    "modelo_ingresos": ("texto", "Producto: modelo de ingresos y precio"),
    "competencia": ("texto", "Producto: competencia"),
    "canal": ("texto", "Producto: canal de venta"),
    "hipotesis": (("hipotesis", "como_se_valida"), "Producto: hipótesis por validar"),
}
_CORREO = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
# Teléfono: 9 o más dígitos seguidos o separados por espacio, punto, guion o paréntesis (una fecha ISO tiene 8).
_TELEFONO = re.compile(r"(?<![\w-])\+?\d(?:[\s().-]?\d){8,}(?![\w-])")
_FECHA_ISO = re.compile(r"\b(?:19|20)\d\d-\d\d-\d\d\b")
_ENLACE = re.compile(r"https?://\S+")
_REFERENCIA = re.compile(r"\b([EAHR])-(\d+)\b")


class BorradorInvalido(Exception):
    """El borrador no se puede usar; el mensaje lista todos los problemas."""


# --------------------------------------------------------------------------- texto


def _linea(texto: str | None) -> str:
    return " ".join((texto or "").split())


def _celda(texto: str | None) -> str:
    return _linea(texto).replace("|", "\\|") or FALTA


def _lista_md(items: list[str]) -> str:
    return "\n".join(f"- {_linea(x)}" for x in items) or f"- {FALTA}"


def _fila(*celdas: str) -> str:
    return "| " + " | ".join(_celda(c) for c in celdas) + " |"


def _id(letra: str, n: int) -> str:
    return f"{letra}-{n:02d}"


# --------------------------------------------------------------------------- validación


def _comprobar(valor, forma, donde: str, errores: list[str]):
    """Devuelve el valor limpio según su forma, o None si estaba vacío. Anota los errores."""
    if forma == "texto":
        if not isinstance(valor, str):
            errores.append(f"{donde}: debe ser texto")
            return None
        return valor.strip() or None
    if forma == "lista":
        if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
            errores.append(f"{donde}: debe ser una lista de textos")
            return None
        limpia = [x.strip() for x in valor if x.strip()]
        return limpia or None
    # Tabla: lista de objetos con esas columnas (todas texto, salvo "requisitos" de una fase, que es lista).
    if not isinstance(valor, list) or not all(isinstance(x, dict) for x in valor):
        errores.append(f"{donde}: debe ser una lista de objetos con {', '.join(forma)}")
        return None
    filas = []
    for i, fila in enumerate(valor, 1):
        sobran = set(fila) - set(forma)
        if sobran:
            errores.append(f"{donde} #{i}: claves desconocidas: {', '.join(sorted(sobran))}")
        limpia = {}
        for columna in forma:
            sub = "lista" if columna == "requisitos" else "texto"
            limpia[columna] = _comprobar(
                fila.get(columna, "" if sub == "texto" else []), sub, f"{donde} #{i}.{columna}", errores
            )
        if any(limpia.values()):
            filas.append(limpia)
    return filas or None


def _objeto(valor, esquema: dict, donde: str, errores: list[str]) -> dict:
    if not isinstance(valor, dict):
        errores.append(f"{donde}: debe ser un objeto")
        return {}
    sobran = set(valor) - set(esquema)
    if sobran:
        errores.append(f"{donde}: claves desconocidas: {', '.join(sorted(sobran))}")
    return {
        clave: _comprobar(valor[clave], forma, f"{donde}.{clave}", errores)
        for clave, (forma, _) in esquema.items()
        if clave in valor
    }


def validar(datos) -> tuple[dict, list[str]]:
    """(borrador limpio, pendientes). Lanza BorradorInvalido con todos los problemas juntos."""
    errores: list[str] = []
    if not isinstance(datos, dict):
        raise BorradorInvalido("el borrador debe ser un objeto JSON")
    permitidas = {"nombre", "descripcion", "tipo", "norte", *OPCIONALES}
    sobran = set(datos) - permitidas
    if sobran:
        errores.append(f"claves desconocidas: {', '.join(sorted(sobran))}")

    b: dict = {}
    for clave in ("nombre", "descripcion"):
        b[clave] = _comprobar(datos.get(clave, ""), "texto", clave, errores)
        if not b[clave] and not any(e.startswith(clave) for e in errores):
            errores.append(f"{clave}: obligatorio")
    tipo = datos.get("tipo")
    if not isinstance(tipo, str) or tipo not in TIPOS:
        errores.append(f"tipo: debe ser uno de {', '.join(TIPOS)}")
    b["tipo"] = tipo
    norte = _objeto(datos.get("norte", {}), {k: ("texto", v) for k, v in NORTE.items()}, "norte", errores)
    for clave, etiqueta in NORTE.items():
        if norte.get(clave) and not norte[clave].strip(".… "):  # "..." es la marca de "por llenar", no contenido
            norte[clave] = None
        if not norte.get(clave) and not any(e.startswith(f"norte.{clave}") for e in errores):
            errores.append(f"norte.{clave} ({etiqueta}): obligatorio; el Norte tiene que quedar firme")
    b["norte"] = norte

    for clave, (forma, _) in OPCIONALES.items():
        if clave not in datos or forma == "objeto":
            continue
        b[clave] = _comprobar(datos[clave], forma, clave, errores)
    if "alcance" in datos:
        b["alcance"] = _objeto(datos["alcance"], {k: ("lista", v) for k, v in ALCANCE.items()}, "alcance", errores)
    for seccion, esquema, propio in (("cliente", CLIENTE, "cliente"), ("producto", PRODUCTO, "producto")):
        if seccion in datos:
            if tipo != propio:
                errores.append(f"{seccion}: solo va con tipo {propio}")
            b[seccion] = _objeto(datos[seccion], esquema, seccion, errores)

    _comprobar_datos_personales(datos, "", errores)
    for fila in b.get("requisitos") or []:
        if fila["tipo"] and fila["tipo"] not in TIPOS_REQUISITO:
            errores.append(f"requisitos: tipo «{fila['tipo']}» no es uno de {', '.join(TIPOS_REQUISITO)}")
        if fila["prioridad"] and fila["prioridad"] not in PRIORIDADES:
            errores.append(f"requisitos: prioridad «{fila['prioridad']}» no es una de {', '.join(PRIORIDADES)}")
    _comprobar_referencias(b, errores)
    if errores:
        raise BorradorInvalido("el borrador tiene problemas:\n  - " + "\n  - ".join(errores))
    return b, pendientes(b)


def _comprobar_datos_personales(valor, donde: str, errores: list[str]) -> None:
    """Correos y teléfonos en cualquier parte del borrador son error. Los nombres no se pueden detectar:
    eso queda a cargo de quien arma el borrador (roles, no personas)."""
    if isinstance(valor, dict):
        for clave, sub in valor.items():
            _comprobar_datos_personales(sub, f"{donde}.{clave}" if donde else str(clave), errores)
    elif isinstance(valor, list):
        for i, sub in enumerate(valor, 1):
            _comprobar_datos_personales(sub, f"{donde} #{i}", errores)
    elif isinstance(valor, str) and _parece_personal(valor, en_fuentes=donde.startswith("fuentes")):
        errores.append(f"{donde}: parece un correo o un teléfono; sin datos personales en el repo (usa el rol)")


def _parece_personal(texto: str, en_fuentes: bool) -> bool:
    """Un correo o un teléfono. Una fecha no lo es, ni el número dentro del enlace de una fuente."""
    if en_fuentes:
        texto = _ENLACE.sub(" · ", texto)
    return bool(_CORREO.search(texto) or _TELEFONO.search(_FECHA_ISO.sub("", texto)))


def _comprobar_referencias(b: dict, errores: list[str]) -> None:
    existen = {
        "E": len(b.get("criterios_exito") or []),
        "R": len(b.get("requisitos") or []),
        "A": len((b.get("cliente") or {}).get("aceptacion") or []),
        "H": len((b.get("producto") or {}).get("hipotesis") or []),
    }

    def revisar(texto: str, donde: str, solo: str | None = None) -> None:
        for letra, numero in _REFERENCIA.findall(texto or ""):
            if (solo and letra != solo) or not 1 <= int(numero) <= existen[letra]:
                errores.append(f"{donde}: {letra}-{numero} no existe en el borrador")

    for i, fila in enumerate(b.get("requisitos") or [], 1):
        revisar(fila["origen"], f"requisitos #{i}.origen")
    for i, fila in enumerate(b.get("fases") or [], 1):
        for ref in fila["requisitos"] or []:
            if not re.fullmatch(r"R-\d+", ref):
                errores.append(f"fases #{i}.requisitos: «{ref}» no es un ID de requisito (R-01…)")
            else:
                revisar(ref, f"fases #{i}.requisitos", "R")
    for i, fila in enumerate(b.get("preguntas") or [], 1):
        revisar(fila["bloquea"], f"preguntas #{i}.bloquea")
    for i, fila in enumerate((b.get("cliente") or {}).get("entregables") or [], 1):
        revisar(fila["aceptacion"], f"cliente.entregables #{i}.aceptacion")


def pendientes(b: dict) -> list[str]:
    """Etiquetas de lo opcional que quedó sin llenar (se informa; no es error)."""
    faltan = [
        etiqueta
        for clave, (forma, etiqueta) in OPCIONALES.items()
        if clave not in SIN_PENDIENTE and forma != "objeto" and not b.get(clave)
    ]
    alcance = b.get("alcance") or {}
    faltan += [etiqueta for clave, etiqueta in ALCANCE.items() if not alcance.get(clave)]
    for seccion, esquema in (("cliente", CLIENTE), ("producto", PRODUCTO)):
        if b["tipo"] == seccion:
            datos = b.get(seccion) or {}
            faltan += [etiqueta for clave, (_, etiqueta) in esquema.items() if not datos.get(clave)]
    return faltan


# --------------------------------------------------------------------------- valores


def valores_por_defecto(nombre: str, descripcion: str, capas: str) -> dict[str, str]:
    """Los marcadores de las plantillas como los deja `preparar`: por llenar."""
    return {
        "nombre": nombre,
        "descripcion": descripcion,
        "capas": capas,
        "tipo": FALTA,
        "para_quien": FALTA,
        "problema_corto": FALTA,
        "no_es": FALTA,
        "sale_bien_si": FALTA,
        "problema": "",
        "usuarios": "",
        "propuesta_valor": "",
        "entra": f"- {FALTA}",
        "no_entra": f"- {FALTA}",
        "restricciones": f"- {FALTA}",
        "principios": f"- {FALTA}",
        "criterios": _fila("E-01", "", "", ""),
        "seccion_tipo": "",
        "historial": "",
        "requisitos": _fila("R-01", "", "Funcional", "Debe", "E-01", "", "Pendiente"),
        "fases": _fila("F-1", "", "", "R-01"),
        "matriz": _fila("R-01", "", "Unitarias", "Pendiente"),
        "decisiones": "",
        "fuentes": _fila("F-01", "", "", "", ""),
        "preguntas": _fila("P-01", "", "", "", "Abierta"),
    }


def valores_de_borrador(b: dict, capas: str, fragmento, hoy: str) -> dict[str, str]:
    """Los marcadores llenos con el borrador validado. `fragmento(nombre, valores)` devuelve el texto de
    un fragmento (`contexto-cliente.md` o `contexto-producto.md`) ya llenado."""
    v = valores_por_defecto(b["nombre"], _linea(b["descripcion"]), capas)
    n = b["norte"]
    v.update(
        tipo=TIPOS[b["tipo"]],
        para_quien=_linea(n["para_quien"]),
        problema_corto=_linea(n["problema"]),
        no_es=_linea(n["no_es"]),
        sale_bien_si=_linea(n["sale_bien_si"]),
    )
    for clave in ("problema", "usuarios", "propuesta_valor"):
        v[clave] = (b.get(clave) or "").strip()
    alcance = b.get("alcance") or {}
    v["entra"] = _lista_md(alcance.get("entra") or [])
    v["no_entra"] = _lista_md(alcance.get("no_entra") or [])
    v["restricciones"] = _lista_md(b.get("restricciones") or [])
    v["principios"] = _lista_md(b.get("principios") or [])
    if b.get("criterios_exito"):
        v["criterios"] = "\n".join(
            _fila(_id("E", i), f["criterio"], f["como_se_mide"], f["meta"])
            for i, f in enumerate(b["criterios_exito"], 1)
        )
    requisitos = b.get("requisitos") or []
    if requisitos:
        v["requisitos"] = "\n".join(
            _fila(
                _id("R", i),
                r["requisito"],
                r["tipo"] or "",
                r["prioridad"] or "",
                r["origen"] or "",
                r["verificacion"] or "",
                "Pendiente",
            )
            for i, r in enumerate(requisitos, 1)
        )
        v["matriz"] = "\n".join(_fila(_id("R", i), "", "", "Pendiente") for i in range(1, len(requisitos) + 1))
    if b.get("fases"):
        v["fases"] = "\n".join(
            _fila(f"F-{i}", f["objetivo"] or "", f["hito"] or "", ", ".join(f["requisitos"] or []))
            for i, f in enumerate(b["fases"], 1)
        )
    if b.get("fuentes"):
        v["fuentes"] = "\n".join(
            _fila(_id("F", i), f["documento"], f["version"], f["seccion"], f["para_que"])
            for i, f in enumerate(b["fuentes"], 1)
        )
    if b.get("preguntas"):
        v["preguntas"] = "\n".join(
            _fila(_id("P", i), p["pregunta"], p["bloquea"], p["como_se_resuelve"], "Abierta")
            for i, p in enumerate(b["preguntas"], 1)
        )
    if b["tipo"] == "cliente":
        c = b.get("cliente") or {}
        entregables = c.get("entregables") or []
        aceptacion = c.get("aceptacion") or []
        v["seccion_tipo"] = "\n" + fragmento(
            "contexto-cliente.md",
            {
                "cliente": _linea(c.get("cliente") or FALTA),
                "aprueba": _linea(c.get("aprueba") or FALTA),
                "alcance_contratado": _linea(c.get("alcance_contratado") or FALTA),
                "fechas": _linea(c.get("fechas") or FALTA),
                "entregables": "\n".join(
                    _fila(_id("D", i), e["entregable"] or "", e["fecha"] or "", e["aceptacion"] or "")
                    for i, e in enumerate(entregables, 1)
                )
                or _fila("D-01", "", "", "A-01"),
                "aceptacion": "\n".join(
                    _fila(_id("A", i), a["criterio"] or "", a["verificacion"] or "")
                    for i, a in enumerate(aceptacion, 1)
                )
                or _fila("A-01", "", ""),
            },
        ).rstrip("\n")
    elif b["tipo"] == "producto":
        p = b.get("producto") or {}
        hipotesis = p.get("hipotesis") or []
        v["seccion_tipo"] = "\n" + fragmento(
            "contexto-producto.md",
            {
                **{
                    clave: _linea(p.get(clave) or FALTA)
                    for clave in ("mercado", "quien_paga", "modelo_ingresos", "competencia", "canal")
                },
                "hipotesis": "\n".join(
                    _fila(_id("H", i), h["hipotesis"] or "", h["como_se_valida"] or "", "Pendiente")
                    for i, h in enumerate(hipotesis, 1)
                )
                or _fila("H-01", "", "", "Pendiente"),
            },
        ).rstrip("\n")
    v["historial"] = _fila(hoy, "Contexto inicial", "Arranque con /arnes:iniciar")
    v["decisiones"] = _fila(
        hoy,
        f"Se crea el esqueleto del proyecto: {TIPOS[b['tipo']].lower()}, capas: {capas}",
        "Arranque con /arnes:iniciar",
    )
    return v
