"""GENERADO POR `scripts/generate_sync.py`. NO SE EDITA A MANO.

Gemelo sincrono de `src/planvortex/resources/uploads.py`.

Lo que haya que cambiar se cambia ALLI y se regenera con `uv run python scripts/generate_sync.py`;
la CI regenera y falla si hay diferencias.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence

from planvortex._core.files import FileSource, upload_part
from planvortex._core.pagination import Page, PageParams
from planvortex._shapes import ImportFile, ImportResult, UploadUpdate
from planvortex.resources_sync.base import Resource, require_id
from planvortex.types import Upload


class UploadsResource(Resource):
    """Upload, list, re-cover and delete the files a publication is built from."""

    def create(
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

            pv.uploads.create(org_id, "./hogaza.jpg")
            pv.uploads.create(org_id, bytes_, filename="hogaza.jpg")
            with open("video.mp4", "rb") as fh:
                pv.uploads.create(org_id, fh)

        ``content_type`` is worth passing whenever the name has no extension or lies: it is what
        decides ``file_type`` and ``file_format`` on the server (§ ``_core/files.py``).

        **Made with AI.** ``ai_generated=True`` declares it (TikTok then shows its AI label) and
        ``ai_tool`` names the tool. Leave it out and the file decides: one whose C2PA manifest or
        IPTC metadata says it was generated or edited with AI comes back with
        ``ai_generated["source"] == "detected"``. Do not send ``False`` by default: it would hide
        the mark the file carries.

        .. code-block:: python

            pv.uploads.create(org_id, "./promo.mp4", ai_generated=True, ai_tool="ElevenLabs")
        """
        campos = _ai_fields(ai_generated, ai_tool)
        with upload_part(file, filename=filename, content_type=content_type) as parte:
            fichero: Upload = self._post_one(
                f"{self._organization_path(id_organization)}/uploads",
                "upload",
                files=parte.files,
                data=campos or None,
                rewind=parte.rewind,
                repeatable=parte.repeatable,
                timeout=timeout,
            )
            return fichero

    def list(
        self,
        id_organization: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> Page[Upload]:
        """The library's files.

        The crops the platform makes for itself (``is_temporal``) are not here, and neither are video
        covers, which are another upload and travel inside theirs.
        """
        pagina: Page[Upload] = self._list(
            f"{self._organization_path(id_organization)}/uploads",
            "uploads",
            {"limit": limit, "offset": offset},
            timeout=timeout,
        )
        return pagina

    def iterate(
        self,
        id_organization: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> Iterator[Upload]:
        """The library's files, chaining pages."""

        def buscar(params: PageParams) -> Page[Upload]:
            return self.list(id_organization, limit=params.limit, offset=params.offset, timeout=timeout)

        return self._iterate_pages(buscar, limit=limit, offset=offset)

    def get(self, id_organization: str, id_upload: str, *, timeout: float | None = None) -> Upload:
        """One file. Ask for it again whenever you need a ``public_path`` that still works."""
        fichero: Upload = self._one(self._path(id_organization, id_upload), "upload", timeout=timeout)
        return fichero

    def update(
        self, id_organization: str, id_upload: str, body: UploadUpdate, *, timeout: float | None = None
    ) -> Upload:
        """Change a video's cover or whether the file is made with AI. Only what you send changes.

        ``{"ai_generated": False}`` unmarks it, except what the PlanVortex planner generated, which
        cannot be unmarked (error ``811``). Marking or unmarking also updates
        ``ai_generated.image`` on the publications that use the file and have not gone out yet.
        """
        fichero: Upload = self._put_one(
            self._path(id_organization, id_upload), "upload", body, timeout=timeout
        )
        return fichero

    def remove(
        self,
        id_organization: str,
        id_upload: str,
        *,
        force: bool = False,
        timeout: float | None = None,
    ) -> None:
        """Delete a file.

        With ``force`` it goes even if a publication still points at it; without it, a file in use is
        kept and only taken out of the library.
        """
        self._delete(
            self._path(id_organization, id_upload),
            {"force_delete": True} if force else None,
            timeout=timeout,
        )

    def import_files(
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
        importacion: ImportResult = self._post(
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


def _ai_fields(ai_generated: bool | None, ai_tool: str | None) -> dict[str, str]:
    """The AI mark as text fields of the multipart. ``None`` sends nothing: the file decides."""
    campos: dict[str, str] = {}
    if ai_generated is not None:
        campos["ai_generated"] = "true" if ai_generated else "false"
    if ai_tool:
        campos["ai_tool"] = ai_tool
    return campos
