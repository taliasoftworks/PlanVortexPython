"""Messaging: the brand's private inbox, one conversation at a time.

WHAT TO KNOW BEFORE CALLING ANYTHING HERE:

- **Not every network has a chat.** LinkedIn, X, TikTok, Bluesky, Discord and Telegram do not, and
  neither does Google Business: on those the API answers error 1502. What decides is ``messages`` in
  ``pv.catalog.social_capabilities()``.
- **It works on every plan, the free one included.** There, ``send()`` can only answer someone who
  already wrote to that account (starting a conversation or sending a template answers error 516
  with ``data.reason``: ``start_conversation`` or ``template``) and spends one of the month's
  replies, shared with comments (past the limit, 515 with ``used``, ``limit`` and ``resets_at`` in
  ``data``). Managing templates needs a paid plan.
- **The first read of an account is slow.** With nothing in the database, the server pulls the
  conversations from the network before answering. The second one comes out of Mongo.
- **Reading a thread marks it as read IN PLANVORTEX**, and only on the first page (``offset: 0``).
  It is not a side effect you can turn off: it is what makes the unread counter go down. **The
  network is not told**: the contact still sees their messages as unread until someone calls
  :meth:`AsyncMessagesResource.mark_conversation_read` or replies.
- **A message's direction is not a field**: it follows from WHICH of the two contacts it carries.
  That is what ``planvortex.types.message_direction``, ``message_contact`` and ``message_contact_id``
  are for.
- **WhatsApp has a 24-hour window.** Past the contact's last reply the only thing that goes through
  is a template; a ``simple_message`` outside that window is rejected by the server.
- **Templates are WhatsApp's and nobody else's.** On the other networks the SDK is not even
  implemented, so what comes back is a 500 with ``code: 500`` — not the 1502 you would expect
  (§ :meth:`AsyncMessagesResource.templates`).

THIS FILE IS THE SOURCE OF ``resources_sync/messages.py``.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import datetime

from planvortex._core.pagination import Page, PageParams
from planvortex._core.transport import DownloadedFile
from planvortex.resources.base import AsyncResource, file_index, require_id
from planvortex.types import (
    Conversation,
    ConversationRead,
    ConversationTotals,
    Message,
    MessageInput,
    MessageTemplate,
)


class AsyncMessagesResource(AsyncResource):
    """Conversations, threads, sending, templates and the unread counter."""

    async def conversations(
        self,
        id_organization: str,
        id_account: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> Page[Conversation]:
        """An account's conversations: a contact, the date of the last message, and how many of
        theirs are unread. Ordered by activity, the most recent first.

        **The first call for an account can take a while**: with nothing stored, the server downloads
        the conversations and their messages from the network before answering. Raise ``timeout`` for
        that one.

        A conversation has no ``_id`` of its own: what opens the thread is
        ``conversation["contact"]["_id"]``.
        """
        pagina: Page[Conversation] = await self._list(
            f"{self._account_path(id_organization, id_account)}/conversations",
            "conversations",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return pagina

    def aiterate_conversations(
        self,
        id_organization: str,
        id_account: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> AsyncIterator[Conversation]:
        """An account's conversations, chaining pages."""

        async def buscar(params: PageParams) -> Page[Conversation]:
            return await self.conversations(
                id_organization,
                id_account,
                limit=params.limit,
                offset=params.offset,
                timeout=timeout,
            )

        return self._iterate_pages(buscar, limit=limit, offset=offset)

    async def conversation_totals(
        self,
        id_organization: str,
        *,
        from_date: datetime | str | None = None,
        to_date: datetime | str | None = None,
        group_by: str | None = None,
        timeout: float | None = None,
    ) -> ConversationTotals:
        """How many conversations the WHOLE organization had in a range, in total or grouped.

        **A conversation is a contact on a day**, not a thread: the same person writing on Monday and
        on Tuesday counts twice. And ``group_value`` is the NUMBER Mongo produces (``$dayOfYear``,
        ``$month``, ``$year``), not a date — with ``group_by="day"`` two years of the same range fall
        on the same value, so narrow the range before grouping by day.

        Without ``group_by`` you get ``{total}`` and with it ``{stats, group}``: two different
        answers, not one with extra fields. The default range is the current month, decided by the
        server.
        """
        totales: ConversationTotals = await self._get(
            f"{self._organization_path(id_organization)}/conversations_total",
            {"from_date": from_date, "to_date": to_date, "group_by": group_by},
            timeout=timeout,
        )
        return totales

    async def account_conversation_totals(
        self,
        id_organization: str,
        id_account: str,
        *,
        from_date: datetime | str | None = None,
        to_date: datetime | str | None = None,
        group_by: str | None = None,
        timeout: float | None = None,
    ) -> ConversationTotals:
        """The same count, for ONE account.

        Two methods and not one with an optional ``id_account``, which is what the Node library does
        with an overload: they are two different routes, and a keyword that silently changes the URL
        is the kind of thing that reads fine and gets the wrong number.
        """
        totales: ConversationTotals = await self._get(
            f"{self._account_path(id_organization, id_account)}/conversations_total",
            {"from_date": from_date, "to_date": to_date, "group_by": group_by},
            timeout=timeout,
        )
        return totales

    async def list(
        self,
        id_organization: str,
        id_account: str,
        id_contact: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> Page[Message]:
        """The thread with a contact, from the most recent to the oldest.

        **Asking for the first page (``offset`` 0 or no ``offset``) marks the thread as read in
        PlanVortex.** It is what makes :meth:`unread_count` go down; there is no way to read it without
        marking it. **It tells the network nothing**: for the contact to see you read it, use
        :meth:`mark_conversation_read`.

        Here, and in the webhook, ``contact_id``, ``from_contact_id`` and ``message_options["files"]``
        come POPULATED. Use ``planvortex.types.message_contact``, ``message_contact_id`` and
        ``message_files`` instead of assuming it.
        """
        pagina: Page[Message] = await self._list(
            self._thread_path(id_organization, id_account, id_contact),
            "messages",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return pagina

    def aiterate(
        self,
        id_organization: str,
        id_account: str,
        id_contact: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> AsyncIterator[Message]:
        """The thread with a contact, chaining pages.

        Careful: the first page marks the thread as read, so walking it whole marks it too.
        """

        async def buscar(params: PageParams) -> Page[Message]:
            return await self.list(
                id_organization,
                id_account,
                id_contact,
                limit=params.limit,
                offset=params.offset,
                timeout=timeout,
            )

        return self._iterate_pages(buscar, limit=limit, offset=offset)

    async def send(
        self,
        id_organization: str,
        id_account: str,
        id_contact: str,
        body: MessageInput,
        *,
        timeout: float | None = None,
    ) -> Message:
        """Send a message to a contact.

        ``simple_message`` and ``file_message`` work on every network with a chat; the rest are Meta's
        or WhatsApp's own shapes and each one needs its block in ``message_options``
        (``template_name`` + ``template_language``, ``whatsappInteractive``, ``metaElements``,
        ``metaQuickReplies``). The text is validated against ``characters`` in
        ``pv.catalog.social_limits()``, which is the CHAT's limit and not a publication's.

        On Facebook and Instagram only **one** attachment per message is accepted (error 1509), and on
        WhatsApp outside the 24-hour window only a template is.

        **Replying marks the contact's messages as read on the network**, just before sending, like
        :meth:`mark_conversation_read`: they see the blue ticks and then your reply. If that fails,
        the message is sent anyway.

        If the template's body has variables, their values go in ``template_parameters``, in order: the
        first fills ``{{1}}``, the second ``{{2}}``. Without them WhatsApp rejects the template. An
        empty value, or one with line breaks, tabs or more than four consecutive spaces, is a 1511
        with ``data["index"]`` pointing at it. Only positional body variables:

        .. code-block:: python

            await pv.messages.send(
                org_id,
                account_id,
                contact_id,
                {
                    "message_type": "template_message",
                    "message_options": {
                        "template_name": "recordatorio_cita",
                        "template_language": "es",
                        "template_parameters": ["María", "jueves 2 de octubre", "17:00"],
                    },
                },
            )

        ``comment_message`` and ``publication_message`` need ``in_response_external_id``: the
        identifier ON THE NETWORK of what is being answered — a comment's ``external_id``, a
        publication's ``external_identifier`` — never a PlanVortex ``_id``, and error 1510 without it.
        The endpoint did not read it from the body until 2026-08-24, which left both types unreachable
        from the public API; they work now, on Facebook and Instagram.

        .. code-block:: python

            await pv.messages.send(
                org_id,
                account_id,
                contact_id,
                {"message_type": "simple_message", "text": "Abrimos de 9 a 14"},
            )
        """
        mensaje: Message = await self._post_one(
            self._thread_path(id_organization, id_account, id_contact),
            "message",
            body,
            timeout=timeout,
        )
        return mensaje

    async def mark_conversation_read(
        self, id_organization: str, id_account: str, id_contact: str, *, timeout: float | None = None
    ) -> ConversationRead:
        """Mark the conversation as read in PlanVortex **and on the network, and the contact sees it**:
        blue ticks on WhatsApp, "Seen" on Messenger and Instagram, read in the Bluesky app. Call it when
        a person has actually seen the conversation; reading it with :meth:`list` does not, and
        replying with :meth:`send` does it on its own.

        It marks the contact's latest message and the network marks everything before it. Calling it
        again is free: once the network has it, nothing is asked of the network. ``network_read``
        says whether the network has it as read when the call ends (see ``ConversationRead``).

        .. code-block:: python

            result = await pv.messages.mark_conversation_read(org_id, account_id, contact_id)
            if not result["network_read"]:
                ...  # read here; the network has no receipts, refused, or it is too old
        """
        respuesta: ConversationRead = await self._post(
            f"{self._thread_path(id_organization, id_account, id_contact)}/read", timeout=timeout
        )
        return respuesta

    async def unread_count(self, id_organization: str, *, timeout: float | None = None) -> int:
        """How many messages are left unread in the organization. It is the badge's number."""
        cuerpo: dict[str, int] = await self._get(
            f"{self._organization_path(id_organization)}/unread_messages", timeout=timeout
        )
        return cuerpo["total"]

    async def remove_by_account(
        self, id_organization: str, id_account: str, *, timeout: float | None = None
    ) -> None:
        """Delete ALL of an account's messages. There is no undo and no confirmation.

        The contacts stay: what goes is the messages.
        """
        await self._delete(f"{self._account_path(id_organization, id_account)}/messages", timeout=timeout)

    async def templates(
        self,
        id_organization: str,
        id_account: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> Page[MessageTemplate]:
        """The account's message templates.

        **WHATSAPP ONLY.** No other network implements them, and asking on another does not give the
        1502 of "this network has no chat": the SDK raises a bare error and the global handler turns
        it into an **HTTP 500 with ``code: 500``**. Check the account is WhatsApp's before calling.

        What comes back is what Meta returns, with its names: ``name``, ``status``, ``components`` and
        ``language``. It is not translated into anything of ours because the template you have to name
        when sending is theirs.
        """
        pagina: Page[MessageTemplate] = await self._list(
            f"{self._account_path(id_organization, id_account)}/message_templates",
            "templates",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return pagina

    async def create_template(
        self,
        id_organization: str,
        id_account: str,
        template: MessageTemplate,
        *,
        timeout: float | None = None,
    ) -> MessageTemplate:
        """Create a template. **WhatsApp only** (§ :meth:`templates`).

        The body travels in Meta's format, as is; a new template is born under review and cannot be
        used until Meta approves it.
        """
        guardada: MessageTemplate = await self._post_one(
            f"{self._account_path(id_organization, id_account)}/message_templates",
            "template",
            template,
            timeout=timeout,
        )
        return guardada

    async def delete_template(
        self,
        id_organization: str,
        id_account: str,
        template_id: str,
        template_name: str,
        *,
        timeout: float | None = None,
    ) -> None:
        """Delete a template. **WhatsApp only** (§ :meth:`templates`).

        BOTH things are needed, the identifier and the name: Meta deletes by name and uses the ``id``
        to tell apart the languages of the same template. They travel in the query, not in the body.
        """
        await self._delete(
            f"{self._account_path(id_organization, id_account)}/message_templates",
            {"template_id": template_id, "template_name": template_name},
            timeout=timeout,
        )

    async def download_file(
        self,
        id_organization: str,
        id_account: str,
        id_message: str,
        index: int,
        *,
        timeout: float | None = None,
    ) -> DownloadedFile:
        """One file of a message that arrived from the network (``message_options["files_urls"][index]``):
        a photo, a video, a voice note, a document or a sticker. PlanVortex does not store it: it asks
        the network for it right now and streams it back without keeping a copy.

        On WhatsApp this is the ONLY way to open a file: none has a ``url``, because WhatsApp only
        hands them over with the account's token. On Instagram and Messenger it is needed when Meta's
        CDN ``url`` has expired. WhatsApp lets go of a file 7 days after it arrived: from then on it
        is error 1515. A 1516 means the message is not from that account or has no file there.

        A ``disposition`` of ``"attachment"`` is a document somebody outside sent: don't render it
        inside your own pages.
        """
        mensaje = require_id(id_message, "id_message")
        return await self._download_file(
            f"{self._account_path(id_organization, id_account)}/messages/{mensaje}/files/{file_index(index)}",
            timeout=timeout,
        )

    def _organization_path(self, id_organization: str) -> str:
        return f"/organizations/{require_id(id_organization, 'id_organization')}"

    def _account_path(self, id_organization: str, id_account: str) -> str:
        cuenta = require_id(id_account, "id_account")
        return f"{self._organization_path(id_organization)}/accounts/{cuenta}"

    def _thread_path(self, id_organization: str, id_account: str, id_contact: str) -> str:
        contacto = require_id(id_contact, "id_contact")
        return f"{self._account_path(id_organization, id_account)}/messages/{contacto}"
