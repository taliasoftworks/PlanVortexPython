"""La biblioteca de ficheros (capa 2), con los diez metodos del recurso.

Aqui se fija el `multipart` entero, que es lo que no se puede improvisar: **el campo se llama
`file`** —el servidor lo lee con `uploadMulter.single("file")` y cualquier otro nombre llega como
"no se subio ningun fichero"—, y **el `content-type` de la parte decide que guarda el servidor**, no
el contenido ni la extension. Un `application/octet-stream` se lleva un error 805 con un JPEG
perfectamente valido dentro.

Las reglas del reintento de la § Trampa P5 —el `seek(0)`, el flujo que no se puede repetir— viven en
`test_files.py`, donde se prueban sin red.
"""

from __future__ import annotations

import inspect
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pytest
from pytest_httpx2 import HTTPXMock

from planvortex import FileError, PlanVortexConfigError
from planvortex.resources.uploads import AsyncUploadsResource
from tests.conftest import BASE_URL, ClienteDePrueba
from tests.contrato import cuerpo, partes_multipart, peticiones, query, ruta, unica

ORG = f"{BASE_URL}/organizations/org1"
FICHERO = {"_id": "up1", "name": "hogaza.jpg", "file_type": "image"}
OPENAPI = Path(__file__).resolve().parent.parent / "openapi" / "planvortex.openapi.json"
BYTES = b"\xff\xd8\xff\xe0 no es un jpeg de verdad, pero pesa"


def test_sube_desde_una_ruta_y_monta_el_multipart(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock, tmp_path: Path
) -> None:
    """El nombre sale de la ruta y el tipo de la extension. Y la libreria abre y cierra ella."""
    httpx_mock.add_response(url=f"{ORG}/uploads", method="POST", json={"upload": FICHERO})
    ruta_local = tmp_path / "hogaza.jpg"
    ruta_local.write_bytes(BYTES)

    assert cliente.esperar(cliente.pv.uploads.create("org1", ruta_local)) == FICHERO

    peticion = unica(httpx_mock)
    partes = partes_multipart(peticion)
    assert partes["file"] == BYTES
    assert b'filename="hogaza.jpg"' in partes["file:headers"]
    assert b"image/jpeg" in partes["file:headers"]
    assert ruta(peticion) == "/organizations/org1/uploads"


def test_sube_desde_bytes_con_su_nombre(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/uploads", method="POST", json={"upload": FICHERO})

    subido = cliente.esperar(cliente.pv.uploads.create("org1", BYTES, filename="hogaza.png"))

    assert subido == FICHERO
    assert b"image/png" in partes_multipart(unica(httpx_mock))["file:headers"]


def test_el_content_type_se_puede_imponer(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    """Para el nombre que no lleva extension o que miente. Es lo que decide `file_type` en el servidor."""
    httpx_mock.add_response(url=f"{ORG}/uploads", method="POST", json={"upload": FICHERO})

    cliente.esperar(cliente.pv.uploads.create("org1", BYTES, filename="descarga", content_type="image/jpeg"))

    assert b"image/jpeg" in partes_multipart(unica(httpx_mock))["file:headers"]


def test_un_nombre_sin_extension_conocida_no_llega_a_salir(cliente: ClienteDePrueba) -> None:
    """Antes que mandar un `octet-stream` que el servidor rechaza con un 805 poco explicativo."""
    with pytest.raises(PlanVortexConfigError, match="content_type"):
        cliente.esperar(cliente.pv.uploads.create("org1", BYTES, filename="descarga"))


def test_lista_lee_e_itera_la_biblioteca(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/uploads?limit=2&offset=0", json={"uploads": [FICHERO], "total": 1})
    httpx_mock.add_response(url=f"{ORG}/uploads?limit=1&offset=0", json={"uploads": [FICHERO], "total": 1})
    httpx_mock.add_response(url=f"{ORG}/uploads?limit=1&offset=1", json={"uploads": [], "total": 1})
    httpx_mock.add_response(url=f"{ORG}/uploads/up1", json={"upload": FICHERO})

    pagina = cliente.esperar(cliente.pv.uploads.list("org1", limit=2, offset=0))
    todos = cliente.iterar(cliente.pv.uploads, "aiterate", "org1", limit=1)
    uno = cliente.esperar(cliente.pv.uploads.get("org1", "up1"))

    assert pagina.data == todos == [FICHERO]
    assert uno == FICHERO


def test_cambia_la_portada_de_un_video(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    """Los dos campos viajan juntos. Desde la fase 39 el servidor solo cambia lo que se manda."""
    httpx_mock.add_response(url=f"{ORG}/uploads/up1", method="PUT", json={"upload": FICHERO})

    portada = {"cover_image": "up2", "cover_offset": 1500}
    assert cliente.esperar(cliente.pv.uploads.update("org1", "up1", portada)) == FICHERO
    assert cuerpo(unica(httpx_mock)) == portada


def test_el_borrado_forzado_va_en_camelcase_y_solo_cuando_se_pide(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    """`forceDelete` es el quinto camelCase, el que faltaba en la lista escrita a mano del roadmap."""
    httpx_mock.add_response(
        url=f"{ORG}/uploads/up1?forceDelete=true", method="DELETE", json={"success": True}
    )
    httpx_mock.add_response(url=f"{ORG}/uploads/up2", method="DELETE", json={"success": True})

    cliente.esperar(cliente.pv.uploads.remove("org1", "up1", force=True))
    cliente.esperar(cliente.pv.uploads.remove("org1", "up2"))

    forzado, normal = (query(peticion) for peticion in peticiones(httpx_mock))
    assert forzado == {"forceDelete": ["true"]}
    assert normal == {}


def test_la_importacion_es_parcial_a_proposito(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    """De dos ficheros entra uno, y `errors` dice cual fallo y por que. Los dos arrays vuelven."""
    httpx_mock.add_response(
        url=f"{ORG}/uploads/import",
        method="POST",
        json={
            "uploads": [FICHERO],
            "errors": [
                {
                    "external_id": "drive-2",
                    "name": "presupuesto",
                    "code": 2204,
                    "message": "El proveedor no da los bytes",
                }
            ],
        },
    )

    resultado = cliente.esperar(
        cliente.pv.uploads.import_files(
            "org1",
            "int1",
            [{"external_id": "drive-1", "name": "hogaza.jpg"}, {"external_id": "drive-2"}],
        )
    )

    assert resultado["uploads"] == [FICHERO]
    assert resultado["errors"][0]["code"] == 2204
    assert cuerpo(unica(httpx_mock)) == {
        "id_integration": "int1",
        "files": [{"external_id": "drive-1", "name": "hogaza.jpg"}, {"external_id": "drive-2"}],
    }


# Fase 39 del servidor: la marca de IA. Viaja como dos campos de texto del multipart, y sin ella
# NO se manda nada, porque un `false` taparia la marca que traiga el propio fichero.


def test_la_marca_de_ia_viaja_en_el_multipart(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/uploads", method="POST", json={"upload": FICHERO})

    cliente.esperar(
        cliente.pv.uploads.create(
            "org1", BYTES, filename="promo.jpg", ai_generated=True, ai_tool="ElevenLabs"
        )
    )

    partes = partes_multipart(unica(httpx_mock))
    assert partes["file"] == BYTES
    assert partes["ai_generated"] == b"true"
    assert partes["ai_tool"] == b"ElevenLabs"


def test_sin_decir_nada_no_viaja_ningun_campo_de_ia(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/uploads", method="POST", json={"upload": FICHERO})
    httpx_mock.add_response(url=f"{ORG}/uploads", method="POST", json={"upload": FICHERO})

    cliente.esperar(cliente.pv.uploads.create("org1", BYTES, filename="foto.jpg"))
    cliente.esperar(cliente.pv.uploads.create("org1", BYTES, filename="foto.jpg", ai_generated=False))

    sin_decir, que_no = (partes_multipart(peticion) for peticion in peticiones(httpx_mock))
    assert "ai_generated" not in sin_decir
    assert que_no["ai_generated"] == b"false"


def test_marca_y_desmarca_un_fichero_ya_subido(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/uploads/up1", method="PUT", json={"upload": FICHERO})

    cliente.esperar(cliente.pv.uploads.update("org1", "up1", {"ai_generated": True, "ai_tool": "Suno"}))

    assert cuerpo(unica(httpx_mock)) == {"ai_generated": True, "ai_tool": "Suno"}


def test_la_importacion_lleva_la_marca_de_la_tanda_y_la_de_cada_fichero(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(
        url=f"{ORG}/uploads/import", method="POST", json={"uploads": [FICHERO], "errors": []}
    )

    cliente.esperar(
        cliente.pv.uploads.import_files(
            "org1",
            "int1",
            [{"external_id": "drive-1", "ai_generated": False}],
            ai_generated=True,
            ai_tool="Midjourney",
        )
    )

    assert cuerpo(unica(httpx_mock)) == {
        "id_integration": "int1",
        "files": [{"external_id": "drive-1", "ai_generated": False}],
        "ai_generated": True,
        "ai_tool": "Midjourney",
    }


# La biblioteca: los filtros del listado, lo que usa cada fichero, el resumen y el borrado en lote.

DE_LA_BIBLIOTECA = {**FICHERO, "pending_publications": 0, "cleanup_date": "2027-01-14T10:00:00.000Z"}

TODOS_LOS_FILTROS: dict[str, Any] = {
    "file_type": "video",
    "q": "promo",
    "older_than": 30,
    "before": datetime(2026, 11, 1, tzinfo=timezone.utc),
    "unused": True,
    "ai_generated": False,
    "min_size": 50_000_000,
    "expires_within": 7,
    "scope": "organization",
    "sort": "cleanup_date",
    "order": "asc",
    "limit": 10,
    "offset": 20,
}


def test_el_listado_manda_cada_filtro_con_su_nombre(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(json={"uploads": [DE_LA_BIBLIOTECA], "total": 1})

    pagina = cliente.esperar(cliente.pv.uploads.list("org1", **TODOS_LOS_FILTROS))

    assert pagina.data == [DE_LA_BIBLIOTECA]
    assert query(unica(httpx_mock)) == {
        "file_type": ["video"],
        "q": ["promo"],
        "older_than": ["30"],
        "before": ["2026-11-01T00:00:00+00:00"],
        "unused": ["true"],
        # Un `False` tambien es un filtro: los que NO estan hechos con IA.
        "ai_generated": ["false"],
        "min_size": ["50000000"],
        "expires_within": ["7"],
        "scope": ["organization"],
        "sort": ["cleanup_date"],
        "order": ["asc"],
        "limit": ["10"],
        "offset": ["20"],
    }


@pytest.mark.parametrize("metodo", ["list", "aiterate"])
def test_al_listado_no_le_falta_ningun_parametro_del_spec(metodo: str) -> None:
    """Los argumentos se escriben a mano en los dos metodos, asi que un filtro nuevo del servidor no
    llegaria solo: esto se pone rojo el dia que el spec traiga uno que aqui no se puede pedir.
    """
    spec = json.loads(OPENAPI.read_text(encoding="utf8"))
    parametros = spec["paths"]["/organizations/{id_organization}/uploads"]["get"]["parameters"]
    resueltos = [
        spec["components"]["parameters"][entrada["$ref"].rsplit("/", 1)[-1]] if "$ref" in entrada else entrada
        for entrada in parametros
    ]
    del_spec = {entrada["name"] for entrada in resueltos if entrada["in"] == "query"}

    firma = inspect.signature(getattr(AsyncUploadsResource, metodo)).parameters.values()
    del_metodo = {argumento.name for argumento in firma if argumento.kind is argumento.KEYWORD_ONLY}

    assert del_metodo - {"timeout"} == del_spec == set(TODOS_LOS_FILTROS)


def test_al_recorrer_los_filtros_van_en_todas_las_paginas(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(json={"uploads": [DE_LA_BIBLIOTECA] * 2, "total": 3})
    httpx_mock.add_response(json={"uploads": [DE_LA_BIBLIOTECA], "total": 3})

    filtros = {**TODOS_LOS_FILTROS, "limit": 2, "offset": 0}
    todos = cliente.iterar(cliente.pv.uploads, "aiterate", "org1", **filtros)

    primera, segunda = (query(peticion) for peticion in peticiones(httpx_mock))
    assert len(todos) == 3
    assert set(primera) == set(TODOS_LOS_FILTROS)
    assert segunda == {**primera, "offset": ["2"]}


def test_una_fecha_sin_zona_no_llega_a_salir(cliente: ClienteDePrueba) -> None:
    with pytest.raises(PlanVortexConfigError, match="before"):
        cliente.esperar(cliente.pv.uploads.list("org1", before=datetime(2026, 11, 1)))


def test_get_da_el_fichero_y_publications_las_que_lo_esperan(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    """La ficha trae las dos mitades en la misma respuesta, y cada metodo da la suya."""
    fichero = {**FICHERO, "pending_publications": 1}
    espera = {"_id": "pub1", "id_account": "acc1", "social_network": "tiktok", "state": "ready"}
    for _ in range(2):
        httpx_mock.add_response(url=f"{ORG}/uploads/up1", json={"upload": fichero, "publications": [espera]})

    assert cliente.esperar(cliente.pv.uploads.get("org1", "up1")) == fichero
    assert cliente.esperar(cliente.pv.uploads.publications("org1", "up1")) == [espera]


def test_el_resumen_viene_sin_sobre(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    resumen = {
        "organization": {
            "bytes": 900,
            "images": {"files": 2, "bytes": 100},
            "videos": {"files": 1, "bytes": 700},
            "covers": {"files": 1, "bytes": 50},
            "temporal": {"files": 1, "bytes": 50},
        },
        "pool": {"used_bytes": 900, "limit_bytes": 3_000_000_000},
        "retention_days": 60,
        "expiring_soon": {"count": 1, "bytes": 750},
        "daily_upload": {"used": 800, "limit": 2_000_000_000, "resets_at": "2026-12-16T23:00:00.000Z"},
    }
    httpx_mock.add_response(url=f"{ORG}/uploads/summary", json=resumen)
    httpx_mock.add_response(url=f"{ORG}/uploads/summary?scope=mine", json=resumen)

    assert cliente.esperar(cliente.pv.uploads.summary("org1")) == resumen
    assert cliente.esperar(cliente.pv.uploads.summary("org1", scope="mine")) == resumen


BORRADO = {"dry_run": False, "deleted": ["up1"], "skipped": [], "freed_bytes": 482_133, "remaining": 0}


def test_borra_en_lote_por_ids_y_lo_que_no_se_borra_no_es_una_excepcion(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    respuesta = {**BORRADO, "skipped": [{"_id": "up2", "code": 808, "publications": ["pub1"]}]}
    httpx_mock.add_response(url=f"{ORG}/uploads/bulk_delete", method="POST", json=respuesta)

    assert cliente.esperar(cliente.pv.uploads.bulk_delete("org1", {"ids": ["up1", "up2"]})) == respuesta
    assert cuerpo(unica(httpx_mock)) == {"ids": ["up1", "up2"]}


def test_borra_en_lote_por_filtro_con_la_fecha_en_iso(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(
        url=f"{ORG}/uploads/bulk_delete", method="POST", json={**BORRADO, "dry_run": True}
    )
    filtro = {
        "file_type": "video",
        "before": datetime(2026, 11, 1, tzinfo=timezone.utc),
        "unused": True,
        # El 0 y el `False` son valores, no huecos.
        "min_size": 0,
        "ai_generated": False,
    }

    cliente.esperar(
        cliente.pv.uploads.bulk_delete("org1", {"filter": filtro, "scope": "mine", "dry_run": True})
    )

    assert cuerpo(unica(httpx_mock)) == {
        "filter": {**filtro, "before": "2026-11-01T00:00:00+00:00"},
        "scope": "mine",
        "dry_run": True,
    }
    # Y el filtro de quien llama no se toca: es el mismo que va a usar en la llamada de verdad.
    assert isinstance(filtro["before"], datetime)


@pytest.mark.parametrize("valor", [None, "", "  "], ids=["none", "vacio", "en_blanco"])
def test_un_filtro_sin_valor_no_llega_a_borrar(cliente: ClienteDePrueba, valor: object) -> None:
    """Un valor que se perdio por el camino no puede acabar en un borrado sin ese filtro. El servidor
    tambien lo rechaza (813); aqui no sale NINGUNA peticion (no hay mock), ni con `dry_run`.
    """
    cuerpo_malo: Any = {"filter": {"file_type": "video", "older_than": valor}, "dry_run": True}
    with pytest.raises(TypeError, match="older_than"):
        cliente.esperar(cliente.pv.uploads.bulk_delete("org1", cuerpo_malo))


def test_el_tope_de_subida_del_dia_dice_cuanto_falta(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    """Sale 429 con un `Retry-After` de horas: se levanta con el dato dentro, no se espera."""
    httpx_mock.add_response(
        url=f"{ORG}/uploads",
        method="POST",
        status_code=429,
        headers={"retry-after": "51000"},
        json={"code": 815, "message": "Daily upload limit reached", "data": {"retry_after": 51000}},
    )

    with pytest.raises(FileError) as fallo:
        cliente.esperar(cliente.pv.uploads.create("org1", BYTES, filename="promo.jpg"))

    assert fallo.value.code == 815
    assert fallo.value.retry_after == 51000
