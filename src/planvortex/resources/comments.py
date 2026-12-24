"""Comments and reviews: the public conversation hanging off what was published.

WHAT TO KNOW BEFORE CALLING ANYTHING HERE:

- **They are TWO different reads, not one paginated.** :meth:`AsyncCommentsResource.list` is THE
  INBOX: it comes out of PlanVortex's database, is free, answers as fast with one account as with
  twenty, and is a PHOTOGRAPH of the last time the network was read.
  :meth:`AsyncCommentsResource.thread` is THE THREAD: it asks the network right then and reconciles.
  To paint a list, the inbox; to open a conversation, the thread.
- **The live thread can cost money.** On X it is one credit per comment returned, which is why the
  answer carries ``credits_consumed``. On every other network it is ``0``. It is also why there is
  no iterator for the thread: chaining pages there is only a bill nobody asked for.
- **The two reads paginate differently.** The inbox goes by numeric ``offset``; the thread, by the
  OPAQUE ``next_cursor`` the previous call returned, handed back as ``offset``.
- **Not every network allows the same things.** Before painting a button,
  :meth:`AsyncCommentsResource.actions`: Instagram, X, Bluesky and TikTok do not let you delete
  somebody else's, LinkedIn has no "hide" (neither do Discord and Telegram), and Google Business only lets
  you delete **your own reply**.
- **Nor every ACCOUNT.** A LinkedIn personal profile publishes but has no inbox: LinkedIn does not
  let any app read the comments on a profile, only on a page. Everything here raises error 2600 on
  one. Check ``account.get("extra_data", {}).get("is_personal_profile")`` first, or list the accounts with
  ``capability="comments"``, which already leaves them out.
- **On TikTok comments are turned on per account, in the PlanVortex dashboard.** It is a second
  authorization of the account (personal or Business) that TikTok sends back to the dashboard,
  so the API cannot do it. Until then that account raises error 2600 (and ``capability="comments"``
  leaves it out); ``account["extra_data"]["tiktok_business"]["comments"]`` says whether they are
  on. A TikTok comment's ``external_id`` is ``{video_id}/{comment_id}``: treat it as opaque.
- **On Telegram the inbox starts the day the channel was connected.** The Bot API cannot read the
  past: a bot only learns what happens while it is inside, so nothing written before the connection
  exists here and never will. Say so in your interface — an inbox that opens empty on a busy channel
  reads like a failure of yours.
- **It works on every plan, the free one included**, with three differences on the free one: X is
  left out (its comments are not in the lists, and an X account, comment or publication answers
  error 516 with ``data.social_network``), every reply spends one of the month's replies, shared
  with messages (past the limit, ``reply()`` answers 515 with ``used``, ``limit`` and ``resets_at``
  in ``data``), and comments are collected from the publications of the last 7 days. What is left
  of the allowance is ``replies`` in ``pv.organizations.use()``.
- **Deleting deletes ON THE NETWORK**, not just from the inbox. The row is kept, marked, so that the
  next read does not bring it back to life.

THIS FILE IS THE SOURCE OF ``resources_sync/comments.py``.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence
from typing import Any

from planvortex._core.files import FileSource, require_one_attachment, upload_part
from planvortex._core.pagination import Page, PageParams
from planvortex._core.transport import DownloadedFile
from planvortex._shapes import CommentReplyResult, CommentUpdate
from planvortex.resources.base import AsyncRequestSender, AsyncResource, Query, file_index, require_id
from planvortex.resources.catalog import AsyncCatalogResource
from planvortex.types import Comment, CommentActions, CommentThread


class AsyncCommentsResource(AsyncResource):
    """The inbox, the live threads, and what may be done to a comment on each network."""

    def __init__(self, client: AsyncRequestSender, catalog: AsyncCatalogResource) -> None:
        super().__init__(client)
        # El catalogo se RECIBE en vez de pedirse otra vez: `social_comment_actions()` es una
        # constante del despliegue y el recurso del catalogo ya la cachea por instancia. Pedirla
        # aqui por nuestra cuenta seria una segunda copia de lo mismo, con su propia caducidad.
        self._catalog = catalog

    async def list(
        self,
        id_organization: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        social_network: Sequence[str] | None = None,
        id_account: str | None = None,
        id_publication: str | None = None,
        unread: bool | None = None,
        search: str | None = None,
        rating: Sequence[int] | None = None,
        timeout: float | None = None,
    ) -> Page[Comment]:
        """THE INBOX of the whole organization, ordered by the network's date.

        It comes out of the database: it calls no network, spends no credits and does not fail
        because an account is disconnected. It is a photograph — ``collected_date`` says of when — so
        to see the state of a conversation right now you open :meth:`thread`.

        **What we write does not show up here**: our replies are stored (the thread needs them) but
        they are not incoming mail.

        **On Telegram this is ALL there is**, and it starts the day the channel was connected: there
        is no live read to complete it with, and no way to import what came before.

        Here, and only here, ``id_account`` and ``id_publication`` come POPULATED.

        ``rating`` is what makes a review inbox usable — "show me the one and two star ones" — and it
        leaves nothing out on the networks without stars, because their comments carry no rating.

        .. code-block:: python

            page = await pv.comments.list(org_id, unread=True, rating=[1, 2])
        """
        pagina: Page[Comment] = await self._list(
            f"{self._organization_path(id_organization)}/comments",
            "comments",
            self._list_query(
                limit, offset, social_network, id_account, id_publication, unread, search, rating
            ),
            timeout=timeout,
        )
        return pagina

    def aiterate(
        self,
        id_organization: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        social_network: Sequence[str] | None = None,
        id_account: str | None = None,
        id_publication: str | None = None,
        unread: bool | None = None,
        search: str | None = None,
        rating: Sequence[int] | None = None,
        timeout: float | None = None,
    ) -> AsyncIterator[Comment]:
        """The inbox, chaining pages. It is a database read: it costs no credits."""

        async def buscar(params: PageParams) -> Page[Comment]:
            return await self.list(
                id_organization,
                limit=params.limit,
                offset=params.offset,
                social_network=social_network,
                id_account=id_account,
                id_publication=id_publication,
                unread=unread,
                search=search,
                rating=rating,
                timeout=timeout,
            )

        return self._iterate_pages(buscar, limit=limit, offset=offset)

    async def unread_count(self, id_organization: str, *, timeout: float | None = None) -> int:
        """How many are left unread in the organization. It is the badge's number.

        Ours do not count: a comment we wrote is not waiting to be read.
        """
        cuerpo: dict[str, int] = await self._get(
            f"{self._organization_path(id_organization)}/unread_comments", timeout=timeout
        )
        return cuerpo["total"]

    async def thread(
        self,
        id_organization: str,
        id_publication: str,
        *,
        limit: int | None = None,
        offset: str | int | None = None,
        timeout: float | None = None,
    ) -> CommentThread:
        """THE THREAD of a publication, read LIVE against the network.

        The network wins: the text, the counters and the very existence come from it, and of what was
        stored only ``_id``, ``read`` and ``replied`` survive. A comment the network no longer
        returns is marked deleted and stops showing up in the inbox.

        **On X it costs one credit per comment returned** (``credits_consumed`` says so afterwards).
        A publication that never went out answers error 936: there is no thread to read.

        **On Telegram it is NOT live**, and that is the one exception to everything above: the Bot
        API has no method that lists the replies to a post, so what comes back is PlanVortex's own
        inbox — what the bot has seen since the channel was connected. Nothing is reconciled and
        nothing is swept as deleted, because there is nothing to compare against. And a channel with
        no linked discussion group has no comments at all: error 965.

        ``offset`` here is the ``next_cursor`` of the previous page, not a number of elements.
        """
        hilo: CommentThread = await self._get(
            f"{self._publication_path(id_organization, id_publication)}/comments",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return hilo

    async def thread_by_account(
        self,
        id_organization: str,
        id_account: str,
        *,
        limit: int | None = None,
        offset: str | int | None = None,
        timeout: float | None = None,
    ) -> CommentThread:
        """THE THREAD of an ACCOUNT, the twin of the previous one, for the networks whose comments do
        not hang off a publication of ours.

        There are two. On Google Business a review hangs off the LISTING, not off a post, so that
        account has no publication to call :meth:`thread` with. Careful with ``total``: it is the
        number of REVIEWS, which is not the length of ``comments`` — our replies travel in the same
        array, hanging off the review they answer.

        On Discord it is what people tell the brand in the CHANNEL itself: replies to its posts and
        mentions of its bot. The threads of the posts are still in :meth:`thread`.
        """
        hilo: CommentThread = await self._get(
            f"{self._account_path(id_organization, id_account)}/comments",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return hilo

    async def replies(
        self,
        id_organization: str,
        id_comment: str,
        *,
        limit: int | None = None,
        offset: str | int | None = None,
        timeout: float | None = None,
    ) -> CommentThread:
        """The REPLIES to a comment, also live (and also billed on X).

        On the first page — and only on the first — OUR replies that the network is not listing yet
        are slipped in: they have just been written and indexing takes its time. Without that,
        refreshing the thread right after replying would show nothing and look like it never sent.
        """
        hilo: CommentThread = await self._get(
            f"{self._path(id_organization, id_comment)}/replies",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return hilo

    async def reply(
        self, id_organization: str, id_comment: str, text: str, *, timeout: float | None = None
    ) -> CommentReplyResult:
        """Reply IN PUBLIC, hanging off that comment.

        It is not a private message: to write to the commenter through the chat there is
        ``pv.messages.send()``, and not every network allows it. The text cannot be empty and has its
        own limit, ``comment_characters``, which **is not a publication's** (Facebook takes 60.000 in
        a post and 8.000 in a comment); going over answers error 948. To reply with an image or a
        video, :meth:`reply_with_file`.

        **On Google Business this is an upsert**: a review has at most one reply, so replying again
        replaces the text of the one that is there. Label the button accordingly.

        It leaves the comment marked read and replied.
        """
        respuesta: CommentReplyResult = await self._post(
            f"{self._path(id_organization, id_comment)}/reply", {"text": text}, timeout=timeout
        )
        return respuesta

    async def reply_with_file(
        self,
        id_organization: str,
        id_comment: str,
        file: FileSource | None = None,
        *,
        id_upload: str | None = None,
        text: str | None = None,
        filename: str | None = None,
        content_type: str | None = None,
        timeout: float | None = None,
    ) -> CommentReplyResult:
        """Reply IN PUBLIC with an image or a video, and a text if you like.

        The file comes from the library (``id_upload``) or is uploaded in the same call (``file``),
        and then **it is not stored**: it goes to the network and is gone, although it counts toward
        the day's upload limit (815, given back if the file did not reach the network).

        Today Facebook, Threads, LinkedIn, Bluesky, Discord, Telegram and X take a file. What each one
        accepts, by type and weight, is under ``comments`` in ``pv.catalog.social_reply_attachments()``,
        and the server checks it before anything is sent or any quota or credit is spent: what does not
        fit is a 1518 with ``data["reason"]`` (``type``, ``size``, or ``files_not_supported`` on
        Instagram, YouTube, TikTok and Google Business, which reply with text only). An ``id_upload``
        from another organization is an 806.

        **With a file the text is its caption**: it is counted against ``caption_characters`` (948
        with ``data["field"] == "caption"`` past it) and can be left out wherever ``text_required`` is
        ``False``, which is everywhere but LinkedIn. On X it costs the same as a text reply: X does not
        bill the upload. What went out stays in the reply's ``files_urls`` and is downloaded with
        :meth:`download_file`; on X the link arrives with the next read of the thread.

        .. code-block:: python

            await pv.comments.reply_with_file(org_id, comment_id, "./blue.jpg", text="Here it is in blue")
            await pv.comments.reply_with_file(org_id, comment_id, id_upload=upload_id)
        """
        require_one_attachment(file, id_upload)
        ruta = f"{self._path(id_organization, id_comment)}/reply"
        respuesta: CommentReplyResult
        if id_upload is not None:
            cuerpo: dict[str, Any] = {}
            if text is not None:
                cuerpo["text"] = text
            cuerpo["files"] = [require_id(id_upload, "id_upload")]
            respuesta = await self._post(ruta, cuerpo, timeout=timeout)
            return respuesta

        assert file is not None  # lo garantiza require_one_attachment
        campos = {"text": text} if text is not None else None
        with upload_part(file, filename=filename, content_type=content_type) as parte:
            respuesta = await self._post(
                ruta,
                files=parte.files,
                data=campos,
                rewind=parte.rewind,
                repeatable=parte.repeatable,
                timeout=timeout,
            )
            return respuesta

    async def update(
        self, id_organization: str, id_comment: str, body: CommentUpdate, *, timeout: float | None = None
    ) -> Comment:
        """Change ``read`` (ours) and/or ``hidden`` (the network's) in a single call.

        Both are accepted together because the screen changes them from the same place, but they are
        not the same thing: ``read`` never leaves PlanVortex and ``hidden`` goes to the network and
        may not be allowed there.
        """
        comentario: Comment = await self._put_one(
            self._path(id_organization, id_comment), "comment", body, timeout=timeout
        )
        return comentario

    async def mark_read(
        self, id_organization: str, id_comment: str, read: bool = True, *, timeout: float | None = None
    ) -> Comment:
        """Mark read or unread. A shortcut for :meth:`update` for what is done all the time."""
        return await self.update(id_organization, id_comment, {"read": read}, timeout=timeout)

    async def download_file(
        self, id_organization: str, id_comment: str, index: int, *, timeout: float | None = None
    ) -> DownloadedFile:
        """One file of the comment (the photo, GIF, sticker or video at ``files_urls[index]``), fetched
        from the network right now: PlanVortex does not store it and streams it back without a copy.

        It is needed when the file has no ``url`` (LinkedIn gives only the image's id; Telegram's link
        carries the bot's token; a Bluesky video is an HLS playlist) or when the ``url`` stopped
        loading (Facebook, Threads and Discord expire it). If the network no longer has it, error
        1515; if the comment has no file at that position, 2602. A Telegram bot cannot download more
        than 20 MB: past that it is a 1515 with ``data["reason"] == "too_big"``.

        A ``disposition`` of ``"attachment"`` is a document somebody outside posted: don't render it
        inside your own pages.
        """
        return await self._download_file(
            f"{self._path(id_organization, id_comment)}/files/{file_index(index)}", timeout=timeout
        )

    async def remove(self, id_organization: str, id_comment: str, *, timeout: float | None = None) -> None:
        """Delete the comment **on the social network**.

        Only where the network allows it: ``delete_own`` and ``delete_others`` in :meth:`actions` are
        two different permissions, and on Google Business the only deletable thing is our own reply
        to a review. The row is kept, marked as deleted, so the next read does not resurrect it.

        On Telegram the network allows both, and both still depend on a permission the customer
        controls: the bot has to be an administrator of the discussion group with the right to
        delete. When it is not, the answer is error 969 — which is the difference between "this
        network cannot" and "this particular channel cannot".
        """
        await self._delete(self._path(id_organization, id_comment), timeout=timeout)

    async def actions(self, *, timeout: float | None = None) -> dict[str, CommentActions]:
        """What may be done to each network's comments: reply, hide, delete your own, delete theirs.

        It is what decides which buttons get painted, and **it does not follow from
        ``social_capabilities``**: that a network has comments says nothing about what it lets you do
        with them. Cached along with the rest of the catalogue.
        """
        matriz: dict[str, CommentActions] = await self._catalog.social_comment_actions(timeout=timeout)
        return matriz

    async def actions_for(
        self, social_network: str, *, timeout: float | None = None
    ) -> CommentActions | None:
        """The four flags of ONE network, or ``None`` if that network has no comments.

        Two methods instead of one overloaded on the argument's type — which is what the Node library
        does — because in Python an overload that changes the return type by looking at ``isinstance``
        is a footgun for whoever is not running a type checker, and this reads better at the call
        site anyway: ``if (await pv.comments.actions_for("linkedin")) is None``.
        """
        matriz = await self.actions(timeout=timeout)
        return matriz.get(social_network)

    def _list_query(
        self,
        limit: int | None,
        offset: int | None,
        social_network: Sequence[str] | None,
        id_account: str | None,
        id_publication: str | None,
        unread: bool | None,
        search: str | None,
        rating: Sequence[int] | None,
    ) -> Query:
        return {
            "limit": limit,
            "offset": offset,
            "social_network": social_network,
            "id_account": id_account,
            "id_publication": id_publication,
            # El servidor enciende el filtro con la MERA PRESENCIA del parametro: cualquier valor
            # que no sea el literal "false" cuenta como "si". Mandar `unread=false` pediria justo lo
            # contrario de lo que dice el codigo de quien llama, asi que un `False` se omite.
            "unread": True if unread else None,
            "search": search,
            "rating": rating,
        }

    def _organization_path(self, id_organization: str) -> str:
        return f"/organizations/{require_id(id_organization, 'id_organization')}"

    def _path(self, id_organization: str, id_comment: str) -> str:
        comentario = require_id(id_comment, "id_comment")
        return f"{self._organization_path(id_organization)}/comments/{comentario}"

    def _account_path(self, id_organization: str, id_account: str) -> str:
        cuenta = require_id(id_account, "id_account")
        return f"{self._organization_path(id_organization)}/accounts/{cuenta}"

    def _publication_path(self, id_organization: str, id_publication: str) -> str:
        publicacion = require_id(id_publication, "id_publication")
        return f"{self._organization_path(id_organization)}/publish/{publicacion}"
