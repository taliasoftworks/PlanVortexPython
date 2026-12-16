"""An organization's file library: what gets attached to a publication.

FOUR WARNINGS THAT SAVE AN AFTERNOON:

1. **``public_path`` expires.** It is a signed URL, not a permanent link: it stays byte-identical
   within the same hour — caching it that long is correct — and stops serving afterwards. Storing it
   in your database is the classic mistake; three days later every one of them is broken.
2. **The type is decided by the ``content-type`` you send**, not by the content and not by the
   extension. The library guesses it from the name; if the name has no extension, pass it
   (see ``_core/files.py``).
3. **The caps are the server's**: 5 MB per image and 200 MB per video, plus the organization's
   storage quota. All three are checked against the bytes that actually arrive, so a big file fails
   halfway through the upload with an 802, an 803 or an 804 — not before starting. There is also a
   limit to what a client uploads IN A DAY (815, with ``error.retry_after`` until midnight):
   deleting files does not give it back.
4. **A file nobody uses expires**, 30, 60 or 90 days after its last use depending on the plan. This
   is not storage, and keeping an ``_id`` to use it months later ends in a 2509: upload it again.
   What is in a scheduled publication never expires (``cleanup_date``).

THIS FILE IS THE SOURCE OF ``resources_sync/uploads.py``.
"""

from __future__ import annotations

import builtins
from collections.abc import AsyncIterator, Sequence
from datetime import datetime
from typing import Any, Literal

from planvortex._core.files import FileSource, upload_part
from planvortex._core.pagination import Page, PageParams
from planvortex._core.query import format_datetime
from planvortex._shapes import BulkDeleteInput, ImportFile, ImportResult, UploadUpdate
from planvortex.resources.base import AsyncResource, require_id
from planvortex.types import (
    BulkDeleteResult,
    FileType,
    LibraryUpload,
    Upload,
    UploadPublication,
    UploadScope,
    UploadSort,
    UploadsSummary,
)


class AsyncUploadsResource(AsyncResource):
    """Upload, list, re-cover and delete the files a publication is built from."""

    async def create(
        self,
        id_organization: str,
        file: FileSource,
        *,
        filename: str | None = None,
        content_type: str | None = None,
        ai_generated: bool | None = None,
        ai_tool: str | None = None,
        timeout: float | None = None,
    ) -> Upload:
        """Upload a file. Takes a path, ``bytes``, an open binary file or an iterable of ``bytes``.

        A path is the good one for anything big: it is the only form that neither goes through
        memory nor asks you to remember to close anything.

        .. code-block:: python

            await pv.uploads.create(org_id, "./hogaza.jpg")
            await pv.uploads.create(org_id, bytes_, filename="hogaza.jpg")
            with open("video.mp4", "rb") as fh:
                await pv.uploads.create(org_id, fh)

        ``content_type`` is worth passing whenever the name has no extension or lies: it is what
        decides ``file_type`` and ``file_format`` on the server (§ ``_core/files.py``).

        **Made with AI.** ``ai_generated=True`` declares it (TikTok then shows its AI label) and
        ``ai_tool`` names the tool. Leave it out and the file decides: one whose C2PA manifest or
        IPTC metadata says it was generated or edited with AI comes back with
        ``ai_generated["source"] == "detected"``. Do not send ``False`` by default: it would hide
        the mark the file carries.

        .. code-block:: python

            await pv.uploads.create(org_id, "./promo.mp4", ai_generated=True, ai_tool="ElevenLabs")
        """
        campos = _ai_fields(ai_generated, ai_tool)
        with upload_part(file, filename=filename, content_type=content_type) as parte:
            fichero: Upload = await self._post_one(
                f"{self._organization_path(id_organization)}/uploads",
                "upload",
                files=parte.files,
                data=campos or None,
                rewind=parte.rewind,
                repeatable=parte.repeatable,
                timeout=timeout,
            )
            return fichero

    async def list(
        self,
        id_organization: str,
        *,
        file_type: FileType | None = None,
        q: str | None = None,
        older_than: int | None = None,
        before: datetime | str | None = None,
        unused: bool | None = None,
        ai_generated: bool | None = None,
        min_size: int | None = None,
        expires_within: int | None = None,
        scope: UploadScope | None = None,
        sort: UploadSort | None = None,
        order: Literal["asc", "desc"] | None = None,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> Page[LibraryUpload]:
        """The library's files, with filters that combine with each other. ``total`` counts what
        matches them.

        .. code-block:: python

            # videos over 50 MB that no pending publication uses, the biggest first
            await pv.uploads.list(org_id, file_type="video", min_size=50_000_000, unused=True, sort="size")
            # what will be deleted by itself in the next 7 days
            await pv.uploads.list(org_id, expires_within=7, sort="cleanup_date")

        - ``q`` is part of the file name; ``older_than``, days since it was uploaded; ``min_size``, bytes.
          ``before`` takes a ``datetime`` **with a timezone** or an ISO-8601 string.
        - ``ai_generated=False`` is a filter too: only the ones NOT marked as made with AI.
        - ``scope`` is whose files, for a signed-in user. An app always sees every file.
        - Without ``order``, the newest and the biggest first, names from A to Z, and what is deleted
          sooner first.

        The crops the platform makes for itself (``is_temporal``) are not here, and neither are video
        covers, which are another upload and travel inside theirs.
        """
        pagina: Page[LibraryUpload] = await self._list(
            f"{self._organization_path(id_organization)}/uploads",
            "uploads",
            {
                "file_type": file_type,
                "q": q,
                "older_than": older_than,
                "before": before,
                "unused": unused,
                "ai_generated": ai_generated,
                "min_size": min_size,
                "expires_within": expires_within,
                "scope": scope,
                "sort": sort,
                "order": order,
                "limit": limit,
                "offset": offset,
            },
            timeout=timeout,
        )
        return pagina

    def aiterate(
        self,
        id_organization: str,
        *,
        file_type: FileType | None = None,
        q: str | None = None,
        older_than: int | None = None,
        before: datetime | str | None = None,
        unused: bool | None = None,
        ai_generated: bool | None = None,
        min_size: int | None = None,
        expires_within: int | None = None,
        scope: UploadScope | None = None,
        sort: UploadSort | None = None,
        order: Literal["asc", "desc"] | None = None,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> AsyncIterator[LibraryUpload]:
        """The library's files, chaining pages, with the filters of :meth:`list`.

        Do not delete what you are walking over: every deletion shifts the next page and skips files.
        That is what :meth:`bulk_delete` is for.
        """

        async def buscar(params: PageParams) -> Page[LibraryUpload]:
            return await self.list(
                id_organization,
                file_type=file_type,
                q=q,
                older_than=older_than,
                before=before,
                unused=unused,
                ai_generated=ai_generated,
                min_size=min_size,
                expires_within=expires_within,
                scope=scope,
                sort=sort,
                order=order,
                limit=params.limit,
                offset=params.offset,
                timeout=timeout,
            )

        return self._iterate_pages(buscar, limit=limit, offset=offset)

    async def get(
        self, id_organization: str, id_upload: str, *, timeout: float | None = None
    ) -> LibraryUpload:
        """One file. Ask for it again whenever you need a ``public_path`` that still works."""
        fichero: LibraryUpload = await self._one(
            self._path(id_organization, id_upload), "upload", timeout=timeout
        )
        return fichero

    async def publications(
        self, id_organization: str, id_upload: str, *, timeout: float | None = None
    ) -> builtins.list[UploadPublication]:
        """The publications that use this file and have not gone out yet, the earliest first. They are
        what makes deleting it answer an ``808``.

        It also comes back empty when whoever asks cannot read publications: how many there are is
        always in the file's ``pending_publications``.
        """
        pendientes: builtins.list[UploadPublication] = await self._one(
            self._path(id_organization, id_upload), "publications", timeout=timeout
        )
        return pendientes

    async def summary(
        self, id_organization: str, *, scope: UploadScope | None = None, timeout: float | None = None
    ) -> UploadsSummary:
        """What the library takes up, what expires in the next 7 days and what was uploaded today.

        ``scope`` only changes whose files ``expiring_soon`` counts.
        """
        resumen: UploadsSummary = await self._get(
            f"{self._organization_path(id_organization)}/uploads/summary", {"scope": scope}, timeout=timeout
        )
        return resumen

    async def update(
        self, id_organization: str, id_upload: str, body: UploadUpdate, *, timeout: float | None = None
    ) -> Upload:
        """Change a video's cover or whether the file is made with AI. Only what you send changes.

        ``{"ai_generated": False}`` unmarks it, except what the PlanVortex planner generated, which
        cannot be unmarked (error ``811``). Marking or unmarking also updates
        ``ai_generated.image`` on the publications that use the file and have not gone out yet.
        """
        fichero: Upload = await self._put_one(
            self._path(id_organization, id_upload), "upload", body, timeout=timeout
        )
        return fichero

    async def remove(
        self,
        id_organization: str,
        id_upload: str,
        *,
        force: bool = False,
        timeout: float | None = None,
    ) -> None:
        """Delete a file, and with a video its cover too. It cannot be undone.

        If a publication that has not gone out yet uses it, it is not deleted: error ``808``, with
        which ones in ``error.data["publications"]``. With ``force`` it is deleted anyway and taken out
        of all of them, which will go out without it, or fail if the network requires a file. To
        delete several, :meth:`bulk_delete`.
        """
        await self._delete(
            self._path(id_organization, id_upload),
            {"force_delete": True} if force else None,
            timeout=timeout,
        )

    async def bulk_delete(
        self, id_organization: str, body: BulkDeleteInput, *, timeout: float | None = None
    ) -> BulkDeleteResult:
        """Delete several files at once: a list of ``ids``, or everything that matches a ``filter``.
        **It cannot be undone**, so try it first with ``dry_run``: same answer, nothing deleted.

        .. code-block:: python

            unused_videos: UploadsFilter = {"file_type": "video", "older_than": 90, "unused": True}
            preview = await pv.uploads.bulk_delete(org_id, {"filter": unused_videos, "dry_run": True})
            print(len(preview["deleted"]), "videos,", preview["freed_bytes"], "bytes")

            while True:
                result = await pv.uploads.bulk_delete(org_id, {"filter": unused_videos})
                if not result["remaining"] or not result["deleted"]:
                    break

        - What a pending publication uses is **never** deleted here: it comes back in ``skipped`` with
          the ``808``. To force it, :meth:`remove` with ``force``, one at a time.
        - Each call deletes 500 files at most: what is left is in ``remaining``.
        - ``ids`` and ``filter`` together, or neither, is an ``814``, and so is a filter the whole
          library matches. A key that does not exist is an ``813``.

        And a filter WITH NO VALUE never leaves: ``{"file_type": "video", "older_than": days}`` with
        ``days`` at ``None`` is a ``TypeError`` that names it, and not a deletion without that filter.
        """
        borrado: BulkDeleteResult = await self._post(
            f"{self._organization_path(id_organization)}/uploads/bulk_delete",
            _bulk_delete_body(body),
            timeout=timeout,
        )
        return borrado

    async def import_files(
        self,
        id_organization: str,
        id_integration: str,
        files: Sequence[ImportFile],
        *,
        ai_generated: bool | None = None,
        ai_tool: str | None = None,
        timeout: float | None = None,
    ) -> ImportResult:
        """Bring files chosen in an integration — the Drive picker — into the library.

        The answer is PARTIAL on purpose: look at ``errors`` even when ``uploads`` brought something,
        because of six files four can get in. A ``2204`` means the provider has no bytes to give: a
        native Google document is not a file you can download.

        It is called ``import_files`` and not ``import`` because ``import`` is a Python keyword. It is
        the one name in this library that could not stay as the API writes it.

        ``ai_generated`` and ``ai_tool`` are the AI mark for the whole batch, as in :meth:`create`;
        a file can bring its own, which wins.
        """
        cuerpo: dict[str, object] = {
            "id_integration": require_id(id_integration, "id_integration"),
            "files": list(files),
        }
        if ai_generated is not None:
            cuerpo["ai_generated"] = ai_generated
        if ai_tool:
            cuerpo["ai_tool"] = ai_tool
        importacion: ImportResult = await self._post(
            f"{self._organization_path(id_organization)}/uploads/import",
            cuerpo,
            timeout=timeout,
        )
        return importacion

    def _organization_path(self, id_organization: str) -> str:
        return f"/organizations/{require_id(id_organization, 'id_organization')}"

    def _path(self, id_organization: str, id_upload: str) -> str:
        fichero = require_id(id_upload, "id_upload")
        return f"{self._organization_path(id_organization)}/uploads/{fichero}"


def _bulk_delete_body(body: BulkDeleteInput) -> dict[str, Any]:
    """The body as it travels: dates in ISO-8601 with their offset, and no filter left empty.

    In a listing an empty filter only brings too many results. Here they are deleted.
    """
    cuerpo: dict[str, Any] = dict(body)
    filtro = body.get("filter")
    if filtro is not None:
        cuerpo["filter"] = {clave: _filter_value(clave, valor) for clave, valor in filtro.items()}
    return cuerpo


def _filter_value(name: str, value: object) -> object:
    if value is None or (isinstance(value, str) and not value.strip()):
        raise TypeError(
            f"filter[{name!r}] has no value ({value!r}), and the files would be deleted without that "
            "filter. Give it one or take it out."
        )
    return format_datetime(value, field=name) if isinstance(value, datetime) else value


def _ai_fields(ai_generated: bool | None, ai_tool: str | None) -> dict[str, str]:
    """The AI mark as text fields of the multipart. ``None`` sends nothing: the file decides."""
    campos: dict[str, str] = {}
    if ai_generated is not None:
        campos["ai_generated"] = "true" if ai_generated else "false"
    if ai_tool:
        campos["ai_tool"] = ai_tool
    return campos
