"""Mensajeria (capa 2): conversaciones, hilos, envio y plantillas.

Lo que se fija aqui:

- **`conversations_total` son DOS rutas**, la de la organizacion y la de una cuenta, y por eso son
  dos metodos: un argumento opcional que cambia la URL en silencio es justo lo que devuelve el
  numero de otro.
- **`in_response_external_id` viaja en el cuerpo.** El servidor no lo copiaba hasta el 2026-08-24 y
  eso dejaba `comment_message` y `publication_message` inalcanzables desde la API publica.
- **Borrar una plantilla lleva las dos cosas en la QUERY**, identificador y nombre, no en el cuerpo:
  Meta borra por nombre y usa el `id` para desambiguar entre idiomas.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from pytest_httpx2 import HTTPXMock

from planvortex import PlanVortexConfigError
from tests.conftest import BASE_URL, ClienteDePrueba
from tests.contrato import cuerpo, partes_multipart, peticiones, query, ruta, unica

ORG = f"{BASE_URL}/organizations/org1"
CUENTA = f"{ORG}/accounts/acc1"
CONTACTO = {"_id": "con1", "name": "Marta"}
MENSAJE = {
    "_id": "msg1",
    "text": "Abrimos de 9 a 14",
    "message_type": "simple_message",
    "message_options": {},
    "contact_id": CONTACTO,
}


def test_las_conversaciones_se_listan_y_se_iteran(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    conversacion = {"contact": CONTACTO, "last_message_date": "2026-08-27T10:00:00Z", "unread": 2}
    httpx_mock.add_response(
        url=f"{CUENTA}/conversations?limit=1&offset=0",
        json={"conversations": [conversacion], "total": 1},
        is_reusable=True,
    )
    httpx_mock.add_response(
        url=f"{CUENTA}/conversations?limit=1&offset=1", json={"conversations": [], "total": 1}
    )

    pagina = cliente.esperar(cliente.pv.messages.conversations("org1", "acc1", limit=1, offset=0))
    todas = cliente.iterar(cliente.pv.messages, "aiterate_conversations", "org1", "acc1", limit=1)

    # Una conversacion NO tiene `_id`: lo que abre el hilo es el `_id` del contacto.
    assert pagina.data == todas == [conversacion]
    assert todas[0]["contact"]["_id"] == "con1"


def test_los_totales_de_conversaciones_son_dos_rutas(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/conversations_total?group_by=day", json={"stats": [], "group": "day"})
    httpx_mock.add_response(url=f"{CUENTA}/conversations_total", json={"total": 12})

    organizacion = cliente.esperar(cliente.pv.messages.conversation_totals("org1", group_by="day"))
    cuenta = cliente.esperar(cliente.pv.messages.account_conversation_totals("org1", "acc1"))

    # Sin `group_by` es `{total}` y con el es `{stats, group}`: dos respuestas, no una con campos mas.
    assert organizacion == {"stats": [], "group": "day"}
    assert cuenta == {"total": 12}
    de_organizacion, de_cuenta = peticiones(httpx_mock)
    assert ruta(de_organizacion) == "/organizations/org1/conversations_total"
    assert ruta(de_cuenta) == "/organizations/org1/accounts/acc1/conversations_total"


def test_el_hilo_con_un_contacto_se_lista_y_se_itera(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(
        url=f"{CUENTA}/messages/con1?limit=1&offset=0",
        json={"messages": [MENSAJE], "total": 1},
        is_reusable=True,
    )
    httpx_mock.add_response(url=f"{CUENTA}/messages/con1?limit=1&offset=1", json={"messages": [], "total": 1})

    pagina = cliente.esperar(cliente.pv.messages.list("org1", "acc1", "con1", limit=1, offset=0))
    todos = cliente.iterar(cliente.pv.messages, "aiterate", "org1", "acc1", "con1", limit=1)

    assert pagina.data == todos == [MENSAJE]


def test_enviar_un_mensaje_simple(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{CUENTA}/messages/con1", method="POST", json={"message": MENSAJE})

    enviado = cliente.esperar(
        cliente.pv.messages.send(
            "org1", "acc1", "con1", {"message_type": "simple_message", "text": "Abrimos de 9 a 14"}
        )
    )

    assert enviado == MENSAJE
    assert cuerpo(unica(httpx_mock)) == {
        "message_type": "simple_message",
        "text": "Abrimos de 9 a 14",
    }


def test_la_respuesta_privada_a_un_comentario_lleva_el_identificador_de_la_red(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    """EL CAMPO QUE EL SERVIDOR NO LEIA. Sin el, el mensaje sale con el destinatario vacio."""
    httpx_mock.add_response(
        url=f"{CUENTA}/messages/con1",
        method="POST",
        json={"message": {**MENSAJE, "message_type": "comment_message"}},
    )

    cliente.esperar(
        cliente.pv.messages.send(
            "org1",
            "acc1",
            "con1",
            {
                "message_type": "comment_message",
                "text": "Te escribo por privado",
                "in_response_external_id": "ig_comment_9",
            },
        )
    )

    assert cuerpo(unica(httpx_mock))["in_response_external_id"] == "ig_comment_9"


def test_las_variables_de_la_plantilla_viajan_en_orden(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    """Lo que convierte una plantilla aprobada en un recordatorio con el nombre y la hora."""
    httpx_mock.add_response(
        url=f"{CUENTA}/messages/con1",
        method="POST",
        json={"message": {**MENSAJE, "message_type": "template_message"}},
    )

    cliente.esperar(
        cliente.pv.messages.send(
            "org1",
            "acc1",
            "con1",
            {
                "message_type": "template_message",
                "message_options": {
                    "template_name": "recordatorio_cita",
                    "template_language": "es",
                    "template_parameters": ["María", "jueves 2 de octubre", "17:00"],
                },
            },
        )
    )

    assert cuerpo(unica(httpx_mock))["message_options"] == {
        "template_name": "recordatorio_cita",
        "template_language": "es",
        "template_parameters": ["María", "jueves 2 de octubre", "17:00"],
    }


def test_el_contador_de_mensajes_sin_leer(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{ORG}/unread_messages", json={"total": 3})

    assert cliente.esperar(cliente.pv.messages.unread_count("org1")) == 3


def test_marcar_leida_en_la_red_es_un_post_sin_cuerpo_a_read(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(
        url=f"{CUENTA}/messages/con1/read", method="POST", json={"success": True, "network_read": False}
    )

    resultado = cliente.esperar(cliente.pv.messages.mark_conversation_read("org1", "acc1", "con1"))

    # `False` es una respuesta, no un error: la red no tiene «visto» o falló, y en PlanVortex queda leída
    assert resultado == {"success": True, "network_read": False}
    peticion = unica(httpx_mock)
    assert ruta(peticion) == "/organizations/org1/accounts/acc1/messages/con1/read"
    assert peticion.content == b""


def test_borrar_los_mensajes_de_una_cuenta(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{CUENTA}/messages", method="DELETE", json={"success": True})

    assert cliente.esperar(cliente.pv.messages.remove_by_account("org1", "acc1")) is None
    assert ruta(unica(httpx_mock)) == "/organizations/org1/accounts/acc1/messages"


def test_las_plantillas_se_listan_se_crean_y_se_borran(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    """El formato es el de Meta y no se traduce: `name`, `status`, `components`, `language`."""
    plantilla = {"name": "horario", "status": "APPROVED", "language": "es", "components": []}
    httpx_mock.add_response(
        url=f"{CUENTA}/message_templates?limit=10", json={"templates": [plantilla], "total": 1}
    )
    httpx_mock.add_response(url=f"{CUENTA}/message_templates", method="POST", json={"template": plantilla})
    httpx_mock.add_response(
        url=f"{CUENTA}/message_templates?template_id=t1&template_name=horario",
        method="DELETE",
        json={"success": True},
    )

    pagina = cliente.esperar(cliente.pv.messages.templates("org1", "acc1", limit=10))
    creada = cliente.esperar(cliente.pv.messages.create_template("org1", "acc1", plantilla))
    borrada = cliente.esperar(cliente.pv.messages.delete_template("org1", "acc1", "t1", "horario"))

    assert pagina.data == [plantilla]
    assert creada == plantilla
    assert borrada is None
    _, crear, borrar = peticiones(httpx_mock)
    assert cuerpo(crear) == plantilla
    # Las dos claves en la QUERY, no en el cuerpo: es un DELETE.
    assert query(borrar) == {"template_id": ["t1"], "template_name": ["horario"]}
    assert cuerpo(borrar) is None


# Los archivos que llegan por mensaje privado NO los guarda PlanVortex (fase 43 del servidor): la
# ruta los pide a la red y los reenvia. Se fija que llegan en bytes, con el tipo y el nombre de las
# cabeceras, y que un error sigue siendo el error tipado aunque la llamada pidiera bytes.
ARCHIVO = f"{CUENTA}/messages/msg1/files/1"


def test_un_archivo_llega_en_bytes_con_su_tipo_y_su_nombre(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(
        url=ARCHIVO,
        content=b"%PDF-1.4\n",
        headers={
            "content-type": "application/pdf",
            "content-disposition": (
                "attachment; filename=\"presupuesto a_o.pdf\"; filename*=UTF-8''presupuesto%20a%C3%B1o.pdf"
            ),
        },
    )

    archivo = cliente.esperar(cliente.pv.messages.download_file("org1", "acc1", "msg1", 1))

    assert ruta(unica(httpx_mock)) == "/organizations/org1/accounts/acc1/messages/msg1/files/1"
    assert archivo.data == b"%PDF-1.4\n"
    assert archivo.content_type == "application/pdf"
    assert archivo.file_name == "presupuesto año.pdf"
    assert archivo.disposition == "attachment"


def test_una_nota_de_voz_va_en_linea_y_sin_parametros(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(
        url=ARCHIVO,
        content=b"OggS",
        headers={"content-type": "audio/ogg; codecs=opus", "content-disposition": "inline"},
    )

    archivo = cliente.esperar(cliente.pv.messages.download_file("org1", "acc1", "msg1", 1))

    assert archivo.content_type == "audio/ogg"
    assert archivo.file_name is None
    assert archivo.disposition == "inline"


def test_un_archivo_que_whatsapp_ya_solto_es_un_1515_tipado(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    httpx_mock.add_response(
        url=ARCHIVO,
        status_code=400,
        json={
            "code": 1515,
            "message": "The network no longer has this file",
            "data": {"social_network": "whatsapp"},
        },
    )

    try:
        cliente.esperar(cliente.pv.messages.download_file("org1", "acc1", "msg1", 1))
    except Exception as error:
        assert type(error).__name__ == "MessagingError"
        assert getattr(error, "code", None) == 1515
    else:
        raise AssertionError("tenia que lanzar el 1515")


def test_una_posicion_que_no_es_un_entero_no_sale_a_la_red(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock
) -> None:
    malos: tuple[Any, ...] = (1.5, -1, True, "1")
    for malo in malos:
        try:
            cliente.esperar(cliente.pv.messages.download_file("org1", "acc1", "msg1", malo))
        except TypeError:
            continue
        raise AssertionError(f"{malo!r} tenia que dar TypeError")
    assert peticiones(httpx_mock) == []


# Un archivo en un mensaje (fase 44 del servidor). De la biblioteca va en JSON, con el id dentro de
# `message_options.files`; del disco va en multipart, con el archivo en `file` y el texto y el tipo
# como campos. Y vuelven los DOS mensajes de Messenger e Instagram.
TEXTO = {**MENSAJE, "_id": "msg-texto"}
ARCHIVO_ENVIADO = {**MENSAJE, "_id": "msg-archivo", "message_type": "file_message"}


def test_un_archivo_de_la_biblioteca_va_en_json(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(
        url=f"{CUENTA}/messages/con1",
        method="POST",
        json={"message": ARCHIVO_ENVIADO, "messages": [ARCHIVO_ENVIADO]},
    )

    enviado = cliente.esperar(
        cliente.pv.messages.send_file("org1", "acc1", "con1", id_upload="up1", text="La carta de hoy")
    )

    assert cuerpo(unica(httpx_mock)) == {
        "message_type": "file_message",
        "text": "La carta de hoy",
        "message_options": {"files": ["up1"]},
    }
    assert enviado == {"message": ARCHIVO_ENVIADO, "messages": [ARCHIVO_ENVIADO]}


def test_un_pdf_del_disco_va_en_multipart_y_vuelven_los_dos_mensajes(
    cliente: ClienteDePrueba, httpx_mock: HTTPXMock, tmp_path: Path
) -> None:
    httpx_mock.add_response(
        url=f"{CUENTA}/messages/con1",
        method="POST",
        json={"message": ARCHIVO_ENVIADO, "messages": [TEXTO, ARCHIVO_ENVIADO]},
    )
    presupuesto = tmp_path / "presupuesto.pdf"
    presupuesto.write_bytes(b"%PDF-1.4 %%EOF")

    enviado = cliente.esperar(
        cliente.pv.messages.send_file("org1", "acc1", "con1", presupuesto, text="Aqui tienes el presupuesto")
    )

    partes = partes_multipart(unica(httpx_mock))
    assert partes["file"] == b"%PDF-1.4 %%EOF"
    assert b'filename="presupuesto.pdf"' in partes["file:headers"]
    assert b"application/pdf" in partes["file:headers"]
    assert partes["message_type"] == b"file_message"
    assert partes["text"] == b"Aqui tienes el presupuesto"
    # Messenger e Instagram: el texto salio antes, como mensaje propio
    assert [m["_id"] for m in enviado["messages"]] == ["msg-texto", "msg-archivo"]
    assert enviado["message"]["_id"] == "msg-archivo"


def test_sin_texto_no_viaja_el_campo(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=f"{CUENTA}/messages/con1", method="POST", json={"message": ARCHIVO_ENVIADO})

    enviado = cliente.esperar(
        cliente.pv.messages.send_file("org1", "acc1", "con1", b"\xff\xd8\xff", filename="foto.jpg")
    )

    partes = partes_multipart(unica(httpx_mock))
    assert "text" not in partes
    assert b"image/jpeg" in partes["file:headers"]
    # Un servidor que no manda `messages`: es el del archivo, no un KeyError
    assert enviado["messages"] == [ARCHIVO_ENVIADO]


def test_un_archivo_y_solo_uno(cliente: ClienteDePrueba, httpx_mock: HTTPXMock) -> None:
    with pytest.raises(PlanVortexConfigError, match="not both"):
        cliente.esperar(cliente.pv.messages.send_file("org1", "acc1", "con1", b"x", id_upload="up1"))
    with pytest.raises(PlanVortexConfigError, match="missing"):
        cliente.esperar(cliente.pv.messages.send_file("org1", "acc1", "con1", text="hola"))

    assert peticiones(httpx_mock) == []
