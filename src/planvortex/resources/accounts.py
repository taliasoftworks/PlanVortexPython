"""Social accounts connected to an organization.

TWO THINGS THAT ARE NOT GUESSABLE:

- **An app cannot CONNECT an account.** Connecting Instagram is an OAuth with a person in front of
  it, and app credentials are no good for that: :meth:`AsyncAccountsResource.connect_links`,
  :meth:`AsyncAccountsResource.connect` and :meth:`AsyncAccountsResource.enable` answer 519 when
  called with them. You issue a temporal token (``organizations.create_connect_token``), hand it to
  the person, and call these with a client authenticated by it: ``pv.as_temporal_token(token)``.
- **``error_code`` other than ``0`` is a broken account**, not a failure of this call. It stays in
  the listing with its data, but it neither publishes nor measures until somebody reconnects it.

THIS FILE IS THE SOURCE OF ``resources_sync/accounts.py``.
"""

from __future__ import annotations

import builtins
from collections.abc import AsyncIterator, Mapping, Sequence
from datetime import datetime
from typing import Any

from planvortex._core.errors import NO_ERROR_CODE, create_error_from_response
from planvortex._core.pagination import Page, PageParams
from planvortex._shapes import AccountConnectResponse, AccountUpdate, ConnectResult, EnableResult
from planvortex.resources.base import AsyncResource, require_id
from planvortex.types import (
    Account,
    AccountMetricNames,
    AccountMetrics,
    ConnectLink,
    ConnectSession,
    Destination,
    PersistentMenu,
    PublishSettings,
)

# Lo que la red social pego a la URL de vuelta. Se pasa TAL CUAL, sin tocar ni filtrar: cada red
# manda lo suyo (`code` y `state` casi todas, `oauth_token`/`oauth_verifier` X, ...).
ConnectCallbackParams = Mapping[str, "str | Sequence[str] | None"]


class AsyncAccountsResource(AsyncResource):
    """The connected accounts, the connection flow and the metrics already measured."""

    async def connect_links(
        self,
        id_organization: str,
        *,
        social_network: Sequence[str] | None = None,
        redirect_uri: str | None = None,
        timeout: float | None = None,
    ) -> list[ConnectLink]:
        """The authorization links of each connectable network, to send the person to theirs.

        **With app credentials it answers 519.** Call it with a client authenticated by the temporal
        token: ``pv.as_temporal_token(token).accounts.connect_links(org_id)``.

        **A network that cannot give a link simply does not appear**, and that is a legitimate answer
        rather than a failure: it is what happens to Discord in an organization that has not saved
        its own bot credentials yet.

        **LOOK AT ``authorization``, NOT AT WHETHER ``link`` IS EMPTY.** Twelve of the fourteen networks
        are ``redirect`` and the person is sent to ``link``. The other two are not, and neither of them
        fails visibly if you walk the list redirecting to ``link``:

        * **WhatsApp is not a URL at all**: its sign-up is Meta's Embedded Signup, a popup your own
          page raises with the Facebook JavaScript SDK, so its ``link`` is the empty string and what
          you need to open it travels in ``authorization``. Redirecting to it sends your user to your
          own page.
        * **Telegram has a link and still is not a redirect**: it opens a private chat with the
          PlanVortex bot and nobody comes back from it. The account is born later, when the person
          adds the bot to their channel, and it is announced over the WebSocket and the
          ``new_account`` webhook — never as the answer to a call of yours. Open it in another tab
          and keep listening.

        :func:`~planvortex.types.is_redirect_authorization`,
        :func:`~planvortex.types.is_meta_embedded_signup` and
        :func:`~planvortex.types.is_telegram_bot_authorization` are what narrow each one.

        CAREFUL: ``redirect_uri`` here is which PlanVortex front the NETWORK returns the user to, for
        a white-label deployment, and it has to be one the server has registered or the call answers
        532 — it cannot be a URL of yours, because the networks only accept redirect URIs registered
        in their own application. Where YOUR user ends up is decided in
        ``organizations.create_connect_token``.
        """
        enlaces: list[ConnectLink] = await self._one(
            f"{self._organization_path(id_organization)}/connect_links",
            "links",
            {"social_network": social_network, "redirect_uri": redirect_uri},
            timeout=timeout,
        )
        return enlaces

    async def connect(
        self,
        id_organization: str,
        social_network: str,
        params: ConnectCallbackParams | None = None,
        *,
        timeout: float | None = None,
    ) -> ConnectResult:
        """Complete the connection with whatever the network stuck onto the return URL.

        **Most integrations never need this call.** The return URL is built by the network from the
        link in :meth:`connect_links` and points at a PlanVortex front: it is that front which calls
        here. The method exists for whoever serves their own interface on one of the domains
        registered on the server. In the normal integration it is enough to send the user to the
        temporal token's ``url`` and wait for them to come back.

        **The endpoint answers 200 even when it failed**, with the error inside the body, because the
        browser lands here from a redirect and a bare 400 would be a broken page. The library undoes
        that patch: if ``errorCode`` arrives it **raises** the error it deserves, exactly like any
        other method, so what comes out of here is only good accounts.

        **And they come back DISABLED**: they take no plan slot and publish nothing until
        :meth:`enable` is called. One authorization can leave several — a Facebook user with four
        pages is four of them — which is why there is a choosing step in the middle.
        """
        ruta = (
            f"{self._organization_path(id_organization)}"
            f"/account-connect/{require_id(social_network, 'social_network')}"
        )
        cuerpo: AccountConnectResponse = await self._get(ruta, params, timeout=timeout)

        codigo = cuerpo.get("errorCode")
        if codigo:
            # El `errorCode` viaja como CADENA y es el codigo del catalogo, asi que se reconstruye el
            # error como si hubiera venido en un cuerpo de error normal: asi quien llama coge un
            # `AccountError` o un `PlanLimitError` y no una forma distinta solo aqui.
            raise create_error_from_response(
                body={
                    "code": int(codigo) if codigo.lstrip("-").isdigit() else NO_ERROR_CODE,
                    "message": cuerpo.get("errorMsg") or f"The connection did not complete ({codigo}).",
                },
                status=200,
            )

        resultado: ConnectResult = {"accounts": cuerpo.get("accounts") or []}
        if "redirect_uri" in cuerpo:
            resultado["redirect_uri"] = cuerpo["redirect_uri"]
        return resultado

    async def enable(
        self, id_organization: str, id_account: str, *, timeout: float | None = None
    ) -> EnableResult:
        """Enable one of the accounts :meth:`connect` left behind, or recover one that got
        disconnected while its stored token still works (if it does not, error 700 and it has to be
        authorized again).

        **This is the step that takes a plan slot**: with the quota full it answers 706, so call it
        one at a time and check the room first (``organizations.limits``). It is also the step that
        turns the network's webhooks on, on any plan that is not the free one.

        **On Slack it is also what puts the app inside the channel**, and there is a case here that
        does not fail in this call and does fail on the first publication: on a **public** channel
        the app joins by itself, and on a **private** one it cannot — Slack has no API for that —
        and somebody has to type ``/invite @PlanVortex`` inside the channel. This call still
        succeeds and the account stays connected; what fails is publishing, with error 980. Say it
        **before** they pick the channel, not afterwards.
        """
        cuerpo: Any = await self._post(f"{self._path(id_organization, id_account)}/enable", timeout=timeout)
        # `success: true` no se devuelve: un fallo llega como excepcion, asi que aqui solo interesa
        # si el token temporal traia un sitio al que mandar al usuario despues.
        destino = cuerpo.get("redirect_uri") if isinstance(cuerpo, dict) else None
        return {"redirect_uri": destino} if isinstance(destino, str) else {}

    async def list(
        self,
        id_organization: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        name: str | None = None,
        social_network: Sequence[str] | None = None,
        accounts: Sequence[str] | None = None,
        capability: str | None = None,
        timeout: float | None = None,
    ) -> Page[Account]:
        """An organization's accounts.

        ``capability`` filters by what the account's network can do — ``publications``, ``messages``,
        ``products``, ``webhooks``, ``persistent_menu``, ``comments``, ``statistics`` — applied on
        the server with the same matrix ``catalog.social_capabilities()`` publishes. It is how you
        ask for "the accounts I can publish with" without keeping a table of your own. ``comments``
        also looks at each account: it leaves out LinkedIn personal profiles, which have no inbox
        although LinkedIn pages do. ``statistics`` leaves out the networks PlanVortex reads no
        metric from (today WhatsApp): the accounts worth offering on a statistics screen.
        """
        pagina: Page[Account] = await self._list(
            f"{self._organization_path(id_organization)}/accounts",
            "accounts",
            {
                "limit": limit,
                "offset": offset,
                "name": name,
                "social_network": social_network,
                "accounts": accounts,
                "capability": capability,
            },
            timeout=timeout,
        )
        return pagina

    def aiterate(
        self,
        id_organization: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        name: str | None = None,
        social_network: Sequence[str] | None = None,
        accounts: Sequence[str] | None = None,
        capability: str | None = None,
        timeout: float | None = None,
    ) -> AsyncIterator[Account]:
        """An organization's accounts, chaining pages."""

        async def buscar(params: PageParams) -> Page[Account]:
            return await self.list(
                id_organization,
                limit=params.limit,
                offset=params.offset,
                name=name,
                social_network=social_network,
                accounts=accounts,
                capability=capability,
                timeout=timeout,
            )

        return self._iterate_pages(buscar, limit=limit, offset=offset)

    async def get_connect_session(
        self, id_organization: str, id_session: str, *, timeout: float | None = None
    ) -> ConnectSession:
        """A connect session: what your user authorized when the token was issued with
        ``account_selection="integrator"``. It is what you draw in YOUR account picker.

        ``id_session`` is the ``connect_session`` that arrives at your ``redirect_uri`` (and the one
        ``create_connect_token`` returned: compare them, so a session somebody else started cannot
        land in your user's browser). If an ``error`` arrives with it, the connection did not
        finish (``access_denied`` when they cancelled, ``no_accounts`` when the network returned
        none, ``connect_failed`` with ``error_code``) and the session is still ``pending``: the same
        link can be tried again.

        **Only the app that issued the token** can read it. Any other gets 551, the same as a session
        that does not exist or has expired; a ``returned`` one lives thirty minutes.
        """
        sesion: ConnectSession = await self._one(
            f"/organizations/{require_id(id_organization, 'id_organization')}"
            f"/connect_sessions/{require_id(id_session, 'id_session')}",
            "connect_session",
            timeout=timeout,
        )
        return sesion

    async def confirm_connect_session(
        self,
        id_organization: str,
        id_session: str,
        account_ids: Sequence[str],
        *,
        timeout: float | None = None,
    ) -> builtins.list[Account]:
        """Enable the accounts your user picked and close the session. An empty list means "none".

        **All or nothing**: if the new accounts do not fit in the plan it answers 706 with
        ``{limit, used, requested}`` and enables NONE, so that number can be shown as it is.
        Accounts with ``already_enabled`` do not count. Each enabled account fires the
        ``new_account`` webhook, as on any other connection.
        """
        cuerpo: Any = await self._post(
            f"/organizations/{require_id(id_organization, 'id_organization')}"
            f"/connect_sessions/{require_id(id_session, 'id_session')}/confirm",
            {"accounts": builtins.list(account_ids)},
            timeout=timeout,
        )
        cuentas: builtins.list[Account] = cuerpo.get("accounts", []) if isinstance(cuerpo, dict) else []
        return cuentas

    async def get(self, id_organization: str, id_account: str, *, timeout: float | None = None) -> Account:
        """One account's record."""
        cuenta: Account = await self._one(self._path(id_organization, id_account), "account", timeout=timeout)
        return cuenta

    async def update(
        self, id_organization: str, id_account: str, body: AccountUpdate, *, timeout: float | None = None
    ) -> Account:
        """Change the name the account is shown under inside PlanVortex (it renames nothing on the
        social network) and, on **Discord**, what is brought in from the channel to the comment
        inbox: ``comments_settings={"all_channel_messages": True}`` is every message people write;
        by default, only replies to your posts and mentions of your bot. Any other network ignores it.
        """
        cuenta: Account = await self._put_one(
            self._path(id_organization, id_account), "account", body, timeout=timeout
        )
        return cuenta

    async def remove(self, id_organization: str, id_account: str, *, timeout: float | None = None) -> None:
        """Disconnect the account and **delete its publications**. What was already published on the
        network stays where it is: this does not touch it.
        """
        await self._delete(self._path(id_organization, id_account), timeout=timeout)

    async def metrics(
        self,
        id_organization: str,
        id_account: str,
        *,
        from_date: datetime | str | None = None,
        to_date: datetime | str | None = None,
        names: Sequence[str] | None = None,
        timeout: float | None = None,
    ) -> AccountMetrics:
        """The series of an account's already-measured metrics.

        It is a read of what was stored, not a call to the network: looking at the chart costs no
        credits. The grouping is decided by the range — up to 31 days by day, up to 720 by month, and
        beyond that by year — and comes said in ``group``.

        ``names`` are the RAW names, the ones :meth:`metric_list` returns. Without it every measure
        comes back. A ``datetime`` needs a timezone, or the library raises rather than guess
        (§ Trampa P8).
        """
        metricas: AccountMetrics = await self._get(
            f"{self._path(id_organization, id_account)}/metrics",
            {"from_date": from_date, "to_date": to_date, "names": names},
            timeout=timeout,
        )
        return metricas

    async def metric_list(
        self, id_organization: str, id_account: str, *, timeout: float | None = None
    ) -> AccountMetricNames:
        """The RAW names of the metrics this account's network publishes.

        They are what you pass to :meth:`metrics` and what comes back in every row. This is not the
        common vocabulary — that is a publication's ``metrics``: here each network speaks its own
        language (``page_impressions``, ``total_interactions``, ``allPageViews``).
        """
        nombres: AccountMetricNames = await self._get(
            f"{self._path(id_organization, id_account)}/metric_list", timeout=timeout
        )
        return nombres

    async def destinations(
        self,
        id_organization: str,
        id_account: str,
        *,
        refresh: bool | None = None,
        timeout: float | None = None,
    ) -> builtins.list[Destination]:
        """The places INSIDE the account a publication can be sent to: on Pinterest, the boards.

        **Most networks have none, and that is not your fault**: connecting the account already says
        where a publication comes out — the wall, the channel, the profile — and there the call
        answers 992. Only the networks with ``destinations`` in ``catalog.social_capabilities()``
        have a list.

        **Where they exist, the destination is REQUIRED**: what comes back here is what goes in
        ``destination["id"]`` when creating the publication, and without it the publication is
        created in ``withErrors`` with the 987.

        The **sections** of a board are not in this list: they are in :meth:`destination`.
        ``refresh=True`` skips the server's short cache, for a board created a moment ago — not on
        every call: all of PlanVortex's Pinterest traffic leaves through one application.
        """
        # `builtins.list` y no `list`: dentro de la clase, `list` es el metodo de listar cuentas.
        destinos: builtins.list[Destination] = await self._one(
            f"{self._path(id_organization, id_account)}/destinations",
            "destinations",
            {"refresh": refresh},
            timeout=timeout,
        )
        return destinos

    async def destination(
        self,
        id_organization: str,
        id_account: str,
        id_destination: str,
        *,
        refresh: bool | None = None,
        timeout: float | None = None,
    ) -> Destination:
        """One destination with its detail: on Pinterest, the board's **sections**, which is what
        goes in ``destination["section_id"]``. They are not in :meth:`destinations` because reading
        them for every board would cost one call to the network per board.

        It is checked against THIS account's destinations: one that is not in it answers 993,
        whether or not it exists on the network.
        """
        destino: Destination = await self._one(
            f"{self._path(id_organization, id_account)}/destinations/"
            f"{require_id(id_destination, 'id_destination')}",
            "destination",
            {"refresh": refresh},
            timeout=timeout,
        )
        return destino

    async def publish_settings(
        self, id_organization: str, id_account: str, *, timeout: float | None = None
    ) -> PublishSettings:
        """What the account allows WHEN PUBLISHING, read from the network right now. Today only
        TikTok: the networks with ``publish_settings`` in ``catalog.social_capabilities()``;
        anywhere else it raises error 2508.

        It is what TikTok's guidelines ask to show before posting: which account the post goes to
        (``creator["nickname"]``), the privacy options the account allows NOW
        (``visibility_options``, offered with none chosen in advance), the interactions the creator
        switched off in the app (``interactions[...]["disabled"]``) and the longest video it can
        post. Read it every time your compose screen opens: an account can go from public to
        private in between.

        ``can_post`` false means TikTok will not take a post from this account now (``reason``
        carries its code): tell the user to try later instead of sending it. If TikTok does not
        answer, it is error 919, never an empty list.
        """
        ajustes: PublishSettings = await self._one(
            f"{self._path(id_organization, id_account)}/publish_settings",
            "publish_settings",
            timeout=timeout,
        )
        return ajustes

    async def get_persistent_menu(
        self, id_organization: str, id_account: str, *, timeout: float | None = None
    ) -> PersistentMenu:
        """The chat's fixed menu, one entry per language.

        Only the networks with messaging have one: on the others the call returns error 710. Check it
        with ``persistent_menu`` in ``catalog.social_capabilities()``.
        """
        menu: PersistentMenu = await self._one(
            f"{self._path(id_organization, id_account)}/persistent_menu",
            "persistent_menu",
            timeout=timeout,
        )
        return menu

    async def set_persistent_menu(
        self,
        id_organization: str,
        id_account: str,
        menu: PersistentMenu,
        *,
        timeout: float | None = None,
    ) -> PersistentMenu:
        """Replace the chat's fixed menu. It is a REPLACEMENT: what is not in the list disappears.

        The entry with ``locale: "default"`` is compulsory — it is the one shown when no other fits.
        """
        guardado: PersistentMenu = await self._post_one(
            f"{self._path(id_organization, id_account)}/persistent_menu",
            "persistent_menu",
            {"persistent_menu": menu},
            timeout=timeout,
        )
        return guardado

    def _organization_path(self, id_organization: str) -> str:
        return f"/organizations/{require_id(id_organization, 'id_organization')}"

    def _path(self, id_organization: str, id_account: str) -> str:
        cuenta = require_id(id_account, "id_account")
        return f"{self._organization_path(id_organization)}/accounts/{cuenta}"
