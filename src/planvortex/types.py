"""The PUBLIC types of the package: the names you talk about the API with.

Underneath every one of them is ``planvortex._generated.models``, which comes out of the public
OpenAPI document and is never edited by hand. This file is the thin layer on top, and it does three
things a generator cannot:

1. **It gives them readable names.** In the generated module a schema is called
   ``PublicationsPublicationInput``, because the 16 documents of the specification are merged into
   one and a client's ``Plan`` is not an organization's ``Plan``. Here it is ``PublicationInput``.
   The ones describing *the same thing* across sections live in ``common.json`` and keep their bare
   name — ``Publication``, ``Account``, ``Upload``, ``Message``, ``Contact`` — which is what stops
   one server object from becoming two Python types.
2. **It publishes the value lists at runtime.** ``SOCIAL_NETWORKS`` is a real tuple you can iterate
   over and validate against, derived from the same ``Literal`` the type checker reads, so the two
   can never drift apart.
3. **It says what the type cannot say by itself**, such as that ``public_path`` expires.

**Everything here is a ``TypedDict``, so a resource is a plain ``dict``**: it is
``publication["_id"]`` and never ``publication.id``. That is deliberate, and it is the whole reason
this library does not use models — the primary key of every PlanVortex resource is called ``_id``,
and pydantic cannot have a field whose name starts with an underscore. The names of the API are not
translated either: ``_id`` is ``_id`` and ``id_organization`` is ``id_organization``, exactly as the
documentation you have open next to this says.

A NOTE ON THE ``Literal`` TYPES. ``SocialNetwork``, ``PublicationState`` and their friends are
closed unions, which is not what the Node library does — TypeScript can write an *open* enum
(``T | (string & {})``) and Python cannot: ``Literal[...] | str`` collapses to ``str`` and loses the
autocompletion, which is the worst of both worlds. So the closed one is what is published, and the
rule that follows from it is that **the arguments this library accepts are typed ``str``**, so a
network released after this version still works; only the fields it *returns* are narrowed. If you
compare one against a value this release does not know, the type checker will complain and the
runtime will not — the list grows, so ask ``pv.catalog.social_networks()`` instead of hardcoding it.
"""

from __future__ import annotations

from typing import Literal, TypeAlias, TypeGuard, cast, get_args

from planvortex import _shapes
from planvortex._generated import models as _models

# =================================================================================================
# Enumeraciones abiertas: el `Literal` para el comprobador y la tupla para el runtime
# =================================================================================================

SocialNetwork: TypeAlias = _models.SocialNetwork
"""A supported social network. The runtime list is :data:`SOCIAL_NETWORKS`."""

PublishableNetwork: TypeAlias = _shapes.PublishableNetwork
"""A network that accepts publications: thirteen of the fourteen. The runtime list is
:data:`PUBLISHABLE_NETWORKS`, and :func:`is_publishable_network` is what narrows a
:data:`SocialNetwork` down to it."""

CommentNetwork: TypeAlias = _models.CommentsCommentNetworkName
"""A network whose comments PlanVortex reads. The runtime list is :data:`COMMENT_NETWORKS`.

It is **not** :data:`PublishableNetwork` minus something: the two lists are independent.
``pinterest`` publishes and is NOT here — Pinterest's API does not let anyone read a pin's comments,
although the number does arrive in its metrics — just as ``google_business`` is here and does not
publish."""

ContactChannel: TypeAlias = _models.ContactChannel
"""Where a contact can be reached: a network with messaging, or ``email``.

It is a SUBSET of :data:`SocialNetwork` and not all of it — ``telegram`` and ``slack`` are
networks and not channels, because a bot cannot start a conversation with anybody. The runtime
list is
:data:`CONTACT_CHANNELS`."""

MessageType: TypeAlias = _models.MessageType
"""What kind of message it is. ``simple_message`` and ``file_message`` work on every network."""

IntegrationProviderName: TypeAlias = _models.IntegrationsIntegrationProviderName
"""A supported integration provider."""

MetricName: TypeAlias = _models.DashboardMetricName
"""A metric of the COMMON vocabulary — the one that can be added up across networks.

Closed on purpose, unlike :data:`SOCIAL_NETWORKS`: this is not a list that grows with every new
network, it is the translation that makes them comparable. A name that is not here is a network's
raw name and cannot be added to anything.
"""

# Estas cinco NO tienen un esquema propio en el spec: son enumeraciones declaradas en linea dentro
# de `Publication`, de `Upload` y de `AiPlan`, asi que el generador las emite como un `Literal`
# anonimo dentro del campo y no hay nada que importar. Se escriben aqui, y `tests/test_types.py`
# las compara contra el bundle: es la unica parte de este fichero que puede quedarse atras sola.

PublicationState: TypeAlias = Literal["ready", "withErrors", "sended", "draft", "publishing"]
"""The state of a publication.

``draft`` is never sent; ``ready`` is scheduled; ``publishing`` is in the network's hands right now;
``sended`` went out; ``withErrors`` failed and carries the reason in ``publication_errors``.
"""

PublicationType: TypeAlias = Literal["profile", "page", "group", "reels", "stories", "message"]
"""Where inside the network a publication goes: profile, page, group, reel, story or message."""

FileType: TypeAlias = Literal["video", "image"]
"""``image`` or ``video``."""

UploadScope: TypeAlias = Literal["mine", "organization"]
"""Whose files, when the one asking is a signed-in USER: ``mine`` (their own, plus the ones apps and
integrations uploaded) or ``organization`` (everyone's, which needs the
``client_organization_files:delete`` permission; error ``520`` without it). With app credentials it
changes nothing: an app always sees every file.
"""

UploadSort: TypeAlias = Literal["creation_date", "size", "name", "cleanup_date"]
"""What the library is sorted by. With ``cleanup_date``, the files that have no date always come last."""

FileFormat: TypeAlias = Literal["mp4", "jpeg", "gif", "png", "jpg"]
"""The format of the STORED bytes.

``heic``/``heif`` get in through the door — that is what an iPhone produces — but never come back
out: they are converted to JPEG while being ingested.
"""

EngagementBase: TypeAlias = Literal["reach", "impressions", "followers"]
"""What a publication's engagement rate is divided by.

Not every network reports reach, so it falls back: ``reach``, else ``impressions``, else
``followers`` (which is all there is on Bluesky and on Discord). **Two rows with different bases are
not comparable**: if you put them in the same table, say which one it is.
"""

AiPlanState: TypeAlias = Literal["pending", "generating", "generated", "validated", "failed", "cancelled"]
"""The state of an AI plan. ``pending`` and ``generating`` are the two you poll on."""

AiPlanResultsSort: TypeAlias = Literal[
    "engagement_per_publication",
    "engagement",
    "impressions",
    "reach",
    "credits_per_engagement",
    "credits_spent",
    "week_start",
]
"""What the results of the AI plans can be ordered by.

Each one carries its natural direction and there is no ``order``: ``credits_per_engagement`` is
better the LOWER it is, ``week_start`` goes newest first and everything else highest first. Plans
without the value go last, whatever the direction.
"""

PlannerTemplateName: TypeAlias = Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]
"""What an AI plan is generated FROM: the source of the content, not a different flow.

Publish days, language, tone, ``shared`` and the images stay cross-cutting options, and each
template declares which of them it accepts. It is **closed** on purpose, unlike the Node library's:
here a template you have not heard of goes red where you branch on it instead of slipping through.
"""

PlannerTemplateFieldType: TypeAlias = Literal[
    "text", "textarea", "url", "boolean", "select", "date", "uploads_with_description", "catalog_products"
]
"""The control one field of the source step needs.

``uploads_with_description`` (photos, each with its own description) and ``catalog_products``
(products read live from a connected catalogue) are the signal that the field needs a component of
its own; the rest are ordinary controls.
"""

# --- las tuplas de runtime -----------------------------------------------------------------------
#
# Se derivan del propio `Literal` con `get_args` y no se copian a mano: son las dos caras de lo
# mismo, y una lista copiada se queda atras en la primera red nueva sin que nadie lo note — hasta
# que un `if red in SOCIAL_NETWORKS` empieza a decir que no a una red que si existe.

SOCIAL_NETWORKS: tuple[SocialNetwork, ...] = cast("tuple[SocialNetwork, ...]", get_args(SocialNetwork))
"""Every social network this release knows about, as a tuple you can iterate at runtime.

**The list grows** — it has gone from six to fourteen in two years — so treat a value you do not
recognise as a network you have not heard of yet, never as an error. What is authoritative at any
moment is ``GET /social_networks``; this tuple is what shipped with this version of the package.

They do not all do the same things, either: ``whatsapp`` is messaging with no feed and
``google_business`` is a business listing that receives reviews, so neither of them publishes. The
capabilities are published by ``GET /social_capabilities``.
"""

PUBLISHABLE_NETWORKS: tuple[PublishableNetwork, ...] = cast(
    "tuple[PublishableNetwork, ...]", get_args(PublishableNetwork)
)
"""The networks that accept publications, as a tuple you can iterate at runtime.

It is :data:`SOCIAL_NETWORKS` minus ``google_business``, and it grows the same way. Authoritative
at any moment is ``GET /allowed_social_publications``; this is what shipped with this version.
"""

COMMENT_NETWORKS: tuple[CommentNetwork, ...] = cast("tuple[CommentNetwork, ...]", get_args(CommentNetwork))
"""The networks whose comments PlanVortex reads. Also grows.

Knowing that a network has comments is not enough to know what you can do with them: Instagram, X
and Bluesky do not let you delete somebody else's, LinkedIn has no "hide", and Google Business only
lets you delete **your own** reply. That matrix is ``GET /social_comment_actions``.
"""

CONTACT_CHANNELS: tuple[ContactChannel, ...] = cast("tuple[ContactChannel, ...]", get_args(ContactChannel))
"""Every channel a contact can be reached on."""

MESSAGE_TYPES: tuple[MessageType, ...] = cast("tuple[MessageType, ...]", get_args(MessageType))
"""Every kind of message.

``comment_message`` and ``publication_message`` are in the list but **cannot be sent through the
public API**: both need the identifier of what they are answering and the endpoint does not read it
from the body, so the message would leave with no recipient.
"""

INTEGRATION_PROVIDERS: tuple[IntegrationProviderName, ...] = cast(
    "tuple[IntegrationProviderName, ...]", get_args(IntegrationProviderName)
)
"""The third-party tools an organization can pull material from. Grows too.

An **integration** is not an **app**: an app (:data:`ClientApp`) is API access to PlanVortex. Half
the marketing copy has called both the same thing; this library does not.
"""

PUBLICATION_STATES: tuple[PublicationState, ...] = cast(
    "tuple[PublicationState, ...]", get_args(PublicationState)
)
"""Every state a publication can be in."""

PUBLICATION_TYPES: tuple[PublicationType, ...] = cast(
    "tuple[PublicationType, ...]", get_args(PublicationType)
)
"""Everywhere inside a network a publication can go."""

AI_PLAN_STATES: tuple[AiPlanState, ...] = cast("tuple[AiPlanState, ...]", get_args(AiPlanState))
"""Every state an AI plan can be in."""

PLANNER_TEMPLATES: tuple[PlannerTemplateName, ...] = cast(
    "tuple[PlannerTemplateName, ...]", get_args(PlannerTemplateName)
)
"""Every planner template this release knows about, as a tuple you can iterate at runtime.

**This list grows too**, and what is authoritative at any moment is ``GET /planner_templates`` —
which also publishes what each one COSTS, and that is the part you must never copy: a price written
by hand in your interface shows what the server no longer charges.
"""

# =================================================================================================
# Catalogo
# =================================================================================================

SocialLimits: TypeAlias = _models.CatalogSocialLimits
"""The per-network limits: characters, images, video duration, file size.

Published by the server, which is who validates them — whoever enforces a limit is who gets to
announce it. Bluesky carries **two** different counts of the same text (300 graphemes in
``characters`` and 3.000 bytes in ``max_post_bytes``) because ``len()`` lies in both directions. A
``0`` in ``max_post_bytes``, ``comment_characters`` or ``title_characters`` means "this network does
not measure that", never "zero".

**Every number comes with its UNIT**, in ``character_units`` and ``title_units``: a 280 says nothing
until you know X counts WEIGHT (``x_weighted``) and Threads counts graphemes. Count in that unit and
you get the server's verdict before sending.
"""

SocialLimitsMap: TypeAlias = _models.CatalogSocialLimitsMap
"""One number per network, with EVERY network present."""

CharacterUnit: TypeAlias = _models.CatalogCharacterUnit
"""The unit a network counts its ``characters`` limit in (``SocialLimits["character_units"]``).

- ``utf16``: UTF-16 code units, JavaScript's ``String.length``. NOT Python's ``len()``, which counts
  code points: an emoji outside the BMP is 1 for ``len()`` and 2 here. ``len(text.encode("utf-16-le")) // 2``
  gives the right number.
- ``graphemes``: what a person calls one character. Bluesky and Threads.
- ``x_weighted``: X's weighted length, as ``twitter-text`` computes it: every link counts 23 however
  long it is, Latin text counts 1 and any emoji or Chinese, Japanese or Korean character counts 2.

A unit this release does not know may appear: when you cannot count in it, skip the local check and
let the API answer.
"""

TitleUnit: TypeAlias = _models.CatalogTitleUnit
"""The unit a network counts its ``title_characters`` limit in.

``code_points`` (Python's ``len()``) on Pinterest, ``utf16`` everywhere else.
"""

AspectRatios: TypeAlias = _models.CatalogAspectRatios
"""The crops a network accepts, as a number and as it is written. Parallel indices."""

SocialCapabilities: TypeAlias = _models.CommentsSocialCapabilities
"""What a network can do: publish, messages, products, webhooks, persistent menu, comments."""

PublicationLimits: TypeAlias = _shapes.PublicationLimits
"""The caps of a publication that do not depend on the network. Today, only its manual retries.

Written by hand because the specification declares it inline and the generator only emits
``components/schemas``; ``tests/test_shapes_parity.py`` is what keeps it honest.
"""

PlannerTemplate: TypeAlias = _models.CatalogPlannerTemplate
"""One planner template, as ``GET /planner_templates`` publishes it.

**``generates_images: False`` means the pictures come from the SOURCE** — the user's own, the
catalogue's — and the plan spends no image credits at all: the same week of 7 publications with a
picture on each goes from 519 credits to 48. That is worth saying BEFORE the plan is created, not
after.

And ``regenerate`` is per template: the one that did not generate the picture cannot regenerate
it. Offering that button anyway charges the user 70 credits to replace their own photo with an
invented one.

``unsupported_networks`` are the networks whose accounts a plan of that template cannot carry
(2120): filter the accounts you offer with it, instead of letting the user pick a YouTube account
for a week of product photos.
"""

PlannerTemplateField: TypeAlias = _models.CatalogPlannerTemplateField
"""One field of the source step.

``max`` and ``min`` are in the FIELD's own units: characters of a text, items of a list, and
**days** of a date — the 60 of ``event_date`` are how far ahead of the plan week the countdown
may point. Read them from here: hardcoding them is how an interface ends up rejecting at a number
the server does not use, or accepting one it does.
"""

CommentActions: TypeAlias = _models.CommentsCommentActions
"""What can be done with a network's comments, one by one. It is what decides which buttons exist.

Published separately from :data:`SocialCapabilities` and on purpose: knowing that a network *has*
comments says nothing about whether you may hide one or delete somebody else's.
"""

AttachmentType: TypeAlias = _models.CatalogAttachmentType
"""One kind of file a network takes when you answer: ``kind`` (``image``, ``video`` or
``document``, which is a PDF), its formats in ``mime_types`` and its weight limit in
``max_size_mb`` (1 MB = 1,048,576 bytes)."""

Attachments: TypeAlias = _models.CatalogAttachments
"""What a network takes in ONE place: a private message or a reply to a comment.

- An empty ``types`` means no files there (Bluesky's private messages, Instagram's replies).
- ``max_files`` is how many go in one send: 1 today, 0 where there are none.
- ``text_with_file`` says whether the text travels with the file, as its caption, counted against
  ``caption_characters``. When it is ``False`` (Messenger, Instagram) the network does not join
  them: the text goes first as a message of its own, with the usual limit.
- ``text_required`` says whether a send WITH a file still needs text. Only LinkedIn, in replies;
  where there are no files it is ``True``.

It is what the server checks before calling the network (error 1518), so it is not copied: ask for
it with ``pv.catalog.social_reply_attachments()``.
"""

ReplyAttachments: TypeAlias = _models.CatalogReplyAttachments
"""What a network takes when you answer: in a private message (``messages``) and in a reply to a
comment (``comments``)."""

# =================================================================================================
# Cliente, organizacion y plan
# =================================================================================================

Client: TypeAlias = _models.ClientsClient
"""A client: who contracts the plan, and who the organizations hang from."""

ClientPlan: TypeAlias = _models.ClientsPlan
"""A client's SUBSCRIPTION, which is not the same as the resources it hands out — those are in
``plan_data``.

Reading ``plan_identifier`` to work out the limits is the classic mistake: a ``custom`` plan carries
its own.
"""

PlanData: TypeAlias = _models.PlanData
"""The resources a plan hands out. On a client it is what was contracted; on an organization, the
share assigned to it.

CAREFUL WITH THE SUM: what is assigned to a client's organizations can never exceed what the client
has contracted — asking for more comes back as a 1400-1408.

STORAGE IS NOT HERE: no plan limits how much space the files take up. What stops an upload is the
daily limit (:data:`DailyUpload`), and files nobody uses expire.
"""

PlanUseData: TypeAlias = _models.PlanUseData
"""What is being CONSUMED right now: a :data:`PlanData` plus ``publications``, ``users`` and
``space``.

``space`` is what the files take up, in BYTES, and it is information: there is no limit to compare it
against.

``publications`` is a METRIC, not a quota — publications are unlimited on every plan — so there is
no ceiling to compare it against: do not draw it as a bar. What throttles whoever publishes too
much is RATE (a per-hour cap per account, and the per-network daily caps in ``GET /social_limits``),
not the plan.

Not to be confused with :data:`PlanUse`, which is the dashboard's whole block: consumption, what
was handed down, and the limits together.
"""

Organization: TypeAlias = _models.Organization
"""An organization: the container of accounts, publications and files. They nest.

``actual_plan`` is what was ASSIGNED, and **it is missing when nothing was assigned** — then the
organization shares the plan of the first parent that has one, or the client's unallocated
remainder. For the numbers that really apply, ask for :data:`Limit`.
"""

Limit: TypeAlias = _models.OrganizationsLimit
"""What actually applies to one organization, already resolved. This is the number to show."""

ClientUpdate: TypeAlias = _shapes.ClientUpdate
"""What a client lets you change: its name and its type. Anything else is ignored, not rejected."""

ClientWithOrganizations: TypeAlias = _shapes.ClientWithOrganizations
"""A client with its root organizations inside, as the shortcut listing returns them."""

OrganizationCreate: TypeAlias = _models.OrganizationsOrganizationCreate
"""What you send to create an organization, root or child. ``actual_plan`` is the quota it is given.

The specification declares the same shape twice, once per route; they are the same body and this is
the one type for both.
"""

OrganizationUpdate: TypeAlias = _models.OrganizationsOrganizationUpdate
"""What you send to change an organization: its quota, its statistics settings.

**The name is not in here and that is not an omission**: the server keeps the current one and
ignores whatever arrives, on both routes. An organization is named when it is created.
"""

OrganizationUse: TypeAlias = _shapes.OrganizationUse
"""What an organization spends, what it has already handed down and what its client uploaded today.
They only travel when asked."""

OrganizationUser: TypeAlias = _models.OrganizationsUser
"""A person with a role in an organization. Their identifier is ``id``, Keycloak's, not an ``_id``:
these people do not live in PlanVortex's database.
"""

StatsSettings: TypeAlias = _models.StatsSettings
"""Whether the robot refreshes this organization's statistics by itself.

``auto_refresh_twitter`` is the one that spends real money: on X, measuring costs credits.
"""

AiContext: TypeAlias = _models.AiContext
"""The brand context the AI writes with for this organization."""

AiSettings: TypeAlias = _models.ClientsAiSettings
"""A client's AI provider configuration (BYOK), scope by scope.

A scope set to ``None`` deletes its configuration and returns that scope to PlanVortex's credits.
"""

SocialCredentials: TypeAlias = _models.SocialCredentials
"""An organization's own application credentials (BYOB). The secrets never come out."""

SocialCredentialsInput: TypeAlias = _models.OrganizationsSocialCredentialsInput
"""The credentials as they are SENT. Write-only: nothing that goes in here ever comes back.

All three are needed the first time; afterwards, whatever is omitted is kept.
"""

# =================================================================================================
# Conexion de cuentas
# =================================================================================================

ConnectLink: TypeAlias = _models.Link
"""How ONE network is connected.

Almost always it is a link: you send the user there and the network returns them to PlanVortex,
which completes the connection. **Almost — so look at ``authorization["type"]``, not at whether
``link`` is empty.** There are two exceptions, and neither of them fails visibly if you treat it
as one:

* **WhatsApp has no authorization URL at all.** Its sign-up is Meta's Embedded Signup, a popup your
  own page raises with the Facebook JavaScript SDK, which answers over ``postMessage`` with data
  (the ``waba_id``, the ``phone_number_id``) that does not fit in a query string. Its ``link`` is the
  empty string and the popup's parameters travel in ``authorization``.
* **Telegram has a link and still is not a redirect.** It opens a private chat with the PlanVortex
  bot, and nobody comes back from it: the account is born when the person adds that bot to their
  channel, and it is announced over the WebSocket and the ``new_account`` webhook. Open it in
  another tab and keep listening.
"""

ConnectToken: TypeAlias = _shapes.ConnectToken
"""The temporal token a PERSON connects an account with: the hosted ``url`` and the ``token`` itself.

Fifteen minutes, one organization, one connection, and it cannot issue another token.
"""

AccountSelection: TypeAlias = Literal["planvortex", "integrator"]
"""Who shows the screen where the person picks which accounts to enable. ``"planvortex"`` is the
default; with ``"integrator"`` the person comes back to your ``redirect_uri`` with a connect session
and the picker is yours. See :data:`ConnectSession`.
"""

ConnectSession: TypeAlias = _models.AccountsConnectSession
"""A connection in ``account_selection="integrator"`` mode: what your user authorized, so your app
can show its own picker and confirm with ``accounts.confirm_connect_session()``.

Only the app that issued the token can read it. ``accounts`` are the ones THIS authorization
brought back, never other pending accounts of the organization; ``already_enabled`` marks a
reconnection, which takes no slot; and ``accounts_used`` / ``accounts_limit`` are the plan counter.
A ``returned`` session lives thirty minutes.
"""

ConnectSessionAccount: TypeAlias = _models.AccountsConnectSessionAccount
"""One account of a :data:`ConnectSession`: an :data:`Account` plus ``already_enabled``."""

ConnectResult: TypeAlias = _shapes.ConnectResult
"""What completing a connection leaves: accounts, still DISABLED, and where to send the user next."""

EnableResult: TypeAlias = _shapes.EnableResult
"""What enabling an account leaves, which is only the place to send the user afterwards, if any."""

SocialAuthorizationMethod: TypeAlias = _models.AccountsSocialAuthorizationMethod
"""How a network is authorized: ``redirect`` (twelve of the fourteen), ``meta_embedded_signup``
(WhatsApp) or ``telegram_bot`` (Telegram).

**It is a union pretending to be one type.** OpenAPI cannot say "these five fields only when ``type``
is ``meta_embedded_signup``", so the generated shape declares all of them optional — and reading
``authorization["app_id"]`` off it passes ``mypy --strict`` while raising ``KeyError`` against a
``redirect`` entry. :func:`is_redirect_authorization`, :func:`is_meta_embedded_signup` and
:func:`is_telegram_bot_authorization` narrow it to :data:`RedirectAuthorization`,
:data:`MetaEmbeddedSignupAuthorization` and :data:`TelegramBotAuthorization`, which do say it.

**And the list grows**: skipping a ``type`` this version does not know is an honest answer, sending
somebody to a ``link`` because the ``if/elif`` did not cover their case is not.
"""

RedirectAuthorization: TypeAlias = _shapes.RedirectAuthorization
"""``authorization`` when the network is authorized with a URL. Narrowed by
:func:`is_redirect_authorization`."""

MetaEmbeddedSignupAuthorization: TypeAlias = _shapes.MetaEmbeddedSignupAuthorization
"""``authorization`` when the network is authorized with Meta's popup — WhatsApp, and nothing else.
Narrowed by :func:`is_meta_embedded_signup`."""

TelegramBotAuthorization: TypeAlias = _shapes.TelegramBotAuthorization
"""``authorization`` when the network is connected by adding the PlanVortex bot to a channel —
Telegram, and nothing else. The one entry with a ``link`` that is not a redirection. Narrowed by
:func:`is_telegram_bot_authorization`."""

# =================================================================================================
# Recursos
# =================================================================================================

Account: TypeAlias = _models.Account
"""A social account connected to an organization.

On Discord an account is a **channel**, not a profile: publishing to two channels of the same server
spends two accounts of the plan. ``error_code`` other than ``0`` means the connection broke — expired
token, permission taken away — and it has to be connected again.

On LinkedIn one authorization brings two kinds of account: the **personal profile** of whoever
authorizes and each **page** they manage. Both publish and have statistics, but only pages have a
comment inbox: LinkedIn does not let any app read the comments on a personal profile, so every
``comments`` call on one raises error 2600. Tell them apart with ``extra_data["is_personal_profile"]``;
absent means a page (those connected before profiles existed).

On TikTok comments need a second authorization of the same account (TikTok API for Business,
personal and Business accounts alike), turned on from the PlanVortex dashboard. Until then the
account publishes and has statistics, and every ``comments`` call raises error 2600.
``extra_data["tiktok_business"]`` says whether they are on (``comments``) and carries
``error_code`` 2804 when they have to be turned on again, without touching the account's own
``error_code``.
"""

AccountMetrics: TypeAlias = _models.AccountsMetricModel
"""The series of one account metric, already grouped.

``group`` says what each row covers: a range of 31 days or fewer is grouped by day, up to 720 by
month, and beyond that by year. The ``name`` values are the network's RAW names — the same ones the
metric list returns — and not the common vocabulary.
"""

AccountMetricNames: TypeAlias = _models.AccountsMetricList
"""The RAW metric names of one network, which is what the metrics endpoint takes and returns.

They are NOT the common vocabulary (:data:`MetricName`): here each network speaks its own language,
``page_impressions`` against ``total_interactions`` against ``allPageViews``, and two of them cannot
be added together.
"""

AccountUpdate: TypeAlias = _shapes.AccountUpdate
"""What a connected account lets you change: the name it is shown under here and, on Discord, what
is brought in from the channel (``comments_settings``)."""

AccountCommentsSettings: TypeAlias = _shapes.AccountCommentsSettings
"""What goes into an account's comment inbox. Discord only: ``all_channel_messages`` brings in every
message people write in the channel, and not just what is addressed to the brand."""

PersistentMenu: TypeAlias = _models.AccountsPersistentMenu
"""The chat's fixed menu, in Meta's format. Only the networks with messaging have one."""

Destination: TypeAlias = _models.PublicationsDestination
"""A place INSIDE the account a publication can be sent to: on Pinterest, a board.

What ``accounts.destinations()`` and ``accounts.destination()`` return — what you SHOW in a picker.
What you SEND when creating the publication is :data:`PublicationDestination`, with ``id`` as the
identifier (always a string) and ``name`` only as a label.

``privacy`` is worth showing: a pin on a ``SECRET`` board is seen by nobody else, and afterwards
nothing in the statistics explains why it has no impressions. And ``sections`` only comes in the
detail of one destination, never in the list.
"""

PublicationDestination: TypeAlias = _models.PublicationDestination
"""A publication's ``destination``: the board it goes to. See :data:`PublicationInput`.

Only ``id`` decides (and ``section_id``, to send it to a section of the board). ``name`` and
``section_name`` are labels for display — "Recipes > Desserts" — and the server never checks them.
"""

PublishSettings: TypeAlias = _models.PublicationsPublishSettings
"""What an account allows WHEN PUBLISHING, read from the network right now: what
``accounts.publish_settings()`` returns. Today only TikTok, whose content sharing guidelines ask
any app that posts to show it before posting. Values are in the publication's vocabulary:
``visibility_options`` is what you send back in ``visibility``.
"""

Upload: TypeAlias = _models.Upload
"""A file in the organization's library.

CAREFUL WITH ``public_path``: it is a **signed, temporary** URL, not a permanent link. It stays
byte-identical within the same hour — so caching it that long is correct — and stops working after
that. Storing it in your database is the classic mistake: three days later every thumbnail is
broken. Ask for the upload again when you need it.
"""

LibraryUpload: TypeAlias = _models.UploadsLibraryUpload
"""A file of the library WITH ITS USE: what the listing and the detail return.

- ``pending_publications``: how many publications that have not gone out yet use it. While it is not
  ``0``, it cannot be deleted in bulk.
- ``cleanup_date``: when PlanVortex will delete it if nobody uses it before. **Files are not kept
  forever**: they expire 30, 60 or 90 days after their last use, depending on the plan. It is absent
  while the file is in a scheduled publication, because then it is not deleted.
"""

UploadPublication: TypeAlias = _models.UploadsUploadPublication
"""A pending publication that uses a file, projected: it is not a whole :data:`Publication`."""

UploadsFilter: TypeAlias = _shapes.UploadsFilter
"""Which files ``uploads.bulk_delete`` deletes: the same filters as ``uploads.list``."""

UploadsSummary: TypeAlias = _models.UploadsUploadsSummary
"""What an organization's library takes up, in bytes, and what is about to expire.

It is information: no plan limits the space. ``organization`` is this one alone; ``pool``, every
organization that shares a plan with it. It counts the files of every member, covers included, so
adding up the sizes of the listing can give less.
"""

DailyUpload: TypeAlias = _models.DailyUpload
"""What a client has uploaded today and what it can upload per day, in bytes. The limit is 1 GB for
each account of the plan (1 GB in total on the free one), it belongs to ALL its organizations
together, and deleting files does not give it back. Past it, uploading is an ``815`` until
``resets_at``.
"""

MonthlyReplies: TypeAlias = _models.MonthlyReplies
"""The replies a client has sent from the inbox this month (to comments, reviews and private
messages, all together) and its limit. On the free plan ``limit`` is the month's allowance and past
it replying is a ``515`` until ``resets_at``; on the paid plans ``limit`` is ``None``, with no cap, and
``used`` still counts. Reading, hiding, deleting and marking as read spend nothing. It belongs to
the CLIENT: all its organizations share it. Missing with a server older than December 2026.
"""

BulkDeleteInput: TypeAlias = _shapes.BulkDeleteInput
"""What ``uploads.bulk_delete`` deletes: ``ids`` or ``filter``, never both."""

BulkDeleteResult: TypeAlias = _models.UploadsUploadsBulkDelete
"""What a bulk deletion did, or what it would do if it went with ``dry_run``.

**Look at ``skipped`` and ``remaining`` even when it went well**: what a pending publication uses is
not deleted and comes back in ``skipped`` with the ``808``, and what did not fit in the call (500
files at most) is counted in ``remaining``. With ``dry_run`` there is no cap: ``deleted`` brings
everything that matches.
"""

UploadUpdate: TypeAlias = _shapes.UploadUpdate
"""What an upload lets you change: a video's cover and whether the file is made with AI. Only what you
send changes.
"""

ImportFile: TypeAlias = _shapes.ImportFile
"""One file of an integration to bring into the library, as the provider's picker described it."""

ImportFileError: TypeAlias = _shapes.ImportFileError
"""One file that did not get in, and why. Not to be confused with the :class:`planvortex.FileError`
exception: this is data inside a **successful** response.
"""

ImportResult: TypeAlias = _shapes.ImportResult
"""The result of an import, which is PARTIAL on purpose: look at ``errors`` even when it worked."""

FileProperties: TypeAlias = _models.FileProperties
"""Width, height, duration and size of a file, plus which networks it fits in **by its crop**."""

AiImageOrigin: TypeAlias = _models.AiImageOrigin
"""Which model an image came from: the ``ai_generated`` of an :data:`Upload`.

**Only images the AI generated carry it**, never an uploaded photo or a shop's product photo, and it
cannot be edited. It is what you need for YOUR part of the EU AI Act: article 50(4) makes whoever
publishes responsible for telling the audience when a generated image could pass for real, and with
this field you show the label in your own product. PlanVortex puts the mark in the file itself
(C2PA, IPTC and SynthID with the default model); the C2PA does not survive a crop, the IPTC does.
"""

PublicationAiGenerated: TypeAlias = _models.PublicationAiGenerated
"""Which part of a :data:`Publication` the AI generated. **Absent means nothing.**

``text`` is set by the planner when the draft is created and does not change even if the text is
rewritten: it says where it came from, not who reviewed it. ``image`` is recomputed from the files
every time the publication is saved, so replacing the generated image with a photo of your own turns
it off.
"""

PublicationPending: TypeAlias = _models.PublicationPending
"""The network is still **processing** what was sent and PlanVortex is waiting to publish it: the
``pending_publish`` of a :data:`Publication`. Today that is an Instagram video that Meta takes longer
than ~30 seconds to process. The publication stays in ``publishing`` for up to 10 minutes, and
PlanVortex asks Instagram again by itself about once a minute.

**Wait for it. Do not retry it or create it again**, or the video goes out twice. No webhook
announces the outcome: read the publication again after ``next_check``. While it is present the
publication cannot be updated (error 921). ``temp_keys`` and ``data`` are PlanVortex's own
bookkeeping.
"""

Publication: TypeAlias = _models.Publication
"""A publication: scheduled, sent or failed.

TWO THINGS THAT SURPRISE PEOPLE, both checked against the server:

- **``files`` arrives POPULATED**: whole :data:`Upload` objects, not identifiers. Identifiers are
  what you SEND (see :data:`PublicationInput`).
- **``id_account`` changes shape depending on the operation**: the single-publication ones (create,
  read, retry) return it resolved, and the listing and the update return it as an identifier. Use
  :func:`account_id` or :func:`account` instead of assuming either.

If ``state`` is ``withErrors``, the reason is in ``publication_errors`` — which is a LIST — and its
``code`` is a PlanVortex catalogue code, never an HTTP status.

**``expired_files`` says the publication has LOST files**: they were in a draft or in a failed one that
nobody touched in time, and they expired. While there is any it does not go out (a ``2509`` in
``publication_errors``): change its files or its text, or accept publishing it without them with
``publications.update(..., {"expired_files": None})``.
"""

PublicationInput: TypeAlias = _shapes.PublicationInput
"""What you send to create or update a publication. Here ``files`` ARE identifiers.

``publish_date`` accepts a ``datetime`` as well as an ISO-8601 string and the library serializes it
— but **it has to carry a timezone**. A naive ``datetime`` raises instead of guessing: assuming UTC
publishes at the wrong time for whoever is in Madrid, and assuming the process's local zone does it
for whoever is in Docker.

That ``datetime`` is why this is the one shape written by hand on top of the generated type: OpenAPI
has a ``string`` with ``format: date-time`` and no way to say "or the language's own date". Its
``social_network`` is :data:`PublishableNetwork`, which is **thirteen** networks and not fourteen.
"""

PublicationErrorDetail: TypeAlias = _models.PublicationError
"""One reason a publication failed, as it travels inside ``publication_errors``.

NOT to be confused with :class:`planvortex.PublicationError`, which is the EXCEPTION this library
raises when a request fails. This is data inside a **successful** response: the publication was
saved, and here is why it did not go out.
"""

PublicationRetryResult: TypeAlias = _models.PublicationsPublicationRetry
"""What retrying leaves: the publication as it ended up, plus the cap the server enforces.

Read ``max_retries`` from here instead of hardcoding a 3: it is the same number the server checks.
"""

PublicationStats: TypeAlias = _models.PublicationStats
"""The raw metric breakdown the network gives, which is not the same on any two networks."""

PublicationMetrics: TypeAlias = _models.NormalizedMetrics
"""The metrics that are comparable between networks: the ones you can add up in one chart."""

PublicationStatsHistory: TypeAlias = _models.PublicationsPublicationStatsHistory
"""The historical series of one publication, plus its last measurement."""

PublicationStatsPoint: TypeAlias = _models.PublicationsPublicationStatsPoint
"""One measurement of the series: the RUNNING TOTAL at that date, not the day's increment."""

PublicationsStatsResult: TypeAlias = _models.PublicationsPublicationsStatsList
"""The aggregates and the page returned by the publication stats listing."""

Comment: TypeAlias = _models.CommentsComment
"""A comment, or a Google Business review.

Only ``read`` and ``replied`` are ours. Everything else is what the network said, and a live read
overwrites what was stored. THREE THINGS SURPRISE PEOPLE:

- **``id_publication`` is missing** when the comment does not hang off a publication of ours, and
  that is not rare: a Google Business review hangs off the LISTING (there ``publication_external_id``
  is ``locations/{id}``), and a video uploaded by hand or a post older than PlanVortex also get
  comments. What always identifies the target is ``publication_external_id``. On Discord it can be
  the other way round: what is written in the channel itself hangs off the CHANNEL, and there
  ``id_publication``, when present, says which post it answers.
- **``id_account`` and ``id_publication`` change shape depending on the operation**: the inbox
  returns them populated and everything else — the live threads, the reply, the update — returns
  them as strings. Same asymmetry as ``Publication["id_account"]`` and covered the same way, with
  :func:`account_id` / :func:`account` and :func:`publication_id` / :func:`publication`.
- **``text`` can be empty and that is not a failure**: a stars-only review carries no text at all,
  so render ``rating`` beside it instead of treating the row as broken.
"""

CommentAuthor: TypeAlias = _models.CommentsCommentAuthor
"""Who wrote a comment. ``is_own`` tells ours apart from a third party's."""

CommentThread: TypeAlias = _models.CommentsCommentThread
"""A thread read LIVE: what the network says right now, already reconciled with what was stored.

``credits_consumed`` is real money and only on X — one credit per reply returned, ``0`` on every
other network — and ``next_cursor`` is the network's opaque token, handed back AS IS as ``offset``
on the next call. Its absence means there are no more pages.
"""

CommentUpdate: TypeAlias = _shapes.CommentUpdate
"""What you send to change a comment: ``read`` (ours) and/or ``hidden`` (the network's)."""

CommentReplyResult: TypeAlias = _shapes.CommentReplyResult
"""What replying leaves: the comment answered, our reply, and what X charged.

``reply`` **can arrive without ``_id``**: the network publishes first and the row is written
afterwards, and that write is not allowed to fail the request. ``comment["our_reply_external_id"]``
always identifies it.
"""

Contact: TypeAlias = _models.Contact
"""A contact in the organization's address book."""

ContactCreate: TypeAlias = _models.ContactsContactCreate
"""What you send to create a contact.

``social_identifiers`` is NOT optional: a contact with no channel is a contact nobody can write to,
and the server rejects it with error 1601.
"""

ContactUpdate: TypeAlias = _models.ContactsContactUpdate
"""What you send to change a contact.

**``extra_data`` is destructive**: it is the one field the server writes with whatever arrives
instead of merging it, so omitting it DELETES the contact's own fields. The other three are kept
when they do not travel.
"""

ContactExtraData: TypeAlias = _models.ContactExtraData
"""A contact's own fields: the address block and the six free properties."""

SocialIdentifier: TypeAlias = _models.SocialIdentifier
"""The same contact, on one channel. Either a social network or ``email``.

**On WhatsApp there may be no phone number.** Since 2026 Meta leaves the number out for people who
use a WhatsApp username and have not dealt with that business number by phone in the last 30 days.
What always arrives is ``user_id``, their BSUID (``ES.13491208655302741918``), and without a phone it
is also the ``external_identifier``. It has a country code and a dot in front, so it never looks
like a phone number: don't show it or dial it as one. You can still write to them.
"""

SocialIdentifierInput: TypeAlias = _models.ContactsSocialIdentifierInput
"""The same, as it is SENT: here ``_id`` is optional and the server assigns one.

Two types and not one because the one that comes back always carries ``_id`` and the one you send
almost never does; with a single type, either you demand an identifier that does not exist yet or
you stop guaranteeing the one that does.
"""

Message: TypeAlias = _models.Message
"""A message exchanged with a contact.

CAREFUL WITH THE THREE REFERENCE FIELDS. ``contact_id``, ``from_contact_id`` and
``message_options["files"]`` arrive **populated** — the whole object, not the identifier — in the
messages listing and in the webhook PlanVortex posts to your app, and as plain identifiers
everywhere else. Same asymmetry as ``Publication["id_account"]``, and covered the same way: with
:func:`message_contact`, :func:`message_contact_id` and :func:`message_files`.
"""

MessageOptions: TypeAlias = _models.MessageOptions
"""What a message carries besides its text: files, template, payload, Meta cards."""

MessageInput: TypeAlias = _models.MessagesMessageInput
"""What you send to write a message.

``comment_message`` and ``publication_message`` are in :data:`MessageType` but **cannot be sent
from here**: both need the identifier of what they answer and the endpoint does not read it from
the body, so the message would leave with no recipient.
"""

SentMessages: TypeAlias = _shapes.SentMessages
"""What sending a message with a file leaves (``messages.send_file()``): ``message``, the file's,
and ``messages``, everything that was saved. **On Messenger and Instagram, with text, that is two**,
because the network sends the text first as a message of its own."""

MessageTemplate: TypeAlias = dict[str, object]
"""A message template, **in the network's own format**: Meta's ``name``, ``status``, ``components``
and ``language``.

Deliberately not translated into a shape of ours. The template you have to name when sending
(``message_options["template_name"]``) is the network's, so inventing another one here would mean
translating back in the only place it is used. And it is WhatsApp's and nobody else's.
"""

Conversation: TypeAlias = _models.MessagesConversation
"""A conversation: a contact, when they last wrote, and how many of their messages are unread.

It has no ``_id`` of its own — it comes out of an aggregation that projects it away — because a
conversation is not an entity: what exists are the messages with that contact. The identifier that
opens the thread is ``conversation["contact"]["_id"]``.
"""

ConversationTotals: TypeAlias = _models.MessagesConversationTotals
"""How many conversations there were in a range. TWO different responses, not one with extra fields:
without ``group_by`` you get ``{total}`` and with it you get ``{stats, group}``.

Careful with ``group_value``: it is the NUMBER that Mongo's ``$dayOfYear``, ``$month`` or ``$year``
produce — 240, 8, 2026 — and not a date. With ``group_by="day"``, two years of the same range fall
on the same value.
"""

ConversationRead: TypeAlias = _models.MessagesConversationRead
"""What marking a conversation as read ON THE NETWORK returns (``messages.mark_conversation_read``).

``network_read`` says whether the network has it as read when the call ends: the contact sees the
blue ticks (WhatsApp) or "Seen" (Messenger, Instagram). It is ``False`` when the network has no
read receipts, when it refused (calling again retries) or, on WhatsApp, when the latest message is
more than 30 days old. It is read in PlanVortex either way.
"""

Product: TypeAlias = _models.ProductsProduct
"""A product in a Meta Commerce catalog. Facebook pages only.

It speaks Meta's vocabulary and not one of ours, unlike the statistics: what is here are the Graph
API's fields, with their names.
"""

ProductInput: TypeAlias = _models.ProductsProductInput
"""What you send to create a product. With ``id`` inside, it UPDATES the existing one."""

ProductCatalog: TypeAlias = _models.ProductsProductCatalog
"""A Meta Commerce catalog: what groups products and what everything else hangs from."""

ProductCatalogInput: TypeAlias = _models.ProductsProductCatalogInput
"""What you send to create a catalog."""

Integration: TypeAlias = _models.IntegrationsIntegration
"""An ORGANIZATION's connection to a tool it pulls material from: Google Drive, an RSS feed, a
WooCommerce store.

Not to be confused with an **app** (:data:`ClientApp`), which is access to PlanVortex's own API.
Credentials never come out: to know whether the connection is alive there is ``connected``, and the
reason when it is not, in ``error_code``. **2219 is not a failure**: a store connected with the
button is being checked, for a few seconds; if it stays there, reconnect it.
"""

IntegrationProvider: TypeAlias = _models.IntegrationsIntegrationProvider
"""What a provider can do and what its form asks for. It is what decides how to connect, and you
branch on its gates, never on the provider's name:

- ``requires_oauth``: there is a token behind it (Google Drive). **Having a link is not being
  OAuth.**
- ``connect_link``: it connects by sending the user to ``integrations.connect_link``. Drive (its
  OAuth) and WooCommerce (the store's approval button), which also needs what
  ``connect_link_fields`` says first (the store ``url``).
- ``catalog``: it has a product catalogue (``integrations.products``) and is a source for the
  ``from_catalog`` template.
"""

IntegrationFormField: TypeAlias = _models.IntegrationsIntegrationFormField
"""One field of a provider's form. **``secret`` is a credential** (WooCommerce's consumer secret):
mask it, never prefill it when editing and mark it ``autocomplete="new-password"``, or the browser's
password manager fills it with the user's own PlanVortex password and the store answers 2211.
"""

WooCommerceConnectRequest: TypeAlias = _models.IntegrationsWooCommerceConnectRequest
"""Connect a store with keys created by hand, with **read** permission. The approval button
(``integrations.connect_link``) does the same without anyone copying a key, and is the better way
whenever the store allows it: with plain permalinks it cannot (2216).
"""

IntegrationConnectRequest: TypeAlias = (
    _models.IntegrationsGoogleDriveConnectRequest
    | _models.IntegrationsRssConnectRequest
    | _models.IntegrationsWooCommerceConnectRequest
)
"""What you send to connect or reconnect. Three shapes, told apart by ``provider``: with OAuth the
``code`` travels, and without it, the ``config_fields`` form, FLAT (the feed, or the store with its
keys).
"""

RssConfig: TypeAlias = _models.IntegrationsRssConfig
"""The configuration of an RSS feed: what an ``update`` can send in ``config``."""

IntegrationConfig: TypeAlias = _models.IntegrationsIntegrationConfig
"""What an integration's ``config`` holds, per provider. Google Drive: nothing. RSS: the feed.
WooCommerce: how to reach the store, which the server detects when connecting. Never a secret.

Two of the store's keys have to be SHOWN, not just stored:

- **``key_ending``**: disconnecting does not revoke the key (WooCommerce does not let an app delete
  its own), and this is what says which one to delete in WooCommerce > Settings > Advanced > REST API.
- **``tax_location_missing``**: the store's API gives prices WITHOUT tax labelled as "tax included",
  so its taxable products come without ``price``. It is fixed in their WordPress (default customer
  location > shop country) and by reconnecting.
"""

IntegrationCatalogProduct: TypeAlias = _models.IntegrationsIntegrationCatalogProduct
"""A product of a connected store, already normalized: the same shape whatever the store is.

``external_id`` is ALWAYS a string, and it is what goes into ``source["products"]`` of a
``from_catalog`` plan. ``price`` is TEXT to copy verbatim, as the store displays it (tax, symbol,
range): never a number to do arithmetic with, and absent means "no price". **``available: False``
is what is out of stock**: show it marked but do not let it be chosen, and a plan with one is refused
(2112).
"""

IntegrationCatalogPage: TypeAlias = _models.IntegrationsIntegrationCatalogPage
"""One page of a store's catalogue. Without ``next_cursor``, it is the last one. The cursor is
OPAQUE: send it back exactly as it came, and never build or parse one.
"""

IntegrationUpdate: TypeAlias = _shapes.IntegrationUpdate
"""What you send to change an integration: its name, its switch and, on RSS, its configuration."""

IntegrationPickerConfig: TypeAlias = _shapes.IntegrationPickerConfig
"""What the browser needs to open Google Drive's picker. It carries a LIVE, short-lived token: do
not store it and do not log it.
"""

AiPlan: TypeAlias = _models.AiPlansAiPlan
"""A publication plan generated with AI.

**``publications`` changes shape depending on the operation**, like ``Publication["id_account"]``:
reading one plan returns the whole publications with their files, and the LISTING returns their
identifiers. ``organization_context`` is a SNAPSHOT of the organization's brand context at the time
the plan was created, not today's — which is what makes a retry reproducible.

``template`` is ALWAYS there — a plan created before templates existed reads ``standard`` —
and ``source`` is the same kind of snapshot as ``organization_context``: the article already
downloaded, the photos chosen or the products copied, never a live reference. That is why a retry
three days later does not depend on the article still being online.

And ``warnings`` is not an error: they are notices about the LAST attempt on a plan that
generated perfectly well.
"""

AiPlanOptions: TypeAlias = _models.AiPlansAiPlanOptions
"""The options a plan was generated with, already normalized."""

AiPlanOptionsInput: TypeAlias = _models.AiPlansAiPlanOptionsInput
"""The options as they are SENT: all optional, the defaults are the server's."""

AiPlanCreateRequest: TypeAlias = _models.AiPlansAiPlanCreateRequest
"""What you send to queue a plan.

``template`` and ``source`` are OPTIONAL: without them the plan is ``standard``, which is
exactly what every plan did before templates existed. Sending an option the chosen template does not
accept — a ``shared`` on ``from_images`` — is a 2106, not a silent ignore.

**With a Pinterest account in the plan, two more checks run, both at creation:**

- **``destinations`` is required for every Pinterest account**: the board where ALL of that
  account's pins of the plan go, one entry per account (:data:`AiPlanDestination`). Without it — or
  with an id that is not a string of digits — the plan is refused with **2118**, whose
  ``data["accounts"]`` lists EVERY account that fails. Without that check the plan would be
  created, charged, and leave a week of drafts with the 987.
- **A plan that would leave pins without an image is refused with 2119**: a pin is never text
  alone. Only with a template that GENERATES images, and ``data["reason"]`` says why:
  ``images_disabled``, ``max_images`` or ``credits``. The images needed are one per day and per
  account of a network that requires one, Instagram included, because both draw on the same budget.

And ``options["link"]`` is the destination link of every pin of the plan: validated at creation
(994) and dropped when the plan has no network with ``link``.

**Not every network fits every template.** Leave out of ``accounts`` the ones in the template's
``unsupported_networks`` (:data:`PlannerTemplate`), or the plan is refused with **2120** before
anything is read or charged: today that is YouTube on ``from_images`` and ``from_catalog``, where
every publication is the photo of its source and YouTube only uploads video.
"""

AiPlanDestination: TypeAlias = _models.AiPlansAiPlanDestination
"""The board of ONE Pinterest account of the plan: where all its pins go.

One per account and not one per plan, because each profile has its own boards — and in a ``shared``
plan the same content lands on each profile's board with nothing else to touch. There is no default
board stored on the account.
"""

AiPlanSourceInput: TypeAlias = _models.AiPlansAiPlanSourceInput
"""The plan's source, as you SEND it. **One shape per template**.

Send only the fields of the one you chose: what it does not read is ignored, and what it needs and
does not get is a 2112. ``standard`` has no source; ``from_images`` takes ``images``;
``from_text`` takes ``url`` **or** ``text``; ``from_catalog`` takes ``products`` and either
``id_account_catalog`` with ``product_catalog_id`` (a Meta catalogue) **or**
``id_integration_catalog`` (a connected store), never both (2112); ``campaign`` takes
``event_name`` and ``event_date``.

Two traps, neither of which has an error code, so neither fails visibly. **``text`` wins over
``url``** when both arrive — pasting the article is what a user does when the download did not
work, so re-downloading to ignore what they wrote would take away their only way out. And
**``event_date`` is a calendar day**, ``YYYY-MM-DD``, never an ISO instant: it is read in the
plan's timezone, and ``2026-09-15T00:00:00Z`` is the 14th in the afternoon in New York — a whole
day off in a countdown, for half of America.

It is a single ``TypedDict`` with everything optional and not five, because a discriminated union
would need its discriminant inside it and ``template`` travels OUTSIDE ``source``.
"""

AiPlanSourceImageInput: TypeAlias = _models.AiPlansAiPlanSourceImageInput
"""One photo of ``from_images``.

The description is mandatory on purpose: without it the model writes about what it believes it sees,
and with a product photo it gets the product wrong about half the time.
"""

AiPlanSource: TypeAlias = _models.AiPlansAiPlanSource
"""The source as it was STORED: a snapshot taken when the plan was created, not a live reference.

It is what makes a retry reproduce the same plan even if the article went offline or the product
left the catalogue — the same reason as ``organization_context``.
"""

AiPlanSourceProduct: TypeAlias = _models.AiPlansAiPlanSourceProduct
"""A product of the catalogue, copied when the plan was created.

``price`` comes **exactly as the source gave it** (``"9,99 EUR"`` from Meta, ``"14,52 EUR IVA
incluido"`` from a store) and is never converted: the same field is a number in other paths of
Meta's API and there is no way to tell units from cents, and dividing by 100 "just in case" is
precisely how a 10 EUR product gets advertised at 0,10 EUR. ``permalink`` is the product's public
page: the texts use it where a link can be clicked, and a Pinterest pin leads there unless the plan
has its own ``options["link"]``. ``id_upload`` is the picture already copied into an upload of the
organization, because the catalogue's URL expires.
"""

AiPlanNotice: TypeAlias = _models.AiPlansAiPlanNotice
"""Something a plan has to say about itself, in the shape of an API error.

It is shared by ``error`` (only in state ``failed``) and by ``warnings``, which travels
on a plan that generated **fine**. Today there are two warnings:

- **2117 — part of the source did not fit in the plan week.** A plan is WEEKLY and the source does
  not extend it, so 12 photos with 6 slots left publish 6 and the rest are dropped; ``data`` carries
  ``{"source_items": ..., "capacity": ...}``. The slots are your publish days times your accounts,
  so it is better said before creating the plan than after charging for it.
- **922 — a publication of a network that cannot publish without an image was left without one**:
  a pin whose image failed halfway through the generation. The 2119 prevents the configuration
  that causes it, not a provider failure. ``data["id_publication"]`` says which one: it will not
  publish until it has an image.
"""

AiPlanCostEstimate: TypeAlias = _models.AiPlansAiPlanCostEstimate
"""The DETERMINISTIC budget of a plan, computed by the server and never by the model.

``base_cost`` is the unavoidable part — orchestration and texts: if it does not fit in
``available_credits`` the plan is rejected instead of half-generated. ``estimated_cost`` also
includes the affordable images and is an upper bound.
"""

AiPlanCreateResult: TypeAlias = _models.AiPlansAiPlanCreateResponse
"""What queueing a plan returns: the plan in ``pending`` and what it was estimated to cost."""

AiPlanRegenerateResult: TypeAlias = _shapes.AiPlanRegenerateResult
"""What regenerating one publication leaves. ``credits_spent`` is the PLAN's total, not this call's."""

AiPlanResult: TypeAlias = _models.AiPlanResult
"""What ONE plan achieved with what it published.

**The averages only count measured publications** (``publications.measured``): one still scheduled,
one that failed or one published an hour ago that nobody has measured yet does not lower anything —
it simply is not there.

``engagement_per_publication`` is the number plans are ranked by, and **only a plan with
``ranked: True`` competes** — at least 3 measured publications, or all of them if it published fewer.
``maturing: True`` says its numbers are still moving: comparing it with last month's plan is unfair
to the new one. And a key missing from ``metrics`` means no publication of the plan reports it, not
a zero.

**Being first is not being good**, and that is what ``engagement_vs_average`` is for: the plan's
average over what your usual posts would get on the same networks (1 = your average, 2 = twice it).
The ranking still orders by ``engagement_per_publication``, so the first plan can be below 1 — a
LinkedIn plan gets less per post than an Instagram one and can still double its own network's average.
"""

AiPlanResultsGroup: TypeAlias = _models.AiPlanResultsGroup
"""The aggregate of a set of plans. ``engagement_per_publication`` is a WEIGHTED average — every
interaction over every measured publication — not the average of each plan's average."""

AiPlanResultsTemplateGroup: TypeAlias = _models.AiPlansAiPlanResultsTemplateGroup
"""The aggregate of the plans of ONE template: the answer to «which kind of plan works for me?»."""

AiPlanResults: TypeAlias = _models.AiPlansAiPlanResults
"""What :meth:`~planvortex.resources.ai_plans.AsyncAiPlansResource.results` returns: the totals,
the breakdown per template and the page of plans."""

ClientApp: TypeAlias = _models.AppsClientApp
"""A client app: the credentials an integration authenticates with."""

ClientAppInput: TypeAlias = _models.AppsClientAppInput
"""What you send to create or update an app. On update, it REPLACES the five fields."""

# =================================================================================================
# Dashboard
# =================================================================================================

DashboardRange: TypeAlias = _models.DashboardDashboardRange
"""The range that was applied and the previous period it is compared against, of the SAME length.

It is not "last month": comparing 30 days against a calendar month would move the delta with the
calendar.
"""

MetricRow: TypeAlias = _models.DashboardMetricRow
"""One aggregated row of account metrics.

``group`` is the axis value — the day, the network, the account identifier — and it is **``None``
when the grouping was ``total``**: the field always travels, the value is not always a string.
"""

PublicationsSummary: TypeAlias = _models.DashboardPublicationsSummary
"""The publication counts of a range."""

PublicationsSummaryResult: TypeAlias = _shapes.PublicationsSummaryResult
"""The same counts, with the range they were computed over, as ``dashboard.publications`` returns
them. ``by_day`` counts what was CREATED and ``published_by_day`` what WENT OUT: two different
questions over two different sets.
"""

MetricsResult: TypeAlias = _shapes.MetricsResult
"""The aggregated account metrics of a range, plus the axis they were grouped on."""

TopPublicationsResult: TypeAlias = _shapes.TopPublicationsResult
"""The ranking of a range by one metric, plus the range and the metric that were applied."""

TopPublication: TypeAlias = _models.DashboardTopPublication
"""One row of the ranking. **It does not have the shape of a** :data:`Publication`: it comes out of
the stats aggregation, so there is no ``_id`` (the identifier is ``id_publication``) and the content
travels nested under ``publication``.
"""

PlanUse: TypeAlias = _models.DashboardPlanUse
"""What an organization spends, what it has handed down to its children, and what it has."""

AccountWithError: TypeAlias = _models.DashboardAccountWithError
"""A broken account: expired token or revoked permission. It neither publishes nor measures until it
is reconnected.
"""

DashboardPublicationRef: TypeAlias = _models.DashboardDashboardPublicationRef
"""A publication as the health block PROJECTS it: four fields, not a :data:`Publication`."""

DashboardAiPlanRef: TypeAlias = _models.DashboardDashboardAiPlanRef
"""The last AI plan, projected, as the plans block returns it."""

Dashboard: TypeAlias = _models.DashboardDashboard
"""The whole home screen.

**A missing block is not an error**: each one is checked against its own permission and skipped when
the caller cannot read it, instead of failing the request. ``available_blocks`` says which ones were
allowed; one that is ``True`` and does not arrive means there was no data.
"""

# =================================================================================================
# Los campos que la API devuelve de DOS formas
# =================================================================================================
#
# En TypeScript un `typeof value === "string"` estrecha la union sobre la marcha, y escribirlo en
# cada sitio es aceptable. Con TypedDict es un `isinstance` de tres lineas cada vez, asi que se
# escribe una sola vez aqui. No hacen E/S, asi que no tienen gemelo sincrono: los dos clientes las
# usan tal cual.


def is_redirect_authorization(
    authorization: SocialAuthorizationMethod,
) -> TypeGuard[RedirectAuthorization]:
    """The network is authorized with a URL: send the person to the entry's ``link``.

    **Do not narrow it with ``if authorization["type"] == "redirect"``**: the generated type is one
    flat ``TypedDict``, so no type checker can tell the two branches apart and you keep the five
    popup fields — all of them optional, all of them a ``KeyError`` waiting — inside the branch that
    has none of them.
    """
    return authorization["type"] == "redirect"


def is_meta_embedded_signup(
    authorization: SocialAuthorizationMethod,
) -> TypeGuard[MetaEmbeddedSignupAuthorization]:
    """The network is authorized with Meta's *Embedded Signup* popup. **WhatsApp, and nothing else.**

    Inside this branch the five fields the popup takes are required, so ``authorization["app_id"]``
    is a string and not a hope. Opening the popup is browser work the library does not do.
    """
    return authorization["type"] == "meta_embedded_signup"


def is_telegram_bot_authorization(
    authorization: SocialAuthorizationMethod,
) -> TypeGuard[TelegramBotAuthorization]:
    """The network is connected by dropping the PlanVortex bot into a channel. **Telegram, alone.**

    Inside this branch ``bot_username`` and ``add_to_group_link`` are strings and not a hope. And
    the branch has to EXIST: this is the one entry that has a ``link`` and is still not somewhere to
    redirect. Send the person there and they land in a chat nobody comes back from — the account
    turns up minutes later, when they add the bot to their channel, and the only thing that says so
    is the ``new_account`` notification.
    """
    return authorization["type"] == "telegram_bot"


def is_publishable_network(social_network: str) -> TypeGuard[PublishableNetwork]:
    """The network accepts publications, so it can go in a :data:`PublicationInput`.

    An account's ``social_network`` is one of **fourteen** and a publication's is one of **thirteen** —
    ``google_business`` is a business listing, it receives reviews and not posts — so handing one
    straight to the other is a type error even when you have already filtered the accounts with
    ``capability="publications"`` and it cannot happen at runtime. This is the bridge::

        red = cuenta["social_network"]
        if not is_publishable_network(red):
            continue
        pv.publications.create(org_id, cuenta["_id"], {"social_network": red, "text": texto})

    **Do not narrow it with ``if red != "google_business"``**: that reads as a negative comparison
    against a fourteen-value union and leaves the other thirteen plus itself, which is where it
    started.

    It takes a ``str`` on purpose, so a network released after this version can be checked without
    the checker objecting first — the same rule every argument in this library follows.
    """
    return social_network in PUBLISHABLE_NETWORKS


def account_id(resource: Publication | Comment) -> str:
    """The account identifier of a publication or a comment, populated or not.

    ``id_account`` arrives resolved in some operations and as a string in others — in publications,
    the single-resource ones against the listing; in comments, exactly the other way round — and
    this covers it without writing the ``isinstance`` in every place.
    """
    valor = resource["id_account"]
    return valor if isinstance(valor, str) else valor["_id"]


def account(resource: Publication | Comment) -> Account | None:
    """The account when it comes populated, and ``None`` when the API only sent the identifier.

    The counterpart of :func:`account_id`.
    """
    valor = resource["id_account"]
    return None if isinstance(valor, str) else valor


def publication_id(resource: Comment) -> str | None:
    """The publication identifier of a comment, populated or not.

    ``None`` in the two cases where there really is no publication behind it: the review that hangs
    off a Google Business listing, and the post that was not published from PlanVortex.
    """
    valor = resource.get("id_publication")
    if valor is None:
        return None
    return valor if isinstance(valor, str) else valor["_id"]


def publication(resource: Comment) -> Publication | None:
    """The publication when it comes populated — only the comments inbox resolves it — and ``None``
    when the API sent the identifier, or when there is no publication behind it.
    """
    valor = resource.get("id_publication")
    return None if valor is None or isinstance(valor, str) else valor


def message_direction(message: Message) -> Literal["incoming", "outgoing", "unknown"]:
    """Which way a message goes.

    It is not a field: it follows from WHICH of the two contacts it carries. ``from_contact_id`` is
    the contact writing to us and ``contact_id`` is us writing to them, and the server guarantees
    that exactly one arrives (``ERROR_CODE_1503`` if neither, ``1504`` if both). The ``"unknown"``
    is there for a message built by hand that has not been through the server yet.
    """
    if message.get("from_contact_id"):
        return "incoming"
    return "outgoing" if message.get("contact_id") else "unknown"


def message_contact_id(message: Message) -> str | None:
    """The contact identifier of a message, populated or not and whoever wrote it.

    For the direction there is :func:`message_direction`; what matters here is WHO is being talked
    to, which is the same person in both directions.
    """
    valor = message.get("from_contact_id") or message.get("contact_id")
    if valor is None:
        return None
    return valor if isinstance(valor, str) else valor["_id"]


def message_contact(message: Message) -> Contact | None:
    """The contact of a message when it comes populated — the listing and the webhook — and ``None``
    when the API only sent the identifier. The counterpart of :func:`message_contact_id`.
    """
    valor = message.get("from_contact_id") or message.get("contact_id")
    return None if valor is None or isinstance(valor, str) else valor


def message_files(message: Message) -> list[Upload]:
    """The attached files of a message that came populated.

    The ones that arrived as identifiers do NOT come out here: for those there is
    :func:`message_file_ids`.
    """
    adjuntos = message["message_options"].get("files", [])
    return [fichero for fichero in adjuntos if not isinstance(fichero, str)]


def message_file_ids(message: Message) -> list[str]:
    """The identifiers of a message's attached files, populated or not."""
    adjuntos = message["message_options"].get("files", [])
    return [fichero if isinstance(fichero, str) else fichero["_id"] for fichero in adjuntos]


__all__ = [
    "AI_PLAN_STATES",
    "COMMENT_NETWORKS",
    "CONTACT_CHANNELS",
    "INTEGRATION_PROVIDERS",
    "MESSAGE_TYPES",
    "PLANNER_TEMPLATES",
    "PUBLICATION_STATES",
    "PUBLICATION_TYPES",
    "PUBLISHABLE_NETWORKS",
    "SOCIAL_NETWORKS",
    "Account",
    "AccountCommentsSettings",
    "AccountMetricNames",
    "AccountMetrics",
    "AccountSelection",
    "AccountUpdate",
    "AccountWithError",
    "AiContext",
    "AiImageOrigin",
    "AiPlan",
    "AiPlanCostEstimate",
    "AiPlanCreateRequest",
    "AiPlanCreateResult",
    "AiPlanDestination",
    "AiPlanNotice",
    "AiPlanOptions",
    "AiPlanOptionsInput",
    "AiPlanRegenerateResult",
    "AiPlanResult",
    "AiPlanResults",
    "AiPlanResultsGroup",
    "AiPlanResultsSort",
    "AiPlanResultsTemplateGroup",
    "AiPlanSource",
    "AiPlanSourceImageInput",
    "AiPlanSourceInput",
    "AiPlanSourceProduct",
    "AiPlanState",
    "AiSettings",
    "AspectRatios",
    "AttachmentType",
    "Attachments",
    "BulkDeleteInput",
    "BulkDeleteResult",
    "CharacterUnit",
    "Client",
    "ClientApp",
    "ClientAppInput",
    "ClientPlan",
    "ClientUpdate",
    "ClientWithOrganizations",
    "Comment",
    "CommentActions",
    "CommentAuthor",
    "CommentNetwork",
    "CommentReplyResult",
    "CommentThread",
    "CommentUpdate",
    "ConnectLink",
    "ConnectResult",
    "ConnectSession",
    "ConnectSessionAccount",
    "ConnectToken",
    "Contact",
    "ContactChannel",
    "ContactCreate",
    "ContactExtraData",
    "ContactUpdate",
    "Conversation",
    "ConversationRead",
    "ConversationTotals",
    "DailyUpload",
    "Dashboard",
    "DashboardAiPlanRef",
    "DashboardPublicationRef",
    "DashboardRange",
    "Destination",
    "EnableResult",
    "EngagementBase",
    "FileFormat",
    "FileProperties",
    "FileType",
    "ImportFile",
    "ImportFileError",
    "ImportResult",
    "Integration",
    "IntegrationCatalogPage",
    "IntegrationCatalogProduct",
    "IntegrationConfig",
    "IntegrationConnectRequest",
    "IntegrationFormField",
    "IntegrationPickerConfig",
    "IntegrationProvider",
    "IntegrationProviderName",
    "IntegrationUpdate",
    "LibraryUpload",
    "Limit",
    "Message",
    "MessageInput",
    "MessageOptions",
    "MessageTemplate",
    "MessageType",
    "MetaEmbeddedSignupAuthorization",
    "MetricName",
    "MetricRow",
    "MetricsResult",
    "MonthlyReplies",
    "Organization",
    "OrganizationCreate",
    "OrganizationUpdate",
    "OrganizationUse",
    "OrganizationUser",
    "PersistentMenu",
    "PlanData",
    "PlanUse",
    "PlanUseData",
    "PlannerTemplate",
    "PlannerTemplateField",
    "PlannerTemplateFieldType",
    "PlannerTemplateName",
    "Product",
    "ProductCatalog",
    "ProductCatalogInput",
    "ProductInput",
    "Publication",
    "PublicationAiGenerated",
    "PublicationDestination",
    "PublicationErrorDetail",
    "PublicationInput",
    "PublicationLimits",
    "PublicationMetrics",
    "PublicationPending",
    "PublicationRetryResult",
    "PublicationState",
    "PublicationStats",
    "PublicationStatsHistory",
    "PublicationStatsPoint",
    "PublicationType",
    "PublicationsStatsResult",
    "PublicationsSummary",
    "PublicationsSummaryResult",
    "PublishSettings",
    "PublishableNetwork",
    "RedirectAuthorization",
    "ReplyAttachments",
    "RssConfig",
    "SentMessages",
    "SocialAuthorizationMethod",
    "SocialCapabilities",
    "SocialCredentials",
    "SocialCredentialsInput",
    "SocialIdentifier",
    "SocialIdentifierInput",
    "SocialLimits",
    "SocialLimitsMap",
    "SocialNetwork",
    "StatsSettings",
    "TelegramBotAuthorization",
    "TitleUnit",
    "TopPublication",
    "TopPublicationsResult",
    "Upload",
    "UploadPublication",
    "UploadScope",
    "UploadSort",
    "UploadUpdate",
    "UploadsFilter",
    "UploadsSummary",
    "WooCommerceConnectRequest",
    "account",
    "account_id",
    "is_meta_embedded_signup",
    "is_publishable_network",
    "is_redirect_authorization",
    "is_telegram_bot_authorization",
    "message_contact",
    "message_contact_id",
    "message_direction",
    "message_file_ids",
    "message_files",
    "publication",
    "publication_id",
]
