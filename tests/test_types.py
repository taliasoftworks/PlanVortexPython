"""Las ayudas para los campos que la API devuelve de DOS formas.

No es una comodidad: es la unica forma de escribir codigo que funcione con las dos respuestas del
servidor sin repetir un `isinstance` en cada sitio. `id_account` llega resuelto en unas operaciones
y como cadena en otras —en publicaciones, las de una sola frente al listado; en comentarios, justo
al reves—, y lo mismo pasa con `id_publication` y con los tres campos de referencia de un mensaje.

Cada prueba se hace con LAS DOS formas, que es lo unico que demuestra que la ayuda sirve: una que
solo se probara con la poblada pasaria igual escribiendo `resource["id_account"]["_id"]` a pelo.
"""

from __future__ import annotations

import sys
from typing import Any, TypeGuard, cast

# El mismo corte que `_generated/models.py`: en 3.10 los modelos usan el `NotRequired` de
# `typing_extensions`, y el `get_type_hints` de `typing` de 3.10 no lo reconoce, asi que lo deja
# envolviendo el tipo (`NotRequired[X] is X` da falso). El de `typing_extensions` lo quita en todas
# las versiones. Desde el 02-10-2026 la CI de 3.10 estuvo en rojo por esto.
if sys.version_info >= (3, 11):
    from typing import get_type_hints
else:
    from typing_extensions import get_type_hints

from planvortex.types import (
    COMMENT_NETWORKS,
    PUBLISHABLE_NETWORKS,
    SOCIAL_NETWORKS,
    Account,
    AiImageOrigin,
    Comment,
    Message,
    MetaEmbeddedSignupAuthorization,
    Publication,
    PublicationAiGenerated,
    PublicationPending,
    PublishableNetwork,
    RedirectAuthorization,
    SocialAuthorizationMethod,
    TelegramBotAuthorization,
    Upload,
    account,
    account_id,
    is_meta_embedded_signup,
    is_publishable_network,
    is_redirect_authorization,
    is_telegram_bot_authorization,
    message_contact,
    message_contact_id,
    message_direction,
    message_file_ids,
    message_files,
    publication,
    publication_id,
)

CUENTA = cast("Account", {"_id": "acc1", "name": "Panaderia", "social_network": "instagram"})
FICHERO = cast("Upload", {"_id": "up1", "name": "hogaza.jpg", "file_type": "image"})
CONTACTO: dict[str, Any] = {"_id": "con1", "name": "Marta"}


def _publicacion(id_account: Any) -> Publication:
    return cast("Publication", {"_id": "pub1", "id_account": id_account})


def _comentario(**extra: Any) -> Comment:
    return cast("Comment", {"_id": "com1", "id_account": "acc1", **extra})


def _mensaje(**extra: Any) -> Message:
    return cast("Message", {"_id": "msg1", "message_options": {"files": []}, **extra})


# ------------------------------------------------------------------------------ la cuenta


def test_el_id_de_la_cuenta_sale_de_las_dos_formas() -> None:
    """Con la cadena que devuelve el listado y con la cuenta entera que devuelve leer una."""
    assert account_id(_publicacion("acc1")) == "acc1"
    assert account_id(_publicacion(CUENTA)) == "acc1"


def test_la_cuenta_solo_sale_cuando_de_verdad_viene() -> None:
    """`None` y no un diccionario a medias: inventar una cuenta con un solo campo seria peor."""
    assert account(_publicacion("acc1")) is None
    assert account(_publicacion(CUENTA)) == CUENTA


def test_lo_mismo_vale_para_un_comentario() -> None:
    """La asimetria de los comentarios va al reves que la de las publicaciones, y da igual: las dos
    ayudas miran la forma del valor y no de que operacion viene.
    """
    assert account_id(_comentario(id_account=CUENTA)) == "acc1"
    assert account(_comentario(id_account="acc1")) is None


# -------------------------------------------------------------------------- la publicacion


def test_el_id_de_la_publicacion_de_un_comentario_sale_de_las_dos_formas() -> None:
    assert publication_id(_comentario(id_publication="pub1")) == "pub1"
    assert publication_id(_comentario(id_publication=_publicacion("acc1"))) == "pub1"


def test_un_comentario_sin_publicacion_no_es_un_fallo() -> None:
    """Y no es raro: la resena de Google Business cuelga de la FICHA, y un video subido a mano o un
    post anterior a PlanVortex tampoco tienen publicacion nuestra detras.
    """
    assert publication_id(_comentario()) is None
    assert publication(_comentario()) is None


def test_la_publicacion_solo_sale_cuando_viene_poblada() -> None:
    """Solo la bandeja de comentarios la resuelve; todo lo demas manda el identificador."""
    assert publication(_comentario(id_publication="pub1")) is None
    assert publication(_comentario(id_publication=_publicacion("acc1"))) == _publicacion("acc1")


# ------------------------------------------------------------------------------ el mensaje


def test_la_direccion_del_mensaje_se_deduce_de_que_contacto_trae() -> None:
    """No es un campo. `from_contact_id` es el contacto escribiendonos y `contact_id` nosotros a el,
    y el servidor garantiza que viene exactamente uno (1503 si ninguno, 1504 si los dos).
    """
    assert message_direction(_mensaje(from_contact_id="con1")) == "incoming"
    assert message_direction(_mensaje(contact_id="con1")) == "outgoing"
    assert message_direction(_mensaje()) == "unknown"


def test_el_contacto_del_mensaje_es_el_mismo_escriba_quien_escriba() -> None:
    """Para la direccion esta `message_direction`; aqui lo que importa es CON QUIEN se habla."""
    assert message_contact_id(_mensaje(from_contact_id=CONTACTO)) == "con1"
    assert message_contact_id(_mensaje(contact_id="con1")) == "con1"
    assert message_contact_id(_mensaje()) is None


def test_el_contacto_poblado_se_devuelve_entero() -> None:
    assert message_contact(_mensaje(from_contact_id=CONTACTO)) == CONTACTO
    assert message_contact(_mensaje(contact_id="con1")) is None


def test_los_adjuntos_se_separan_en_los_poblados_y_los_identificadores() -> None:
    """El listado y el webhook mandan los ficheros enteros; el resto, sus identificadores. Y una
    misma lista puede traer de los dos, que es lo que hace falso el `if` de una sola comprobacion.
    """
    mensaje = _mensaje(message_options={"files": ["up0", FICHERO]})

    assert message_files(mensaje) == [FICHERO]
    assert message_file_ids(mensaje) == ["up0", "up1"]


def test_un_mensaje_sin_adjuntos_devuelve_listas_vacias_y_no_falla() -> None:
    assert message_files(_mensaje()) == []
    assert message_file_ids(_mensaje()) == []


# --------------------------------------------------------------- como se autoriza cada red

REDIRECT = cast("SocialAuthorizationMethod", {"type": "redirect"})
POPUP = cast(
    "SocialAuthorizationMethod",
    {
        "type": "meta_embedded_signup",
        "app_id": "123",
        "config_id": "456",
        "graph_version": "v23.0",
        "feature_type": "whatsapp_business_app_onboarding",
        "session_info_version": "3",
    },
)
BOT = cast(
    "SocialAuthorizationMethod",
    {
        "type": "telegram_bot",
        "bot_username": "PlanVortexBot",
        "add_to_group_link": "https://t.me/PlanVortexBot?startgroup=true&admin=delete_messages",
    },
)


def test_cada_predicado_reconoce_lo_suyo_y_solo_lo_suyo() -> None:
    """Las tres formas, con los tres predicados: es lo unico que demuestra que discriminan.

    Uno que solo se probara con la suya pasaria igual devolviendo `True` siempre.

    Los que niegan van PRIMERO, y no es manía: un `TypeGuard` estrecha la rama positiva, asi que en
    cuanto se afirma `is_redirect_authorization(REDIRECT)` mypy da esa constante por
    `RedirectAuthorization` para el resto de la funcion y pasarsela despues a otro predicado es un
    error de tipos. Que ese error aparezca al reordenarlo es, de hecho, la mejor prueba de que el
    estrechado funciona de verdad y no solo sobre el papel.
    """
    assert not is_meta_embedded_signup(REDIRECT)
    assert not is_telegram_bot_authorization(REDIRECT)
    assert not is_redirect_authorization(POPUP)
    assert not is_telegram_bot_authorization(POPUP)
    assert not is_redirect_authorization(BOT)
    assert not is_meta_embedded_signup(BOT)
    assert is_redirect_authorization(REDIRECT)
    assert is_meta_embedded_signup(POPUP)
    assert is_telegram_bot_authorization(BOT)


def test_telegram_tiene_enlace_y_aun_asi_no_es_una_redireccion() -> None:
    """La trampa entera de esta red, en una linea.

    Es la unica entrada con `link` lleno que NO se puede redirigir: abre un chat con el bot y de ahi
    no vuelve nadie. Quien ramifique por "?viene `link` vacio?" —que es como se distinguia a
    WhatsApp cuando solo habia dos formas— la trata como una redireccion y manda a su usuario a un
    sitio del que no se sale. Por eso se ramifica por `type` y por eso este predicado existe.
    """
    assert not is_redirect_authorization(BOT)
    assert BOT["bot_username"] == "PlanVortexBot"
    assert "startgroup" in BOT["add_to_group_link"]


def test_una_cuarta_forma_de_autorizar_no_es_ninguna_de_las_tres() -> None:
    """El caso que hace falta escribir un `else`, y que hoy no existe.

    La lista de redes crece y la de metodos crece con ella —`telegram_bot` fue exactamente eso—. Los
    tres predicados contestan que no, que es la respuesta correcta: quien recorra `connect_links` con
    un `if/elif` y sin `else` se saltaria esa red en silencio en vez de mandar al usuario a una
    pagina en blanco.
    """
    futura = cast("SocialAuthorizationMethod", {"type": "device_code"})
    assert not is_redirect_authorization(futura)
    assert not is_meta_embedded_signup(futura)
    assert not is_telegram_bot_authorization(futura)


def test_los_predicados_estrechan_y_no_solo_contestan_si_o_no() -> None:
    """Lo que hace util a un predicado aqui es su ANOTACION, no lo que devuelve.

    Devolver `bool` funciona igual en ejecucion y deja el codigo de quien llama sin estrechar: el
    tipo generado es plano y con los cinco campos opcionales, asi que dentro del `if` se seguirian
    leyendo campos que ahi no estan y `mypy --strict` seguiria en verde (§ Trampa P13). Esto fija la
    firma, que es la parte que se pierde sin hacer ruido si alguien "simplifica" el `TypeGuard`.
    """
    assert get_type_hints(is_redirect_authorization)["return"] == TypeGuard[RedirectAuthorization]
    assert get_type_hints(is_meta_embedded_signup)["return"] == TypeGuard[MetaEmbeddedSignupAuthorization]
    assert get_type_hints(is_telegram_bot_authorization)["return"] == TypeGuard[TelegramBotAuthorization]


# =================================================================================================
# La red que publica
# =================================================================================================


def test_la_red_que_publica_se_reconoce_y_google_business_no() -> None:
    """La unica de las once que no publica, contra una que si.

    Un predicado que contestara `True` siempre pasaria la mitad de esto, asi que hacen falta las
    dos. Y `google_business` no es un caso raro: es una red conectable de pleno derecho que aparece
    en `accounts.list` sin filtro, o sea que quien recorra sus cuentas se la encuentra.
    """
    assert not is_publishable_network("google_business")
    assert is_publishable_network("instagram")


def test_una_red_que_esta_version_no_conoce_no_publica_todavia() -> None:
    """Contesta que no, que es la respuesta segura y no la correcta.

    La lista crece varias veces al ano, asi que este predicado se queda corto entre versiones. Falso
    negativo: quien lo use se salta una red que si publicaria, en vez de mandar un `social_network`
    que el servidor contesta con un 702. Si eso importa, lo que manda es
    `catalog.allowed_social_publications()`, que lo pregunta.
    """
    assert not is_publishable_network("mastodon")


def test_el_predicado_estrecha_y_no_solo_contesta_si_o_no() -> None:
    """Igual que los dos de `authorization`: lo que vale aqui es la ANOTACION.

    Devolver `bool` funciona identico en ejecucion y deja a quien llama exactamente donde estaba —
    con un `str` que no cabe en `PublicationInput["social_network"]`—, que es justo el error que
    este predicado existe para quitar.
    """
    assert get_type_hints(is_publishable_network)["return"] == TypeGuard[PublishableNetwork]


def test_las_que_publican_son_las_de_siempre_menos_una() -> None:
    """Las dos tuplas de runtime, una contra la otra.

    Salen las dos de `get_args` sobre su `Literal`, asi que esto no compara dos listas copiadas: lo
    que fija es la RELACION entre ellas, que es lo que un lector da por hecho al ver los dos nombres
    juntos. Que las dos casen con el spec ya lo mira `tests/test_shapes_parity.py`.
    """
    assert set(PUBLISHABLE_NETWORKS) < set(SOCIAL_NETWORKS)
    assert set(SOCIAL_NETWORKS) - set(PUBLISHABLE_NETWORKS) == {"google_business"}
    assert all(is_publishable_network(red) for red in PUBLISHABLE_NETWORKS)
    # Telegram publica, aunque no tenga OAuth ni bandeja de chat: son cosas distintas.
    assert is_publishable_network("telegram")


def test_pinterest_publica_y_no_comenta() -> None:
    """La primera red que entra en una lista y NO en la otra: el caso simetrico de Google Business.

    La API de Pinterest no deja leer los comentarios de un pin, asi que meterla en
    ``COMMENT_NETWORKS`` prometeria una bandeja que no existe. Es la prueba de verdad de que las dos
    listas son independientes y no una la otra menos algo.
    """
    assert "pinterest" in PUBLISHABLE_NETWORKS
    assert "pinterest" not in COMMENT_NETWORKS
    assert "google_business" in COMMENT_NETWORKS
    assert "google_business" not in PUBLISHABLE_NETWORKS


def test_tiktok_tiene_comentarios_cuenta_a_cuenta() -> None:
    """Fase 42 del servidor: la RED tiene comentarios, cada cuenta los tiene si los activa en el panel.

    La red entra en ``COMMENT_NETWORKS``; lo que dice si una cuenta concreta los tiene es
    ``extra_data["tiktok_business"]``, y tiene que poder leerse sin ``cast``.
    """
    assert "tiktok" in COMMENT_NETWORKS
    assert "tiktok" in PUBLISHABLE_NETWORKS
    cuenta: Account = {
        "_id": "66d04a6a427f4c43b9d97f54",
        "id_organization": "66d04a6a427f4c43b9d97f00",
        "id_client": "66d04a6a427f4c43b9d97f01",
        "name": "Panaderia Nordwind",
        "social_network": "tiktok",
        "creation_date": "2026-11-19T09:00:00.000Z",
        "error_code": 0,
        "extra_data": {
            "tiktok_business": {
                "username": "panaderia",
                "connected_at": "2026-11-19T09:00:00.000Z",
                "comments": True,
                "messages": False,
            }
        },
    }
    assert cuenta.get("extra_data", {}).get("tiktok_business", {}).get("comments") is True


# ------------------------------------------------------------------------------ la marca de IA


def test_la_marca_de_ia_es_opcional_en_la_imagen_y_en_la_publicacion() -> None:
    """Fase 16 del servidor (AI Act art. 50): ausente quiere decir que nada es de IA.

    Si alguien regenerara los modelos y el campo pasara a obligatorio, el codigo que lee
    ``upload.get("ai_generated")`` seguiria funcionando y el que construye un ``Upload`` a mano
    dejaria de pasar el ``mypy`` del integrador sin que nada aqui lo avisara.
    """
    origen: AiImageOrigin = {
        "source": "planvortex",
        "provider": "openrouter",
        "model": "google/gemini-3.1-flash-image",
        "generated_at": "2026-09-30T09:00:00.000Z",
    }
    marcada: PublicationAiGenerated = {"text": True, "image": False}
    # Fase 39: lo declarado y lo detectado no traen proveedor ni modelo
    declarado: AiImageOrigin = {"source": "user", "tool": "ElevenLabs"}
    assert declarado["source"] == "user"

    assert "ai_generated" in get_type_hints(Upload)
    assert "ai_generated" not in Upload.__required_keys__
    assert "ai_generated" not in Publication.__required_keys__
    assert get_type_hints(Upload)["ai_generated"] is AiImageOrigin
    assert get_type_hints(Publication)["ai_generated"] is PublicationAiGenerated
    assert origen["provider"] == "openrouter"
    assert marcada["text"] is True


def test_el_video_que_instagram_aun_procesa_tiene_tipo_propio() -> None:
    """``pending_publish``: el reel que Meta tarda en procesar deja la publicacion en ``publishing``.

    Es opcional en la publicacion (casi nunca esta) y ``next_check`` es lo que tiene que leer el
    integrador para saber cuando volver a mirar, en vez de reintentar y publicar el video dos veces.
    """
    pendiente: PublicationPending = {
        "next_check": "2026-10-03T10:01:00.000Z",
        "deadline": "2026-10-03T10:10:00.000Z",
    }

    assert "pending_publish" not in Publication.__required_keys__
    assert get_type_hints(Publication)["pending_publish"] is PublicationPending
    assert "next_check" in get_type_hints(PublicationPending)
    assert pendiente["next_check"] == "2026-10-03T10:01:00.000Z"
