"""GENERADO POR `scripts/generate_models.py`. NO SE EDITA A MANO.

Sale de `openapi/planvortex.openapi.json`, que a su vez sale de los `swagger/*-swagger.json` de
PlanVortexHome. Si algo de aqui no cuadra con la API, lo que hay que arreglar es el spec.

Estos tipos son un DETALLE INTERNO: los nombres van prefijados por dominio para que el `Plan` de un
cliente y el de una organizacion no se pisen, y los objetos declarados en linea reciben el nombre
que el generador se inventa. La superficie publica del paquete son los tipos con nombre legible de
`planvortex/types.py`, que se construyen encima de estos.
"""

import sys
from typing import Any, Literal, TypeAlias

if sys.version_info >= (3, 11):
    from typing import NotRequired, TypedDict
else:  # pragma: no cover - la rama la elige el interprete, no un test
    from typing_extensions import NotRequired, TypedDict


class CommentsSettings(TypedDict):
    """
    What goes into this account's comment inbox. Only `discord` uses it, and its absence means the defaults.
    """

    all_channel_messages: NotRequired[bool]
    """
    Discord only. `false` (the default): the inbox gets what is addressed to the brand, that is, replies to your posts in the channel and mentions of your bot. `true`: it gets every message a person writes in the channel, which is meant for a support or questions channel where nobody mentions the bot. Turning it off later keeps what already came in.
    """


class TiktokBusiness(TypedDict):
    """
    `tiktok` only, and only once somebody has turned comments on for this account in the PlanVortex dashboard. Absent means comments were never turned on: the account publishes, and every comment endpoint answers `2600`. It cannot be turned on through the API, because TikTok sends that authorization back to the dashboard and nowhere else.
    """

    username: NotRequired[str]
    """
    The TikTok @username that authorized, already checked against this account's. Comments are only turned on for the same account that publishes.
    """
    display_name: NotRequired[str]
    connected_at: NotRequired[str]
    """
    When comments were turned on.
    """
    comments: NotRequired[bool]
    """
    `true` when the comment inbox works for this account. Read it together with `error_code`.
    """
    messages: NotRequired[bool]
    """
    TikTok direct messages. Always `false` today.
    """
    error_code: NotRequired[int]
    """
    Absent or `0` when it works. `2804` when TikTok no longer accepts the authorization behind comments: they have to be turned on again in the dashboard. It never touches the account's own `error_code`, so publishing keeps working.
    """


class ExtraData(TypedDict):
    """
    What only makes sense on this account's network. Only the keys documented here are part of the contract: anything else in the object can change without notice.
    """

    is_personal_profile: NotRequired[bool]
    """
    `linkedin` only. `true` on the personal profile of whoever authorized, `false` on a page. A profile publishes and has statistics but no comment inbox (error `2600`). Pages connected before personal profiles existed do not carry it, so treat absent as a page.
    """
    tiktok_business: NotRequired[TiktokBusiness]
    """
    `tiktok` only, and only once somebody has turned comments on for this account in the PlanVortex dashboard. Absent means comments were never turned on: the account publishes, and every comment endpoint answers `2600`. It cannot be turned on through the API, because TikTok sends that authorization back to the dashboard and nowhere else.
    """


AccountsMetricList: TypeAlias = list[
    Literal[
        "page_total_actions",
        "page_call_phone_clicks_logged_in_unique",
        "page_get_directions_clicks_logged_in_unique",
        "page_website_clicks_logged_in_unique",
        "page_post_engagements",
        "page_consumptions_unique",
        "page_negative_feedback",
        "page_negative_feedback_unique",
        "page_fans_online_per_day",
        "page_impressions",
        "page_impressions_unique",
        "page_impressions_paid",
        "page_impressions_paid_unique",
        "page_impressions_organic_v2",
        "page_impressions_organic_unique_v2",
        "page_impressions_viral",
        "page_impressions_viral_unique",
        "page_impressions_nonviral",
        "page_impressions_nonviral_unique",
        "page_posts_impressions",
        "page_posts_impressions_unique",
        "page_posts_impressions_paid",
        "page_posts_impressions_paid_unique",
        "page_posts_impressions_organic",
        "page_posts_impressions_organic_unique",
        "page_posts_served_impressions_organic_unique",
        "page_posts_impressions_viral",
        "page_posts_impressions_viral_unique",
        "page_posts_impressions_nonviral",
        "page_posts_impressions_nonviral_unique",
        "impressions",
        "reach",
        "total_interactions",
        "accounts_engaged",
        "likes",
        "comments",
        "saves",
        "shares",
        "replies",
        "follows_and_unfollows",
        "profile_links_taps",
        "website_clicks",
        "profile_views",
        "organicFollowerGain",
        "paidFollowers",
        "impressionCount",
        "uniqueImpressionsCount",
        "clickCount",
        "likeCount",
        "commentCount",
        "shareCount",
        "allPageViews",
        "allPageViewsUnique",
        "overviewPageViews",
        "overviewPageViewsUnique",
        "customButtonClicks",
        "careersPageViews",
        "follows",
        "share",
        "views",
    ]
]


class Stat(TypedDict):
    date: str
    """
    First measurement of the group: the moment its first measured day ENDED, so the midnight after it. To place the row on a chart use `period`.
    """
    period: NotRequired[str]
    """
    The day, month or year that was measured, matching `group`: `2026-11-24`, `2026-11` or `2026`.
    """
    name: str
    """
    The metric's RAW name, the one the network publishes — the same names `GET .../metric_list` returns.
    """
    group_value: int
    """
    The group's ordinal: day of the year, month, or year, matching `group`.
    """
    group: Literal["day", "month", "year"]
    aggregation: NotRequired[Literal["sum", "last"]]
    """
    How the days of the group were put together. `sum` for what happens every day (impressions, page views, followers gained). `last` for a running total (followers): adding up thirty snapshots of 15 followers would say 450.
    """
    value: float
    """
    The value of the group, already put together as `aggregation` says. Rows with `sum` can be added up across groups; rows with `last` cannot.
    """


class AccountsMetricModel(TypedDict):
    """
    A metric series for one account, already grouped. `group` says what each row covers: a range of 31 days or less is grouped by day, up to 720 by month, and beyond that by year.
    """

    stats: list[Stat]
    """
    One row per metric and per group. Empty when nothing was measured in the range.
    """
    group: Literal["day", "month", "year"]


class AccountsPersistentMenuItem(TypedDict):
    locale: NotRequired[str]
    """
    `default`, or a locale such as `es_ES`.
    """
    composer_input_disabled: NotRequired[bool]
    """
    `true` hides the text box, leaving the menu as the only way to answer.
    """
    call_to_actions: NotRequired[list[dict[str, Any]]]
    """
    The buttons. A `postback` sends you its `payload` as a message; a `web_url` opens a page; a `nested` holds more buttons.
    """


AccountsPersistentMenu: TypeAlias = list[AccountsPersistentMenuItem]
"""
The chat's fixed menu, one entry per locale, in Meta's own format. The entry with `locale: "default"` is required and is what is shown when no other locale matches.
"""


class AccountsSocialAuthorizationMethod(TypedDict):
    """
    **How** an account of this network is authorized, which is not always "send the user to this URL".

    Almost every network is `redirect`: open `link` and the network sends the person back to PlanVortex with a code. Two are not:

    • **WhatsApp.** Its sign-up is Meta's *Embedded Signup*: a popup raised by the Facebook JavaScript SDK from your own page, which returns — over `postMessage` — session data (`waba_id`, `phone_number_id`) that no query string carries. Its `link` is therefore an empty string.
    • **Telegram.** There is no OAuth here: no consent screen, no `code`, no account token. `link` opens a private chat with the PlanVortex bot, the person then adds that bot to their channel, and **the account is created from that event**, not from any request of yours. Which means the connection cannot be finished by calling `GET /organizations/{id_organization}/account-connect/telegram` — see that endpoint.

    Branch on `authorization.type`, never on whether `link` is empty.
    """

    type: Literal["redirect", "meta_embedded_signup", "telegram_bot"]
    """
    `redirect`: send the user to `link`. `meta_embedded_signup`: open the Meta popup with the fields below. `telegram_bot`: open `link` in another tab and wait for the account to show up.
    """
    app_id: NotRequired[str]
    """
    `meta_embedded_signup` only. Goes to `FB.init({appId})`. It is the same Meta app whose secret PlanVortex uses to exchange the code afterwards.
    """
    config_id: NotRequired[str]
    """
    `meta_embedded_signup` only. Goes to `FB.login(cb, {config_id})` — the Embedded Signup configuration.
    """
    graph_version: NotRequired[str]
    """
    `meta_embedded_signup` only. Goes to `FB.init({version})`. This is the JavaScript SDK version, not the Graph version PlanVortex calls server-side: they move independently.
    """
    feature_type: NotRequired[str]
    """
    `meta_embedded_signup` only. Goes to `extras.featureType`.
    """
    session_info_version: NotRequired[str]
    """
    `meta_embedded_signup` only. Goes to `extras.sessionInfoVersion`.
    """
    bot_username: NotRequired[str]
    """
    `telegram_bot` only. The bot's `@name`, **without the at sign**. Published here so you never have to write it by hand: it is the name the person will see in Telegram, and it changes with the deployment.
    """
    add_to_group_link: NotRequired[str]
    """
    `telegram_bot` only. The **second** step, and it does not follow from the first: `link` opens the list of channels and this one opens the list of groups. It adds the bot to the channel's linked discussion group, which is what turns comments on — a Telegram channel with no discussion group has no comment inbox at all (error 965). Optional for the user: publishing and statistics work without it.
    """
    state: NotRequired[str]
    """
    `meta_embedded_signup` only, and only with a temporal token issued with `account_selection=integrator`. The popup hands the `code` back in JavaScript, not in a URL from Meta, so whoever builds the return URL has to add this as `state`. The PlanVortex page does it for you.
    """


class AiContext(TypedDict):
    """
    Brand context for AI generation. Every field is optional; the ones you fill in are what the model is told about the business.
    """

    brand_name: NotRequired[str]
    """
    Commercial name, when it differs from the organization's.
    """
    description: NotRequired[str]
    """
    What the organization does.
    """
    sector: NotRequired[str]
    audience: NotRequired[str]
    """
    Who the content is aimed at.
    """
    value_proposition: NotRequired[str]
    website: NotRequired[str]
    shop_url: NotRequired[str]
    blog_url: NotRequired[str]
    social_urls: NotRequired[list[str]]
    """
    Social profiles or other reference links.
    """
    default_tone: NotRequired[str]
    """
    Default tone. A tone set on the plan itself wins over this one.
    """
    keywords: NotRequired[list[str]]
    """
    Recurring keywords and hashtags.
    """
    products: NotRequired[str]
    """
    Products or services that may be promoted.
    """
    avoid: NotRequired[str]
    """
    Topics, expressions or competitors that must never appear.
    """
    notes: NotRequired[str]
    """
    Anything else the model should know.
    """


class AiImageOrigin(TypedDict):
    """
    Marks a file as made or retouched with AI, and says who says so (`source`):

    - `planvortex`: generated by the PlanVortex AI planner. It carries `provider`, `model`, `generated_at` and `id_ai_plan`, and it **cannot be unmarked** (error `811`).
    - `user`: declared by whoever uploaded it, with `ai_generated: true` on upload or later with `PUT`. `tool` is the tool they named, if any.
    - `detected`: the file said so itself when it was uploaded. Its C2PA manifest or its IPTC metadata carried the digital source type `trainedAlgorithmicMedia` (generated) or `compositeWithTrainedAlgorithmicMedia` (edited with AI). PlanVortex reads what the generator declared and does not guess: it cannot see invisible watermarks such as SynthID, nor metadata already stripped (screenshots, files forwarded through messaging apps, many editors). A C2PA manifest that says the photo came from a camera is not marked.

    `user` and `detected` can be unmarked with `PUT .../uploads/{id_upload}` and `{"ai_generated": false}`. Absent means nobody says the file was made with AI.

    What the mark does: TikTok receives `is_aigc` and shows its «Creator labeled as AI-generated» label, and a video goes up to YouTube with `containsSyntheticMedia`, which YouTube shows as altered or synthetic content; when PlanVortex crops or recompresses an image for a network it writes the IPTC marker back, which is what Meta, LinkedIn and Pinterest read; and `Publication.ai_generated.image` follows it, also on publications not sent yet when the mark changes. Use it to show your own AI label: under article 50(4) of the EU AI Act, telling the audience is the job of whoever publishes.

    Images made with the planner's default model also carry a signed C2PA manifest, IPTC metadata and a SynthID watermark in the file itself. The C2PA signature does not survive a change of pixels.
    """

    source: Literal["planvortex", "user", "detected"]
    """
    Who says the file was made with AI.
    """
    provider: NotRequired[str]
    """
    `planvortex` only: the AI provider that answered, `openrouter` unless the client brought its own key.
    """
    model: NotRequired[str]
    """
    `planvortex` only: the model, as it was requested, for instance `google/gemini-3.1-flash-image`.
    """
    generated_at: NotRequired[str]
    """
    `planvortex` only: when it was generated.
    """
    id_ai_plan: NotRequired[str]
    """
    `planvortex` only: the AI plan that generated it.
    """
    tool: NotRequired[str]
    """
    `user` and `detected`: the tool, when it is known. What the person named («ElevenLabs»), or the software agent of the C2PA action («Adobe Firefly»).
    """
    found_in: NotRequired[Literal["c2pa", "iptc"]]
    """
    Where the file carried the mark: a C2PA manifest or the IPTC metadata. Present on `detected`, and on `user` when the file also carried one.
    """
    digital_source_type: NotRequired[
        Literal["trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia"]
    ]
    """
    The IPTC term the file carried: generated with AI, or edited with AI.
    """
    marked_at: NotRequired[str]
    """
    `user` and `detected`: when it was marked.
    """


class Publications(TypedDict):
    total: int
    """
    Publications of the plan that still exist. Deleted ones do not count.
    """
    published: int
    """
    Went out to the network.
    """
    measured: int
    """
    Published **and** with metrics collected: the only ones the averages use.
    """
    scheduled: int
    """
    Scheduled, or being published right now.
    """
    failed: int
    """
    Failed to publish.
    """


class Publications1(TypedDict):
    published: int
    measured: int


class AiPlansAiPlanCostEstimate(TypedDict):
    """
    Deterministic cost estimate computed by the backend (never by the model). BYOK scopes cost 0 credits.
    """

    base_cost: int
    """
    Mandatory cost (orchestration + target texts). The orchestration half depends on the TEMPLATE and on the size of its source: `orchestration_cost` + `orchestration_cost_per_source_item` x units, both published in `GET /planner_templates`. The plan is rejected if this exceeds the available credits.
    """
    estimated_cost: int
    """
    Total estimated cost including the financeable images (upper bound).
    """
    texts_target: int
    images_target: int
    """
    How many images the plan will generate. **0 when the template does not generate them** (`from_images`, `from_catalog`): the pictures come from the source, so the plan spends no image credits at all — a week of 7 publications with a picture on each goes from 519 credits to 48. That is worth saying out loud before the plan is created.
    """
    available_credits: int


class AiPlansAiPlanNotice(TypedDict):
    """
    Something the plan has to say about itself, in the same shape as an API error.
    """

    code: int
    message: str
    data: NotRequired[dict[str, Any]]


class AiPlansAiPlanOptions(TypedDict):
    """
    Generation options as they were STORED, already normalised: `publish_days` comes sorted and deduplicated, and every default has been resolved.
    """

    timezone: str
    """
    IANA timezone for the optimal publish slots (typically the user's browser timezone). publish_date is stored in UTC.
    """
    week_start: str
    """
    Start of the week to plan (slots are generated between this date and +7 days). Defaults to now.
    """
    publish_days: list[int]
    """
    Days of the week the plan publishes on, in ISO 8601 numbering (1 = Monday ... 7 = Sunday). Defaults to the whole week. There is still at most ONE publication per day and account, so this is what bounds the size and the cost of the plan: the number of generated posts is (selected days x accounts). Must be a non-empty array of unique integers between 1 and 7, or the request is rejected with 2106. The 7-day window starts at week_start, so each ISO day appears exactly once: with a week_start in mid-week, day 1 (Monday) is the FOLLOWING Monday. If the selected days leave no future slot at all, the request is rejected with 2108.
    """
    language: str
    """
    Language of the generated texts.
    """
    tone: NotRequired[str]
    """
    Optional tone (e.g. 'cercano', 'profesional') passed to the prompt.
    """
    allow_images: bool
    """
    Whether images may be generated. Each image costs 70 AI credits.
    """
    max_images: NotRequired[int]
    """
    Optional cap on the number of images; the credit budget may reduce it further.
    """
    gallery_uploads: list[str]
    """
    Upload ids from the organization's gallery used as visual reference for the generated images.
    """
    shared: bool
    """
    Generate ONE piece of content per day and replicate it across every account, each scheduled at the best hour for ITS network, instead of one publication per account and day. Cheaper — one text and one image per day — and it caps images at 7.
    """
    use_organization_context: bool
    """
    Use the organization's brand context in the prompts. It is copied into the plan as a SNAPSHOT when the plan is created, so a retry or a regeneration uses the context the plan was asked with even if the configuration changed meanwhile.
    """
    link: NotRequired[str]
    """
    The destination link given to the plan's publications on the networks with `link: true` (today `pinterest`). Absent when none was sent or the plan has no such network.
    """


class AiPlansAiPlanOptionsInput(TypedDict):
    """
    Generation options, as you SEND them: every one is optional and the server fills in its default. Optimal publish slots are chosen deterministically by the backend from a fixed table per network, converted to this timezone; the model never invents times.
    """

    timezone: NotRequired[str]
    """
    IANA timezone for the optimal publish slots (typically the user's browser timezone). publish_date is stored in UTC. Optional; defaults to `"Europe/Madrid"`.
    """
    week_start: NotRequired[str]
    """
    Start of the week to plan (slots are generated between this date and +7 days). Defaults to now.
    """
    publish_days: NotRequired[list[int]]
    """
    Days of the week the plan publishes on, in ISO 8601 numbering (1 = Monday ... 7 = Sunday). Defaults to the whole week. There is still at most ONE publication per day and account, so this is what bounds the size and the cost of the plan: the number of generated posts is (selected days x accounts). Must be a non-empty array of unique integers between 1 and 7, or the request is rejected with 2106. The 7-day window starts at week_start, so each ISO day appears exactly once: with a week_start in mid-week, day 1 (Monday) is the FOLLOWING Monday. If the selected days leave no future slot at all, the request is rejected with 2108. Optional; defaults to `[1,2,3,4,5,6,7]`.
    """
    language: NotRequired[str]
    """
    Language of the generated texts. Optional; defaults to `"es"`.
    """
    tone: NotRequired[str]
    """
    Optional tone (e.g. 'cercano', 'profesional') passed to the prompt.
    """
    allow_images: NotRequired[bool]
    """
    Whether images may be generated. Each image costs 70 AI credits. Optional; defaults to `true`. Forced to `false` when the template does not generate images (`generates_images: false`), where the picture comes from the source and costs nothing.
    """
    max_images: NotRequired[int]
    """
    Optional cap on the number of images; the credit budget may reduce it further.
    """
    gallery_uploads: NotRequired[list[str]]
    """
    Upload ids from the organization's gallery used as visual reference for the generated images. They are references for the images the model GENERATES, so a template that does not generate them does not accept them either (`allows_gallery`): sending them to `from_images` or `from_catalog` is a 2106.
    """
    shared: NotRequired[bool]
    """
    Generate ONE piece of content per day and replicate it across every account, each scheduled at the best hour for ITS network, instead of one publication per account and day. Cheaper — one text and one image per day — and it caps images at 7. Optional; defaults to `false`. **Not every template accepts it** (`allows_shared` in `GET /planner_templates`): `from_images` and `from_catalog` do not, because each of their publications carries a photo of its own, and sending `true` to them is rejected with 2106.
    """
    use_organization_context: NotRequired[bool]
    """
    Use the organization's brand context in the prompts. It is copied into the plan as a SNAPSHOT when the plan is created, so a retry or a regeneration uses the context the plan was asked with even if the configuration changed meanwhile. Optional; defaults to `true`.
    """
    link: NotRequired[str]
    """
    **The destination link** of the plan's publications — the pin's `link`, the same for every publication of the plan. Optional: a pin without a link is legitimate, it just takes nobody anywhere. On `from_catalog`, each pin leads to **its product's page** (`permalink`) when this is absent; when it is present, it wins.

    It only reaches the publications of the networks that answer `link: true` in `GET /social_capabilities` (today `pinterest`); with none of them in the plan it is dropped. With one, it is validated **at creation**: a URL Pinterest would reject is a **994** now (`data.reason` `invalid_url` or `too_long`), not a week of pins failing at publish time.
    """


class Range(TypedDict):
    """
    The range that was actually used. The plans in it are those whose **week** starts inside it.
    """

    from_date: str
    to_date: str
    previous_from_date: NotRequired[str]
    previous_to_date: NotRequired[str]


class Image(TypedDict):
    id_upload: NotRequired[str]
    description: NotRequired[str]


class Event(TypedDict):
    """
    `campaign`. The event and its date, already normalised to the start of ITS day in the plan timezone.
    """

    name: NotRequired[str]
    date: NotRequired[str]


class AiPlansAiPlanSourceImageInput(TypedDict):
    """
    One photo of `from_images`.
    """

    id_upload: str
    """
    An upload of the organization. It has to be an image: a video or an audio is rejected here, not later at publish time.
    """
    description: str
    """
    What is in the photo. **Mandatory on purpose**: without it the model writes about what it believes it sees, and with a product photo it gets the product wrong about half the time.
    """


class AiPlansAiPlanSourceInput(TypedDict):
    """
    The plan's source, as you SEND it. **One shape per template**: send only the fields of the template you chose — what it does not read is ignored, and what it needs and does not get is a 2112.

    It is validated when the plan is **created**, not when it is generated: the article is downloaded, the catalogue or the store is read live and the product pictures are copied. So a source that does not work fails while the user is still there and can fix it, and what gets stored is a SNAPSHOT — a retry three days later does not depend on the article still being online or the product still being in the catalogue.

    | Template | Fields |
    | --- | --- |
    | `standard` | none — no source |
    | `from_images` | `images` |
    | `from_text` | `url` **or** `text` |
    | `from_catalog` | `id_account_catalog` + `product_catalog_id` (a Meta catalogue) **or** `id_integration_catalog` (a connected store), and `products` |
    | `campaign` | `event_name`, `event_date` |
    """

    images: NotRequired[list[AiPlansAiPlanSourceImageInput]]
    """
    `from_images`. Your own photos, each with its own description, **in the order that tells the story**: the orchestrator picks one per publication and keeps its position in `source_index`, so photo 3 can be the "before" and photo 7 the "after". Up to 20 (`max_source_items`), and each one has to be an image upload of this organization (806 otherwise).
    """
    url: NotRequired[str]
    """
    `from_text`. The article the plan is written from. It is downloaded at creation, and only `http`/`https` addresses that resolve to a **public** IP are accepted — checked again before every redirect (2114). A page that answers something that is not text or HTML, or that carries no usable text once stripped, is a 2113: paste the text in `text` instead.
    """
    text: NotRequired[str]
    """
    `from_text`. The article pasted by hand. **It wins over `url`** when both come: pasting is what a user does when the download did not work (a paywall, a page that needs JavaScript), so re-downloading to ignore what they wrote would take away their only way out. Truncated to 12.000 characters — the cap is what keeps the estimate honest, since the real charge is per use. Under 200 characters it is not an article, it is the theme, which is `prompt` and another field (2116).
    """
    id_account_catalog: NotRequired[str]
    """
    `from_catalog`, from a **Meta catalogue**. Which account's catalogue the products come from. It has to belong to the organization (2103) and be on a network that supports products (2115). It only chooses the catalogue: the publications still go to every account in `accounts` — a LinkedIn account can publish a product from a Facebook catalogue. **Exclusive with `id_integration_catalog`** (both at once is a 2112).
    """
    product_catalog_id: NotRequired[str]
    """
    `from_catalog` with `id_account_catalog` only. The catalogue itself, as the network identifies it: an account can have several catalogues, a store is one.
    """
    id_integration_catalog: NotRequired[str]
    """
    `from_catalog`, from a **connected store**. An integration of the organization whose provider has `catalog: true` (a WooCommerce store), enabled; another organization's is a 2200, without confirming it exists. The products are its `external_id`s, from `GET .../integrations/{id_integration}/products`. Like the account, it only chooses the catalogue: the publications go to every account in `accounts`. **Exclusive with `id_account_catalog`.**
    """
    products: NotRequired[list[str]]
    """
    `from_catalog`. Ids of the chosen products, **in the order they should tell the week**. Up to 12 — a unit here is not an id already in the database: it is a live read plus a real download inside this request, with the user waiting. Repeated ids are deduplicated. They are ALL checked against the catalogue before a single picture is downloaded (2112 naming the missing one, or the one that is out of stock), and each picture is copied into an upload of the organization: a catalogue's picture URL expires or changes, and a plan published weeks later would carry a broken file. The copies stay in the organization's library like any other file.
    """
    event_name: NotRequired[str]
    """
    `campaign`. What the countdown is towards ("Rebajas de verano", "Apertura del local"). Over 120 characters it is **rejected, not truncated**: a name cut mid-word would come out that way in all seven publications, and whatever else needs saying goes in `prompt`.
    """
    event_date: NotRequired[str]
    """
    `campaign`. The day of the event. **Send a calendar day, `YYYY-MM-DD` — never an ISO instant.** A bare date is read in the plan's `options.timezone`, which is the whole point: `2026-09-15T00:00:00Z` is midnight UTC, that is the 14th in the afternoon in New York — a whole day off in a countdown, for half of America, with no error anywhere. It cannot fall before the plan week (`options.week_start`) nor more than 60 days after it (2112). And it does **not** move `publish_days`: if the event lands on a day you did not choose, the plan respects your choice and it is up to you to say so.
    """


class AiPlansAiPlanSourceProduct(TypedDict):
    """
    A product of the catalogue, copied when the plan was created.
    """

    external_id: NotRequired[str]
    """
    The id it has in the catalogue: the network's, or the store's.
    """
    name: NotRequired[str]
    description: NotRequired[str]
    price: NotRequired[str]
    """
    The price **exactly as the source gave it**: Meta's formatted price ("9,99 €"), or a store's displayed price with its tax, symbol and range ("14,52 € IVA incluido"). It is never converted: the same field is a number in other paths of Meta's API and there is no way to tell units from cents, and dividing by 100 "just in case" is precisely how a 10 € product gets advertised at 0,10 €. The prompt is told to copy it verbatim or to say nothing. Absent when the product has no price, and on a store's taxable products while its `config.tax_location_missing` is true.
    """
    permalink: NotRequired[str]
    """
    The product's public page (a store's product page, or the `url` of the Meta catalogue item), kept only when it is an http(s) address. The texts use it on the networks where a link in the text can be clicked, never on Instagram or TikTok; and a Pinterest pin leads there unless the plan has its own `options.link`. Absent on plans created before the field existed.
    """
    id_upload: NotRequired[str]
    """
    The product picture, copied into an upload of the organization. The network CDN URL expires; this one does not.
    """


class AppsClientApp(TypedDict):
    """
    An app: the credentials a third-party integration authenticates with.

    **The secret is not here.** It lives in Keycloak and is read with `GET /clients/{id_client}/apps/{id_app}/secret`, which needs a user token.
    """

    _id: str
    id_client: str
    id_user: NotRequired[str]
    """
    The user who created the app, when it was created from the panel.
    """
    name: str
    keycloak_client_idenfifier: str
    """
    The app's `client_id`. Fixed for the life of the app: it cannot be changed once created (error 547).
    """
    allowed_domains: list[str]
    redirect_urls: list[str]
    webhook_url: NotRequired[str]
    """
    Where PlanVortex posts events, when one is configured.

    **The body is an array of changes, not a single object**, and it carries two signature headers computed with this app's secret over the **raw** body: `x-hub-signature` (`sha1=<hex>`) and `x-hub-signature-256` (`sha256=<hex>`). Verify against the bytes you received — parsing the JSON and re-serialising it changes them and the signature will not match.

    The events delivered today are `new_account`, `change_state_account`, `publication_published`, `publication_failed`, `messages`, `messaging_postbacks`, `messaging_seen`, `messaging_error`, `message_echoes`, `comments`, `integration_error`, `ai_plan_generated` and `ai_plan_failed`. Messages and comments are sent on every plan while the client is active. The payload is documented in the `comments` specification.

    Your endpoint has to answer a 2xx within 10 seconds, and redirects are not followed. The dashboard can send a signed test of any event to this URL («Test webhook», with `test: true` in the change) and lists the app's recent deliveries. **Every** app of the client that has a `webhook_url` receives every event, not only the app whose call caused it: with two apps, each event arrives twice. Delivery is best effort: PlanVortex does not retry a webhook that fails.
    """
    creation_date: str
    deleted: bool
    """
    Deleting an app marks it instead of removing it — the Keycloak client is gone, so it can no longer get a token — and the listing filters those out.
    """
    deleted_date: NotRequired[str]


class AppsClientAppInput(TypedDict):
    name: str
    """
    A name for the app. Cannot be blank (error 525).
    """
    keycloak_client_idenfifier: str
    """
    The app's `client_id`, which is what you send to `POST /oauth/token`.

    **Format is enforced** (error 533): lowercase letters, numbers, `.`, `-` and `_`, starting with a letter or a number, between 3 and 64 characters — `shop-integration`, not `Shop Integration`. Keycloak itself accepts anything, so an identifier with a space in it used to create an app that could never get a token.

    It also has to be unique across PlanVortex (error 534), and **it cannot be changed once the app exists** (error 547): it is what your integration authenticates with, so renaming it would lock out everything already using the old one. Send it unchanged on an update, or leave it out. The spelling of the field is historical and kept for compatibility.
    """
    allowed_domains: NotRequired[list[str]]
    """
    Origins allowed to call the API with this app's identity. Every entry has to be a valid URL (error 531).
    """
    redirect_urls: NotRequired[list[str]]
    """
    URLs the connect flow is allowed to come back to. A `redirect_uri` that is not in this list is refused when issuing a temporal connect token (error 532).
    """
    webhook_url: NotRequired[str]
    """
    Where PlanVortex posts events. It must be an `https://` URL that points to a public address (error 535, with the reason in `data.reason`): `localhost`, a private IP or a name without a domain are refused. Send `null` or `""` to remove it. See `ClientApp.webhook_url` for what arrives and how it is signed.
    """


class AppsOAuthError(TypedDict):
    """
    The error shape of the token endpoint, and **only** of the token endpoint. Every other endpoint in the API answers with `Error` instead.
    """

    error: Literal["invalid_request", "invalid_client", "unsupported_grant_type", "slow_down", "server_error"]
    error_description: NotRequired[str]


class AppsTokenRequest(TypedDict):
    grant_type: Literal["client_credentials"]
    """
    Only `client_credentials` is supported.
    """
    client_id: NotRequired[str]
    """
    The app's identifier. Can travel here or in `Authorization: Basic`.
    """
    client_secret: NotRequired[str]
    """
    The app's secret. Can travel here or in `Authorization: Basic`.
    """
    scope: NotRequired[str]
    """
    Optional. Passed through to the identity provider; there are no PlanVortex-defined scopes today.
    """


class AppsTokenResponse(TypedDict):
    access_token: str
    """
    Send it as `Authorization: Bearer <access_token>`.
    """
    token_type: str
    """
    Always `Bearer`.
    """
    expires_in: int
    """
    Seconds the token is valid for. Refresh shortly before it runs out; there is no refresh token.
    """
    scope: NotRequired[str]


class CatalogAspectRatios(TypedDict):
    """
    Accepted crops. `values` and `text` are parallel arrays: same index, same ratio.
    """

    values: list[float]
    """
    The ratio as a number (width divided by height), which is what validation compares against.
    """
    text: list[str]
    """
    The same ratio written the way a person reads it.
    """


class CatalogAttachmentType(TypedDict):
    """
    One kind of file a network accepts, with its formats and its weight limit.
    """

    kind: Literal["image", "video", "document"]
    """
    How the file travels on the network. `document` is a PDF.
    """
    mime_types: list[str]
    """
    The MIME types it accepts, ready for an `<input accept>`.
    """
    max_size_mb: float
    """
    The heaviest file of this kind the network takes, in MB (1 MB = 1,048,576 bytes).
    """


class CatalogAttachments(TypedDict):
    """
    The files a network accepts in one place. An empty `types` means no files there.
    """

    types: list[CatalogAttachmentType]
    max_files: int
    """
    How many files one send takes: 1 today, 0 where there are no files.
    """
    text_with_file: bool
    """
    `true`: the text travels with the file, as its caption. `false`: the network does not join them, and the text goes first as a message of its own, with the usual text limit (`characters` in `GET /social_limits`).
    """
    caption_characters: int
    """
    The caption limit when `text_with_file` is `true`, in the units of `character_units` in `GET /social_limits`. 0 otherwise.
    """
    text_required: bool
    """
    Whether a send WITH a file still needs text. `false`: the file can go on its own. `true` on LinkedIn, which takes no comment without text, and wherever there are no files.
    """


CatalogCharacterUnit: TypeAlias = Literal["utf16", "graphemes", "x_weighted"]
"""
How a network counts the length of a text. See `character_units` in `SocialLimits`.
"""


class Regenerate(TypedDict):
    """
    What can be regenerated on a publication of this plan.
    """

    text: NotRequired[bool]
    image: NotRequired[bool]


class CatalogPlannerTemplateField(TypedDict):
    """
    One field of the source step. `uploads_with_description` (photos, each with its own description) and `catalog_products` (products read live from a connected catalogue) need a dedicated component; the rest are ordinary controls.
    """

    name: NotRequired[str]
    type: NotRequired[
        Literal[
            "text",
            "textarea",
            "url",
            "boolean",
            "select",
            "date",
            "uploads_with_description",
            "catalog_products",
        ]
    ]
    required: NotRequired[bool]
    default: NotRequired[Any]
    options: NotRequired[list[str]]
    max: NotRequired[int]
    """
    Cap in the field's **own units**: characters of a text, items of a list, and **days** of a `date` — the `event_date` of `campaign` carries 60, which is how far ahead of the plan week the countdown may point.
    """
    min: NotRequired[int]
    """
    Floor in the field's own units. Today only `from_text`: under 200 characters it is not an article, it is the theme, which is `prompt` and another field. Published for the same reason as `max` — without it your UI hardcodes the 200 and the user gets a 2116 AFTER pasting the text instead of while pasting it.
    """


class CatalogReplyAttachments(TypedDict):
    """
    What a network accepts when you answer.
    """

    messages: CatalogAttachments
    comments: CatalogAttachments


CatalogSocialLimitsMap: TypeAlias = dict[str, int]
"""
One number per network. Every network in `/social_networks` is present.

**And a few keys are not a network.** Some limits depend on the *kind* of publication rather than on the network alone, and those get a compound key next to the plain one: `instagram_story`, `facebook_reel`, `telegram_media`. Read the plain key by default and the compound one when it applies.
"""


CatalogTitleUnit: TypeAlias = Literal["utf16", "code_points"]
"""
How a network counts the length of a title. `code_points` is `Array.from(text).length` in JavaScript.
"""


class ClientsAiScopeSetting(TypedDict):
    """
    AI provider configuration for a single scope (BYOK). On write, api_key is required the first time and is stored encrypted; on subsequent writes it can be omitted to keep the existing key (send only provider/model). On read, the api_key is NEVER returned — only has_api_key is exposed.
    """

    provider: Literal["openrouter", "openai", "google", "anthropic"]
    """
    Fixed catalogue of allowed providers. The provider must support the capability of the scope (text for orchestrator/text, image for image).
    """
    model: str
    """
    Model identifier at the chosen provider (e.g. google/gemini-3-flash).
    """
    api_key: NotRequired[str]
    """
    Provider API key. Write-only: accepted on PUT, stored encrypted (AES-256-GCM), never returned.
    """
    has_api_key: NotRequired[bool]
    """
    Read-only. True when an encrypted API key is stored for this scope.
    """


class ClientsAiSettings(TypedDict):
    """
    Per-scope AI provider configuration (BYOK). Only the scopes you send are touched; a scope set to `null` clears its configuration and returns that scope to PlanVortex credits. `orchestrator` and `text` need a text-capable provider, `image` needs an image-capable one. `video` is reserved for a later phase.
    """

    orchestrator: NotRequired[ClientsAiScopeSetting | None]
    """
    Configuration of the `orchestrator` scope. **`null` clears it** and returns the scope to PlanVortex credits.
    """
    text: NotRequired[ClientsAiScopeSetting | None]
    """
    Configuration of the `text` scope. **`null` clears it** and returns the scope to PlanVortex credits.
    """
    image: NotRequired[ClientsAiScopeSetting | None]
    """
    Configuration of the `image` scope. **`null` clears it** and returns the scope to PlanVortex credits.
    """


ClientsRolesClientPermissions: TypeAlias = Literal[
    "client:update",
    "client:read",
    "client:delete",
    "client_app:create",
    "client_app:update",
    "client_app:read",
    "client_app:delete",
    "client_roles:create",
    "client_roles:update",
    "client_roles:read",
    "client_roles:delete",
    "client_roles_users:read",
    "client_roles_users:create",
    "client_roles_users:delete",
    "client_organization:create",
    "client_organization:update",
    "client_organization:read",
    "client_organization:delete",
    "client_organization_roles:read",
    "client_organization_roles:create",
    "client_organization_roles:update",
    "client_organization_roles:delete",
    "client_organization_users_roles:read",
    "client_organization_users_roles:create",
    "client_organization_users_roles:delete",
    "client_organization_accounts:read",
    "client_organization_accounts:create",
    "client_organization_accounts:update",
    "client_organization_accounts:delete",
    "client_organization_files:read",
    "client_organization_files:create",
    "client_organization_files:update",
    "client_organization_files:delete",
    "client_organization_publications:read",
    "client_organization_publications:create",
    "client_organization_publications:update",
    "client_organization_publications:delete",
    "client_organization_publications_stats:read",
    "client_organization_account_stats:read",
]


ClientsRolesClientPermissionsList: TypeAlias = list[ClientsRolesClientPermissions]


class ClientsRolesClientPermissionsOne(TypedDict):
    permissions: NotRequired[ClientsRolesClientPermissionsList]


class ClientsRolesRole(TypedDict):
    name: NotRequired[str]
    permissions: NotRequired[ClientsRolesClientPermissionsList]


class ClientsRolesRoleInput(TypedDict):
    """
    Name and permission list of a role.
    """

    name: str
    """
    Role name, shown when inviting a user.
    """
    permissions: list[
        Literal[
            "client:update",
            "client:read",
            "client:delete",
            "client_app:create",
            "client_app:update",
            "client_app:read",
            "client_app:delete",
            "client_roles:create",
            "client_roles:update",
            "client_roles:read",
            "client_roles:delete",
            "client_roles_users:read",
            "client_roles_users:create",
            "client_roles_users:delete",
            "client_organization:create",
            "client_organization:update",
            "client_organization:read",
            "client_organization:delete",
            "client_organization_roles:read",
            "client_organization_roles:create",
            "client_organization_roles:update",
            "client_organization_roles:delete",
            "client_organization_users_roles:read",
            "client_organization_users_roles:create",
            "client_organization_users_roles:delete",
            "client_organization_accounts:read",
            "client_organization_accounts:create",
            "client_organization_accounts:update",
            "client_organization_accounts:delete",
            "client_organization_products:create",
            "client_organization_products:update",
            "client_organization_products:read",
            "client_organization_products:delete",
            "client_organization_files:read",
            "client_organization_files:create",
            "client_organization_files:update",
            "client_organization_files:delete",
            "client_organization_publications:read",
            "client_organization_publications:create",
            "client_organization_publications:update",
            "client_organization_publications:delete",
            "client_organization_publications_stats:read",
            "client_organization_account_stats:read",
            "client_organization_messages:create",
            "client_organization_messages:read",
            "client_organization_messages:delete",
            "client_organization_contacts:create",
            "client_organization_contacts:read",
            "client_organization_contacts:update",
            "client_organization_contacts:delete",
            "client_organization_ai_plans:create",
            "client_organization_ai_plans:read",
            "client_organization_ai_plans:update",
            "client_organization_ai_plans:delete",
        ]
    ]
    """
    Permissions granted by this role.
    """


class ClientsRolesRoleList(TypedDict):
    roles: NotRequired[list[ClientsRolesRole]]
    total: NotRequired[int]


class ClientsRolesRoleOne(TypedDict):
    rol: NotRequired[ClientsRolesRole]


class ClientsRolesUser(TypedDict):
    id: NotRequired[str]
    username: NotRequired[str]
    email: NotRequired[str]
    firstname: NotRequired[str]
    lastname: NotRequired[str]


class ClientsRolesUserList(TypedDict):
    users: NotRequired[list[ClientsRolesUser]]
    total: NotRequired[int]


class CommentsAiPlanWebhookError(TypedDict):
    """
    Why an AI plan failed, inside `AiPlanWebhookChange.error`: the same `code` and `message` as `AiPlan.error`. Its `data` is left out, because it can carry what the AI provider answered; read the plan for it.
    """

    code: int
    message: str


class CommentsCommentActions(TypedDict):
    """
    What one network lets you do to a comment. Four booleans and never fewer: an absent key would be indistinguishable from an oversight.
    """

    reply: bool
    hide: bool
    delete_own: bool
    """
    Delete a comment **you** wrote. On Google Business this means your reply to a review — the review itself is never deletable.
    """
    delete_others: bool
    """
    Delete somebody else's comment
    """


class CommentsCommentAuthor(TypedDict):
    """
    Who wrote it. Embedded in the comment and **not** a contact: a YouTube commenter has no private inbox you could ever write to, so they get no contact record.
    """

    external_id: str
    """
    The author's id on the network. When the network gives none — Google Business publishes no identifier for a reviewer — this falls back to the review's own id, which means two reviews by the same person look like two different authors. There is no way around it from the API.
    """
    name: NotRequired[str]
    """
    Display name. Always present for a review, including anonymous ones, which get a placeholder rather than an empty string. On LinkedIn it is read from LinkedIn on every request and is not stored by PlanVortex: it is absent when LinkedIn does not return the member's profile, and LinkedIn only lets you cache it for 24 hours (see the LinkedIn section above).
    """
    profile_pic: NotRequired[str]
    """
    Link to the author's picture, when the network gives one. On LinkedIn it is read on every request like `name`, it is a signed link that expires after a few weeks, and LinkedIn's servers refuse most downloads that do not come from a browser: show it in an `<img>`, do not copy it.
    """
    is_own: bool
    """
    Whether the connected account wrote it. This is what separates "delete mine" from "delete theirs", and what keeps your own replies out of the inbox.
    """


CommentsCommentNetworkName: TypeAlias = Literal[
    "facebook",
    "instagram",
    "twitter",
    "linkedin",
    "youtube",
    "tiktok",
    "google_business",
    "bluesky",
    "discord",
    "telegram",
    "threads",
]
"""
A network that has comments. Treat it as an open list: a new one is added before your integration hears about it.
"""


class CommentsIntegrationWebhookChange(TypedDict):
    """
    One change in the array PlanVortex posts to your app's `webhook_url`, when an **integration** stopped working: a revoked Google Drive token, a feed that no longer answers, a publication quota that ran out.

    It carries neither `id_account` nor `social_network`, because an integration hangs off the organization and not off any account — which is exactly why it is a type of its own. A consumer that only understands account changes sees a `field` it does not know and ignores it, which is what should happen.
    """

    field: Literal["integration_error"]
    id_integration: str
    id_organization: str
    provider: str
    """
    `google_drive` or `rss` today. **This list grows**: treat it as an open enumeration.
    """
    error_code: int
    """
    PlanVortex error code saying what went wrong. Integration codes live in the 2200-2299 range.
    """
    test: NotRequired[bool]
    """
    Only present on a **test** delivery, sent with the «Test webhook» button of the dashboard. A real event never carries it. A test also carries the header `x-planvortex-test: 1`, and its ids are made up except `id_organization`, which is a real organization of yours.
    """


class CommentsPublicationWebhookError(TypedDict):
    """
    Why a publication failed: the first entry of its `publication_errors`, without its `data`. The `code` is from the PlanVortex error catalogue.
    """

    code: int
    message: str


class CommentsSocialCapabilities(TypedDict):
    """
    The coarse gates of one network
    """

    publications: bool
    messages: bool
    products: bool
    webhooks: bool
    persistent_menu: bool
    comments: bool
    destinations: bool
    """
    The network publishes into **places inside the account**, and every publication has to name one: a Pinterest board. When this is `true`, read `GET /organizations/{id_organization}/accounts/{id_account}/destinations` and send one back in `destination` — a publication created without it lands in state `withErrors` with `publication_errors[].code = 987`. Today only `pinterest`.
    """
    link: bool
    """
    The publication carries a **destination link of its own** (`link`), separate from its text: where a pin takes whoever clicks it. On a network that answers `false` the field is deleted on save, so do not offer it. Today only `pinterest`.
    """
    reply_control: bool
    """
    The publication can say **who can reply** to it (`reply_control`): anyone, the account's followers, the profiles it follows or the profiles mentioned in the text. It is set when the publication goes out and cannot be changed afterwards. On a network that answers `false` the field is deleted on save, so do not offer it. Today only `threads`.
    """
    visibility: bool
    """
    The publication can say **who can see it** when it goes out (`visibility`). On a network that answers `false` the field is deleted on save, so do not offer it. Today `youtube` (public, unlisted, private) and `tiktok` (public, friends, followers, private; which ones each account allows comes from `publish_settings`).
    """
    made_for_kids: bool
    """
    The publication can say whether it is **made for kids** (`made_for_kids`, COPPA). On a network that answers `false` the field is deleted on save, so do not offer it. Today only `youtube`.
    """
    interactions: bool
    """
    The publication can say **what the audience can do** with it (`interactions`: comment, Duet, Stitch). On a network that answers `false` the field is deleted on save, so do not offer it. Today only `tiktok`.
    """
    commercial_content: bool
    """
    The publication can declare that it is **commercial content** (`commercial_content`: your brand, branded content). On a network that answers `false` the field is deleted on save, so do not offer it. Today only `tiktok`.
    """
    publish_settings: bool
    """
    What each **account** allows when publishing is read from the network: `GET /organizations/{id_organization}/accounts/{id_account}/publish_settings` (privacy options, interactions the creator switched off, longest video, whether it can post now). Offer the `visibility` values from there, not a fixed list. Today only `tiktok`.
    """
    statistics: bool
    """
    PlanVortex reads **statistics** for this network: account metrics (`GET /organizations/{id_organization}/accounts/{id_account}/metrics`, whose names come from `.../metric_list`) and, on the networks that publish, the metrics of each publication. It is `true` exactly when the network declares at least one account metric, so it never promises a statistics screen that would stay empty. Today every network but `whatsapp`, which does not publish and has none.
    """


ContactChannel: TypeAlias = Literal[
    "facebook",
    "instagram",
    "linkedin",
    "tiktok",
    "twitter",
    "whatsapp",
    "youtube",
    "google_business",
    "bluesky",
    "discord",
    "email",
]
"""
Where a contact can be reached. Every social network that has messaging, plus `email` for a contact created by hand instead of arriving from a network.

**This list grows** with the networks: treat it as an open enumeration.
"""


class ContactExtraData(TypedDict):
    """
    Your own fields on the contact. The address block is known to PlanVortex; the six generic properties are yours to use, and they are what `extra_data` filters on.
    """

    place_id: NotRequired[str]
    address: NotRequired[str]
    city: NotRequired[str]
    state: NotRequired[str]
    country: NotRequired[str]
    country_code: NotRequired[str]
    zip_code: NotRequired[str | float]
    number: NotRequired[str | float]
    building: NotRequired[str | float]
    floor: NotRequired[str | float]
    door: NotRequired[str | float]
    coords: NotRequired[list[float]]
    """
    Longitude and latitude, in that order.
    """
    string_property: NotRequired[str]
    string_property2: NotRequired[str]
    boolean_property: NotRequired[bool]
    boolean_property2: NotRequired[bool]
    number_property: NotRequired[float]
    number_property2: NotRequired[float]


class ContactsSocialIdentifierInput(TypedDict):
    """
    The same person on one channel, as you SEND it. `_id` is optional here and PlanVortex mints one when it is missing — which is the difference with `SocialIdentifier`, where it always travels back.
    """

    _id: NotRequired[str]
    """
    Only when you are keeping an identifier the API already gave you.
    """
    external_identifier: NotRequired[str]
    """
    The contact id on that channel — the phone number on WhatsApp, the PSID on Messenger. Optional in the model, but a contact without it cannot be written to, and it is what deduplicates on create. On WhatsApp, for someone whose number you don't have, the `user_id` (BSUID) of a contact the API already returned also works: PlanVortex then writes to them through it.
    """
    social_network: ContactChannel


class DailyUpload(TypedDict):
    """
    How much a client has uploaded today and how much it can upload per day, in bytes. The daily limit is **1 GB for every account of the plan** (1 GB in total on Free), and on Custom that is every account contracted, with no ceiling.

    It belongs to the client: all its organizations share it. It counts what is uploaded and imported, not what PlanVortex generates, and deleting a file does not give it back. Over it, uploading is error `815`.
    """

    used: int
    limit: int
    resets_at: str
    """
    Midnight in the server's time zone (Europe/Madrid), when `used` goes back to `0`.
    """


class AvailableBlocks(TypedDict):
    """
    Which blocks the caller was allowed to see. A `false` here is a permission (or plan) answer; a block that is `true` but empty means there is no data.
    """

    health: bool
    publications: bool
    publication_metrics: bool
    account_metrics: bool
    plan_use: bool
    ai_plans: bool
    messages: bool
    ai_plan_results: bool
    """
    Needs both `ai_plans:read` and `publication_stats:read`: the block shows plans and their publications' metrics.
    """


class ByStateItem(TypedDict):
    state: NotRequired[str]
    total: NotRequired[int]


class Messages(TypedDict):
    unread: int


class Error(TypedDict):
    code: int
    message: str
    data: NotRequired[dict[str, Any]]


class DashboardDashboardAiPlanRef(TypedDict):
    """
    The most recent AI plan, projected: enough to tell at a glance whether one is still generating, failed, or is waiting to be validated. `publications` are identifiers here.
    """

    _id: str
    state: Literal["pending", "generating", "generated", "validated", "failed", "cancelled"]
    prompt: NotRequired[str]
    credits_spent: NotRequired[int]
    publications: NotRequired[list[str]]
    creation_date: str
    generation_end_date: NotRequired[str]
    error: NotRequired[Error]


class PublicationError(TypedDict):
    code: int
    message: str
    data: NotRequired[dict[str, Any]]


class PublicationWarning(TypedDict):
    code: int
    message: str
    data: NotRequired[dict[str, Any]]


class DashboardDashboardRange(TypedDict):
    """
    The range that was actually used, plus the previous period of exactly the same length. The previous one is not "last month": comparing 30 days against a calendar month would move the delta with the calendar.
    """

    from_date: str
    to_date: str
    previous_from_date: str
    previous_to_date: str


DashboardMetricName: TypeAlias = Literal[
    "impressions",
    "reach",
    "engagement",
    "likes",
    "comments",
    "shares",
    "saves",
    "clicks",
    "video_views",
    "profile_views",
    "followers",
    "followers_gained",
]
"""
A metric in PlanVortex's common vocabulary. Each network reports what it reports and PlanVortex translates it; a metric a network does not publish is absent, never zero.
"""


class DashboardMetricRow(TypedDict):
    group: str | None
    """
    The value of the axis: the day, the network or the account identifier. **`null` when `group_by` was `total`** — the field is always there, the value is not always a string.
    """
    name: DashboardMetricName
    value: float


class ByDayItem(TypedDict):
    day: NotRequired[str]
    """
    `YYYY-MM-DD`, in UTC.
    """
    state: NotRequired[str]
    total: NotRequired[int]


class Error1(TypedDict):
    """
    Error payload returned by every failing request.

    **Classify by `code`, never by the HTTP status.** Almost every domain error travels with HTTP 400: a disconnected account, a feature the plan does not include and a text that is too long are all 400. Three codes answer 401 (`501` invalid token, `522` expired token, `520` missing permission), the rate and volume limits answer 429 (`545`, `557`, `815`, `926`, `978`, `979`, `991`), with a `Retry-After` header when the wait is known, and an unexpected failure answers 500.

    The catalogue grows with the product, so treat an unknown `code` as a generic failure instead of rejecting it.
    """

    message: str
    """
    Human readable description of the error.
    """
    code: int
    """
    PlanVortex error code. Ranges: 500-557 auth, tokens, client apps and connect sessions · 601-612 user · 700-718 social accounts · 800-815 files · 900-996 publications · 1000-1003 general · 1100-1111 organizations · 1200-1207 roles · 1300-1311 client plan · 1400-1408 organization plan · 1500-1517 messaging · 1600-1601 contacts · 1900-1906 payments · 2000-2099 products · 2100-2199 AI plans · 2200-2299 integrations · 2500-2599 publication fields, the ones that no longer fit in 900-996 (visibility, made for kids, TikTok's interactions and commercial content) · 2600-2699 comments, the ones that no longer fit in 945-948 · 2700-2799 Discord · 2800-2899 TikTok comments, the ones that go through TikTok API for Business.
    """
    data: NotRequired[dict[str, Any]]
    """
    Extra context attached to the error, when there is any.
    """


class AspectRatio(TypedDict):
    """
    Width divided by height, as a number and as a person writes it.
    """

    value: float
    text: str


class FileProperties(TypedDict):
    """
    Measurements taken when the file was ingested. Always present on an upload.
    """

    width: int
    """
    `0` on a file whose dimensions could not be read.
    """
    height: int
    duration: int
    """
    Seconds. `0` on an image.
    """
    size_in_bytes: int
    aspect_ratio: AspectRatio
    """
    Width divided by height, as a number and as a person writes it.
    """
    allowed_social_networks: list[str]
    """
    The networks whose accepted crops this file's ratio matches, with a 0.1 margin. It is about the RATIO only: a network listed here can still reject the file for its duration or its weight (see `GET /social_limits`).
    """


class IntegrationsGoogleDriveConnectRequest(TypedDict):
    provider: Literal["google_drive"]
    code: str
    """
    OAuth code returned to the redirect of connect_link. Single-use.
    """


class IntegrationsIntegrationCatalogProduct(TypedDict):
    """
    A product of a connected store, already normalised: the same shape whatever the store is.
    """

    external_id: str
    """
    The id it has in the store. **Always a string**, even where the store uses numbers. It is what goes into `source.products` of a `from_catalog` plan.
    """
    name: str
    description: NotRequired[str]
    """
    Plain text, already stripped of HTML, entities and page-builder shortcodes, cut at 400 characters without splitting a word.
    """
    price: NotRequired[str]
    """
    Text ready to be copied **verbatim**, as the store displays it: with its tax suffix, its currency symbol and the range of a variable product ("36,30 € - 48,40 € IVA incluido"); for a product on sale, the sale price alone. Never a number to do arithmetic with. **Absent = no price**: the product has none, or it is taxable and the store's `config.tax_location_missing` is true.
    """
    image_url: NotRequired[str]
    """
    The first image of the product. It is the store's own URL: it can be slow, or blocked when loaded from another domain.
    """
    permalink: NotRequired[str]
    """
    The product's public page in the store.
    """
    available: bool
    """
    Can it be chosen? **false for what is out of stock**: show it, marked, but do not let it be picked. Advertising what cannot be bought is worse than not advertising, and a plan with one is rejected (`2112`). A product on backorder is available.
    """


class IntegrationsIntegrationConfig(TypedDict):
    """
    What `config` holds, per provider. `google_drive`: nothing. `rss`: the feed settings. `woocommerce`: how to reach the store, which the server detects when connecting. None of it is a secret.
    """

    url: NotRequired[str]
    """
    `rss`: the feed. `woocommerce`: the store, as it was resolved when connecting (after its own redirects, which from then on are never followed). **A store's `url` cannot be changed with `PUT`** (`2220`): it decides which server receives the stored key. Changing store is reconnecting.
    """
    id_accounts: NotRequired[list[str]]
    """
    `rss`.
    """
    publication_type: NotRequired[str]
    """
    `rss`.
    """
    template: NotRequired[str]
    """
    `rss`.
    """
    auto_publish: NotRequired[bool]
    """
    `rss`.
    """
    import_image: NotRequired[bool]
    """
    `rss`.
    """
    seen_guids: NotRequired[list[str]]
    """
    `rss`. Entries already processed (last 200, FIFO). Owned by the job: filled at connection time with everything the feed already had, so the back catalogue is never published.
    """
    last_checked: NotRequired[str]
    """
    `rss`.
    """
    api_base: NotRequired[Literal["wp-json", "rest_route"]]
    """
    `woocommerce`. Where the store's REST API answers: `wp-json` (`/wp-json/wc/v3/…`) or `rest_route` (`/?rest_route=/wc/v3/…`), the fallback for stores with plain permalinks. A `rest_route` store cannot use the approval button (`2216`).
    """
    auth_mode: NotRequired[Literal["basic", "query"]]
    """
    `woocommerce`. How the key travels: `basic` (the `Authorization` header) or `query` (in the URL, only for hostings that drop that header). Detected when connecting.
    """
    key_ending: NotRequired[str]
    """
    `woocommerce`. The last 7 characters of the consumer key, which is what WooCommerce shows in its key list (WooCommerce → Settings → Advanced → REST API). Disconnecting cannot revoke the key: this is how the user finds which one to delete there.
    """
    currency: NotRequired[str]
    """
    `woocommerce`. The store currency, when the key could read it (it needs a shop manager's key). Only used for a product that comes without `price_html`.
    """
    tax_location_missing: NotRequired[bool]
    """
    `woocommerce`. **true when the store's API gives prices WITHOUT tax, labelled as tax included.** It happens with the default customer location set to geolocate (or to no location), prices entered without tax and tax based on the customer's address: an API request has no customer, so WooCommerce has nowhere to charge tax, and `price_html` reads "20,00 € IVA incluido" where the shop charges 24,20 €. While it is true, the store's **taxable products come back without a price** rather than with a wrong one; products with no tax keep theirs. It is checked when connecting, so after fixing the setting (WooCommerce → Settings → General → Default customer location → Shop country/region) the store has to be reconnected. Always present on a store, also as `false`.
    """


class IntegrationsIntegrationFormField(TypedDict):
    """
    One field of a provider's form. Build the form from these, not from a copy of your own: the server that validates the field is the one that announces it.
    """

    name: str
    type: Literal["url", "text", "textarea", "boolean", "accounts", "select", "secret"]
    """
    `accounts` is a picker of the organization's accounts. `secret` is a credential (WooCommerce's consumer secret): mask it, never prefill it when editing, and mark the input as a new password (`autocomplete="new-password"`), or the browser's password manager fills it with the user's own PlanVortex password and the store answers `2211`.
    """
    required: bool
    default: NotRequired[Any]
    options: NotRequired[list[str]]


IntegrationsIntegrationProviderName: TypeAlias = Literal["google_drive", "rss", "woocommerce"]


class IntegrationsRssConfig(TypedDict):
    """
    Provider-specific configuration. Empty for google_drive.
    """

    url: NotRequired[str]
    id_accounts: NotRequired[list[str]]
    publication_type: NotRequired[str]
    template: NotRequired[str]
    auto_publish: NotRequired[bool]
    import_image: NotRequired[bool]
    seen_guids: NotRequired[list[str]]
    """
    Entries already processed (last 200, FIFO). Owned by the job: filled at connection time with everything the feed already had, so the back catalogue is never published.
    """
    last_checked: NotRequired[str]


class IntegrationsRssConnectRequest(TypedDict):
    provider: Literal["rss"]
    url: str
    """
    Public feed URL (RSS 2.0 or Atom). Private or authenticated feeds are not supported.
    """
    id_accounts: list[str]
    """
    Accounts of this organization the entries will be published to. At least one, otherwise 2206.
    """
    publication_type: NotRequired[str]
    """
    Optional; defaults to `"profile"`.
    """
    template: NotRequired[str]
    """
    Text template. Placeholders: {{title}}, {{link}}, {{summary}}. The result is truncated to the character limit of each network, taken from GET /social_limits. Optional; defaults to `"{{title}}\\n\\n{{link}}"`.
    """
    auto_publish: NotRequired[bool]
    """
    false (the default) creates each entry as a draft for review. true schedules it a few minutes out, so there is a window to catch it before it goes out on the client's networks. Optional; defaults to `false`.
    """
    import_image: NotRequired[bool]
    """
    Import the entry's featured image (enclosure, media:content or the first <img> of the content) into the library and attach it. Optional; defaults to `true`.
    """


class IntegrationsWooCommerceConnectRequest(TypedDict):
    provider: Literal["woocommerce"]
    url: str
    """
    The store address. **https only**: a store that only answers on http is not connected, because the key would travel in the clear. Its redirects (http to https, bare domain to www) are resolved now, without credentials, and the final URL is what gets stored.
    """
    consumer_key: str
    """
    Starts with `ck_`. Created in WooCommerce → Settings → Advanced → REST API with **Read** permission.
    """
    consumer_secret: str
    """
    Starts with `cs_`. Stored encrypted and never returned by any endpoint.
    """


class Reaction(TypedDict):
    emoji: str
    """
    The emoji, as the network sends it.
    """
    by: Literal["contact", "account"]
    """
    Who reacted: the `contact`, or the `account` itself (the business, from the network's own app or inbox).
    """
    date: str
    """
    When the reaction was added.
    """


MessageType: TypeAlias = Literal[
    "simple_message",
    "file_message",
    "comment_message",
    "publication_message",
    "quick_reply_message",
    "button_message",
    "elements_message",
    "postback_message",
    "template_message",
    "interactive_message",
    "unsupported_message",
]
"""
What kind of message this is. `simple_message` and `file_message` work everywhere; the rest are network-specific shapes.

`unsupported_message` only ever **arrives**: a message the network does not let the API show. On WhatsApp it is a type the API cannot read, with WhatsApp's reason in `message_errors`; if the number is also in the WhatsApp Business app, the message can be read there. On Instagram and Messenger it is something that is not a file, such as an audio shared from Instagram's own library, which arrives as an empty template. It carries no files and keeps the caption as `text` when there is one. Sending one is refused.
"""


class MessagesConversationRead(TypedDict):
    success: Literal[True]
    network_read: bool
    """
    Whether the contact now sees the conversation as read on the network. `false` when the network has no read receipts, refused the request (call again to retry), or the latest WhatsApp message is older than 30 days.
    """


class MessagesConversationTotals1(TypedDict):
    """
    Two different answers, not one with optional fields: **without** `group_by` you get `{total}`, **with** it you get `{stats, group}`. Never both.
    """

    total: int
    """
    Conversations in the range. A conversation is one contact on one day, so the same person writing on Monday and on Tuesday counts twice.
    """


class Stat1(TypedDict):
    groupValue: int
    """
    The **number** Mongo's `$dayOfYear` / `$month` / `$year` gives, not a date: 240 for day, 8 for month, 2026 for year. Two years in the same `day` series collide on the same value — narrow the range instead.
    """
    totalConversations: int


class MessagesConversationTotals2(TypedDict):
    """
    Two different answers, not one with optional fields: **without** `group_by` you get `{total}`, **with** it you get `{stats, group}`. Never both.
    """

    group: Literal["day", "month", "year"]
    """
    The grouping that was applied.
    """
    stats: list[Stat1]
    """
    The series, sorted ascending. Empty when the range has no conversations.
    """


MessagesConversationTotals: TypeAlias = MessagesConversationTotals1 | MessagesConversationTotals2
"""
Two different answers, not one with optional fields: **without** `group_by` you get `{total}`, **with** it you get `{stats, group}`. Never both.
"""


class MonthlyReplies(TypedDict):
    """
    How many replies the client has sent from the inbox this calendar month, and how many its plan allows. A reply is an answer to a comment or a review, or a private message. Reading, hiding, deleting and marking as read do not count.

    On the free plan the limit is 30 a month, comments and private messages together, and past it replying is error `515` until `resets_at`. On the paid plans `limit` is `null` because there is no cap, and `used` still counts.

    It belongs to the client: all its organizations share it.
    """

    used: int
    limit: int | None
    """
    `null` on the paid plans, which have no cap.
    """
    resets_at: str
    """
    The first moment of next month in the server's time zone (Europe/Madrid), when `used` goes back to `0`.
    """


class NormalizedMetrics(TypedDict):
    """
    Metrics translated to a **common vocabulary** shared by every network, which is what makes two networks comparable and summable (each network names them differently: `page_post_engagements`, `total_interactions`, `views`…).

    **A missing key means the network does not publish that metric** — it is never an implicit zero. A key present with value `0` means it was measured and came out zero. Never default a missing key to 0 when displaying it.

    `engagement` is the network's own total when it provides one, and otherwise the sum of likes, comments, shares, saves and clicks. Video views are deliberately excluded from it: a view is not an interaction.
    """

    impressions: NotRequired[int]
    """
    Times the content was shown (not unique)
    """
    reach: NotRequired[int]
    """
    Unique users reached
    """
    engagement: NotRequired[int]
    """
    Total interactions
    """
    likes: NotRequired[int]
    comments: NotRequired[int]
    shares: NotRequired[int]
    saves: NotRequired[int]
    clicks: NotRequired[int]
    video_views: NotRequired[int]
    profile_views: NotRequired[int]
    followers: NotRequired[int]
    """
    Followers accumulated at that date, not the day's gain.
    """
    followers_gained: NotRequired[int]
    """
    Followers gained that day.
    """


class OrganizationsRolesOrganizationRole(TypedDict):
    """
    An organization role as the API returns it. Note it exposes `total_users` and never the list of user identifiers.
    """

    _id: NotRequired[str]
    """
    Role identifier.
    """
    id_organization: NotRequired[str]
    """
    Organization the role belongs to.
    """
    name: NotRequired[str]
    """
    Role name.
    """
    default: NotRequired[bool]
    """
    Whether this is a default role. Default roles cannot be updated or deleted, and their last user cannot be removed.
    """
    permissions: NotRequired[
        list[
            Literal[
                "organization:create",
                "organization:update",
                "organization:read",
                "organization:delete",
                "organization_roles:create",
                "organization_roles:update",
                "organization_roles:read",
                "organization_roles:delete",
                "organization_users_roles:read",
                "organization_users_roles:create",
                "organization_users_roles:delete",
                "accounts:create",
                "accounts:update",
                "accounts:read",
                "accounts:delete",
                "products:create",
                "products:update",
                "products:read",
                "products:delete",
                "files:create",
                "files:update",
                "files:read",
                "files:delete",
                "publications:create",
                "publications:update",
                "publications:read",
                "publications:delete",
                "account_stats:read",
                "publication_stats:read",
                "messages:create",
                "messages:read",
                "messages:delete",
                "contacts:create",
                "contacts:read",
                "contacts:update",
                "contacts:delete",
                "ai_plans:create",
                "ai_plans:read",
                "ai_plans:update",
                "ai_plans:delete",
            ]
        ]
    ]
    """
    Organization permissions granted by this role.
    """
    total_users: NotRequired[int]
    """
    Number of users in the role.
    """
    creation_date: NotRequired[str]
    """
    When the role was created.
    """


class OrganizationsRolesOrganizationRoleInput(TypedDict):
    """
    Name and permission list of an organization role. Both properties overwrite the stored value.
    """

    name: str
    """
    Role name. Must be unique inside the organization.
    """
    permissions: list[
        Literal[
            "organization:create",
            "organization:update",
            "organization:read",
            "organization:delete",
            "organization_roles:create",
            "organization_roles:update",
            "organization_roles:read",
            "organization_roles:delete",
            "organization_users_roles:read",
            "organization_users_roles:create",
            "organization_users_roles:delete",
            "accounts:create",
            "accounts:update",
            "accounts:read",
            "accounts:delete",
            "products:create",
            "products:update",
            "products:read",
            "products:delete",
            "files:create",
            "files:update",
            "files:read",
            "files:delete",
            "publications:create",
            "publications:update",
            "publications:read",
            "publications:delete",
            "account_stats:read",
            "publication_stats:read",
            "messages:create",
            "messages:read",
            "messages:delete",
            "contacts:create",
            "contacts:read",
            "contacts:update",
            "contacts:delete",
            "ai_plans:create",
            "ai_plans:read",
            "ai_plans:update",
            "ai_plans:delete",
        ]
    ]
    """
    Complete list of organization permissions granted by this role.
    """


class OrganizationsRolesOrganizationRoleList(TypedDict):
    roles: NotRequired[list[OrganizationsRolesOrganizationRole]]
    total: NotRequired[int]
    """
    Total number of roles in the organization, ignoring pagination.
    """


class OrganizationsRolesOrganizationRoleOne(TypedDict):
    rol: NotRequired[OrganizationsRolesOrganizationRole]


class OrganizationsRolesPermissionList(TypedDict):
    permissions: NotRequired[
        list[
            Literal[
                "organization:create",
                "organization:update",
                "organization:read",
                "organization:delete",
                "organization_roles:create",
                "organization_roles:update",
                "organization_roles:read",
                "organization_roles:delete",
                "organization_users_roles:read",
                "organization_users_roles:create",
                "organization_users_roles:delete",
                "accounts:create",
                "accounts:update",
                "accounts:read",
                "accounts:delete",
                "products:create",
                "products:update",
                "products:read",
                "products:delete",
                "files:create",
                "files:update",
                "files:read",
                "files:delete",
                "publications:create",
                "publications:update",
                "publications:read",
                "publications:delete",
                "account_stats:read",
                "publication_stats:read",
                "messages:create",
                "messages:read",
                "messages:delete",
                "contacts:create",
                "contacts:read",
                "contacts:update",
                "contacts:delete",
                "ai_plans:create",
                "ai_plans:read",
                "ai_plans:update",
                "ai_plans:delete",
            ]
        ]
    ]


class Role(TypedDict):
    _id: NotRequired[str]
    name: NotRequired[str]


class OrganizationsRolesUserInOrganization(TypedDict):
    id: NotRequired[str]
    """
    User identifier.
    """
    username: NotRequired[str]
    email: NotRequired[str]
    enabled: NotRequired[bool]
    """
    `false` while an invitation is still pending acceptance.
    """
    firstname: NotRequired[str]
    lastname: NotRequired[str]
    roles: NotRequired[list[Role]]
    """
    Roles this user holds in the organization.
    """


class OrganizationsRolesUserInOrganizationList(TypedDict):
    users: NotRequired[list[OrganizationsRolesUserInOrganization]]
    total: NotRequired[int]
    """
    Total number of users, ignoring pagination. May be higher than the length of `users` if some user no longer exists in the identity provider.
    """


class OrganizationsSocialCredentialsInput(TypedDict):
    """
    Credentials of the organization's own Discord application. **Write-only**: nothing sent here ever comes back.

    All three are required the first time. Afterwards, what you leave out is kept — so the `client_id` can be fixed without resending the secrets.
    """

    client_id: NotRequired[str]
    """
    The Discord application's id (its *Application ID*, which is also its client id).
    """
    client_secret: NotRequired[str]
    """
    The application's OAuth2 secret. Stored encrypted.
    """
    bot_token: NotRequired[str]
    """
    The bot's token. Stored encrypted, and validated against Discord before anything is saved.
    """


class OrganizationsUser(TypedDict):
    id: NotRequired[str]
    username: NotRequired[str]
    email: NotRequired[str]
    firstname: NotRequired[str]
    lastname: NotRequired[str]


class OrganizationsUserList(TypedDict):
    users: NotRequired[list[OrganizationsUser]]
    total: NotRequired[int]


class PlanData(TypedDict):
    """
    The resources a plan grants. On a client it is what was contracted; on an organization, the slice of it that was assigned. The sum across all the organizations of a client can never exceed what the client has contracted.

    Users are NOT here: every plan has unlimited users, so they are neither charged nor split between organizations. They are still counted, in `PlanUseData.users`. Storage is not here either: no plan limits how much space the files take up. What they take up is in `PlanUseData.space`, and a `space` sent when a plan is assigned is ignored. There are no `artificial_inteligence`, `whatsapp` or `stats` flags either: statistics and WhatsApp are on every plan, and what gates AI is `ai_credits` — a plan with credits has AI, and Free has zero.
    """

    accounts: int
    """
    Social accounts that may be connected.
    """
    integrations: int
    """
    Connections to a third-party tool material is pulled from (Google Drive, an RSS feed). Not the same thing as an app: an app is API access, and it has its own allowance in `apps`.
    """
    apps: NotRequired[int]
    """
    Apps this plan allows: 1 on Free, 2 on Basic, 5 on Pro, 10 on Custom. Each one is a `client_id` with a secret, so each one is a key to the whole public API — which every plan has, Free included. Unlike accounts this is NOT split between organizations: an app belongs to the client. On a use payload it is how many exist right now.
    """
    twitter_credits: NotRequired[int]
    """
    Monthly X (Twitter) credits. X bills per use: 15 per post, 200 if the text contains a link, 15 per deletion, 1 per stat read, 1 per timeline item. The pool resets on the 1st of each calendar month and does not roll over.
    """
    ai_credits: NotRequired[int]
    """
    Monthly AI credits (1 credit = $0.001 of provider cost): 15 per plan orchestration pass, 2 per generated text, 70 per generated image. Resets monthly and does not roll over. A client using its own provider key (BYOK) does not consume them in that scope.
    """


class PlanUseData(PlanData):
    """
    What is being consumed right now. Same shape as PlanData plus `space`, `publications` and `users`, which are counted but neither charged nor split between organizations.
    """

    space: int
    """
    What the stored files take up, in BYTES. A METRIC, not a quota: no plan has a storage limit, so there is nothing to compare it against. What does apply to files is the daily upload limit (`DailyUpload`) and that the ones nobody uses expire.
    """
    publications: NotRequired[int]
    """
    Publications created in the current calendar month. A METRIC, not a quota: publications are unlimited on every plan, so there is no limit to compare it against. What throttles publishing is rate, not plan — see the per-hour and per-network daily caps.
    """
    users: NotRequired[int]
    """
    Users with access right now. A METRIC, not a quota: users are unlimited on every plan, so there is no limit to compare it against.
    """


class ProductsProductCatalog(TypedDict):
    """
    A Meta commerce catalogue, as the network returns it.
    """

    id: NotRequired[str]
    name: NotRequired[str]
    product_count: NotRequired[int]
    feed_count: NotRequired[int]
    default_image_url: NotRequired[str]
    is_local_catalog: NotRequired[bool]
    is_catalog_segment: NotRequired[bool]


class ProductsProductCatalogInput(TypedDict):
    name: str


class ProductsProductInput(TypedDict):
    """
    A product in Meta's Commerce vocabulary. Only the fields PlanVortex depends on are listed; anything else Meta accepts travels through untouched.
    """

    id: NotRequired[str]
    """
    Send it to update an existing product. Leave it out to create one.
    """
    retailer_id: str
    """
    **Your** identifier for the product. It is what ties the Meta catalogue to your system.
    """
    name: str
    description: NotRequired[str]
    price: int
    """
    In **cents** of `currency`. 1250 is 12,50.
    """
    currency: str
    """
    ISO 4217 code, for example `EUR`.
    """
    image_url: str
    additional_image_urls: NotRequired[list[str]]
    url: NotRequired[str]
    """
    The product's page on your site.
    """
    availability: NotRequired[
        Literal[
            "in stock",
            "out of stock",
            "preorder",
            "available for order",
            "discontinued",
            "pending",
            "mark_as_sold",
        ]
    ]
    condition: NotRequired[
        Literal[
            "new", "refurbished", "used", "used_like_new", "used_good", "used_fair", "cpo", "open_box_new"
        ]
    ]
    brand: NotRequired[str]
    category: NotRequired[str]
    color: NotRequired[str]


class ExpiredFile(TypedDict):
    _id: str
    """
    The identifier the file had. It no longer exists.
    """
    name: str
    file_type: Literal["video", "image"]
    expired_at: str
    """
    When it was deleted.
    """


class PublicationAiGenerated(TypedDict):
    """
    Which part of a publication was generated by AI. **Absent means nothing was.**

    Use it to show your own AI label: under article 50(4) of the EU AI Act, telling the audience is the job of whoever publishes.
    """

    text: bool
    """
    The text was written by the AI planner. Set when the draft is created and never changed afterwards, not even if the text is rewritten: it says where the text came from, not who reviewed it.
    """
    image: bool
    """
    At least one of the files carries `ai_generated`. Recomputed every time the publication is saved, so replacing an AI image with a photo of your own turns it off.
    """


class PublicationCommercialContent(TypedDict):
    """
    Whether a publication is commercial content. Both `false` is the same as omitting it.
    """

    your_brand: NotRequired[bool]
    """
    It promotes the creator or their own business. TikTok labels it "Promotional content".
    """
    branded_content: NotRequired[bool]
    """
    It is a paid partnership promoting a third party. TikTok labels it "Paid partnership", and it cannot be private.
    """


class PublicationDestination(TypedDict):
    """
    **Where inside the account** a publication goes, on the networks where choosing the account is not yet choosing the destination. Today that is `pinterest` alone, where it is the board the pin is saved to.

    Ask `destinations` in `GET /social_capabilities` instead of keeping a list of your own, and read the account's boards with `GET /organizations/{id_organization}/accounts/{id_account}/destinations`.

    **On Pinterest it is required.** A publication created without it is created in state `withErrors` with `publication_errors[].code = 987` and the background job will not attempt it — the same treatment as a YouTube video with no title, and for the same reason: a scheduled publication that dies at 3 a.m. over a board that was missing from the start is a failure that could have been told to the person while they were still there.

    **On every other network the field is deleted, not rejected.** A `destination` on a Facebook publication would be a field that does nothing, and giving it back in the response would be worse than dropping it.

    `name` and `section_name` are labels for display ("Recipes > Desserts"). The server never checks them and nothing is decided by them: what publishes is `id`.
    """

    id: NotRequired[str]
    """
    The board id. **Always a string**, never a number: Pinterest's ids are long integers, so a client that sends one as a JSON number has already lost digits to rounding before the request arrives. That is refused — `publication_errors[].code = 987` with `data.reason = "invalid_id"` — rather than published to some other board. Sending the board's *name* instead of its id fails the same way, which is the likeliest first mistake of an integration.
    """
    name: NotRequired[str]
    """
    The board's label, for display. Decides nothing.
    """
    section_id: NotRequired[str]
    """
    Pinterest only: the section of the board, optional. Absent or empty means the board itself. Same rule as `id` — anything that is not a string of digits is `data.reason = "invalid_section_id"`. A board's sections arrive in the detail of one destination, not in the list of them.
    """
    section_name: NotRequired[str]
    """
    The section's label, for display. Decides nothing.
    """


class PublicationInteractions(TypedDict):
    """
    What the audience can do with a publication. `true` allows it; a missing key is the network's default.
    """

    comments: NotRequired[bool]
    """
    The audience can comment.
    """
    duet: NotRequired[bool]
    """
    The audience can make a Duet with the video. Ignored on a photo post.
    """
    stitch: NotRequired[bool]
    """
    The audience can make a Stitch with the video. Ignored on a photo post.
    """


class PublicationPending(TypedDict):
    """
    Present only while the network is still **processing** what was sent, and PlanVortex is waiting to publish it. Today that happens on Instagram alone, when Meta takes longer than the ~30 seconds the request waits to process the media. In practice, that means videos.

    The publication stays in state `publishing`, and the background job asks Instagram again about once a minute until it goes out (`sended`) or fails (`withErrors`). It gives up 10 minutes after the media was sent to Instagram, and then the publication ends in `withErrors` with code 999. The object disappears as soon as the publication is resolved.

    **Wait for it. Do not retry it and do not create it again**: it has not failed, and a second publication would put the same video out twice. Your app's webhook receives `publication_published` or `publication_failed` when it is resolved; without a webhook, read the publication again after `next_check`. While this object is present the publication **cannot be updated** (error 921), for the same reason.
    """

    next_check: NotRequired[str]
    """
    When PlanVortex will ask the network again. A good moment to read the publication again: asking before it changes nothing.
    """
    deadline: NotRequired[str]
    """
    When PlanVortex stops waiting. If the network has not finished by then, the publication ends in `withErrors` (999 on Instagram).
    """
    temp_keys: NotRequired[list[str]]
    """
    PlanVortex's own bookkeeping: the temporary cropped files the network may still be downloading. Do not rely on it.
    """
    data: NotRequired[dict[str, Any]]
    """
    PlanVortex's own bookkeeping to resume the publication (on Instagram, the ids of Meta's containers). Its content may change without notice.
    """


class PublicationStats(TypedDict):
    """
    Raw, per-network metrics for a publication. Only the fields that belong to the publication's own social network are returned.

    **An absent field is not a zero.** A field is present only when the network actually reported it; `0` means the network measured zero. This matters most on X (Twitter), where metrics are split into groups with different access levels: `public_metrics` (likes, replys, retwets, quotes, bookmarks, impressions) is always available, while clicks, the pre-computed `engagement` and the video playback quartiles come from X's non-public metrics — only for your own posts, within 30 days of publishing, and only if the app is entitled to them. When they are unavailable they are omitted rather than returned as `0`. Do not default missing fields to zero when displaying them.

    On `discord` there are only two: `likes` (the reactions on the message) and `comments` (the messages in its thread). There is no impressions figure anywhere in Discord's API, so engagement is computed over the server's member count.

    On `bluesky` there are no impressions and no reach either — only the public counters — so engagement is computed over followers.

    On `threads` there are six, and the one that matters is `views`: it is the only one of the four newest networks with something like impressions, so its engagement rate is computed over a real base and not over followers. Sharing arrives split in three — `reposts`, `quotes` and `shares` (outside Threads) — and the three are added into one figure, the same criterion as on X; the breakdown stays in `raw`. A reply is what every other network calls a comment.

    On `telegram` there are two as well, and **neither of them is asked for**: the Bot API has no method that returns a message's metrics, so `reactions` arrives on its own through the bot and `comments` is counted in PlanVortex's own inbox. There are no impressions, no reach, no views and no forwards to be had anywhere in it, so engagement is computed over followers.

    On `slack` there is exactly **one**, `reactions`, and the other absences are the informative part: the Web API publishes no impressions, no reach, no views and no clicks for a message, so those keys are missing rather than zero. There is no `comments` either — Slack threads are not read at all (`comments` is `false` in `GET /social_capabilities`). Engagement is computed over the channel's members.

    On `pinterest` there are seven, and three of them exist nowhere else: `saves` — the gesture the whole network is built on —, `outbound_clicks` (clicks that left the pin towards its `link`, which is the one normalised as the common `clicks`) and `pin_clicks` (clicks that opened the pin inside Pinterest, with no common equivalent). `impressions` is real here, so the engagement rate is computed over it and not over followers. `video_views` only exists on a video pin. And `comments` is the odd one: Pinterest **counts** them and offers no way to read them, so the number is reported while `comments` is `false` in `GET /social_capabilities` — this network has no comment inbox, and it is not a gap waiting to be filled.
    """

    likes: NotRequired[int]
    loves: NotRequired[int]
    wows: NotRequired[int]
    hahas: NotRequired[int]
    sorrys: NotRequired[int]
    angers: NotRequired[int]
    impressions: NotRequired[int]
    negative_feedback: NotRequired[int]
    clicks: NotRequired[int]
    page_likes: NotRequired[int]
    video_views: NotRequired[int]
    comments: NotRequired[int]
    follows: NotRequired[int]
    profile_activity: NotRequired[int]
    profile_visits: NotRequired[int]
    shares: NotRequired[int]
    reach: NotRequired[int]
    saved: NotRequired[int]
    saves: NotRequired[int]
    """
    Pinterest. Times the pin was saved to a board — the gesture the network is built on. Normalised as `saves` and counted towards engagement. Not the same key as `saved`, which is Instagram's.
    """
    outbound_clicks: NotRequired[int]
    """
    Pinterest. Clicks that left the pin towards its `link`. This is the one normalised as the common `clicks`.
    """
    pin_clicks: NotRequired[int]
    """
    Pinterest. Clicks that opened the pin inside Pinterest without leaving it. No common equivalent, so it lives only here.
    """
    retwets: NotRequired[int]
    replys: NotRequired[int]
    quotes: NotRequired[int]
    url_link_clicks: NotRequired[int]
    """
    X (Twitter). Clicks on links in the post. Comes from X's non-public metrics: omitted when unavailable.
    """
    user_profile_clicks: NotRequired[int]
    """
    X (Twitter). Clicks on the author's profile from the post. Comes from X's non-public metrics: omitted when unavailable.
    """
    bookmarks: NotRequired[int]
    """
    X (Twitter). Times the post was saved to bookmarks. Always available (`public_metrics`). Normalised as `saves` and counted towards engagement.
    """
    engagement: NotRequired[int]
    """
    Total interactions. LinkedIn reports it directly. On X it comes from the non-public metrics and, when present, takes precedence over the sum of the individual interactions — it includes interactions the API does not break down.
    """
    playback_0_count: NotRequired[int]
    """
    X (Twitter). Video playbacks that reached 0% — i.e. started. Comes from X's non-public metrics: omitted when unavailable.
    """
    playback_25_count: NotRequired[int]
    """
    X (Twitter). Video playbacks that reached 25%. Comes from X's non-public metrics: omitted when unavailable.
    """
    playback_50_count: NotRequired[int]
    """
    X (Twitter). Video playbacks that reached 50%. Comes from X's non-public metrics: omitted when unavailable.
    """
    playback_75_count: NotRequired[int]
    """
    X (Twitter). Video playbacks that reached 75%. Comes from X's non-public metrics: omitted when unavailable.
    """
    playback_100_count: NotRequired[int]
    """
    X (Twitter). Video playbacks that reached 100%. Comes from X's non-public metrics: omitted when unavailable.
    """
    share: NotRequired[int]
    shareMentions: NotRequired[int]
    views: NotRequired[int]
    reactions: NotRequired[int]
    """
    Telegram, Slack and Pinterest. Every reaction on the post, all emoji together, normalised as `likes`. On `telegram` and `slack` it is the **complete state and not an increment**: it goes down when somebody takes theirs back. On `slack` it is the only metric the network gives.
    """
    reactions_by_emoji: NotRequired[dict[str, int]]
    """
    Telegram. The same total broken down by emoji. Reactions with a custom emoji are grouped under a single key: their identifier means nothing outside the server that created it.
    """


class Section(TypedDict):
    id: str
    name: str


class PublicationsDestination(TypedDict):
    """
    A place inside the account a publication can be sent to: on Pinterest, a board.
    """

    id: str
    """
    What goes in `destination.id` when creating a publication. **Always a string**, even though Pinterest's are long integers — parse it as text or you will lose digits.
    """
    name: str
    """
    The name to show in a picker.
    """
    description: NotRequired[str]
    """
    The destination's own description, when the network has one.
    """
    image: NotRequired[str]
    """
    A cover image for the picker, when the network has one.
    """
    privacy: NotRequired[str]
    """
    Pinterest: `PUBLIC`, `PROTECTED` or `SECRET`. Worth showing: a pin on a secret board is seen by nobody else, and afterwards there is nothing in the statistics that explains why it has no impressions.
    """
    sections: NotRequired[list[Section]]
    """
    Pinterest: the board's sections, which is what goes in `destination.section_id`. **Only in the detail of one destination** — listing them for every board would cost one call to the network per board.
    """


class PublicationsPublicationInput(TypedDict):
    """
    Body accepted when creating or updating a publication. Only these properties are read; anything else in the payload is ignored.
    """

    social_network: NotRequired[
        Literal[
            "facebook",
            "instagram",
            "twitter",
            "linkedin",
            "tiktok",
            "whatsapp",
            "youtube",
            "bluesky",
            "discord",
            "telegram",
            "threads",
            "slack",
            "pinterest",
        ]
    ]
    """
    Network the publication targets. **Required when creating**: the request fails with error 702 if it is missing or not one of these values. It must match the network of the account in the path.

    Not every connectable network publishes — a local business listing receives reviews, not posts — so this list is shorter than the one in `GET /social_networks`. Ask `GET /allowed_social_publications` rather than hardcoding it, because it grows.
    """
    text: NotRequired[str]
    """
    Body text of the publication. Either `text` or at least one entry in `files` is required: if both are empty the publication is still created, but in state `withErrors` with `publication_errors[].code = 915`. Maximum length depends on the network. On YouTube this is the video **description** (5,000 characters), and the publication must carry exactly one video file and no images — otherwise it is created in state `withErrors` with `publication_errors[].code = 943`. For X (Twitter), a text containing a link costs 200 credits instead of 15.

    **On Telegram the limit depends on what else the publication carries**: 4.096 characters while it is text only, and **1.024** the moment it has an image or a video, because then the text is the caption of a photo, a video or an album and no longer a message. Over the limit it is created in state `withErrors` with `publication_errors[].code = 967`, whose `data` carries `characters`, `max_characters` and `has_media`. Both numbers are published, as `characters.telegram` and `characters.telegram_media` in `GET /social_limits`.

    **On Slack the limit is 4.000 characters** and it is counted over the text you send, not over what travels: `&`, `<` and `>` are escaped before publishing, so a text made of ampersands grows on the wire and is still measured here. Over the limit the publication is created in state `withErrors` with `publication_errors[].code = 981`. And because the escaped text is what is measured on the wire, a text that passed at 4.000 characters and is full of `&` is **trimmed** before going out — Slack does not reject a long `text`, it truncates it or splits it into several messages, and one publication showing up as two posts is worse. The text goes out **plain**: Slack speaks *mrkdwn* and not Markdown, and PlanVortex sends no `blocks`, so `**bold**` is published literally.

    **On Pinterest `text` is the pin's description**, at most 800 characters — the title is the separate `title` field, which is the first thing anyone arriving from Facebook gets wrong. Over it, `publication_errors[].code = 995` with `data.field = "description"`.
    """
    title: NotRequired[str]
    """
    Title for the publication. Only some networks use it: optional on LinkedIn, and **required on YouTube**, where it is the video title and must be 100 characters or fewer — a publication without it, or with a longer one, is created in state `withErrors` with `publication_errors[].code = 944`.

    **On Pinterest it is the pin's title**, optional and at most 100 characters; over it the publication is created in state `withErrors` with `publication_errors[].code = 995` and `data.field = "title"`.
    """
    destination: NotRequired[PublicationDestination]
    """
    Where inside the account the publication goes. **Required on the networks that answer `destinations: true` in `GET /social_capabilities`** — today `pinterest`, where it is the board — and **deleted** on every other one.

    Read the account's destinations with `GET /organizations/{id_organization}/accounts/{id_account}/destinations` and send back the `id` you got from there. Missing or malformed, the publication is still created, in state `withErrors` with `publication_errors[].code = 987` and a `data.reason` of `missing`, `invalid_id` or `invalid_section_id`. It is **not** checked against the network at creation: that would cost a call to Pinterest on every publication and make creating one depend on Pinterest answering.

    On an update, omitting it keeps the destination that was there.
    """
    link: NotRequired[str]
    """
    **The destination link**: where the publication takes whoever clicks it. Only on the networks that answer `link: true` in `GET /social_capabilities` — today `pinterest`, where it is the whole point of a pin — and **deleted** on every other one. It is not `url`, which is the link to the publication on the network once published.

    It is optional (a pin with no link is legitimate), but if it is sent it must be a real `http(s)://` URL of at most 2.048 characters: a bare domain such as `mysite.com/recipe` is created in state `withErrors` with `publication_errors[].code = 994` and `data.reason` of `invalid_url` or `too_long`. It is checked when the publication is **created**, not when it is published, so a scheduled pin does not die at 3 a.m. over a link that was already wrong.

    On an update: omit it to keep what was there, send `null` or `""` to remove it.
    """
    reply_control: NotRequired[Literal["everyone", "accounts_you_follow", "mentioned_only", "followers_only"]]
    """
    **Who can reply** to the publication. Only on the networks that answer `reply_control: true` in `GET /social_capabilities` (today `threads`), and **deleted** on every other one.

    - `everyone`: anyone. It is the network's default, and what applies when the field is omitted.
    - `followers_only`: only the account's followers.
    - `accounts_you_follow`: only the profiles the account follows.
    - `mentioned_only`: only the profiles mentioned in the text.

    **It is set when the publication goes out and cannot be changed afterwards**: Threads has no way to change it on a published post through its API. A value the network does not accept does not fail the request: the publication is still created, in state `withErrors` with `publication_errors[].code = 997`, whose `data` carries the `allowed` values. It is checked when the publication is **created**, so a scheduled post does not fail at 3 a.m. over a value that was already wrong.

    On an update: omit it to keep what was there, send `null` or `""` to go back to the network's default.
    """
    visibility: NotRequired[Literal["public", "unlisted", "friends", "followers", "private"]]
    """
    **Who can see the publication** when it goes out. Only on the networks that answer `visibility: true` in `GET /social_capabilities` (today `youtube` and `tiktok`), and **deleted** on every other one.

    - `public`: anyone. It is what applies when the field is omitted.
    - `unlisted` (YouTube only): only people with the link. It does not show on the channel or in search.
    - `friends` (TikTok only): followers the account follows back.
    - `followers` (TikTok only, private accounts): the account's followers.
    - `private`: only the owner (on YouTube, also the people they invite from YouTube Studio).

    Both networks require this to be **the user's choice**: if your software publishes on behalf of someone, ask them. On TikTok your interface must have **no default**, and the options to offer are the ones this account allows right now, from `GET /organizations/{id_organization}/accounts/{id_account}/publish_settings`. If, by the time the publication goes out, the account no longer allows the chosen one (it went from public to private), it is not swapped for another: the publication ends in `withErrors` with `publication_errors[].code = 2505`. Omitting it on TikTok keeps the old behaviour (public if the account allows it, otherwise the first value it allows), which is fine for a script but not for a screen a person uses.

    A value the network does not accept does not fail the request: the publication is still created, in state `withErrors` with `publication_errors[].code = 2500`, whose `data` carries the `allowed` values. It is checked when the publication is **created**, so a scheduled video does not fail at 3 a.m. over a value that was already wrong.

    If YouTube does not leave the video with the visibility that was asked for, the publication still ends up `sended` (the video is on the channel) and carries a warning in `publication_warnings` with `code = 2400`.

    On an update: omit it to keep what was there, send `null` or `""` to go back to `public`.
    """
    made_for_kids: NotRequired[bool]
    """
    Whether the video is **made for kids**. Only on the networks that answer `made_for_kids: true` in `GET /social_capabilities` (today `youtube`), and **deleted** on every other one. Absent means `false`.

    The law (COPPA) and YouTube's policies require a video directed at children to be uploaded with `true`, and it is the **user's** call: if your software publishes on behalf of someone, ask them. YouTube then turns off features such as comments and personalised ads on that video.

    It must be a JSON boolean. Anything else (`"yes"`, `"no"`, `1`) is not guessed: the publication is still created, in state `withErrors` with `publication_errors[].code = 2501`.

    On an update: omit it to keep what was there, send `null` or `""` to go back to `false`.
    """
    interactions: NotRequired[PublicationInteractions]
    """
    **What the audience can do with the publication**: comment and, on a video, Duet and Stitch. Only on the networks that answer `interactions: true` in `GET /social_capabilities` (today `tiktok`), and **deleted** on every other one.

    `true` allows it, `false` turns it off. A missing key, or the whole field missing, leaves the network's default, which on TikTok is allowed.

    TikTok's content sharing guidelines require this to be **the user's choice**, with **nothing ticked in advance**: if your software publishes on behalf of someone, show the three boxes unticked and send what they tick. Whatever the creator has switched off in their TikTok privacy settings is sent switched off, whatever this says (`interactions.*.disabled` in `GET /organizations/{id_organization}/accounts/{id_account}/publish_settings`).

    A key other than these three, or a value that is not a JSON boolean, does not fail the request: the publication is still created, in state `withErrors` with `publication_errors[].code = 2502`.

    On an update: omit it to keep what was there, send `null` or `""` to go back to the network's default.
    """
    commercial_content: NotRequired[PublicationCommercialContent]
    """
    Whether the publication is **commercial content**. Only on the networks that answer `commercial_content: true` in `GET /social_capabilities` (today `tiktok`), and **deleted** on every other one. Absent, or both `false`, means it is not.

    TikTok's guidelines ask for a disclosure switch that is **off by default** and, when it is on, for at least one of the two boxes before the post can go out. Send the object only when the user switched it on.

    A paid partnership (`branded_content: true`) **cannot be private**: with `visibility` `private` or `followers` the publication is created in state `withErrors` with `publication_errors[].code = 2504`. Any other key, or a value that is not a JSON boolean, is code 2503.

    On an update: omit it to keep what was there, send `null` or `""` to remove it.
    """
    files: NotRequired[list[str]]
    """
    Identifiers of uploads previously created through the uploads endpoints, attached to this publication. They have to be uploads of this organization: one of another organization answers error `806`. An identifier that does not exist any more leaves it in state `withErrors` with `publication_errors[].code = 2509`, unless it is a `draft`: files that go unused for a while are deleted (see `cleanup_date` in the file listing).

    **On Slack the files travel inside the message**, not as publications of their own: up to 10 attachments counting images and videos together (`publication_errors[].code = 982` over it), each one under the `max_file_size_mb.slack` ceiling (code 983), and anything the upload itself refuses comes back as code 986.

    **On Pinterest a pin is an image or a video, never text alone** (code 922 with neither), and it is of one kind only: two to five images make a carousel — outside that range, code 990 — images and videos are not mixed and there is no more than one video (code 916). The weight ceilings are two orders of magnitude apart, so `max_file_size_mb.pinterest` is the **image** one (~20 MB) while a video is allowed far more; over either, code 996 with `data.max_mb`.
    """
    expired_files: NotRequired[None]
    """
    Only `null` does something, and only when updating: it accepts that the files in the publication's `expired_files` are gone, so that it can go out without them. Any other value is ignored, so sending a whole publication back does not accept it by accident. Not needed when the same call changes `files`, `text` or `title`.
    """
    publish_date: NotRequired[str]
    """
    When the publication must go out. If omitted, it is published immediately. An invalid date returns error 938.
    """
    name: NotRequired[str]
    """
    Internal name for the publication. Useful for grouping; never shown on the social network.
    """
    publication_type: NotRequired[Literal["profile", "page", "group", "reels", "stories"]]
    """
    Defaults to `profile`. Not every network accepts every type, and an unsupported combination returns error 923. Allowed values are: facebook and instagram -> profile, reels, stories; twitter, linkedin, tiktok and youtube -> profile; whatsapp -> stories. YouTube has no separate type for Shorts: any vertical video of 3 minutes or less is classified as one automatically.
    """
    state: NotRequired[Literal["ready", "withErrors", "sended", "draft", "publishing"]]
    """
    Send `draft` to store the publication without publishing it. If omitted, the state is resolved automatically: `ready` when everything validates, `withErrors` otherwise. Forcing `sended` marks it as published without actually sending it.
    """


class Latest(TypedDict):
    """
    The most recent row of the series, with the network's raw payload attached. Absent when the series is empty.
    """

    collected_date: str
    metrics: NormalizedMetrics
    engagement_base: NotRequired[Literal["reach", "impressions", "followers"]]
    raw: NotRequired[PublicationStats]
    """
    What the network answered, unprocessed.
    """


class PublicationsPublicationStatsPoint(TypedDict):
    """
    One measurement of a publication. `metrics` is the **running total** at `collected_date`, not that day's increment.
    """

    collected_date: str
    """
    Day of the measurement, normalized to 00:00
    """
    metrics: NormalizedMetrics
    engagement_base: NotRequired[Literal["reach", "impressions", "followers"]]
    """
    What the engagement rate is divided by. Two rows with different bases are not comparable: state the base whenever you put them in the same table.
    """


class Range1(TypedDict):
    """
    The resolved range and the immediately preceding period of the same length, which is what `summary.previous_total` covers.
    """

    from_date: NotRequired[str]
    to_date: NotRequired[str]
    previous_from_date: NotRequired[str]
    previous_to_date: NotRequired[str]


class ByNetworkItem2(TypedDict):
    social_network: NotRequired[str]
    publications: NotRequired[int]
    metrics: NotRequired[NormalizedMetrics]


class Summary(TypedDict):
    """
    Aggregates for the whole organization in the range. Omitted when `summary=false`.
    """

    total: NotRequired[NormalizedMetrics]
    previous_total: NotRequired[NormalizedMetrics]
    by_network: NotRequired[list[ByNetworkItem2]]


class Creator(TypedDict):
    """
    Who the post goes to. TikTok's guidelines ask to show the creator's nickname on the compose screen.
    """

    username: NotRequired[str]
    nickname: NotRequired[str]
    avatar_url: NotRequired[str]
    """
    Expires after about two hours: do not store it.
    """


class PublicationsPublishSettingsInteraction(TypedDict):
    disabled: bool


class SocialCredentials(TypedDict):
    """
    What can be read back about an organization's own application. The secrets are not here and never will be.
    """

    client_id: NotRequired[str]
    application_name: NotRequired[str]
    """
    The application's name, as Discord returned it when the credentials were validated.
    """
    verified_date: NotRequired[str]
    """
    When the credentials were last validated against Discord.
    """
    has_client_secret: NotRequired[bool]
    """
    Whether a secret is stored. Never the secret.
    """
    has_bot_token: NotRequired[bool]
    """
    Whether a bot token is stored. Never the token.
    """


class SocialFileUrl(TypedDict):
    """
    A file that arrived from the network: a photo, a video, a voice note, a document or a sticker in a private message or a comment. **PlanVortex does not store it**: it stays on the network, and this says where to find it.

    • **With `url`**: the network's own link, which your page can load directly. On Instagram, Messenger, Facebook, Threads and Discord it **expires**; on X and Bluesky it does not.
    • **Without `url`**: the network only hands the file over with a token that never leaves PlanVortex (WhatsApp, and Telegram, whose download link carries the bot's token), or gives only an identifier (LinkedIn, a Bluesky video). Fetch it through the API.

    Either way, when `url` is missing or stops loading, fetch the file with `GET .../messages/{id_message}/files/{index}` or `GET .../comments/{id_comment}/files/{index}`, where `index` is its position in the list. PlanVortex asks the network for it at that moment and streams it back without keeping a copy.
    """

    url: NotRequired[str]
    """
    The network's direct link, when there is one a browser can open. It may expire. Never present on WhatsApp, Telegram, LinkedIn or a Bluesky video.
    """
    mime_type: str
    """
    Always present, so you can decide how to show it. When the network does not say, it is the most likely type: the file fetched through the API comes with its real `Content-Type`.
    """
    name: NotRequired[str]
    """
    The document's file name, when the network gives one.
    """
    external_id: NotRequired[str]
    """
    The file's id on the network (WhatsApp's media id, Telegram's `file_id`, a Bluesky CID, a LinkedIn image URN). Treat it as opaque.
    """


class SocialIdentifier(TypedDict):
    """
    The same person, on one channel.
    """

    _id: str
    external_identifier: NotRequired[str]
    """
    Identifier of the contact on that channel. On WhatsApp it is the phone number, digits only, **except** for someone who uses a WhatsApp username and has not shared their number with that business number: then it is their `user_id` (the BSUID, e.g. `ES.13491208655302741918`). It has a country code and a dot in front, so it never looks like a phone number. Don't show it or dial it as one.
    """
    social_network: ContactChannel
    last_send_date: NotRequired[str]
    """
    Last message received from the contact. On WhatsApp it is what opens the 24-hour window in which a free-form message is allowed.
    """
    user_id: NotRequired[str]
    """
    **WhatsApp only.** The person's business-scoped user id at Meta (BSUID), e.g. `ES.13491208655302741918`. Meta sends it with every message, and since 2026 it may leave the phone number out for people who use a username and have not dealt with that business number by phone in the last 30 days. When there is no phone number it is also the `external_identifier`, and PlanVortex writes to the contact through it. Treat it as opaque: it is scoped to Meta's business portfolio, and it changes when the person changes their number (PlanVortex updates the contact when that happens).
    """


SocialNetwork: TypeAlias = Literal[
    "facebook",
    "instagram",
    "linkedin",
    "tiktok",
    "twitter",
    "whatsapp",
    "youtube",
    "google_business",
    "bluesky",
    "discord",
    "telegram",
    "threads",
    "slack",
    "pinterest",
]
"""
A social network supported by PlanVortex.

**This list grows.** Treat it as an open enumeration: a client that rejects an unknown value breaks the day a network is added, which happens several times a year. Not every network does everything — ask `GET /social_capabilities`.
"""


class StatsSettings(TypedDict):
    """
    Statistics collection settings. Only `auto_refresh_twitter` is read; any other key is ignored.
    """

    auto_refresh_twitter: NotRequired[bool]
    """
    Whether the background job refreshes X (Twitter) statistics automatically. Every other network is free and always refreshed; X charges 1 credit per read, so this is the one setting that makes the robot spend the client's credits. Anything other than an explicit `false` is treated as `true`.
    """


class Success(TypedDict):
    """
    What an operation with nothing to return answers. A failure never looks like this: it comes back as an `Error` with HTTP 400.
    """

    success: bool


class FileExternal(TypedDict):
    social_network: SocialNetwork
    external_identifier: str
    external_url: str


class Upload(TypedDict):
    """
    A file in the organization's library.

    **`public_path` is a signed, temporary URL, not a permanent link.** Do not store it: it expires. Ask for the upload again when you need it.
    """

    _id: str
    id_organization: str
    name: str
    file_type: Literal["video", "image"]
    file_format: Literal["mp4", "jpeg", "gif", "png", "jpg"]
    """
    The format of the stored bytes. `heic`/`heif` are accepted at the door — that is what an iPhone produces — but never stored: they are converted to JPEG while being ingested, so an upload never comes back with one.
    """
    file_properties: FileProperties
    file_externals: list[FileExternal]
    """
    Where this file ended up on each network it has been published to. Some networks keep their own copy and give it an identifier that is reused instead of uploading the bytes again.
    """
    cover_image: NotRequired["Upload"]
    """
    Cover of a video, which is another upload of its own and comes back already resolved. It never appears on its own in the library listing.
    """
    cover_offset: NotRequired[int]
    """
    Point of the video, in milliseconds, used as the cover frame.
    """
    ai_generated: NotRequired[AiImageOrigin]
    is_temporal: bool
    """
    `true` on a file the platform created for itself — a crop made to fit a network's aspect ratio. Temporary files are deleted after a month, on every plan.
    """
    public_path: str
    """
    Download URL. IMPORTANT: it is a TEMPORARY, signed URL, not a permanent link. It expires (24 hours by default) and must not be stored or shared: ask for the upload again to get a valid one. The URL stays byte-identical within the same hour, so it can be cached for that long.
    """
    creation_date: str
    last_used_at: NotRequired[str]
    """
    When the file was last used: uploaded, imported or generated, put in a publication, or the moment a publication that carries it went out or failed. The automatic cleanup counts from here (see `cleanup_date` in the file listing).
    """


class UploadsLibraryUpload(Upload):
    """
    A file of the library with its use: what the listing and the detail return.
    """

    pending_publications: int
    """
    How many publications that have not gone out yet use this file (`draft`, `ready`, `publishing` or `withErrors`). While it is above `0`, the file cannot be deleted in bulk. One already published does not count.
    """
    cleanup_date: NotRequired[str]
    """
    When the automatic cleanup will delete this file if nobody uses it before: 30 days after `last_used_at` on Free, 60 on Basic and 90 on Pro and Custom. Using it again moves the date. After moving to a plan that keeps files for fewer days, those days count from the change.

    Absent while the file is in a publication that is scheduled (`ready`) or going out (`publishing`), because then it is not deleted. A `draft` or a `withErrors` publication does not protect it. A temporary file is kept for a month on every plan.
    """


class UploadsUploadList(TypedDict):
    uploads: list[UploadsLibraryUpload]
    total: int
    """
    How many files match the filters, not how many came back.
    """


class UploadsUploadOne(TypedDict):
    upload: Upload


class UploadsUploadPublication(TypedDict):
    """
    A pending publication that uses a file. Ask for the publication itself to get the rest.
    """

    _id: str
    id_account: str
    social_network: SocialNetwork
    state: Literal["draft", "ready", "publishing", "withErrors"]
    publish_date: NotRequired[str]
    name: NotRequired[str]
    """
    Internal name, when the publication has one.
    """
    title: NotRequired[str]
    """
    Title, on the networks that have one.
    """
    text: NotRequired[str]


class SkippedItem(TypedDict):
    _id: str
    code: int
    """
    `808`: a pending publication uses it. `806`: it does not exist, or whoever asks cannot see it. Any other code is a failure while deleting that file, and the call can be repeated.
    """
    publications: NotRequired[list[str]]
    """
    With `808`, the publications that use it.
    """


class UploadsUploadsBulkDelete(TypedDict):
    dry_run: bool
    """
    `true` when nothing was deleted.
    """
    deleted: list[str]
    """
    Identifiers of the files deleted. With `dry_run`, of the ones that would be.
    """
    skipped: list[SkippedItem]
    """
    The files that were not deleted, and why.
    """
    freed_bytes: int
    """
    Storage freed, covers included. With `dry_run`, what would be freed.
    """
    remaining: int
    """
    Files that matched and did not fit in this call. Repeat it until this is `0`. Always `0` with `dry_run`, which counts every match.
    """


class UploadsUploadsFilter(TypedDict):
    """
    The filters of `GET .../uploads`, with the same meaning. They combine with each other (AND).
    """

    file_type: NotRequired[Literal["image", "video"]]
    q: NotRequired[str]
    """
    Part of the file name, case-insensitive.
    """
    older_than: NotRequired[int]
    """
    Uploaded more than this many days ago.
    """
    before: NotRequired[str]
    """
    Uploaded before this date (ISO 8601).
    """
    unused: NotRequired[bool]
    """
    `true`: only files that no pending publication uses. The ones in use are skipped anyway; with this they do not appear in `skipped` either.
    """
    ai_generated: NotRequired[bool]
    """
    `true`: only files marked as made with AI. `false`: only the rest.
    """
    min_size: NotRequired[int]
    """
    At least this many bytes.
    """
    expires_within: NotRequired[int]
    """
    Only files the automatic cleanup will delete within this many days if nobody uses them before.
    """


class UploadsUploadsSpace(TypedDict):
    files: int
    bytes: int


class Organization1(TypedDict):
    """
    This organization alone.
    """

    bytes: int
    """
    The sum of the four kinds.
    """
    images: UploadsUploadsSpace
    """
    Images, covers aside.
    """
    videos: UploadsUploadsSpace
    """
    Videos.
    """
    covers: UploadsUploadsSpace
    """
    Covers of videos. They are not in the listing and go away with their video.
    """
    temporal: UploadsUploadsSpace
    """
    Files the platform created for itself (`is_temporal`). They are deleted after a month, on every plan.
    """


class Pool(TypedDict):
    """
    What the files of every organization sharing a plan with this one take up.
    """

    used_bytes: int


class ExpiringSoon(TypedDict):
    """
    What the automatic cleanup will delete in the next 7 days if nobody uses it before.
    """

    count: int
    """
    Files, covers aside.
    """
    bytes: int
    """
    What they take up, covers included.
    """


class UploadsUploadsSummary(TypedDict):
    organization: Organization1
    """
    This organization alone.
    """
    pool: Pool
    """
    What the files of every organization sharing a plan with this one take up.
    """
    retention_days: int | None
    """
    How many days without use a file is kept on the client's plan: 30 on Free, 60 on Basic, 90 on Pro and Custom. `null` if there is no limit.
    """
    expiring_soon: ExpiringSoon
    """
    What the automatic cleanup will delete in the next 7 days if nobody uses it before.
    """
    daily_upload: DailyUpload


class Account(TypedDict):
    """
    A social account connected to an organization.

    On `discord`, on `telegram` and on `slack` an account is a **channel**, not a profile: publishing to two Discord channels of the same server — or to two Telegram channels of the same brand, or to `#anuncios` and `#general` of the same Slack workspace — costs two accounts of the plan.

    On `linkedin` one authorization brings two kinds of account: the **personal profile** of whoever authorizes and each **page** they manage. Both publish and both have statistics, but only pages have a comment inbox: LinkedIn does not let any app read the comments on a member's posts, so on a profile every comment endpoint returns error `2600`. `extra_data.is_personal_profile` tells them apart.

    On `tiktok` comments need a second authorization of the same account (TikTok API for Business, personal and Business accounts alike), turned on from the PlanVortex dashboard. Until then the account publishes and has statistics, and every comment endpoint returns error `2600`. `extra_data.tiktok_business` says whether comments are on.

    `error_code` other than `0` means the connection is broken — an expired token, a permission taken away — and the account has to be connected again. On `telegram` nothing expires, because there is no account token: what breaks the connection is the bot being removed from the channel or losing its permission to post there (error 968). On `slack` the bot token does not expire either: what breaks it is the app being removed from the channel (error 980) or the channel being archived or deleted (error 985).
    """

    _id: str
    id_organization: str
    id_client: str
    """
    The client the organization hangs from. Denormalized here for the plan checks.
    """
    name: str
    """
    Display name of the profile, page or channel.
    """
    username: NotRequired[str]
    """
    The handle, when the network has one. Absent on the networks that do not (a Discord channel, a WhatsApp number, a Google Business listing) and on a **private** Telegram channel, which has no `@name` at all — only public ones do. That is also why a private channel's publications come back with no `url`.
    """
    social_network: SocialNetwork
    """
    Network this account belongs to. **Not every network publishes**: `whatsapp` is a messaging channel with no feed, and `google_business` is a local business listing that receives reviews — both can be connected and both appear here, but neither accepts publications (see `GET /social_capabilities`).
    """
    creation_date: str
    error_code: int
    """
    `0` is a healthy account. Anything else is a PlanVortex error code explaining why the connection stopped working; the account keeps its data but cannot be used until it is reconnected.
    """
    paused: NotRequired[bool]
    """
    The account does not fit in the client's current plan: a paid plan ended, or a smaller one started, with more accounts connected than it allows. A paused account stays connected and keeps its history and its token, but it does not publish (error `718`), is not measured, receives no comments or messages and does not take a slot. Which accounts stay active is chosen once in the PlanVortex dashboard, and moving to a plan with room brings them back without connecting them again. It is not an `error_code`: nothing is broken, so reconnecting does not help.
    """
    image: NotRequired[str]
    """
    Avatar URL as the network publishes it. Empty string when there is none.
    """
    followers_count: NotRequired[int]
    """
    Followers the network reports. Absent on an account that has never been measured. On `telegram` and on `slack` it is the channel's member count, and it is the **only** audience figure either network publishes: there are no views, no impressions and no reach anywhere in the Bot API nor in the Slack Web API.
    """
    next_stats_update: NotRequired[str]
    """
    When the collector will ask the network for this account's stats again.
    """
    next_comments_update: NotRequired[str]
    """
    When the collector will read this account's comments again. Only on the networks whose comments hang off the account and not off a publication — today, `google_business`, whose reviews belong to the listing.
    """
    comments_settings: NotRequired[CommentsSettings]
    """
    What goes into this account's comment inbox. Only `discord` uses it, and its absence means the defaults.
    """
    private_message_link: NotRequired[str]
    """
    A link that opens a private chat with this account (`m.me`, `ig.me`, `wa.me`). Absent on every other network.
    """
    extra_data: NotRequired[ExtraData]
    """
    What only makes sense on this account's network. Only the keys documented here are part of the contract: anything else in the object can change without notice.
    """


class AccountsAccountList(TypedDict):
    accounts: list[Account]
    total: int


class AccountsAccountOne(TypedDict):
    account: Account


class AccountsConnectSessionAccount(Account):
    already_enabled: bool
    """
    `true` when the account was already connected before this authorization (a reconnection). Confirming it takes no slot of the plan.
    """


class Link(TypedDict):
    social_network: SocialNetwork
    link: str
    """
    The network's authorization URL. Send the user there. **Empty when `authorization.type` is `meta_embedded_signup`** — WhatsApp has no URL to give at all.

    On `telegram_bot` it is filled in, and it still is not somewhere to redirect: it opens a Telegram chat, not an authorization screen. Open it in another tab.
    """
    authorization: AccountsSocialAuthorizationMethod


class AccountsSocialLinksList(TypedDict):
    links: list[Link]
    """
    One entry per network that can be connected right now.
    """


class AiPlanResult(TypedDict):
    """
    What ONE AI plan achieved with what it published.

    **Where the numbers come from.** A plan keeps its publications, and each publication keeps the last known value of its metrics (the same ones `GET /organizations/{id}/publications/stats` returns). This adds those up — nothing here is measured twice or asked to the network again.

    **Only the publications that went out and were measured count** (`publications.measured`). A post scheduled for tomorrow, one that failed or one published an hour ago that nobody has measured yet does not lower the average: it is simply not in it.

    **A missing metric is not a zero**, as everywhere else: if no publication of the plan reports `reach`, the plan has no `reach` key.
    """

    id_ai_plan: str
    id_organization: str
    """
    The organization the plan belongs to. In the dashboard block it can be a **child** of the organization you asked about, and a plan is only reachable by id through its own organization.
    """
    prompt: str
    template: Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]
    """
    What the plan was generated from. A plan created before templates existed reads `standard`.
    """
    state: Literal["generated", "validated"]
    """
    Only these two can have results. A `generated` plan was never validated, but someone may have published some of its drafts by hand.
    """
    week_start: str
    """
    The week the plan publishes in. **This is what the range filters on**, not the creation date.
    """
    creation_date: str
    archived_date: NotRequired[str]
    """
    Archived plans are included: archiving is visibility only, and what they published is still published.
    """
    accounts: int
    """
    Accounts the plan was generated for.
    """
    social_networks: list[SocialNetwork]
    """
    Networks the plan published on. With the `social_network` filter, only the filtered ones.
    """
    credits_spent: int
    """
    AI credits the plan cost, for the whole plan.
    """
    publications: Publications
    metrics: NormalizedMetrics
    engagement_per_publication: NotRequired[float]
    """
    Interactions per measured publication — **the number plans are ranked by**. The total rewards size (seven accounts for seven days beat one account even if each post does half as well), and the engagement rate divides by reach on some networks and by followers on others, which makes two plans on different networks incomparable. Absent when nothing is measured yet.
    """
    expected_engagement_per_publication: NotRequired[float]
    """
    What **your usual posts** would get with the same mix of networks: the organization's average interactions per measured post on each network, weighted by how many measured posts the plan has there. Two measured posts on Instagram (average 5) and two on LinkedIn (average 1) expect (2·5 + 2·1) / 4 = 3.

    The average covers **every** measured post of the organization in the range, AI ones included, on the same networks. Weighting by network is what keeps a LinkedIn-only plan from always reading as below average just because LinkedIn moves less than Instagram.
    """
    engagement_vs_average: NotRequired[float]
    """
    `engagement_per_publication` divided by `expected_engagement_per_publication`: **1 means like your average, 2 twice as much, 0.5 half**. This is the number that says whether a plan is *good*, not just first — the ranking still orders by `engagement_per_publication`, so the first plan can be below 1. Absent with nothing measured or no average to compare with.
    """
    credits_per_engagement: NotRequired[float]
    """
    AI credits per interaction: what each interaction cost. Lower is better. Absent with no interactions, with no credits spent (your own AI key) and **whenever `social_network` is filtered** — the cost belongs to the whole plan, and dividing it by one network's interactions would overprice every one of them.
    """
    last_publish_date: NotRequired[str]
    ranked: bool
    """
    Whether the plan competes in the ranking: it needs at least **3 measured publications**, or all of them if it published fewer. With a single measurement, one lucky post would put its plan first.
    """
    maturing: bool
    """
    Its numbers are still moving: something is still scheduled, or its last publication is less than 7 days old. Comparing it with a plan from last month is unfair to the new one — say so rather than hiding it.
    """


class AiPlanResultsGroup(TypedDict):
    """
    The aggregate of a set of plans: all of them, or those of one template.
    """

    plans: int
    ranked_plans: int
    """
    How many of them compete in the ranking (see `AiPlanResult.ranked`).
    """
    publications: Publications1
    metrics: NormalizedMetrics
    engagement_per_publication: NotRequired[float]
    """
    A **weighted** average: every interaction of the group divided by every measured publication of the group — not the average of each plan's average, which would let a one-post plan weigh as much as a forty-post one.
    """
    expected_engagement_per_publication: NotRequired[float]
    """
    What your usual posts would get with the group's mix of networks, weighted like its average. Only plans that have a reference count.
    """
    engagement_vs_average: NotRequired[float]
    """
    The group's interactions per post over what was expected, computed over the **same** plans on both sides — a plan with no reference cannot add its interactions to one side only.
    """
    credits_spent: int
    """
    Credits of every plan in the group.
    """
    credits_per_engagement: NotRequired[float]
    """
    Credits per interaction, counting **only the plans that already have something measured**: a plan validated yesterday brings its whole cost and no interactions, and would make the group look expensive for arriving late. Absent with the `social_network` filter.
    """


class AiPlansAiPlanDestination(TypedDict):
    """
    The destination of ONE account of the plan: the Pinterest board where **all** of that account's publications of the plan go.

    One per ACCOUNT, not one per plan, because a plan can carry three Pinterest profiles and each one has its own boards. And it travels with the account, not with the content: in a `shared` plan the same content replicated to three profiles lands on three boards with nothing else to touch.

    There is no default destination stored on the account: it lives in the plan alone.
    """

    id_account: str
    """
    An account of the plan — one of `accounts`. An entry for an account that is not in the plan is a 2106 (almost always an id swapped by mistake).
    """
    destination: PublicationDestination


class AiPlansAiPlanResultsTemplateGroup(AiPlanResultsGroup):
    template: Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]


class AiPlansAiPlanSource(TypedDict):
    """
    The plan source as it was STORED: a snapshot taken when the plan was created, not a live reference. It is what makes a retry reproduce the same plan even if the article went offline or the product left the catalogue — same reason as `organization_context`.
    """

    text: NotRequired[str]
    """
    `from_text`. The article, already downloaded and truncated. It is never downloaded again.
    """
    url: NotRequired[str]
    """
    `from_text`. The original address, kept for the record and to show where the plan came from.
    """
    images: NotRequired[list[Image]]
    """
    `from_images`. The chosen photos with their descriptions, in the order they were sent — the position IS the `source_index` of the publication that uses it.
    """
    id_account_catalog: NotRequired[str]
    """
    `from_catalog`. The account whose Meta catalogue was read.
    """
    id_integration_catalog: NotRequired[str]
    """
    `from_catalog`. The connected store (an integration) whose catalogue was read. Only one of the two is present.
    """
    products: NotRequired[list[AiPlansAiPlanSourceProduct]]
    """
    `from_catalog`. Snapshot of the chosen products.
    """
    event: NotRequired[Event]
    """
    `campaign`. The event and its date, already normalised to the start of ITS day in the plan timezone.
    """


class CatalogPlannerTemplate(TypedDict):
    template: NotRequired[Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]]
    """
    What the plan is generated FROM, and what you send as `template` when creating it:

    • **`standard`** — a theme prompt, images generated by the model. What every plan was before templates existed.
    • **`from_images`** — the user's own photos, each with its own description. One vision pass over ALL of them at once, so the model can sequence a narrative (photo 3 the "before", photo 7 the "after") instead of writing seven independent posts. It generates no images.
    • **`from_text`** — an article: a URL that is downloaded at creation, or the text pasted by hand.
    • **`from_catalog`** — products read LIVE from a connected catalogue (a Meta catalogue through a connected account, or a connected store such as WooCommerce), with their name, their description, their price, their picture and the link to their page. The one template that cannot be copied by a generic AI tool, because it needs the catalogue connection.
    • **`campaign`** — a countdown towards a date, with a narrative arc: teaser, announcement, reminder, today, thank you. The only plan that is a story instead of seven loose posts.
    """
    allows_shared: NotRequired[bool]
    """
    Does it accept `options.shared` (one content replicated across every account)?
    """
    allows_gallery: NotRequired[bool]
    """
    Does it accept `options.gallery_uploads` (visual references for the generated images)?
    """
    generates_images: NotRequired[bool]
    """
    false = the pictures come from the source, and the plan spends no image credits.
    """
    regenerate: NotRequired[Regenerate]
    """
    What can be regenerated on a publication of this plan.
    """
    orchestration_cost: NotRequired[int]
    """
    Estimated credits for this template's orchestration pass. The real charge is per use.
    """
    orchestration_cost_per_source_item: NotRequired[int]
    """
    Extra estimated credits per unit of source (per image, in `from_images`). 0 when the source does not scale the prompt.
    """
    max_source_items: NotRequired[int]
    """
    Hard cap of source units accepted. 0 = this template has no unit-based source.
    """
    source_fields: NotRequired[list[CatalogPlannerTemplateField]]
    source_requires_any: NotRequired[list[str]]
    """
    Fields of which AT LEAST ONE is needed, even though none of them is required on its own: `from_text` takes the URL or the pasted text, never both empty (2116); `from_catalog` takes `id_account_catalog` or `id_integration_catalog`, and exactly one (2112 with both).

    It exists because a field's `required` cannot say "one or the other", and without it your UI would have to hardcode that rule — exactly the copy this catalogue exists to avoid. Absent = there is nothing of the sort to resolve.
    """
    unsupported_networks: NotRequired[list[SocialNetwork]]
    """
    Networks whose accounts cannot be in a plan of this template: creating one is refused with 2120, before anything is read or charged. The ones that do not publish (`whatsapp`, `google_business`) on every template; and on the templates where every publication is the photo of its source (`from_images`, `from_catalog`), also the ones that do not publish images: `youtube`, which only uploads video.

    It is computed from the same data that validates publishing, not from a list: a new network that does not publish photos drops out on its own. Filter the accounts you offer with it.
    """


class CatalogSocialLimits(TypedDict):
    characters: CatalogSocialLimitsMap
    """
    Maximum length of a publication's text, **in the unit `character_units` gives for that network**. A number alone is not enough: Bluesky and Threads count graphemes, X counts weight (280 of it), and everyone else counts UTF-16 code units, which is what `String.length` returns in JavaScript.

    On Telegram there are **two numbers for the same field**: `telegram` (4.096) while the publication is text only, and `telegram_media` (1.024) the moment it carries an image or a video, because then the text is a media caption and not a message. Switch the counter when the file is attached, not when publish is pressed.
    """
    character_units: dict[str, CatalogCharacterUnit]
    """
    The unit each network counts `characters` in. One value per network, and every network in `/social_networks` is present. `telegram_media` has no entry of its own: it is counted like `telegram`.

    - `utf16`: UTF-16 code units, what `String.length` returns in JavaScript. Most networks.
    - `graphemes`: what a person calls one character (`Intl.Segmenter` in JavaScript, `grapheme` clusters elsewhere). Bluesky and Threads. A family emoji is one grapheme and eleven `String.length` units, so counting it with `.length` rejects posts the network accepts.
    - `x_weighted`: X's weighted length, as computed by the open-source `twitter-text` library (`parseTweet().weightedLength`). Every URL counts 23 however long it is, Latin text counts 1 per character, and any emoji or Chinese, Japanese or Korean character counts 2, after NFC normalisation. A 250-character post with an 80-character link weighs 274 and fits; 141 kanji weigh 282 and do not.

    Bluesky also has a second limit in UTF-8 bytes, in `max_post_bytes`. The server counts in exactly these units, so a client that does too gets the same verdict before sending.
    """
    max_post_bytes: CatalogSocialLimitsMap
    """
    Second text limit, in UTF-8 bytes. `0` means the network does not measure text in bytes; only Bluesky does, at 3.000.
    """
    comment_characters: CatalogSocialLimitsMap
    """
    Maximum length of a reply to a comment. `0` means the network has no comments.
    """
    title_characters: CatalogSocialLimitsMap
    """
    Maximum length of the title. `0` means the network has no title field at all.
    """
    title_units: dict[str, CatalogTitleUnit]
    """
    The unit each network counts `title_characters` in, one value per network. `code_points` on Pinterest, whose pin title accepts 100 emojis (200 `String.length` units); `utf16` everywhere else.
    """
    total_images: CatalogSocialLimitsMap
    """
    How many images one publication accepts. `0` means images are not a publication on that network.

    **On `discord`, `threads` and `slack` it counts images and videos together**, because there the carousel is one message carrying several attachments and not several publications: what is validated is the total number of files. Over it, the publication is created in state `withErrors` — on `slack` with `publication_errors[].code = 982`.

    **On `pinterest` it is a ceiling with a floor under it.** Several images are a carousel of 2 to 5: one image is not a small carousel (it is a plain image pin, which is a different call) and six is not a trimmed one. Outside that range the publication is created in state `withErrors` with `publication_errors[].code = 990`.
    """
    video_duration_in_seconds: CatalogSocialLimitsMap
    """
    Maximum video duration. A network that limits weight instead of duration is not here but in `max_file_size_mb`.
    """
    max_file_size_mb: CatalogSocialLimitsMap
    """
    Maximum size of one file, in megabytes.

    **On `slack` this one is a ceiling, not a promise.** 1.024 MB is what the network allows; the real limit is the lesser of that and the storage the client's own workspace plan still has, which no API exposes. A file inside this number can still come back as error 986. It is the only key in this map with that property.

    **On `pinterest` this number is the IMAGE one** (~20 MB); a video is allowed two orders of magnitude more. It is the one entry in this map that does not apply to every file of its network, so a size warning shown against it would be wrong on every video. Over whichever ceiling applies, the publication is created in state `withErrors` with `publication_errors[].code = 996` and `data.max_mb`.
    """


class ClientsOrganizationCreate(TypedDict):
    """
    Body accepted when creating an organization. Only these properties are read.
    """

    name: str
    """
    Organization name.
    """
    actual_plan: NotRequired[PlanData]
    """
    Resources assigned to this organization, taken from what the client has contracted.
    """


class ClientsOrganizationUpdate(TypedDict):
    """
    Body accepted when updating an organization. NOTE: `name` and `parent_organization` are NOT updatable through this endpoint - the server keeps their current value and silently ignores them.
    """

    actual_plan: NotRequired[PlanData]
    """
    New resource assignment. Validated against what is left of the client's contracted plan; lowering it below what the organization already uses is rejected.
    """
    stats_settings: NotRequired[StatsSettings]
    """
    Statistics collection settings.
    """


class ScheduledChange(TypedDict):
    """
    A plan change that starts at the next renewal: a lower plan, fewer resources on a custom plan, or yearly to monthly billing. Until `date` the client keeps the plan it has. Absent when nothing is scheduled. Moving up is charged at once and never shows here.
    """

    plan_identifier: Literal["free", "basic", "pro", "custom"]
    """
    The plan the client moves to.
    """
    custom_plan: NotRequired[PlanData]
    """
    The resources of the custom plan it moves to. Absent on `basic` and `pro`, whose numbers are fixed.
    """
    billing_interval: Literal["month", "year"]
    date: str
    """
    When the change starts: the renewal date.
    """
    price: NotRequired[float]
    """
    What the new plan will cost each billing period, before tax, in `currency`. Absent when it could not be read from the payment provider.
    """
    currency: Literal["eur", "usd"]


class ClientsPlan(TypedDict):
    """
    The client's SUBSCRIPTION, which is not the same thing as the resources it grants: the numbers live in `plan_data`.
    """

    enabled: bool
    """
    Whether the plan is usable. A disabled client cannot connect accounts or publish.
    """
    status: str
    """
    The subscription's state at the payment provider (`active`, `past_due`, `canceled`, `trialing`, `unpaid`...). A cancelled subscription still works until `current_period_end`.
    """
    isEnabled: bool
    """
    The same thing as `enabled`, recomputed on read rather than stored. Read either; they only disagree if the plan was never saved after changing.
    """
    require_action: NotRequired[bool]
    """
    The payment needs the customer to do something (3-D Secure, a new card).
    """
    plan_identifier: Literal["free", "basic", "pro", "custom"]
    """
    Which plan was contracted. `custom` carries its own numbers in `plan_data`.
    """
    plan_data: PlanData
    """
    **The client's actual limits**, resolved: the named plan's table, or the agreed numbers when `plan_identifier` is `custom`. This is what to read, not the plan's name.
    """
    current_period_start: NotRequired[str]
    current_period_end: NotRequired[str]
    """
    When the current billing period ends. A cancelled plan keeps working until then.
    """
    billing_interval: NotRequired[Literal["month", "year"]]
    """
    How often the plan is billed. A yearly plan costs ten monthly fees, paid up front, and every resource in it is still counted per calendar month (AI and X credits included). Clients from before yearly billing existed read `month`. It means nothing on `free`.
    """
    currency: NotRequired[Literal["eur", "usd"]]
    """
    The currency the plan is charged in: euros in the European Economic Area, dollars everywhere else. It is fixed when the subscription starts and cannot change while it lives, so a different currency means cancelling and subscribing again. Clients from before dollar pricing existed read `eur`. It means nothing on `free`.
    """
    stripe_customer_id: NotRequired[str]
    cancel_at: NotRequired[str]
    """
    The subscription has been cancelled and ends on this date: there are no more charges, and from then on the client is on the `free` plan. Absent while the plan renews, and gone again if the cancellation is withdrawn before that date.
    """
    scheduled_change: NotRequired[ScheduledChange]
    """
    A plan change that starts at the next renewal: a lower plan, fewer resources on a custom plan, or yearly to monthly billing. Until `date` the client keeps the plan it has. Absent when nothing is scheduled. Moving up is charged at once and never shows here.
    """
    downgraded_at: NotRequired[str]
    """
    When the client last moved to a plan with fewer slots than the accounts it had connected, which left some of them `paused`. Cleared once it moves up again and no account is paused.
    """
    accounts_choice_pending: NotRequired[bool]
    """
    There are more accounts than slots and nobody has chosen yet which ones stay active. Until then the most used ones stay active and the rest are `paused`. The choice is made once, in the PlanVortex dashboard.
    """


class CommentsAiPlanWebhookChange(TypedDict):
    """
    One change in the array PlanVortex posts to your app's `webhook_url`, when an **AI plan finished**: `ai_plan_generated` when it came out, `ai_plan_failed` when it gave up.

    Like `IntegrationWebhookChange`, it carries no `id_account` and no `social_network`: a plan can span several networks, and it hangs off the organization. It carries ids and numbers only. Read the plan itself with `GET /clients/{id_client}/organizations/{id_organization}/ai_plans/{id_ai_plan}`.
    """

    field: Literal["ai_plan_generated", "ai_plan_failed"]
    id_ai_plan: str
    id_organization: str
    state: Literal["generated", "failed"]
    """
    The state the plan finished in. It always matches `field`: `generated` with `ai_plan_generated`, `failed` with `ai_plan_failed`.
    """
    template: Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]
    """
    What the plan was generated from, the same value as `AiPlan.template`.
    """
    total_publications: int
    """
    How many draft publications the plan holds. A failed plan can still hold the drafts of its failed attempt; retrying it discards them.
    """
    credits_spent: int
    """
    AI credits the generation consumed, the same figure as `AiPlan.credits_spent`. A failed plan can have spent credits too, and they are not refunded.
    """
    warnings: int
    """
    **How many** non-blocking notices the plan has, not the notices themselves: those are in `AiPlan.warnings`. Above zero the plan is still generated and usable.
    """
    error: NotRequired[CommentsAiPlanWebhookError]
    """
    Only on `ai_plan_failed`: why the plan failed, the same `code` and `message` as `AiPlan.error`. Its `data` does not travel here; read the plan for it.
    """
    test: NotRequired[bool]
    """
    Only present on a **test** delivery, sent with the «Test webhook» button of the dashboard. A real event never carries it. A test also carries the header `x-planvortex-test: 1`, and its ids are made up except `id_organization`, which is a real organization of yours.
    """


class CommentsPublicationWebhookChange(TypedDict):
    """
    One change in the array PlanVortex posts to your app's `webhook_url`, when a **publication finished**: `publication_published` when it went out to the network, `publication_failed` when it ended in `withErrors`.

    It carries ids, the state and, on failure, the first error. Read the publication itself with `GET /organizations/{id_organization}/publish/{id_publication}`, which stays the source of truth if a delivery is lost.
    """

    field: Literal["publication_published", "publication_failed"]
    id_publication: str
    id_organization: str
    id_account: str
    social_network: SocialNetwork
    state: Literal["sended", "withErrors"]
    """
    `sended` when it went out, `withErrors` when it failed.
    """
    external_identifier: NotRequired[str]
    """
    Only in `publication_published`: the publication's id on the network.
    """
    publish_date: NotRequired[str]
    """
    Only in `publication_published`: when it went out.
    """
    error: NotRequired[CommentsPublicationWebhookError]
    """
    Only in `publication_failed`: the first entry of `publication_errors`, without its `data`.
    """
    test: NotRequired[bool]
    """
    Only present on a **test** delivery, sent with the «Test webhook» button of the dashboard. A real event never carries it. A test also carries the header `x-planvortex-test: 1`, and its ids are made up except `id_organization`, which is a real organization of yours.
    """


class Contact(TypedDict):
    """
    A person the organization exchanges messages with. The same contact can be reachable on several channels — that is what `social_identifiers` is.
    """

    _id: str
    id_organization: str
    name: NotRequired[str]
    profile_image: NotRequired[str]
    """
    URL of the contact's avatar on the network. It belongs to the network and it can stop working.
    """
    social_identifiers: list[SocialIdentifier]
    extra_data: NotRequired[ContactExtraData]
    creator_keycloak_identifier: NotRequired[str]
    """
    The user who created the contact, when it was created from the panel instead of arriving from a network.
    """
    creation_date: str
    last_contact_update: str
    """
    Last time the contact's profile was refreshed from the network.
    """


class ContactsContactCreate(TypedDict):
    """
    A new contact. **At least one identifier is mandatory** (`ERROR_CODE_1601` otherwise): a contact with no channel is a contact nobody can write to.

    Creating is idempotent on the FIRST identifier: if the organization already has a contact with that channel and that `external_identifier`, you get the existing one back untouched — `name`, `profile_image` and `extra_data` of the request are ignored. There is no "already exists" error.
    """

    name: NotRequired[str]
    profile_image: NotRequired[str]
    social_identifiers: list[ContactsSocialIdentifierInput]
    extra_data: NotRequired[ContactExtraData]


class ContactsContactUpdate(TypedDict):
    """
    Changes to a contact. `name`, `profile_image` and `social_identifiers` are left alone when you omit them.

    **`extra_data` is the exception and it is destructive**: it is written with whatever the body carries, so omitting it ERASES every custom field on the contact. Read the contact, change what you need and send the whole block back.
    """

    name: NotRequired[str]
    profile_image: NotRequired[str]
    social_identifiers: NotRequired[list[ContactsSocialIdentifierInput]]
    """
    Replaces the whole list, it does not merge into it. Omit it to keep the current one.
    """
    extra_data: NotRequired[ContactExtraData]
    """
    Written as sent. **Omitting it erases the contact's custom fields.**
    """


class DashboardAccountWithError(TypedDict):
    """
    A connected account that has stopped working: an expired token or a revoked permission. Until it is reconnected it neither publishes nor measures.
    """

    _id: str
    name: str
    username: NotRequired[str]
    social_network: SocialNetwork
    image: NotRequired[str]
    error_code: int
    """
    PlanVortex error code that broke it. `0` means healthy, so anything here is non-zero.
    """


class ByNetworkItem(TypedDict):
    social_network: NotRequired[SocialNetwork]
    publications: NotRequired[int]
    metrics: NotRequired[NormalizedMetrics]


class AccountMetrics(TypedDict):
    total: NormalizedMetrics
    previous_total: NormalizedMetrics
    by_day: list[DashboardMetricRow]
    by_network: list[DashboardMetricRow]


class AiPlans(TypedDict):
    total: int
    credits_spent: int
    by_state: list[ByStateItem]
    last_plan: NotRequired[DashboardDashboardAiPlanRef]
    """
    The most recent plan of the organization, **whatever the range**. Absent when there has never been one.
    """
    generated_publications: int
    """
    Publications generated by the plans of the range.
    """
    pending_validation: int
    """
    Plans already generated and **waiting for someone to validate them**: work paid for that is not publishing anything yet.
    """


class AiPlanResults(TypedDict):
    """
    The best AI plans of the range, by interactions per measured publication — the short version of `GET /clients/{id}/organizations/{id}/ai_plans/results`, with the same rules: the range filters on the plan's **week**, and only plans with at least 3 measured publications compete.

    Unlike that endpoint it covers the organization **and its children**, like the rest of this screen, so each plan carries its `id_organization`.
    """

    top: list[AiPlanResult]
    """
    Up to three plans, best first. Only ranked ones.
    """
    plans: int
    """
    Plans with results in the range.
    """
    ranked_plans: int
    """
    How many of those compete in the ranking. `plans > 0` with `ranked_plans: 0` means there are results, just not enough measured yet.
    """
    engagement_per_publication: NotRequired[float]
    """
    Interactions per measured publication across every plan of the range.
    """
    engagement_vs_average: NotRequired[float]
    """
    Interactions per post of every plan of the range over what your usual posts would get on the same networks. 1 means like your average.
    """


class DashboardDashboardPublicationRef(TypedDict):
    """
    A publication as the health block projects it: a handful of fields, not a whole `Publication`. `state` is not among them — the list it came from already says what state it is in.
    """

    _id: str
    name: NotRequired[str]
    text: NotRequired[str]
    social_network: SocialNetwork
    publish_date: NotRequired[str]
    creation_date: NotRequired[str]
    publication_errors: NotRequired[list[PublicationError]]
    """
    Only on the failed ones. Same shape as in a full `Publication`.
    """
    publication_warnings: NotRequired[list[PublicationWarning]]
    """
    What still has to be done **by hand on the network** for a publication that DID go out. Same shape as `publication_errors`, and an empty array when there is nothing to do.

    It is a separate field because these are not failures: the publication stays in state `sended` and must **not** be retried, because retrying would publish it twice. Like `publication_errors`, it belongs to the last attempt.

    Today there is one code. **2400** (YouTube): YouTube accepted the upload but did not make the video public, so YouTube Studio shows it as a draft or private until someone sets its audience and visibility there. The upload does not fail when this happens; PlanVortex reads the video back right after uploading it to find out. `data` carries `requested_privacy_status`, `privacy_status` (what YouTube actually left), `upload_status`, `made_for_kids` and `studio_url`, the YouTube Studio page where it is finished.
    """


class DashboardPlanUse(TypedDict):
    actual_use: PlanUseData
    """
    What the organization and its children are consuming right now.
    """
    actual_asigned: PlanData
    """
    What has been handed down to child organizations out of this organization's plan.
    """
    limits: PlanData
    """
    The plan in force. An organization with no plan of its own inherits the closest parent that has one.
    """
    daily_upload: DailyUpload
    """
    What the **client** has uploaded today and how much it can upload. It is not split between organizations, so all of them show the same figures.
    """
    replies: MonthlyReplies
    """
    The replies the **client** has sent from the inbox this month (comments and private messages together) and its monthly limit. Like `daily_upload` it is not split between organizations. On the free plan this is what tells you how many replies are left.
    """


class ByNetworkItem1(TypedDict):
    social_network: NotRequired[SocialNetwork]
    total: NotRequired[int]


class PublishedByDayItem(TypedDict):
    day: NotRequired[str]
    """
    `YYYY-MM-DD`, in UTC.
    """
    social_network: NotRequired[SocialNetwork]
    total: NotRequired[int]


class DashboardPublicationsSummary(TypedDict):
    total: int
    """
    Publications created in the range.
    """
    by_state: list[ByStateItem]
    by_network: list[ByNetworkItem1]
    by_day: list[ByDayItem]
    """
    Publications **created** each day, split by state.
    """
    published_by_day: list[PublishedByDayItem]
    """
    Publications that actually **went out** each day, split by network. Only the ones in state `sended`.
    """


class Publication1(TypedDict):
    """
    The bit of the publication needed to render the row. Nothing else is projected.
    """

    text: NotRequired[str]
    title: NotRequired[str]
    files: NotRequired[list[Upload]]
    publication_type: NotRequired[str]
    url: NotRequired[str]
    external_identifier: NotRequired[str]


class DashboardTopPublication(TypedDict):
    """
    One row of the ranking. It comes out of the stats aggregation, not out of the publications collection, so it does **not** have the shape of a `Publication`: there is no `_id` (the identifier is `id_publication`) and the content travels nested under `publication`.

    Only publications that have already been measured can appear here. For a listing that includes the unmeasured ones, use `GET /organizations/{id}/publications/stats`.
    """

    id_publication: str
    social_network: SocialNetwork
    publish_date: NotRequired[str]
    collected_date: NotRequired[str]
    """
    When this measurement was taken.
    """
    metrics: NormalizedMetrics
    engagement_base: NotRequired[Literal["reach", "impressions", "followers"]]
    """
    What this row's engagement rate is divided by. **Two rows with different bases are not comparable**, so say which one it is when you put them in the same table.
    """
    publication: Publication1
    """
    The bit of the publication needed to render the row. Nothing else is projected.
    """


class IntegrationsIntegration(TypedDict):
    """
    Credentials are never returned. `connected` is the summary the panel paints: false means the connection failed and needs attention.
    """

    _id: str
    id_organization: str
    id_client: str
    provider: IntegrationsIntegrationProviderName
    name: str
    """
    The Google account, the feed title, or the store's site name.
    """
    external_identifier: NotRequired[str]
    """
    The Google account email, the feed URL, or the store URL.
    """
    config: IntegrationsIntegrationConfig
    """
    Provider-specific configuration, built by the server. **Empty object for `google_drive`** (the Picker supplies everything), the feed settings for `rss` and the store connection for `woocommerce`, so every field here is optional. It never carries a secret.
    """
    enabled: bool
    """
    Only enabled integrations consume plan allowance.
    """
    connected: bool
    """
    `error_code` is empty. It is computed on the way out, not stored: the panel needs to know whether the connection is alive, not with which credentials.
    """
    error_code: NotRequired[int | None]
    """
    PlanVortex error code of the last failure (2203 token revoked, 2205 feed unreachable, 2211 the store rejected its key, 924 no publication allowance left…). **2219 is not a failure**: a store connected with the button is being checked, for a few seconds; if it stays there, the check never finished and the store has to be reconnected.
    """
    last_used_date: NotRequired[str]
    creation_date: str


class IntegrationsIntegrationCatalogPage(TypedDict):
    items: list[IntegrationsIntegrationCatalogProduct]
    next_cursor: NotRequired[str]
    """
    Absent on the last page. **Opaque**: send it back as `cursor` exactly as it came, and never build or parse one. A cursor the server did not issue is a `2208`.
    """


class IntegrationsIntegrationProvider(TypedDict):
    provider: IntegrationsIntegrationProviderName
    requires_oauth: bool
    """
    true = there is an OAuth token behind the connection (Google Drive): connect with `connect_link` + `code`, one per organization and provider. false = no token to renew. **Having a link is not being OAuth**: read `connect_link` for that.
    """
    connect_link: bool
    """
    Can be connected by sending the user to `GET .../integrations/{provider}/connect_link`: Google Drive (its OAuth) and WooCommerce (the store's approval button, which creates the key without anyone copying it). A provider with a link can ALSO have `config_fields`: a WooCommerce store accepts API keys by hand too.
    """
    connect_link_fields: list[IntegrationsIntegrationFormField]
    """
    What `connect_link` needs in its query before it can build the link: the store `url` on WooCommerce, because the link points at the store's own WordPress. Empty on Google Drive.
    """
    file_import: bool
    """
    Contributes files to the library through POST /uploads/import.
    """
    content_feed: bool
    """
    Polled by the poll-feeds job, which turns new entries into publications.
    """
    catalog: bool
    """
    Has a product catalogue: `GET .../integrations/{id_integration}/products`, and a source for the `from_catalog` planner template (`source.id_integration_catalog`). WooCommerce.
    """
    accepted_formats: list[str]
    """
    File formats accepted at the door. **Empty when `file_import` is false** — that is what `rss` returns, and it does not mean "anything goes". heic/heif are accepted and converted to JPEG on ingestion, so what ends up stored is always jpeg.
    """
    config_fields: list[IntegrationsIntegrationFormField]
    """
    The connection form. Empty when the provider connects through OAuth alone.
    """


class MessageOptions(TypedDict):
    """
    Everything a message can carry besides its text. Which block is required depends on `message_type`.
    """

    files: list[str | Upload]
    """
    The uploads attached to the message. To send a `file_message` from the file library, one upload id of this organization (a file from the computer is sent as multipart and is not here). **Populated** wherever the message itself is: the messages list and webhook deliveries carry whole uploads, everything else carries their identifiers. Handle both. A file sent from the library is also in `files_urls`: show it from here while it exists, and from the network once it has expired or been deleted.
    """
    files_urls: list[SocialFileUrl]
    """
    The files that live on the network (see `SocialFileUrl`): those that arrived with the message and, for a message you sent, the one that went out, so it can be downloaded from the network like any other. PlanVortex does not store them. On WhatsApp every file is here, photos and videos included, and none has a `url`. Only the network writes this list: what a request sends here is ignored.
    """
    template_name: NotRequired[str]
    """
    Required for `template_message`.
    """
    template_language: NotRequired[str]
    """
    Required for `template_message`, as the network's language code.
    """
    template_parameters: NotRequired[list[str]]
    """
    For a `template_message` whose body has variables: their values, in order. The first one fills `{{1}}`, the second `{{2}}`, and so on. Without them WhatsApp rejects a template that has variables, so a reminder with the customer's name and time needs this. Each value is a non-empty string with no line breaks, no tabs and no more than four consecutive spaces; anything else answers `1511` with `data.field` = `template_parameters` and `data.index` pointing at the bad value. Only positional body variables are supported: named variables (`{{name}}`) and variables in the header or in a button URL are not sent yet.
    """
    payload: NotRequired[str]
    """
    Payload of a Meta postback.
    """
    metaElements: NotRequired[list[dict[str, Any]]]
    """
    Meta cards, for `elements_message` and `button_message`.
    """
    metaQuickReplies: NotRequired[list[dict[str, Any]]]
    """
    Meta quick replies, for `quick_reply_message`.
    """
    whatsappInteractive: NotRequired[dict[str, Any]]
    """
    WhatsApp interactive list, for `interactive_message`. It needs at least one section.
    """


class MessagesConversation(TypedDict):
    """
    One contact's thread, as it looks in an inbox list.
    """

    contact: Contact
    date: str
    """
    When the last message of the thread was written, which is what the list is sorted by.
    """
    unread_messages: int
    """
    Unread messages **from the contact**. Ours never count.
    """


class MessagesMessageInput(TypedDict):
    """
    What you send to write a message.

    `comment_message` and `publication_message` need `in_response_external_id`, the identifier of the comment or the publication being answered ON THE NETWORK. The endpoint did not read it from the body until 2026-08-24, which left both types unreachable from the public API; it does now.
    """

    message_type: MessageType
    text: NotRequired[str]
    """
    Required for the text-based types. Validated against `characters` in `GET /social_limits`.

    Optional in a `file_message`: on WhatsApp it is the file's caption (`caption_characters` in `GET /social_reply_attachments`), and on Messenger and Instagram it goes first as a message of its own.
    """
    message_options: NotRequired[MessageOptions]
    in_response_external_id: NotRequired[str]
    """
    Required by `comment_message` and `publication_message`, and ignored by every other type (error `1510` when it is missing). It is the identifier the NETWORK gives: a comment's `external_id` or a publication's `external_identifier`, never a PlanVortex `_id`.

    Only Facebook and Instagram do anything with it: `comment_message` sends a private reply to a public comment (Meta's `recipient.comment_id`) and `publication_message` attaches the post as a `MEDIA_SHARE`.
    """


class SocialCredentialsModel(TypedDict):
    """
    The organization's own application credentials, by network. A network that is absent is not configured, and then it does not even appear as connectable.
    """

    discord: NotRequired[SocialCredentials]


class Organization(TypedDict):
    """
    The container of accounts, publications and files. Organizations can nest.
    """

    _id: str
    id_client: str
    """
    The client this organization belongs to.
    """
    name: str
    parent_organization: NotRequired[str]
    """
    The organization this one hangs from. Absent on a root organization.
    """
    creation_date: str
    actual_plan: NotRequired[PlanData]
    """
    The slice of the client's plan assigned to this organization. **Absent when nothing was assigned**, and then the organization shares whatever its nearest parent with a plan has — or, failing that, the client's unassigned remainder. Ask `GET /organizations/{id_organization}/limits` for the effective numbers instead of reading this.
    """
    actual_use: NotRequired[PlanUseData]
    """
    What the plan this organization draws from is using, which is the figure the server checks before letting one more account or integration in: the owner of that plan (this organization if it has a plan of its own, otherwise its nearest parent with one, otherwise the client's shared pool) plus the folders without a plan below it. Organizations sharing a pool therefore show the same `actual_use`; what each one uses on its own is `own_use`. **Only present with `getUse=true`.** `twitter_credits` and `ai_credits` are what has been spent in the current calendar month; the rest is what exists right now.
    """
    own_use: NotRequired[PlanUseData]
    """
    What THIS organization uses on its own, without the folders it shares a plan with. **Only present with `getUse=true`.** `actual_use` is the consumption of the whole pool this organization draws from (the same figure the server checks before letting one more account in), so every organization without a plan of its own shows the same `actual_use`; `own_use` is what hangs from this one. Adding up the `own_use` of the organizations that share a pool gives that pool's `actual_use`. On an organization with a plan of its own and no folders below it, both are the same.
    """
    children_asigned: NotRequired[PlanData]
    """
    What the organizations below this one already have as a plan of their own, counting through the ones that have none. It is the minimum for this organization's own plan: giving it less answers `1400`, `1404`, `1407` or `1408`, with the figure in `data.children_asigned`. **Only present with `getUse=true`.**
    """
    actual_asigned: NotRequired[PlanData]
    """
    What is already handed out to the organizations sharing this plan, which is what is left to assign. **Only present with `getUse=true`.**
    """
    daily_upload: NotRequired[DailyUpload]
    """
    What the **client** has uploaded today and how much it can upload. Every organization of the client shows the same figures. **Only present with `getUse=true`.**
    """
    replies: NotRequired[MonthlyReplies]
    """
    The replies the **client** has sent from the inbox this month, and its monthly limit. Every organization of the client shows the same figures. **Only present with `getUse=true`.**
    """
    ai_context: NotRequired[AiContext]
    stats_settings: NotRequired[StatsSettings]
    social_credentials: NotRequired[SocialCredentialsModel]
    """
    The organization's own application credentials, by network. A network that is absent is not configured, and then it does not even appear as connectable.
    """


class OrganizationsLimit(PlanData):
    """
    What this organization may actually use. An organization with no plan of its own inherits the nearest parent's, and failing that the share of the client's plan that is not assigned to anyone.
    """


class OrganizationsOrganizationCreate(TypedDict):
    """
    Body accepted when creating an organization. Only these properties are read.
    """

    name: str
    """
    Organization name.
    """
    actual_plan: NotRequired[PlanData]
    """
    Resources assigned to this organization, taken from what the client has contracted.
    """


class OrganizationsOrganizationList(TypedDict):
    organizations: list[Organization]
    total: int


class OrganizationsOrganizationOne(TypedDict):
    organization: Organization


class OrganizationsOrganizationUpdate(TypedDict):
    """
    Body accepted when updating an organization. NOTE: `name` and `parent_organization` are NOT updatable through this endpoint - the server keeps their current value and silently ignores them.
    """

    actual_plan: NotRequired[PlanData]
    """
    New resource assignment. Validated against what is left of the client's contracted plan; lowering it below what the organization already uses is rejected.
    """
    stats_settings: NotRequired[StatsSettings]
    """
    Statistics collection settings.
    """


class ProductsProduct(ProductsProductInput):
    """
    A product as the network returns it. `id` is always present here.
    """


class Publication(TypedDict):
    _id: str
    id_organization: str
    id_account: str | Account
    """
    The account the publication goes out through.

    **It is not always the same shape.** The single-publication operations (create, read, retry) return the account already resolved; the listing and the update return its identifier as a string. Check before using it.
    """
    social_network: SocialNetwork
    """
    Always the network of the account in `id_account`.
    """
    name: NotRequired[str]
    """
    Internal name. Never shown on the social network.
    """
    text: NotRequired[str]
    title: NotRequired[str]
    """
    Only the networks that have a title field use it.
    """
    destination: NotRequired[PublicationDestination]
    """
    Where inside the account this publication goes. Only present on the networks that answer `destinations: true` in `GET /social_capabilities`.
    """
    link: NotRequired[str]
    """
    **The destination link**: where the publication takes whoever clicks it. Not to be confused with `url`, which is the link to the publication *on the network* and only exists once it is published.

    Only the networks that answer `link: true` in `GET /social_capabilities` carry it — today `pinterest` alone, where a pin has a `link` field of its own and sending traffic somewhere is the whole point of publishing there. Putting the URL inside `text` instead leaves it visible and unclickable.

    **On every other network the field is deleted on save**, like `destination`.
    """
    reply_control: NotRequired[Literal["everyone", "accounts_you_follow", "mentioned_only", "followers_only"]]
    """
    **Who can reply** to the publication, on the networks that answer `reply_control: true` in `GET /social_capabilities` (today `threads`). Absent means the network's default, which is anyone. It is set when the publication goes out and cannot be changed afterwards.

    **On every other network the field is deleted on save**, like `link`.
    """
    visibility: NotRequired[Literal["public", "unlisted", "friends", "followers", "private"]]
    """
    **Who can see the publication** when it goes out, on the networks that answer `visibility: true` in `GET /social_capabilities` (today `youtube` and `tiktok`). Absent means `public`. It is set when the publication goes out.

    `unlisted` exists only on YouTube; `friends` and `followers` only on TikTok.

    **On every other network the field is deleted on save**, like `reply_control`.
    """
    made_for_kids: NotRequired[bool]
    """
    Whether the video is **made for kids** (COPPA), on the networks that answer `made_for_kids: true` in `GET /social_capabilities` (today `youtube`). Absent means `false`.

    **On every other network the field is deleted on save**, like `reply_control`.
    """
    interactions: NotRequired[PublicationInteractions]
    """
    **What the audience can do with the publication** (comment, Duet, Stitch), on the networks that answer `interactions: true` in `GET /social_capabilities` (today `tiktok`). `true` allows it; a missing key is the network's default (allowed).

    **On every other network the field is deleted on save**, like `reply_control`.
    """
    commercial_content: NotRequired[PublicationCommercialContent]
    """
    Whether the publication is **commercial content** (`your_brand`, `branded_content`), on the networks that answer `commercial_content: true` in `GET /social_capabilities` (today `tiktok`). Absent means it is not.

    **On every other network the field is deleted on save**, like `reply_control`.
    """
    publication_type: Literal["profile", "page", "group", "reels", "stories", "message"]
    state: Literal["ready", "withErrors", "sended", "draft", "publishing"]
    """
    `draft` is never sent; `ready` is scheduled; `publishing` is in the network's hands right now; `sended` went out; `withErrors` failed and carries the reason in `publication_errors`.

    `publishing` usually lasts a few seconds, but it can last **up to 10 minutes** when the network is still processing a video (today, Instagram). Then `pending_publish` is present: wait and read the publication again, do not retry it.
    """
    pending_publish: NotRequired[PublicationPending]
    files: list[Upload]
    """
    The attached files, **already resolved**: every read and write path returns full uploads, not identifiers. Identifiers are what you SEND (see `PublicationInput.files`).
    """
    expired_files: NotRequired[list[ExpiredFile]]
    """
    The files this publication has lost because the automatic cleanup deleted them while it was a `draft` or `withErrors`. They are no longer in `files`.

    **While there are any, the publication does not go out**: scheduling, publishing or retrying it leaves it in `withErrors` with `publication_errors[].code = 2509`. The list is emptied by changing `files`, `text` or `title`, or by updating the publication with `expired_files: null`, which means "publish it without them".
    """
    publish_date: NotRequired[str]
    creation_date: str
    publication_errors: list[PublicationError]
    """
    Why the publication failed, one entry per problem. **It is an array**, and it is empty on a publication that has not failed.

    For a scheduled X (Twitter) publication that runs out of credits at publish time, `code` is 940 and `data` is `{ used, limit }`; the publication stays in state `withErrors`. Your app's webhook receives `publication_failed` when that happens.

    On Instagram, two codes tell you whether a retry makes sense. **998**: Meta rejected the media while processing it (a codec, a duration, a URL it could not download). `data` carries `container_id`, `status_code` and, when Meta gives one, its reason in `status`. Retrying the same file fails the same way: change it first. **999**: Meta had not finished processing the media 10 minutes after it was sent. `data` carries `container_ids` and `minutes`. The file is not the problem, and a retry usually works.

    **2509**: a file of the publication is no longer in the library. `data.expired_files` lists the ones the cleanup deleted (same shape as `expired_files`) and `data.missing_files` the identifiers in `files` that do not exist. Retrying as it is fails the same way: update the publication first.
    """
    publication_warnings: NotRequired[list[PublicationWarning]]
    """
    What still has to be done **by hand on the network** for a publication that DID go out. Same shape as `publication_errors`, and an empty array when there is nothing to do.

    It is a separate field because these are not failures: the publication stays in state `sended` and must **not** be retried, because retrying would publish it twice. Like `publication_errors`, it belongs to the last attempt.

    Today there is one code. **2400** (YouTube): YouTube accepted the upload but did not make the video public, so YouTube Studio shows it as a draft or private until someone sets its audience and visibility there. The upload does not fail when this happens; PlanVortex reads the video back right after uploading it to find out. `data` carries `requested_privacy_status`, `privacy_status` (what YouTube actually left), `upload_status`, `made_for_kids` and `studio_url`, the YouTube Studio page where it is finished.
    """
    retries: int
    """
    Manual retries already spent on a failed publication, against the `max_retries` published by `GET /publication_limits`. Only `POST .../retry` increases it; updating the publication resets it to 0.
    """
    extra_data: NotRequired[dict[str, Any]]
    """
    What one network needs to remember about **this** publication and that has no common field. Absent on a publication whose network needs nothing, which is almost all of them.

    Today only `telegram` writes here, and only `telegram_message_ids`: the ids of every message an album turned into, because deleting the album means deleting all of them.
    """
    external_identifier: NotRequired[str]
    """
    The network's own identifier, once published. On `telegram` an album is one publication that is **several messages**, and this holds the first one; the rest travel in `extra_data.telegram_message_ids`.
    """
    url: NotRequired[str]
    """
    Link to the publication on the network, when there is one. A **private** Telegram channel has no public URL, so it comes back empty even though the post went out.
    """
    statistics: NotRequired[PublicationStats]
    metrics: NotRequired[NormalizedMetrics]
    """
    Last known measurement, in the common vocabulary. Absent until it is measured.
    """
    engagement_base: NotRequired[Literal["reach", "impressions", "followers"]]
    """
    What this publication's engagement rate is divided by.
    """
    stats_updated_date: NotRequired[str]
    next_stats_update: NotRequired[str]
    id_integration: NotRequired[str]
    """
    The integration this publication came from — an RSS feed, for instance. Set when it is created and never changed afterwards.
    """
    ai_generated: NotRequired[PublicationAiGenerated]


class PublicationsPublicationList(TypedDict):
    publications: list[Publication]
    total: int


class PublicationsPublicationOne(TypedDict):
    publication: Publication


class PublicationsPublicationRetry(TypedDict):
    publication: Publication
    max_retries: int
    """
    Retries a failed publication accepts in total. Read it from here instead of hardcoding it: it is the same number the server enforces.
    """


class PublicationsPublicationStatsHistory(TypedDict):
    """
    A publication's measured history plus its last known values.
    """

    id_publication: str
    social_network: SocialNetwork
    publish_date: NotRequired[str]
    stats_updated_date: NotRequired[str]
    """
    Last time it was measured. Absent means never
    """
    next_stats_update: NotRequired[str]
    """
    When the collector will look again. Absent means the 30-day window is over
    """
    metrics: NotRequired[NormalizedMetrics]
    engagement_base: NotRequired[Literal["reach", "impressions", "followers"]]
    statistics: NotRequired[PublicationStats]
    series: list[PublicationsPublicationStatsPoint]
    """
    One row per measured day, oldest first. Empty is valid: nothing has been measured yet.
    """
    latest: NotRequired[Latest]
    """
    The most recent row of the series, with the network's raw payload attached. Absent when the series is empty.
    """


class PublicationsPublicationsStatsList(TypedDict):
    range: NotRequired[Range1]
    """
    The resolved range and the immediately preceding period of the same length, which is what `summary.previous_total` covers.
    """
    metric: NotRequired[str]
    """
    Metric the listing is ordered by
    """
    summary: NotRequired[Summary]
    """
    Aggregates for the whole organization in the range. Omitted when `summary=false`.
    """
    publications: NotRequired[list[Publication]]
    """
    The requested page. Each publication carries its last known `metrics`, `engagement_base` and `stats_updated_date`; a publication that has not been measured yet has none of them.
    """
    total: NotRequired[int]
    """
    Publications matching the filters, for paging
    """


class Interactions(TypedDict):
    """
    One entry per interaction. `disabled: true` means the creator switched it off in their TikTok privacy settings: show it greyed out. It is sent switched off whatever the publication says.
    """

    comments: NotRequired[PublicationsPublishSettingsInteraction]
    duet: NotRequired[PublicationsPublishSettingsInteraction]
    stitch: NotRequired[PublicationsPublishSettingsInteraction]


class PublicationsPublishSettings(TypedDict):
    """
    What the network says, right now, about publishing on one account. Values are in the publication's vocabulary: what you read here is what you send back.
    """

    social_network: SocialNetwork
    creator: NotRequired[Creator]
    """
    Who the post goes to. TikTok's guidelines ask to show the creator's nickname on the compose screen.
    """
    visibility_options: list[Literal["public", "friends", "followers", "private"]]
    """
    The `visibility` values this account allows now. A public account gets `public`, `friends` and `private`; a private one gets `followers` instead of `public`. Offer these and nothing else, with no default.
    """
    interactions: Interactions
    """
    One entry per interaction. `disabled: true` means the creator switched it off in their TikTok privacy settings: show it greyed out. It is sent switched off whatever the publication says.
    """
    max_video_duration_sec: NotRequired[int]
    """
    The longest video this account can post, in seconds. A longer one ends in `withErrors` with `publication_errors[].code = 2506`, before anything is uploaded.
    """
    can_post: bool
    """
    `false` means the network will not take a post from this account now. Ask the user to try later instead of sending it: it would end in `withErrors` with `publication_errors[].code = 2507`.
    """
    reason: NotRequired[str]
    """
    When `can_post` is `false`, the network's code: `spam_risk_too_many_posts` (daily limit of the creator), `spam_risk_user_banned_from_posting`, `reached_active_user_cap`.
    """


class UploadsUploadDetail(TypedDict):
    upload: UploadsLibraryUpload
    publications: list[UploadsUploadPublication]
    """
    The pending publications that use the file, the earliest first. Empty when there are none, and also when whoever asks cannot read publications: `upload.pending_publications` still gives the number.
    """


class AccountsConnectSession(TypedDict):
    """
    A connection in `account_selection=integrator` mode, from the moment the temporal token is issued until your app confirms which accounts stay.
    """

    _id: str
    """
    The id that comes back in your `redirect_uri` as `connect_session`.
    """
    social_network: SocialNetwork
    status: Literal["pending", "returned", "confirmed"]
    """
    `pending`: the person has not come back from the network yet. `returned`: the accounts are waiting for your choice. `confirmed`: done, the session cannot be used again.
    """
    redirect_uri: NotRequired[str]
    keycloak_client_idenfifier: NotRequired[str]
    """
    The app that issued the token. Only that app can read or confirm the session.
    """
    id_client: NotRequired[str]
    id_organization: NotRequired[str]
    accounts: list[AccountsConnectSessionAccount]
    """
    The accounts **this** authorization brought back, in the order the network returned them. Never other pending accounts of the organization. Empty while `pending`.
    """
    accounts_used: int
    """
    Accounts of the plan already in use: the same counter the PlanVortex screen shows.
    """
    accounts_limit: int
    """
    Accounts the plan allows. New accounts beyond `accounts_limit - accounts_used` answer 706 on confirm.
    """
    expires_at: str
    """
    While `pending`, the token's expiry. Once `returned`, thirty minutes after the person came back. After it the session answers 551 and its accounts stay unconnected.
    """
    creation_date: NotRequired[str]


class AiPlansAiPlan(TypedDict):
    _id: str
    id_client: str
    id_organization: str
    keycloak_identifier: NotRequired[str]
    """
    User who requested the generation.
    """
    accounts: list[str]
    """
    Accounts the plan was generated for.
    """
    destinations: NotRequired[list[AiPlansAiPlanDestination]]
    """
    The destination of each account of the plan that needs one (today, the board of every Pinterest account). Empty on a plan without such accounts, and on every plan created before destinations existed.
    """
    prompt: str
    template: NotRequired[Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]]
    """
    What this plan was generated from. Always present: a plan created before templates existed reads `standard`.
    """
    source: NotRequired[AiPlansAiPlanSource]
    """
    The source snapshot. Absent on a `standard` plan, which has no source.
    """
    options: AiPlansAiPlanOptions
    state: Literal["pending", "generating", "generated", "validated", "failed", "cancelled"]
    """
    State machine: pending -> generating -> generated -> validated | failed | cancelled. Reaching `generated` or `failed` is announced to your app's webhook (`ai_plan_generated`, `ai_plan_failed`); without one, poll the plan while state is pending or generating.
    """
    archived_date: NotRequired[str]
    """
    When the plan was archived. Absent means it is active, which is how every plan created before archiving existed comes back.

    It is a field of its own and NOT a value of `state` on purpose: `state` is the generation lifecycle and archiving is orthogonal to it — a `validated` plan that already published gets archived just like a `failed` one. Inside the enum you would have to decide which state it returns to when unarchived, and that question has no answer.

    Archiving is visibility only: it takes the plan out of the default listing and touches no publication. Anything it had scheduled keeps publishing.
    """
    orchestrator_result: NotRequired[dict[str, Any]]
    """
    Raw plan returned by the orchestrator, kept for audit (before validation/trimming).
    """
    publications: list[str | Publication]
    """
    The generated publications — ordinary drafts of the publication domain.

    **It is not always the same shape.** Reading one plan (`GET`, `validate`, `retry`) returns whole publications with their files resolved; the LISTING returns their identifiers as strings. Check before using them.
    """
    credits_spent: int
    """
    AI credits actually consumed by the generation.
    """
    error: NotRequired[AiPlansAiPlanNotice]
    """
    Last generation error. Present only in state `failed`.
    """
    warnings: NotRequired[list[AiPlansAiPlanNotice]]
    """
    Non-blocking notices about the LAST attempt (they are cleared when a new one starts). The plan is generated and perfectly usable; your UI just has to say what happened.

    Today there are two.

    **2117 — some source items did not fit in the plan week.** A plan is weekly and the source does not extend it, so 12 photos with 6 slots left publish 6 and the rest are dropped. `data` carries `{ source_items, capacity }`. Better said BEFORE creating the plan (the slots are the publish days x the accounts) than after charging for it.

    **922 — a publication of a network that cannot publish without an image was left without one.** On Pinterest a pin is an image or a video, never text. The plan cannot be created with a configuration that would cause this (2119), but an image generation that fails halfway through the plan cannot be foreseen. `data` carries `{ step, social_network, id_account, id_publication }`: that draft will not publish until it has an image — regenerate it or attach one.
    """
    attempts: int
    """
    Generation attempts consumed (transient failures are retried, max 2).
    """
    creation_date: str
    generation_end_date: NotRequired[str]
    organization_context: NotRequired[AiContext]
    """
    SNAPSHOT of the organization's brand context taken when the plan was created, so a retry or a regeneration reproduces the same plan even if the configuration changed. Absent when the plan was asked for without context, or when the organization had none.
    """


class AiPlansAiPlanCreateRequest(TypedDict):
    prompt: str
    """
    Theme prompt written by the user.
    """
    template: NotRequired[Literal["standard", "from_images", "from_text", "from_catalog", "campaign"]]
    """
    What the plan is generated FROM. Optional; defaults to `standard`, which is exactly what every plan did before templates existed — send nothing and nothing changes.

    A template is the **source** of the content, not a different flow: `shared`, `publish_days`, `language`, `tone` and the images stay cross-cutting options, and each template declares which of them it accepts. Sending one it does not accept is a 2106, not a silent ignore.

    Read the list, the costs and the fields from `GET /planner_templates`; do not hardcode them.
    """
    source: NotRequired[AiPlansAiPlanSourceInput]
    """
    The source itself. Which fields it carries depends on `template`. Required for every template except `standard`, and validated at creation — 2112, 2113, 2114, 2115, 2116 or a store's own errors (2200, 2207-2214) come back while the user is still there.
    """
    accounts: list[str]
    """
    Account ids (belonging to the organization) to generate the plan for. **Not every network fits every template**: leave out the ones in the template's `unsupported_networks` (`GET /planner_templates`), or the plan is refused with 2120.
    """
    destinations: NotRequired[list[AiPlansAiPlanDestination]]
    """
    Where each account publishes, for the networks that answer `destinations: true` in `GET /social_capabilities` — today `pinterest` alone, where it is the board of every pin of that account.

    **On Pinterest it is required, one entry per Pinterest account of the plan.** A plan without it — or with a board id that is not a string of digits — is rejected with **2118**, listing EVERY account that fails in `data.accounts[]` with the same `reason` as the publication's 987 (`missing`, `invalid_id`, `invalid_section_id`), so your UI can mark them all at once. Without this check the plan would be created, charged, and leave a week of drafts in `withErrors` with the 987.

    Entries for accounts on networks without destinations are dropped, not rejected. The board is **not** checked against Pinterest at creation — that would make creating a plan depend on Pinterest answering; a board that does not exist fails when the pin is published. Read the account's boards with `GET /organizations/{id_organization}/accounts/{id_account}/destinations`.
    """
    options: NotRequired[AiPlansAiPlanOptionsInput]


class AiPlansAiPlanCreateResponse(TypedDict):
    ai_plan: AiPlansAiPlan
    estimated_cost: int
    """
    Shortcut to estimate.estimated_cost.
    """
    estimate: AiPlansAiPlanCostEstimate


class AiPlansAiPlanList(TypedDict):
    ai_plans: list[AiPlansAiPlan]
    total: int


class AiPlansAiPlanOne(TypedDict):
    ai_plan: AiPlansAiPlan


class AiPlansAiPlanResults(TypedDict):
    range: Range
    """
    The range that was actually used. The plans in it are those whose **week** starts inside it.
    """
    sort: str
    """
    The order that was applied.
    """
    totals: AiPlanResultsGroup
    by_template: list[AiPlansAiPlanResultsTemplateGroup]
    """
    One entry per template that has plans in the range, best `engagement_per_publication` first. This is the answer to «which kind of plan works for me?».
    """
    ai_plans: list[AiPlanResult]
    """
    The page of plans, in `sort` order.
    """
    total: int
    """
    Plans with results in the range (and filters), across every page.
    """


class ClientsClient(TypedDict):
    """
    Who contracts the plan and whom the organizations hang from.
    """

    _id: str
    name: str
    client_type: NotRequired[Literal["personal", "company"]]
    creation_date: str
    trial_tested: NotRequired[bool]
    """
    Whether this client has already used its trial.
    """
    actual_plan: ClientsPlan
    ai_settings: NotRequired[ClientsAiSettings]
    """
    Read-only view of the client's own AI provider configuration (BYOK). Written via `PUT /clients/{id_client}/ai-settings`. API keys are stored encrypted and are NEVER returned: each scope only exposes provider, model and has_api_key.
    """
    actual_use: NotRequired[PlanUseData]
    """
    Current consumption across every organization of the client. **Only present with `getUse=true`.** `twitter_credits` and `ai_credits` are what has been spent this calendar month.
    """
    pool_use: NotRequired[PlanUseData]
    """
    What the client's shared pool is using: the root organizations without a plan of their own and the folders below them, which is the `actual_use` each of them shows. **Only present with `getUse=true`.** Together with `actual_asigned` and the plan it splits the plan in three: used by the shared pool, free in the shared pool, and handed out to organizations with a plan of their own. `apps` is not here: apps belong to the client, not to an organization.
    """
    actual_asigned: NotRequired[PlanData]
    """
    What is already handed out to organizations with a plan of their own (root organizations, or organizations under a folder), which is not available to the shared pool any more. **Only present with `getUse=true`.**
    """
    daily_upload: NotRequired[DailyUpload]
    """
    What the client has uploaded today, all its organizations together, and how much it can upload. **Only present with `getUse=true`.**
    """
    replies: NotRequired[MonthlyReplies]
    """
    The replies the client has sent from the inbox this month, all its organizations together, and its monthly limit. **Only present with `getUse=true`.**
    """


class ClientsClientList(TypedDict):
    clients: list[ClientsClient]
    total: int


class ClientsClientOne(TypedDict):
    client: ClientsClient


class ClientsOrganizationList(TypedDict):
    organizations: list[Organization]
    total: int


class ClientsOrganizationOne(TypedDict):
    organization: Organization


class CommentsComment(TypedDict):
    """
    A comment — or a review — as PlanVortex stores it. Remember it is a **snapshot** of what the network said at `collected_date`; the live thread endpoints return the same shape reconciled against the network.
    """

    _id: str
    id_account: str | Account
    """
    The connected account it arrived on.

    **It is not always the same shape.** The inbox listing (`GET /organizations/{id}/comments`) returns the whole account resolved; every other operation — the live threads, the reply, the update — returns its identifier as a string. Check before using it.
    """
    id_organization: str
    id_publication: NotRequired[str | Publication]
    """
    **Your** publication, when there is one — and there often is not: a video uploaded to the channel by hand, a post that predates PlanVortex, and every Google Business review have comments with no publication of ours behind them. What always identifies the target is `publication_external_id`.

    On Discord, a comment written in the channel itself hangs off the channel and not off this publication: here it says which of your posts it answers.

    Same asymmetry as `id_account`: the inbox listing resolves it into the whole publication, every other operation returns the identifier as a string.
    """
    publication_external_id: str
    """
    What the comment hangs off, on the network: the post/video id in most networks, the **listing** (`locations/{id}`) for a Google Business review, the **channel** for what is written in a Discord channel outside the threads of your posts, and the published message's id on Telegram — where the thread that holds the comments *is* the forwarded post.
    """
    external_id: str
    """
    The comment's id on the network. Unique per account, and what makes repeated webhook deliveries idempotent.

    Two exceptions worth knowing, and both are composite ids you should treat as opaque:

    • A Google Business reply has no id of its own — it is a *field* of the review — so PlanVortex fabricates a stable one, `{reviewId}/reply`.
    • A Telegram comment lives in a **different chat** from the post it answers (the channel's linked discussion group), so it needs two ids at once and travels as `{thread}/{message}`: replying wants the first, deleting wants the second.
    • A TikTok comment travels as `{video_id}/{comment_id}`, because TikTok asks for the video to hide a comment or to reply to it.
    """
    parent_external_id: NotRequired[str]
    """
    Present only when this is a reply to another comment
    """
    social_network: CommentsCommentNetworkName
    author: CommentsCommentAuthor
    text: str
    """
    **May legitimately be empty.** A stars-only review carries no text at all, and a comment can be only a photo or a sticker (see `files_urls`), so render `rating` and the files alongside it and never assume a blank comment is a loading failure.
    """
    files_urls: NotRequired[list[SocialFileUrl]]
    """
    The comment's files: a photo, a GIF, a sticker, a video. **PlanVortex does not store them** (see `SocialFileUrl`): open `url` when there is one, and when there is not, or it stops loading, fetch the file with `GET /organizations/{id_organization}/comments/{id_comment}/files/{index}`.

    Facebook, Threads, LinkedIn, X, Bluesky, Discord and Telegram give a comment's files, and on Google Business they are the photos and videos of a review. Instagram and YouTube do not expose them in their APIs, so there the list is always empty. A comment that is only a photo has an empty `text` and one file here.
    """
    rating: NotRequired[int]
    """
    Star rating of a **review**. Present only on review networks — today Google Business. Its absence means "this network has no such thing", never zero.

    It is not decorative: without it a one-star review and a five-star one are the same row, and a stars-only review is a blank line.
    """
    creation_date: str
    """
    When it was written **on the network**. This is what orders the inbox.
    """
    collected_date: str
    """
    When PlanVortex last read it. The inbox is a photograph and this says how old it is.
    """
    read: bool
    """
    Yours, not the network's. A live read never overwrites it.
    """
    replied: bool
    """
    Yours, not the network's. Set when you reply through the API.
    """
    hidden: bool
    """
    Hidden on the network. A hidden comment is never swept as deleted: on YouTube, hiding one makes the API stop returning it forever, and without that exception hiding would be indistinguishable from deleting.

    On TikTok every new comment is hidden for a few minutes while TikTok reviews it. That state is not reported here: during a comment's first ten minutes this keeps the value it already had.
    """
    deleted: bool
    """
    Gone from the network. The row is kept so it is not created again by the next read or by a repeated webhook; it stops appearing in the inbox.
    """
    like_count: NotRequired[int]
    """
    Absent when the network does not publish it — not zero
    """
    reply_count: NotRequired[int]
    """
    Absent when the network does not publish it — not zero
    """
    our_reply_external_id: NotRequired[str]
    """
    The network id of your reply, so you can find it or delete it later
    """


class CommentsCommentThread(TypedDict):
    """
    A live read: asked of the network and reconciled with what was stored.
    """

    comments: list[CommentsComment]
    total: int
    """
    What the network says the total is. On a Google Business listing it is the number of **reviews**, which is not the length of `comments`: your replies travel in the same array as children of the review they answer.
    """
    next_cursor: NotRequired[str]
    """
    Opaque page token from the network. Pass it back as `offset`; absent means there is no next page.
    """
    credits_consumed: int
    """
    X credits this read spent from the client's monthly pool. `0` on every other network. Charged after the fact and by real units, so a failed read charges nothing.
    """


class Health(TypedDict):
    """
    What needs fixing today. Each half has its own permission: somebody who cannot read accounts still sees the failed publications.
    """

    accounts_with_errors: NotRequired[list[DashboardAccountWithError]]
    publications_with_errors: NotRequired[list[DashboardDashboardPublicationRef]]
    """
    Up to ten publications in state `with_errors`, newest first.
    """
    upcoming_publications: NotRequired[list[DashboardDashboardPublicationRef]]
    """
    Up to ten publications due in the next 48 hours.
    """
    total_drafts: NotRequired[int]


class Publications2(DashboardPublicationsSummary):
    previous_total: NotRequired[int]
    """
    The same count for the previous period, for the delta.
    """


class PublicationMetrics(TypedDict):
    total: NormalizedMetrics
    previous_total: NormalizedMetrics
    by_network: list[ByNetworkItem]
    top: list[DashboardTopPublication]


class DashboardDashboard(TypedDict):
    """
    Everything the home screen needs, in ONE round trip.

    **A missing block is not an error.** Each one is checked against its own permission and omitted when the caller cannot read it, instead of failing the whole request; `available_blocks` says which ones were allowed. A block that is `true` in `available_blocks` and absent from the body means there was no data — except `messages`, which also turns to `false` when the plan does not include chat.
    """

    range: DashboardDashboardRange
    available_blocks: AvailableBlocks
    """
    Which blocks the caller was allowed to see. A `false` here is a permission (or plan) answer; a block that is `true` but empty means there is no data.
    """
    health: NotRequired[Health]
    """
    What needs fixing today. Each half has its own permission: somebody who cannot read accounts still sees the failed publications.
    """
    publications: NotRequired[Publications2]
    publication_metrics: NotRequired[PublicationMetrics]
    account_metrics: NotRequired[AccountMetrics]
    plan_use: NotRequired[DashboardPlanUse]
    ai_plans: NotRequired[AiPlans]
    ai_plan_results: NotRequired[AiPlanResults]
    """
    The best AI plans of the range, by interactions per measured publication — the short version of `GET /clients/{id}/organizations/{id}/ai_plans/results`, with the same rules: the range filters on the plan's **week**, and only plans with at least 3 measured publications compete.

    Unlike that endpoint it covers the organization **and its children**, like the rest of this screen, so each plan carries its `id_organization`.
    """
    messages: NotRequired[Messages]


class Message(TypedDict):
    """
    A message exchanged with a contact.

    **Careful with the three reference fields.** `contact_id`, `from_contact_id` and `message_options.files` arrive **populated** — the whole object, not the identifier — in the messages list and in the webhook PlanVortex posts to your app, and as plain identifiers everywhere else. The types say `string | object` because both really happen.
    """

    _id: str
    id_account: str
    contact_id: NotRequired[str | Contact]
    """
    Set when **we** wrote to the contact. Exactly one of `contact_id` and `from_contact_id` is present, and which one tells you the direction of the message.
    """
    from_contact_id: NotRequired[str | Contact]
    """
    Set when the **contact** wrote to us.
    """
    read: bool
    """
    On a message from the contact, whether someone has read it in PlanVortex. On one of ours it is **not** a read receipt (messages sent from the WhatsApp Business app, or imported from the network, are stored as read): use `delivery_status`.
    """
    delivery_status: NotRequired[Literal["sent", "delivered", "read", "failed"]]
    """
    Only on messages **we** sent (`contact_id`): how far the message got, like the ticks in WhatsApp. `sent` means the network accepted it, `delivered` that it reached the contact's device, `read` that the contact saw it, and `failed` that the network rejected it (`message_errors` says why).

    It only moves forward, and each network reports what it can. WhatsApp and Messenger report all three steps, Instagram reports `sent` and `read` (it does not report delivery), and Bluesky only `sent`. A read receipt also covers the earlier messages to that contact, the same as opening the chat.

    Absent when PlanVortex does not know: messages from the contact, messages sent before 15 November 2026 and messages imported from the network's history.

    No webhook event is sent for `delivered`: read the field on the message. A `read` arrives as `messaging_seen`.
    """
    text: NotRequired[str]
    """
    Absent on the messages that carry no text of their own, such as a `messaging_seen` acknowledgement.
    """
    message_type: MessageType
    message_options: MessageOptions
    message_errors: list[Error1]
    """
    Why the network refused this message, if it did. Same shape as an API error. Empty when nothing went wrong.
    """
    in_response_to: NotRequired[str]
    """
    Identifier of the PlanVortex message this one answers.
    """
    in_response_external_id: NotRequired[str]
    """
    Identifier on the network of the publication, comment or message this one answers.
    """
    element_external_id: NotRequired[str]
    """
    Identifier of this message on the network.
    """
    edit_date: NotRequired[str]
    """
    When the contact **edited** this message on the network (WhatsApp allows it for 15 minutes). `text` is already the edited text; the original is not kept.
    """
    deleted_date: NotRequired[str]
    """
    When the contact **deleted** this message for everyone (WhatsApp allows it for two days). The message stays in the thread with no `text` and no files.
    """
    reactions: NotRequired[list[Reaction]]
    """
    The emoji reactions this message has on the network: WhatsApp, Instagram, Messenger and Bluesky. On WhatsApp, Instagram and Messenger each side has at most one reaction per message, and a new one replaces the old; on Bluesky one person can add several. Empty when there are none.

    A reaction is not a new message and **no webhook event is sent** for it: the message itself changes, and the next read returns it with its `reactions`. A reaction to a message PlanVortex never received (sent before the account was connected) is not recorded. On Bluesky, which has no webhook, a new reaction is picked up within a few minutes, and a removed one the next time the conversation is read.
    """
    creation_date: str


class CommentsWebhookChange(TypedDict):
    """
    One change in the array PlanVortex posts to your app's `webhook_url`, when the change concerns a social **account**.

    A publication that finished has a shape of its own (`PublicationWebhookChange`), and so do an integration that stopped working (`IntegrationWebhookChange`) and an AI plan that finished (`AiPlanWebhookChange`). One delivery can mix them. Switch on `field`, and ignore what you do not handle.
    """

    field: Literal[
        "new_account",
        "change_state_account",
        "messages",
        "messaging_postbacks",
        "messaging_seen",
        "messaging_error",
        "message_echoes",
        "comments",
    ]
    """
    What kind of change this is. **Treat it as an open list** and ignore what you do not handle: it grows with the product.

    - `new_account` / `change_state_account`: an account was connected, or its state changed — it stopped working, its token was refreshed, it was disconnected. A WhatsApp number disconnected from the WhatsApp Business app (or by Meta, after about 14 days without the phone using the app) arrives here with `error_code` 717. On `telegram` this is the **only** way to hear about a connection: there is no callback there, so no request of yours ever returns that account.
    - `messages`: a message came in. It travels in `messageObj`.
    - `messaging_postbacks`: the contact pressed a button or a quick reply. Also in `messageObj`.
    - `messaging_seen`: the contact read the conversation. `messageObj` carries the message they read, when we still have it.
    - `messaging_error`: the network refused a message we sent. The reason is in `messageObj.message_errors`.
    - `message_echoes`: WhatsApp only, when the number is also used in the **WhatsApp Business app** on a phone. The business replied from the app, and the reply travels in `messageObj` as **our** message (`contact_id` is set, `from_contact_id` is not). It is a separate `field` on purpose: a bot that answers every `messages` must not answer the business itself.
    - `comments`: a comment came in. It travels in `commentObj`, never in `messageObj`.
    """
    id_account: str
    id_organization: str
    social_network: SocialNetwork
    commentObj: NotRequired[CommentsComment]
    """
    The comment. Present only when `field` is `comments`, and absent even then if the author deleted a comment we had never seen.
    """
    messageObj: NotRequired[Message]
    """
    The message. Present for the messaging fields, never for a comment — a comment is not a message and does not travel in here.

    It arrives **populated**: `contact_id`, `from_contact_id` and `message_options.files` carry whole objects. On `messaging_seen` and `messaging_error` it can be absent, because the message being acknowledged may not be one of ours.
    """
    id_contact: NotRequired[str]
    """
    Only for messaging fields. A comment has no contact: its author is not someone you can write to.
    """
    originalChange: NotRequired[dict[str, Any]]
    """
    The raw payload the social network sent, passed through untouched. Absent on the changes PlanVortex raises itself, such as `new_account`.
    """
    test: NotRequired[bool]
    """
    Only present on a **test** delivery, sent with the «Test webhook» button of the dashboard. A real event never carries it. A test also carries the header `x-planvortex-test: 1`, and its ids are made up except `id_organization`, which is a real organization of yours.
    """
