# Changelog

All notable changes to this package are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.31.0] - 2026-12-23

A private message and a reply to a comment can carry a file.

### Added

- `pv.messages.send_file()`: a photo, a video or a PDF to a contact, from the library (`id_upload=`) or
  from disk (a path, `bytes`, an open binary file or an iterable of `bytes`), which is not stored. It
  returns `SentMessages`: `message`, the file's, and `messages`, everything that was saved. On
  Messenger and Instagram, with text, that is two, because the network sends the text first as a
  message of its own.
- `pv.comments.reply_with_file()`: a public reply with an image or a video, from the library or from
  disk. With a file the text is its caption and can be left out on every network but LinkedIn.
- `pv.catalog.social_reply_attachments()` (`GET /social_reply_attachments`, cached): what each network
  takes in a private message and in a reply to a comment, by type and weight, and what happens to the
  text. Types `ReplyAttachments`, `Attachments` and `AttachmentType`.
- `guess_content_type` knows `.pdf` and `.3gp`.

### Changed

- The OpenAPI copy and the generated types are up to date with the server: the 1518 (a file the network
  does not take), the 1509 with `data["max_files"]`, the 806 of an upload from another organization,
  and `files_urls` on what you send.
- `pv.messages.send()` no longer says that only Facebook and Instagram take one file: every network
  takes one.
- Error 1518 (a file the network does not take there) is a `MessagingError`. Before, it fell outside every
  family.

## [0.30.0] - 2026-12-22

The comment and message inboxes work on the free plan, with a monthly number of replies.

### Added

- `MonthlyReplies`, and `replies` next to `daily_upload` in the client and organization use (`get_use=True`,
  `pv.organizations.use()`) and in the dashboard's `PlanUse`: the replies sent from the inbox this month, comments
  and private messages together, and the limit. `limit` is `None` on the paid plans, which have none. Missing with a
  server older than December 2026.

### Changed

- Comments, messages and contacts no longer answer 516 on the free plan. There, X stays out of the inbox (516 with
  `data.social_network`), a reply past the month's limit answers 515 with `used`, `limit` and `resets_at` in `data`,
  and a message can only answer someone who wrote to that account first (516 with `data.reason`:
  `start_conversation` or `template`). Templates, and creating or updating a contact, still need a paid plan.
- WhatsApp and Google Business connect on the free plan.
- The docstrings of `comments`, `messages`, `contacts` and `MessagingError`, and the README, say so.

## [0.29.1] - 2026-12-21

### Changed

- The links to the API documentation point to its new address, <https://planvortex.com/en/docs>: guides, one page per
  endpoint and one per network, each with samples for this library. The old links redirect there.
- The comments on the types follow the current API reference. `apps` gives the number of apps each plan includes
  (1 on free, 2 on Basic, 5 on Pro and 10 on Custom) and errors 1308 and 546, and the ones about errors say which
  codes answer 401 and 429. No type and no method changes.

## [0.29.0] - 2026-12-17

When a paid plan ends the client moves to the free plan, and moving to a lower plan waits for the
renewal. The types now carry what that leaves behind.

### Added

- `paused` on `Account`: the account does not fit in the client's current plan. It stays connected
  and keeps its history, but it does not publish (`718`), is not measured and receives no comments
  or messages. It is not an `error_code`, so reconnecting does not help; moving to a plan with room
  brings it back.
- Four fields on the client's `actual_plan`: `cancel_at` (the subscription is cancelled and ends that
  day), `scheduled_change` (the plan it moves to at the next renewal, with its date and price),
  `downgraded_at` and `accounts_choice_pending` (there are more accounts than slots and nobody has
  chosen yet which ones stay active). All four are optional and only read: the plan is changed in
  the PlanVortex dashboard.

## [0.28.0] - 2026-12-17

No plan limits how much space files take up any more, so the storage limit leaves the types.

### Removed

- **Breaking, `space` is no longer in `PlanData`**: it is gone from `organizations.limits()`, from
  `plan_data`, from `actual_asigned` and from `limits` in `dashboard.use()`. A server from before
  this change still sends it; the current one does not, so `limits["space"]` raises a `KeyError`.
- **Breaking, `limit_bytes` is no longer in the `pool` of `UploadsSummary`**. `used_bytes` stays.
- **Breaking, `actual_plan` does not take `space`** when you create or update an organization. The
  type used to require it; the server ignores it, so nothing fails at run time, but a type checker
  asks you to delete it.

### Added

- `children_asigned` on `Organization` with `get_use=True`, and in `organizations.use()`: what the
  organizations below this one already have as a plan of their own. A plan smaller than that is
  rejected with `1400`, `1404`, `1407` or `1408`, and the figure comes in `error.data`.

### Changed

- `space` in `PlanUseData` (`actual_use` and `own_use`) is always there and is what the files take
  up, in **bytes**. It is information: there is no limit to compare it with.
- The server no longer answers `804`, `1306`, `1402` or `1403`. Their numbers are not reused and the
  error classes still cover them. What stops an upload is the daily limit, `815`.

## [0.27.0] - 2026-12-16

### Added

- **Filters for the file library.** `uploads.list()` and `uploads.iterate()` (`aiterate()` in the
  asynchronous client) take `file_type`, `q`, `older_than`, `before` (a `datetime` with a timezone or
  an ISO string), `unused`, `ai_generated`, `min_size` and `expires_within`, plus `scope`, `sort`
  and `order`. Each file says how many publications that have not gone out use it
  (`pending_publications`) and when it will be deleted if nobody uses it (`cleanup_date`).
- **`uploads.bulk_delete()`**: up to 500 files in one call, by `ids` or by `filter`. With `dry_run` it
  says what would be deleted without deleting anything. A file that a pending publication uses is
  never deleted: it comes back in `skipped` with code `808`. A filter whose value is `None` or blank
  raises a `TypeError` that names it, and no request leaves.
- **`uploads.summary()`**: the space used by the organization and by its pool, what expires in the
  next 7 days and what has been uploaded today.
- **`uploads.publications()`**: the publications that use a file and have not gone out yet.
- `organizations.use()` also returns `daily_upload`: what the client has uploaded today and its
  daily limit.
- `expired_files` on `Publication`: the files a draft or failed publication lost because they
  expired. It is not sent while there is any. Change its files or its text, or send
  `{"expired_files": None}` to publish it without them.
- New types `LibraryUpload`, `UploadsFilter`, `UploadScope`, `UploadSort`, `UploadPublication`,
  `UploadsSummary`, `DailyUpload`, `BulkDeleteInput` and `BulkDeleteResult`.

### Changed

- **Files that nobody uses expire**, on every plan: 30, 60 or 90 days after their last use. The ones
  in a scheduled publication are kept until it goes out.
- **Uploads have a daily limit per client**: 1 GB for each account of the plan, or 1 GB in total on
  the free plan. Past it they answer `815`, a `FileError` whose `retry_after` says how long until
  midnight. The package does not wait for it.
- The error classes cover the codes the API has added: `AuthError` up to 557, `AccountError` up to 718
  and the 2700s (connecting Discord), `FileError` up to 815 and `PlanLimitError` up to 1311.

### Fixed

- The documentation of `uploads.remove()` said that a file in use was kept and only taken out of the
  library. It is an `808`, with the publications that use it in `error.data["publications"]`, and
  `force` deletes it and takes it out of all of them.
- The documentation of `UploadUpdate` still said that leaving `cover_offset` out cleared it. Only what
  you send changes.

## [0.26.0] - 2026-12-14

### Added

- **The unit of every text limit**: `SocialLimits` gains `character_units` and `title_units`, one
  value per network, with the types `CharacterUnit` and `TitleUnit`. A number alone was not
  enough: X's 280 is a **weight** (`x_weighted`: every link counts 23 however long it is, and any
  emoji or Chinese, Japanese or Korean character counts 2), Bluesky and Threads count graphemes,
  Pinterest counts its title in code points, and everyone else counts UTF-16 code units, which is
  not what Python's `len()` returns. Count in that unit and you get the server's verdict before
  sending.

### Changed

- **X counts weight, not characters.** A 250-character post with an 80-character link weighs 274 and
  is now accepted; 141 kanji weigh 282 and are now rejected with `910`, which carries `characters`
  (the weight) and `max_characters` in `data`.

## [0.25.0] - 2026-12-07

### Added

- **`currency` on `ClientPlan`** (`"eur"` or `"usd"`): the currency the plan is charged in. Euros in
  the European Economic Area, dollars everywhere else. It is fixed when the subscription starts and
  cannot change while it lives. Clients from before dollar pricing read `"eur"`.

### Changed

- **Product catalogues are Facebook only.** Instagram reports `products: false` in the social
  capabilities, and the product routes answer `2003` for an Instagram account: read its catalogue
  through the brand's Facebook page. A Facebook page that is not in a Meta business portfolio
  answers `2001`, because the catalogues belong to the business, and anything else Meta rejects
  is a `2002` with Meta's message in `data`. All three are a `ProductError`.

## [0.24.0] - 2026-12-01

### Added

- **Declare that a file is made or edited with AI.** `uploads.create()` takes `ai_generated` and
  `ai_tool`, `uploads.update()` marks and unmarks a file already uploaded
  (`{"ai_generated": True}`), and `uploads.import_files()` takes them for the whole batch or per
  file. TikTok receives the mark as `is_aigc`. Leave `ai_generated` out and the file decides: one
  whose C2PA manifest or IPTC metadata says it was generated or edited with AI is stored marked.
- `AiImageOrigin` has `source` (`planvortex`, `user` or `detected`), `tool`, `found_in`,
  `digital_source_type` and `marked_at`. `provider`, `model` and `generated_at` are only set on
  what the PlanVortex planner generated, which cannot be unmarked (error `811`, a `FileError`).

### Changed

- With `uploads.update()`, the server now only changes `cover_offset` when you send it. It used to
  be written every time, so leaving it out cleared it.
- `FileError` covers 800-812.

## [0.23.0] - 2026-11-28

### Added

- **`publication_published` and `publication_failed` webhooks**, typed as `PublicationChange` and
  narrowed with `is_publication_change()`. They arrive when a publication finishes: published on
  the spot, scheduled or retried. `external_identifier` is set when it went out, `error` when it
  failed.
- **`is_test_change()`** and `test` on every change: a test sent from «Test webhook» in the
  dashboard carries `test: True` (and the `x-planvortex-test: 1` header). It is signed like a real
  event, so `handle_webhook_request` verifies it the same way.

### Changed

- `comments` now also arrives for YouTube, LinkedIn, X, Discord, Bluesky, Threads and Google
  Business, when PlanVortex reads them. No code change is needed to receive them.

## [0.22.0] - 2026-11-25

### Added

- **Discord: what people tell the brand in the channel itself** reaches the comment inbox: replies
  to your posts and mentions of your bot, read every five minutes. Those comments hang off the
  channel (`publication_external_id` is the channel id), so the live thread is
  `comments.thread_by_account()`, and `id_publication`, when present, is the post they answer.
  Replying posts in the channel and mentions whoever wrote, and nobody else is notified.
- **`accounts.update()` takes `comments_settings`** (`{"all_channel_messages": bool}`, typed as
  `AccountCommentsSettings`), and `Account` has it. Discord only: `True` brings in every message
  people write in the channel, for a support or questions channel. Any other network ignores it.

## [0.21.0] - 2026-11-20

### Added

- **`messages.mark_conversation_read()`**: marks a conversation as read in PlanVortex **and on the
  network, so the contact sees it** (blue ticks on WhatsApp, "Seen" on Messenger and Instagram, read
  in the Bluesky app). It returns `{"success": True, "network_read": bool}`, typed as
  `ConversationRead`: `network_read` is `False` when the network has no read receipts, when it
  refused (calling again retries) or on WhatsApp when the contact's latest message is more than 30
  days old. Calling it again is free once the network has it. Needs `messages:read` and a paid
  plan, like reading.
- **TikTok comments.** `"tiktok"` is now in `CommentNetwork` and `COMMENT_NETWORKS`, so the whole
  `comments` resource works on a TikTok account, and `comments.actions_for("tiktok")` answers
  `{"reply": True, "hide": True, "delete_own": True, "delete_others": False}` (somebody else's
  comment can be hidden, not deleted). Comments are turned on **per account, from the PlanVortex
  dashboard**: it is a second authorization of the same account on TikTok (personal and Business
  accounts alike), and the API cannot complete it because TikTok sends that authorization back
  to the dashboard. Until
  then the account raises error 2600, and `accounts.list(..., capability="comments")` leaves it
  out. The new `extra_data["tiktok_business"]` of an account says whether they are on
  (`comments`) and carries `error_code` 2804 when they have to be turned on again (publishing is
  not affected). A TikTok comment's `external_id` is `{video_id}/{comment_id}`; treat it as
  opaque.

### Changed

- **Reading a conversation with `messages.list()` no longer tells the contact anything**, and it
  never did: it marks the thread read in PlanVortex only. That is now said in the docs, next to the
  new method. What changed on the server is that **replying with `messages.send()` marks the
  contact's messages as read on the network** just before sending; if that fails, the message is
  sent anyway.
- **Hiding or showing one of your own comments raises error 2603** on every network, before
  anything is sent: hiding is for what others write, and your own is deleted instead. On TikTok,
  showing a comment that TikTok's moderation keeps hidden raises 2809 instead of reporting a
  success.
- **Error codes 2800-2899 (TikTok comments) raise `PublicationError`**, like the other comment
  errors, instead of the base `PlanVortexError`.

## [0.20.0] - 2026-11-17

### Added

- **`own_use` on an organization** (with `get_use=True`, in `organizations.get()`, `children()` and
  `clients.organizations()`): what that organization uses on its own, without the folders it shares
  a plan with. `actual_use` is still the figure of the whole pool it draws from, the one the server
  checks before letting one more account in, so every organization in a pool shows the same
  `actual_use`. Adding up the `own_use` of the organizations in a pool gives its `actual_use`.
  `organizations.use()` now returns it too (`OrganizationUse.own_use`). Absent from a server older
  than November 2026.
- **`pool_use` on a client** (with `get_use=True`): what the client's shared pool is using, that
  is, the organizations without a plan of their own that draw straight from the client. With
  `actual_asigned` and `actual_plan["plan_data"]` it splits the plan in three: used by the shared
  pool, free in the shared pool (`plan_data` minus `actual_asigned` minus `pool_use`) and handed out
  to organizations with a plan of their own.
- The regenerated models also carry `Message.delivery_status` (`"sent"`, `"delivered"`, `"read"`
  or `"failed"`), how far a message we sent got, like the ticks in WhatsApp (typing only: the field
  already came back from the API).

### Changed

- **A client's `actual_use` now counts every organization of the client**, which is the figure
  billing charges for. It used to count only the shared pool, so it did not match the accounts on
  the invoice as soon as an organization had a plan of its own. What it counted before is now
  `pool_use`. This is a server change: an organization's `actual_use` keeps its meaning.
- Users in a client's or an organization's consumption are now counted as people: someone with a
  role in three organizations used to count three times.
- On the free plan `google_business` joins `whatsapp` as a network that needs a paid plan: it is
  left out of the connect links, a temporal connect token asked for it answers error 516 and so
  does enabling a new account, because reviews are behind a paid plan. An organization that
  already has an active one can still reconnect it. This is a server change; only the
  descriptions of the regenerated types say so.

## [0.19.0] - 2026-11-13

### Added

- **`statistics` in `catalog.social_capabilities()`.** `True` when PlanVortex reads any metric
  of that network: every network but `whatsapp` today. Use it to decide which accounts to offer on
  a statistics screen instead of finding out from an empty series, or ask the server directly with
  `accounts.list(org, capability="statistics")`.
- The regenerated models also carry `Message.reactions`, the emoji reactions a message has on
  WhatsApp, Instagram, Messenger and Bluesky (typing only: the field already came back from the API).
- **`user_id` on `SocialIdentifier` (WhatsApp).** The person's business-scoped user id at Meta
  (BSUID), such as `ES.13491208655302741918`. Since 2026 Meta may leave the phone number out for
  people who use a WhatsApp username and have not dealt with that business number by phone in the
  last 30 days. For them the WhatsApp `external_identifier` **is the BSUID, not a phone number**: it
  has a country code and a dot in front, so don't show it or dial it as one. You can still write to
  them, and when their number arrives later the same contact gets it, with the same `_id` and
  messages.
- The regenerated models also carry two things the API added to the spec: the `playable` query
  parameter on the file downloads (`download_file()` does not take it yet) and the per-account
  `accounts` list in the `unread_messages` response (`unread_count()` still returns the total).

### Fixed

- **Error 1517 is a `MessagingError`.** It is an audio or a video that could not be converted with
  `playable`; the original file is still there without the parameter. It was above the top of the
  messaging range and arrived as the base error.

## [0.18.0] - 2026-11-10

### Added

- **`pv.messages.download_file()` and `pv.comments.download_file()`.** The files that arrive from
  the network (a photo, a voice note or a document in a private message; a photo, a GIF or a sticker
  in a comment) are not stored by PlanVortex: `files_urls` says where each one is, and these two ask
  PlanVortex to fetch it from the network right then. They return a `DownloadedFile` with the
  `data` bytes, the real `content_type`, the `file_name` when there is one and the `disposition`.
  Every WhatsApp file needs them (none has a `url`, photos and videos included), as do Telegram
  files, LinkedIn images and Bluesky videos. Both exist in the async and the sync client.
- **`files_urls` on comments**: a comment that is only a photo is no longer an empty row. Facebook,
  Threads, LinkedIn, X, Bluesky, Discord and Telegram give them, and on Google Business they are the
  photos and videos of a review; on Instagram and YouTube the list is always empty.

### Fixed

- **Errors 1515 and 1516 are `MessagingError`.** They are the files: 1515 is the network no longer
  having one (on a comment too), 1516 a message with no file at that position.

- **Errors 1513 and 1514 are `MessagingError`.** They are the WhatsApp message templates: 1513 is a
  template PlanVortex refuses before sending it to WhatsApp because WhatsApp would reject its format
  (`data.field` and `data.reason` say which rule, such as `missing_examples`), and 1514 is WhatsApp
  refusing it when it is created (`data.code`, `data.subcode` and `data.message` are WhatsApp’s). Both
  were above the top of the messaging range and arrived as the base error.

## [0.17.0] - 2026-10-28

### Added

- **`message_echoes` webhook event (WhatsApp).** When a WhatsApp number is also used in the
  WhatsApp Business app on a phone, what the business sends from the app arrives as
  `field: "message_echoes"`, with the message in `messageObj` as one of **ours**: `contact_id` is
  the person it was sent to and `from_contact_id` is absent. New type `MessageEchoChange` and
  predicate `is_message_echo_change()`. It is deliberately **not** part of `is_message_change()`: a
  bot that answers every incoming message must not answer the business itself. Store it, do not
  reply.
- **`edit_date` and `deleted_date` on messages.** A contact edited or deleted the message on
  WhatsApp. An edited message already carries the new text; a deleted one has no text and no files.
  No webhook event is sent for either: the message itself changes.
- **`unsupported_message`** in the message types: a WhatsApp message the API cannot show (a voice
  note, a document, a sticker, or a type WhatsApp does not let the API read). It only ever arrives,
  keeps the caption as `text` when there is one, and sending one is refused.

## [0.16.1] - 2026-10-25

### Changed

- The README has a **Guides** section with the longer write-ups on planvortex.com: publishing to
  social media from Python, why a Meta access token lasts 60 days and how to refresh it, character
  limits across social APIs, what posting on X costs, and LinkedIn API access. No code changed.

## [0.16.0] - 2026-10-15

### Added

- **`accounts.publish_settings()`**: what an account allows when publishing, read from the network
  right now. Today only TikTok (`publish_settings` in `catalog.social_capabilities()`; anywhere
  else it raises error 2508). It returns the creator's nickname, the `visibility` values the
  account allows now, the interactions the creator switched off in the app, the longest video it
  can post and whether TikTok will take a post from it right now. TikTok's content sharing
  guidelines ask any app that posts to show these before posting, with no privacy chosen in
  advance: read it every time your compose screen opens. The result is typed as `PublishSettings`.
- **TikTok fields on publications.** `visibility` now also takes `friends` and `followers` (TikTok
  only), and `PublicationInput` and `Publication` gain `interactions` (`comments`, `duet`,
  `stitch`: what the audience can do) and `commercial_content` (`your_brand`, `branded_content`).
  A paid partnership cannot be private (error 2504); values that are not booleans are 2502 and
  2503. When the publication goes out, a visibility the account no longer allows is 2505, a video
  longer than the account can post is 2506, and a creator TikTok will not take a post from right
  now is 2507. All of them land in `publication_errors`.
- `SocialCapabilities` gains `interactions`, `commercial_content` and `publish_settings`.
- Errors 2500-2599 now belong to the `publication` family (`PublicationError`), like 2600. Only
  2508 is raised; the rest travel in `publication_errors`.

## [0.15.0] - 2026-10-14

### Added

- **`billing_interval` on `ClientPlan`** (`"month"` or `"year"`): how often the plan is billed. A
  yearly plan costs ten monthly fees, paid up front, and its resources are still counted per
  calendar month, AI and X credits included. Clients from before yearly billing read `"month"`.

## [0.14.0] - 2026-10-07

### Added

- **LinkedIn personal profiles.** Connecting LinkedIn now returns the personal profile of whoever
  authorizes as well as the pages they manage, and the profile can be enabled like any other
  account. It publishes in that person's name and has statistics, but **no comment inbox**:
  LinkedIn does not let any app read the comments on a member's posts, so every `comments` call on
  a profile raises error 2600. `Account` now types `extra_data["is_personal_profile"]` (`True` on
  the profile, `False` on a page, absent on pages connected before profiles existed), and
  `accounts.list(..., capability="comments")` leaves profiles out.
- **`visibility` and `made_for_kids` on publications**, today on YouTube only: who can see the
  video when it goes out (`public`, `unlisted` or `private`; absent is `public`) and whether it
  is made for kids (COPPA; absent is `false`). Both are typed on `PublicationInput` and on
  `Publication`. They are the user's choice, so ask them if your software publishes for someone. A
  value the network does not take does not fail the request: the publication is created in
  `withErrors` with code 2500 (visibility) or 2501 (not a boolean). On every other network the
  fields are deleted on save; ask `catalog.social_capabilities()` for `visibility` and
  `made_for_kids` rather than checking for YouTube.
- **`publication_warnings` on `Publication`**: what still has to be done by hand on the network
  for a publication that did go out. Same shape as `publication_errors`, but it is not a failure:
  the publication stays `sended` and **must not be retried**, or it goes out twice. Today the only
  code is 2400: YouTube accepted the video but left it as a draft or private, and `data.studio_url`
  is the YouTube Studio page where it is finished.
- Error 2600 is raised as a `PublicationError`, the same class as 945 ("this network has no
  comments"), of which it is the per-account version. It used to fall back to the base class.

## [0.13.0] - 2026-10-03

### Added

- **Two webhook events for AI plans: `ai_plan_generated` and `ai_plan_failed`**, typed as
  `AiPlanChange` (with `AiPlanFailure` for its `error`) and narrowed with `is_ai_plan_change` in
  `planvortex.webhooks`. When a plan finishes, your app's `webhook_url` now hears about it, so you
  no longer have to poll `pv.ai_plans.get` every few seconds. The change carries ids and numbers
  only (`id_ai_plan`, `state`, `template`, `total_publications`, `credits_spent`, how many
  `warnings`, and `error` with its `code` and `message` on a failure), never the prompt or the
  generated text: read the plan once when it arrives. Each plan sends one of the two, never a
  `failed` followed by a `generated`. Deliveries are not retried, so keep polling as the fallback
  if your endpoint can be down.

- **`pending_publish` on `Publication`**, with the `PublicationPending` type to name it. An
  Instagram video that Meta takes more than ~30 seconds to process now comes back in state
  `publishing` with this object, and PlanVortex keeps asking Instagram in the background for up to
  10 minutes. **Wait and read the publication again after `next_check`; do not retry it or create
  it again**, or the video goes out twice. While it is present the publication cannot be updated
  (error 921). It is read-only: nothing new to send.

### Changed

- The reference no longer says that an X publication left without credits (940) fires your app's
  webhook. It never did: no webhook announces publications, so read the publication to find out.
- `publication_errors` documents two new Instagram codes: **998** (Meta rejected the file, so
  retrying it unchanged fails the same way) and **999** (Meta ran out of time, and a retry usually
  works).

## [0.12.0] - 2026-10-02

**Your app can show its own account picker.** Until now the person connecting a social account
always went through PlanVortex's screen to choose which accounts to enable; with
`account_selection="integrator"` that screen is yours. It also brings what the AI planner marks
as generated (`ai_generated`), WhatsApp template variables and Threads' reply control. Nothing was
removed and no signature moved: upgrading from `0.11.0` needs no changes, and `MIGRATION.md` gains
no entry.

### Added

- **Your own account picker.** `organizations.create_connect_token(..., account_selection="integrator")` makes the screen where the person picks which
  accounts to enable yours. The `url` that comes back is the network's own authorization page,
  and the person lands on your `redirect_uri` with `?connect_session=…&social_network=…` without
  seeing anything of PlanVortex. Read what they authorized with `accounts.get_connect_session()` and
  enable the ones they pick with `accounts.confirm_connect_session()`. It needs `social_network` and
  `redirect_uri` (error 549), Telegram cannot use it (550), and confirming is all or nothing: 706
  with `{limit, used, requested}` and none enabled. The new codes 549-554 are `auth` errors.
- **`ai_generated` on `Upload` and on `Publication`**, with the `AiImageOrigin` and
  `PublicationAiGenerated` types in `planvortex.types` to name them. Both are `NotRequired` and
  read-only: nothing new to send.
  - An upload carries it **only when a model generated the image**: the provider, the model, the
    date and the AI plan that asked for it. A photo you uploaded, a product photo from a connected
    shop or an imported image never does.
  - A publication says whether its `text` came from the AI planner (set when the draft is created,
    and it stays even if the text is rewritten) and whether any of its files is an AI `image`
    (recomputed on every save, so swapping the generated image for your own photo turns it off).
    **Absent means nothing is AI**.
  - It is what you need to show your own AI label. Under Article 50(4) of the EU AI Act, telling
    the audience that an image which could pass for real was generated with AI is the job of
    whoever publishes it. The mark inside the file (C2PA, IPTC and SynthID with the default model)
    is PlanVortex's part; the C2PA signature does not survive a crop, the IPTC marker does.
- **WhatsApp template variables**: `message_options["template_parameters"]` on a
  `template_message`, in order (the first fills `{{1}}`). Without them WhatsApp rejects a template
  whose body has variables. An empty value, or one with line breaks, tabs or more than four spaces
  in a row, is error 1511 with `data["index"]` pointing at it. `messages.send` shows a full example.
- **`reply_control` on `PublicationInput`**: who can reply to the publication (`everyone`,
  `followers_only`, `accounts_you_follow`, `mentioned_only`). Only Threads uses it today
  (`reply_control: true` in `catalog.social_capabilities()`); every other network deletes the field
  on save. The spec already declared it and the hand-written body had fallen behind.

### Fixed

- **The README no longer suggests building your own network buttons from `connect_links` with the
  bare token.** The network sends the person back to PlanVortex, and that return only finds the
  token when they came in through the token's `url`: without it they ended up on the PlanVortex
  sign-in page. Your own buttons are one token per network, each one redirecting to its `url`.

## [0.11.0] - 2026-09-29

A connected **WooCommerce store** becomes a source for the AI planner: the `from_catalog` template
can now write a week of posts from the store's real products (name, description, price, picture and
the link to its page), not only from a Meta catalogue. Nothing was removed and no signature moved:
upgrading from `0.10.0` needs no changes, and `MIGRATION.md` gains no entry.

### Added

- **`pv.integrations.products(id_organization, id_integration, cursor=, search=, limit=)`**, over
  `GET /organizations/{id}/integrations/{id}/products`: one page of a connected store's catalogue,
  to choose the products of a plan. Also on the synchronous client. Four things about it are not
  obvious, and all four are in its docstring:
  - **It pages by an opaque cursor**, not by number: send `next_cursor` back as `cursor` exactly as
    it came. There is no `iterate_products` on purpose: every page is a live request to the
    client's own hosting, and finding three products among ten thousand is what `search` is for.
  - **Out-of-stock products come back with `available: False`**: show them, but do not let them be
    chosen, or the plan is refused with 2112.
  - **`price` is text to copy verbatim**, as the store displays it (tax, symbol, range). Absent
    means no price.
  - A store that rejects its key (2211) is marked until it is reconnected; a firewall (2212) or a
    store that does not answer (2213) is not.
- **`url=` and `id_integration=` on `integrations.connect_link`.** The store's approval button: the
  link points at the store's own WordPress, so it needs its address, and `id_integration`
  reconnects a store instead of adding one. After approving, the user comes back with an
  `id_integration`: **read that integration instead of trusting `success`** (2219 means the key is
  still being checked).
- **`"provider": "woocommerce"` in `integrations.connect`**, with a read-only key created by hand
  (`url`, `consumer_key`, `consumer_secret`). It is the way when the store uses plain permalinks and
  the button cannot work (2216).
- **`source["id_integration_catalog"]`** on `ai_plans.create`: the store a `from_catalog` plan
  reads from, exclusive with `id_account_catalog` (both at once is a 2112). The stored products gain
  `permalink`, the product's page, which the texts use where a link can be clicked and where a
  Pinterest pin leads unless the plan has its own `options["link"]`.
- **`unsupported_networks`** on `PlannerTemplate`: the networks whose accounts a plan of that
  template cannot carry. A plan with one is refused with **2120** before anything is read or
  charged; today that is YouTube on `from_images` and `from_catalog`.
- On `IntegrationProvider`, the gates `connect_link`, `connect_link_fields` and `catalog`. **Having a
  link is not being OAuth**: branch on these, never on the provider's name.
- Types `IntegrationCatalogProduct`, `IntegrationCatalogPage`, `IntegrationConfig`,
  `IntegrationFormField` and `WooCommerceConnectRequest`; `"woocommerce"` in
  `INTEGRATION_PROVIDERS`.

### Changed

- **`Integration["config"]` is typed as `IntegrationConfig`**, which adds the store's keys to the
  feed's: `api_base`, `auth_mode`, `key_ending`, `currency` and `tax_location_missing`. Two of them
  have to be shown, not just stored. `key_ending` is how the user finds the key to delete in their
  WordPress after disconnecting, because **WooCommerce does not let an app revoke its own key**; and
  `tax_location_missing: True` means the store's API gives prices without tax labelled as tax
  included, so its taxable products come without a price until the store's setting is fixed and it
  is reconnected. `RssConfig` stays what an `update` takes, and a store's `config` cannot be edited
  at all (2220).
- A form field can now be of type `secret` (WooCommerce's consumer secret): mask it, never prefill
  it, and mark it as a new password so the browser does not fill it with the user's own.

## [0.10.0] - 2026-09-24

Pinterest, the fourteenth network, reaches the package — and it is the first one where choosing
the account does not choose where the publication comes out. **A pin goes to a board**, and that is
a field no other network has. Nothing was removed and no signature moved: upgrading from `0.9.0`
needs no changes, and `MIGRATION.md` gains no entry. The new fields are optional for the other
thirteen networks.

**`PublishableNetwork` is a closed `Literal` written by hand, and it went red on regeneration** —
which is how it is meant to find out. Pinterest is also the first network that enters
`PUBLISHABLE_NETWORKS` and **not** `COMMENT_NETWORKS`, so it is the first real proof that the two
lists are independent.

### Added

- **`pv.accounts.destinations(id_organization, id_account)`** and
  **`pv.accounts.destination(id_organization, id_account, id_destination)`**, over
  `GET /organizations/{id}/accounts/{id}/destinations[/{id}]`: an account's Pinterest boards, and
  one board with its sections. Every other network answers 992 — the account itself is where its
  publications go. Both take `refresh=True` to skip the server's short cache, for a board created
  a moment ago; not on every call, because all of PlanVortex's Pinterest traffic leaves through one
  application. Also on the synchronous client.
- **`"pinterest"` in `PublishableNetwork` and `PUBLISHABLE_NETWORKS`**, and **`destination` and
  `link` on `PublicationInput`.** On Pinterest the board is **required**, and leaving it out does
  not raise: the publication is created in `withErrors` with code 987 and is never attempted.
  `destination["id"]` is **always a string** — Pinterest's ids are long integers. `link` is where
  the pin takes whoever clicks it: it goes in its own field, not inside `text`. On every other
  network both fields are deleted on save. Ask `destinations` and `link` in
  `catalog.social_capabilities()` rather than keeping a list of which network has which.
- **`destinations` on `AiPlanCreateRequest` and `AiPlan`, and `options["link"]`.** A plan with a
  Pinterest account needs that account's board, one entry per account; without it
  `ai_plans.create` raises **2118**, listing every account that fails. A plan that would leave pins
  without an image is refused with **2119** before a single credit is spent, and an image that
  fails halfway through the generation shows up as a **922** in `warnings`, with the publication
  that was left without it.
- Types `Destination`, `PublicationDestination` and `AiPlanDestination`.

### Fixed

- **Pinterest's error codes (987-996) arrived outside every family**, the third time a network's
  codes were born above the ceiling of the publications range (after 978 and 980). They are now
  `PublicationError`. The one that matters most is **991**: Pinterest throttling the application,
  sent as HTTP 429 with `Retry-After` — the answer is to wait, and `error.retry_after` says how long.
- **547, 548 and 716 were unclassified too.** 547 (a client app's identifier cannot change) and
  548 (rotating the secret failed, the method that came with `0.9.0`) are now `AuthError`, and 716
  (another process is renewing the Bluesky session; retry) is `AccountError`.
- A test now checks that **every** error code named in the specification's error tables falls into
  some family, so the next network cannot repeat this without the build going red.
- The prose that counts networks said "nine of the eleven" and "eleven and not twelve" in places;
  it now says fourteen, thirteen of which publish.

## [0.9.0] - 2026-09-17

**Which AI plan worked?** The server can now answer it, and so can this package:
`ai_plans.results()` returns what every plan achieved with what it published, the aggregate per
template and the total.

Nothing was removed and no signature moved: upgrading from `0.8.0` needs no changes, and
`MIGRATION.md` gains no entry.

### Added

- **`pv.ai_plans.results(id_client, id_organization, ...)`**, over
  `GET /clients/{id}/organizations/{id}/ai_plans/results`, in both clients. Four things about it
  are not obvious, and all four are in its docstring:
  - **The range filters on the plan's week** (`week_start`), not on when it was created. A plan
    created today for next week has published nothing yet.
  - **The ranking is interactions per _measured_ publication**, not the total — the total rewards
    the plan with seven accounts even when each post does half as well — and only plans with
    `ranked: True` (at least three measured publications, or all of them) compete in it.
  - **`social_network` recomputes every plan with only its publications on those networks**,
    which is what makes plans on different networks comparable. With that filter
    `credits_per_engagement` is absent: the cost belongs to the whole plan.
  - **It is not a `Page`.** Besides the page it carries `totals` and `by_template`, which do not
    depend on the page, so it comes back whole.
  - **Being first is not being good.** Every plan, group and the dashboard block carry
    `engagement_vs_average`: the plan's interactions per post over what your usual posts get on the
    same networks (`expected_engagement_per_publication`), where **1 is your average**. The ranking
    still orders by interactions per post, so the first plan can be below 1.
- Types `AiPlanResult`, `AiPlanResults`, `AiPlanResultsGroup`, `AiPlanResultsTemplateGroup` and
  the closed `AiPlanResultsSort`.
- **`Dashboard["ai_plan_results"]`** and its `available_blocks["ai_plan_results"]`: the three best
  plans of the range, for the home screen. It needs both `ai_plans:read` and
  `publication_stats:read`, and unlike `ai_plans.results()` it covers the organization **and its
  children**, so each row carries its `id_organization`.
- **`pv.apps.rotate_secret(id_client, id_app)`**, over `POST /clients/{id}/apps/{id}/secret`. The
  route reached the specification before this package, and regenerating the models is what turned
  `tests/test_route_coverage.py` red — which is the test doing its job. **The previous secret stops
  working the moment it answers, and the webhook signature changes with it.** Like `secret()`, it
  needs a user token.

## [0.8.0] - 2026-09-13

Slack, the thirteenth network, reaches the package — and here it arrives the way it should: **three
tests went red the moment the models were regenerated**, because `PublishableNetwork` is a closed
`Literal` written by hand. The Node package did not break at all, and that is worse: its
`SocialNetwork` is an open enumeration, so a missing network there costs autocompletion and
documentation with nothing to signal it.

Nothing was removed and no signature moved: upgrading from `0.7.0` needs no changes, and
`MIGRATION.md` gains no entry.

### Fixed

- **Slack's errors (980-986) were not `PublicationError`.** The publication family stopped at 979,
  so every one of them fell outside the table and arrived as a plain `PlanVortexError` — including
  **980, the commonest error on the whole network**: the PlanVortex app is not in the channel.
  Code that catches `PublicationError` to tell a fixable publication failure from anything else was
  told nothing. The range now reaches 986, both ends are pinned by a test, and the README's range
  table — which a test compares against the package — says so too.

### Added

- **`slack` in `PublishableNetwork`**, so it is in `PUBLISHABLE_NETWORKS` at runtime and
  `is_publishable_network("slack")` answers `True`. It is deliberately **not** in `CommentNetwork`
  nor in `ContactChannel`: Slack has neither a comment inbox nor direct messages, and putting it in
  either would promise a screen that does not exist. `SocialNetwork` picked it up on its own — it
  comes from the generated models.
- **A warning on `accounts.enable()`, because nothing else announces it.** On Slack that call is
  also what puts the app inside the channel. On a **public** channel it joins by itself; on a
  **private** one it cannot — Slack has no API for that — and somebody has to type
  `/invite @PlanVortex` in the channel. The call succeeds either way and the account stays
  connected: what fails is the first publication, with error 980. Say it before your user picks the
  channel.

### Changed

- The prose that counts networks, in the five places it had gone stale: the two union sizes
  (`PublishableNetwork` is now **twelve of the thirteen**), the bridge in `is_publishable_network`,
  `SOCIAL_NETWORKS` ("six to thirteen in two years"), `ContactChannel` — where `slack` joins
  `telegram` as a network that is **not** a channel, for the same reason: a bot cannot start a
  conversation with anybody — and the two examples, `connect.py` and `publish.py`.
## [0.7.0] - 2026-09-04

**Users are unlimited on every plan**, so the quota that said otherwise is gone from the types —
the same correction 0.6.0 made for publications, one axis later.

It is the second half of a change the server made on 03-09-2026: users stopped being something a
plan grants and became something you simply count. `PlanData["users"]` was a **required** key, so
mypy accepted `limits["users"]` and the call raised `KeyError` at runtime, which is the same
failure mode 0.6.0 describes for publications.

### Changed

- **BREAKING (types only): `PlanData["users"]` no longer exists.** The count moved to
  `PlanUseData` as an optional key — how many users have access right now, with no limit to
  compare it against, because there is none. Nothing changes on the wire.
- **The `/apps` operations no longer claim the Custom plan.** Their docstrings still said the API
  needed it. That stopped being true on 02-09-2026, and the docstrings come straight from the
  OpenAPI document, so they were repeating a copy of the spec that had not been rebuilt since.

### Removed

- **`PlanData["artificial_inteligence"]`, `PlanData["stats"]` and `PlanData["whatsapp"]`.**
  Three optional keys describing a plan model that no longer exists: statistics and WhatsApp are on
  every plan, and what gates AI is `ai_credits` — a plan with credits has AI, and Free has zero.

## [0.6.0] - 2026-09-03

**Publications are unlimited on every plan**, so the quota that said otherwise is gone from the
types.

It was never a number this package invented: `PlanData["publications"]` came from the spec, and the
server stopped charging for it on 02-09-2026. What stayed behind was worse than a wrong number — it
was a key mypy kept promising, so `limits["publications"]` type-checked and raised `KeyError` at
runtime.

### Changed

- **BREAKING (types only): `PlanData` no longer has a `publications` key.** The count moved to the
  new `PlanUseData`, which is what `actual_use` has always been in practice: the same shape as a
  plan plus `publications`, and `NotRequired` because a brand-new organization has spent nothing.
  Nothing changes on the wire.
- `OrganizationUse["actual_use"]` is a `PlanUseData`; `actual_asigned` stays a `PlanData`, which is
  the real asymmetry: what a child organization was handed cannot include a metric.
- The `publish` example prints publications as what they are — a monthly count with no ceiling —
  instead of `12 de 100`. What throttles publishing is rate (per hour and account, and the
  per-network daily caps in `GET /social_limits`), not the plan.
- **The `publication` error family now reaches 979, not 960.** Everything above the old ceiling was
  falling outside every range and arriving as a bare `PlanVortexError`: the Bluesky, Discord,
  Telegram and Threads codes (961-977) and, more to the point, the two rate brakes that replaced the
  monthly quota — **978** (publishing too fast on this account) and **979** (that network's daily
  cap). `except PublicationError` now catches them.

### Added

**The public API is on every plan now, the free one included** — it used to be a Custom-plan
feature — and the types follow the three things that came with opening it.

- `PlanData["apps"]`: how many apps the plan allows (1 on Free, 2 on Basic, 5 on Pro, 10 on Custom).
  Each app is a `client_id` with a secret, so each one is a key to the whole API. Unlike accounts,
  users or storage it is **not** split between organizations — an app belongs to the client.
- Three error codes, and the two ranges that were hiding them: **545** (the plan's API rate limit,
  which arrives as a `429` with `Retry-After`) and **546** (the account's email must be verified to
  create an app) are `AuthError`, so that range now runs to 546; **1308** (no more apps fit in this
  plan) is a `PlanLimitError`, so that one runs to 1308.

## [0.5.0] - 2026-09-02

**Threads is the twelfth network**, and the types now know it.

Nothing here removes anything: `SocialNetwork` gains a value, `PublishableNetwork` gains another,
and everything that type-checked before type-checks now. What was wrong until today was quieter than
an error — the committed copy of the spec predated Threads, so an account coming back from a real
API arrived with a `social_network` no `Literal` had ever heard of, and the prose still counted
eleven networks where the API had twelve.

### Changed

- The OpenAPI copy and the generated models are rebuilt from the published document, so `threads`
  is a `SocialNetwork`, a `CommentNetwork` and a publishable network.
- `PublishableNetwork` — hand-maintained, because generating it is not possible — includes
  `threads`: **eleven of the twelve** networks have a feed, and `google_business` is still the one
  that does not.
- The prose that counts networks: a connection link is a `redirect` on **ten of the twelve**, not
  nine of eleven. WhatsApp and Telegram are still the two that are not.

## [0.4.0] - 2026-08-31

An AI plan can now be **archived**, and deleting one finally means what people thought it meant.

The two look alike on a screen and have nothing in common underneath: archiving takes the plan out
of the listing and touches nothing else, while deleting takes the publications that had not gone out
with it. Almost every time someone reaches for "remove" they wanted the first one.

Upgrading from `0.3.0` needs no changes and `MIGRATION.md` gains no entry — everything added here is
additive. **Read the note on `remove()` anyway**: what it deletes changed in the server, so it has
been happening to your `0.3.0` calls for a while and the docs that shipped with them say otherwise.

### Added

- **`ai_plans.archive()` and `ai_plans.unarchive()`**, in both clients. Archiving is **visibility
  only**: the plan leaves the listing and moves to the archived one, no publication is touched —
  anything scheduled keeps publishing — no credits come back, nothing is cancelled. It therefore
  works in **any state**, `generating` included, and it is undone. On the object it is
  `archived_date`: a field, **not** a value of `state`, so reading the state to find out whether a
  plan is archived will never work. Absent means active, which is how every plan created before the
  field existed comes back.
- **`archived` on `ai_plans.list()` and `ai_plans.aiterate()`/`iterate()`.** `True` returns the
  archived plans instead of the active ones, never both at once. A `False` is not sent: the server
  switches the filter on with the literal `"true"`, so it would be noise — and it would suggest a
  third mode with both cupboards open that does not exist.

### Changed

- **`ai_plans.remove()` deletes the plan's publications that have not gone out yet**, not only the
  drafts: if the plan had already been validated, whatever was still scheduled goes too. This is a
  change **in the server**, so it reached your existing calls the day it shipped — before it, a
  validated plan you deleted kept publishing by itself the following week. Two states are
  deliberately left alone: the already published one, because deleting it here would not take it off
  the network and would only lose its history, and the one being published at that very moment.
  If you wanted the plan out of the way without losing anything, that is `archive()`.

## [0.3.0] - 2026-08-31

The AI planner stops being one thing. A plan can now be generated from **your own photos**, from an
**article**, from the **products of a connected catalogue** or as a **countdown towards a date**, and
the package publishes the catalogue that says what each of those accepts and what each of them
costs.

Everything here is additive: `template` and `source` are optional, and a plan created without them
is a `standard` one — exactly what every plan was before templates existed. Upgrading from `0.2.0`
needs no changes and `MIGRATION.md` gains no entry.

**The headline is a price, and it is worth saying out loud before your user creates the plan.**
Images are 94 % of what a plan costs. A template whose pictures come from the source generates none,
so the same week — 7 publications with a picture on each, one account — goes from **519 credits to
48**. That is not a rounding: it is the difference between a feature a customer uses once a month
and one they use every week.

### Added

- **`catalog.planner_templates()`**, in both clients and cached like the rest of the catalogue. It
  answers what a plan can be generated FROM and what each source allows: `allows_shared`,
  `allows_gallery`, `generates_images`, the `regenerate` matrix, `orchestration_cost` and
  `orchestration_cost_per_source_item`, `max_source_items`, and the `source_fields` the source step
  is made of. **Read it, do not copy it** — it is the one catalogue entry that carries prices, and a
  table written by hand in your interface would show a cost the server no longer charges. It is also
  the only route of the catalogue that **wraps its answer** (`{"templates": [...]}`), which is the
  kind of thing that fails without an error: iterating the envelope gives you the string
  `"templates"` and nothing complains.
- **`template` and `source` on `ai_plans.create()`**, with the five templates: `standard`,
  `from_images`, `from_text`, `from_catalog` and `campaign`. A template is the **source** of the
  content and not a different flow — publish days, language, tone, `shared` and the images stay
  cross-cutting options, and each template declares which of them it accepts. Sending one it does
  not accept is a 2106, not a silent ignore.
- **`PlannerTemplateName` and `PLANNER_TEMPLATES`**, plus `PlannerTemplate`,
  `PlannerTemplateField`, `PlannerTemplateFieldType`, `AiPlanSourceInput`,
  `AiPlanSourceImageInput`, `AiPlanSource`, `AiPlanSourceProduct` and `AiPlanNotice`. The
  `Literal` is **closed**, unlike the Node library's open enumeration and for the same reason the
  networks are closed here: a template you have not heard of should go red where you branch on it
  rather than slip through. `AiPlan` now carries `template` — always, a plan created before
  templates existed reads `standard` — and `source`.
- **Errors 2111 to 2117 arrive as `AiPlanError`**, with nothing registered to make them: they fall
  in the 2100-2199 range on their own, and there is now a test that says so rather than assuming it.
  They come back from `create()`, which is the part that surprises: **the source is validated when
  the plan is created, not when it is generated.** The article is downloaded, the catalogue is read
  live and the product pictures are copied inside that call, so a source that does not work fails
  while your user is still in front of it. What gets stored is a snapshot — a `retry` three days
  later does not depend on the article still being online or the product still being in the
  catalogue.

### Changed

- `ai_plans.regenerate` documents that **`"image"` depends on the plan's template**, not only on
  whether the plan allowed images. The template that did not generate the picture cannot regenerate
  it: read `regenerate["image"]` from the catalogue before you draw that button, because on
  `from_images` it charges 70 credits to replace the user's own photo with an invented one.
- `ai_plans.get` documents **`warnings`**, which is a notice on a plan that generated **fine** and
  not an error of the response — the place nobody looks. Today it carries one: **2117**, part of the
  source did not fit in the plan week. A plan is weekly and the source does not extend it, so twelve
  photos with six slots left publish six; `data` brings `{"source_items": ..., "capacity": ...}`,
  and the slots are your publish days times your accounts, so it can be said before creating the
  plan rather than after charging for it.
- Two traps are now written on the types that carry them, because neither has an error code and both
  fail silently. **`source["text"]` wins over `source["url"]`** when both arrive — pasting the
  article is what a user does when the download did not work, so re-downloading to ignore what they
  wrote would take away their only way out. And **`event_date` is a calendar day, `YYYY-MM-DD`**,
  never an ISO instant: it is read in the plan's timezone, and `2026-09-15T00:00:00Z` is the 14th in
  the afternoon in New York — a whole day off in a countdown, for half of America.
- `AiPlanSourceProduct["price"]` says why the price is **never converted**: it comes exactly as the
  network returned it, the same field is a number elsewhere in Meta's API, and dividing by 100 "just
  in case" is precisely how a 10 EUR product gets advertised at 0,10 EUR.
- The route census is **113 of 113**. The new one is `GET /planner_templates`.

## [0.2.0] - 2026-08-30

Telegram, the eleventh network, reaches the package. No endpoint was added and no signature moved:
what changes is what the types know — and unlike in the Node library, where an open enumeration
absorbs an unknown network in silence, here the closed `Literal`s go red until somebody looks. Which
is the point of them.

Upgrading from `0.1.0` needs no changes, and `MIGRATION.md` gains no entry.

### Added

- **A third authorization shape: `TelegramBotAuthorization`, with its predicate
  `is_telegram_bot_authorization`.** This is the part that is genuinely new contract rather than one
  more name in a list. Telegram is the one entry that carries a `link` and still is not somewhere to
  redirect: it opens a private chat with the PlanVortex bot, with no OAuth behind it — no consent
  screen, no `code`, no `redirect_uri` — and the account is born minutes later, when the person
  drops that bot into their channel. It is announced over the WebSocket and the `new_account`
  webhook, never as the answer to a call of yours, and `accounts.connect` cannot finish it: for
  `telegram` that endpoint always answers 700. The block carries `bot_username` (the bot's `@name`,
  without the at sign) and `add_to_group_link`, the second step, which turns comments on by adding
  the bot to the channel's linked discussion group. **Branch on `authorization["type"]`, never on
  whether `link` is empty** — that test was already wrong for WhatsApp and it is worse here, because
  a filled-in `link` makes it look like it worked.
- **`"telegram"` in `PublishableNetwork`** — the one hand-written union in `_shapes.py` — and
  therefore in `PUBLISHABLE_NETWORKS`, `COMMENT_NETWORKS` and `SOCIAL_NETWORKS`, which derive from
  their `Literal` and needed no edit. It is deliberately **not** in `CONTACT_CHANNELS`: Telegram has
  no direct messages, and putting it there would promise a chat inbox that does not exist. That the
  contact channels are now a proper subset of the networks, rather than all of them plus `email`, is
  written down in the test that used to assert the equality.
- **`PublicationStats.reactions` and `reactions_by_emoji`**, which are Telegram's only publication
  metric — and neither of them is asked for. `reactions` is the COMPLETE STATE and not an increment,
  so it goes down when somebody takes theirs back.
- **`Publication.extra_data`**, for what one network has to remember about one publication and that
  has no common field. Today only `telegram_message_ids` writes there: on Telegram an album is one
  publication that is several messages, `external_identifier` holds the first and the rest live
  here, because deleting the album means deleting all of them.

### Changed

- The network-counting prose, which had quietly stopped being true and that no test watches:
  `accounts.connect_links`, `SocialAuthorizationMethod`, `ConnectLink`, `PublishableNetwork` and
  `is_publishable_network` all said "nine of the ten" or "one of ten and one of nine".
- Two warnings about this network are now on the methods that would otherwise surprise you, because
  neither has an error code to announce it. **The comment inbox starts the day the channel was
  connected** — the Bot API cannot read the past, so `comments.list` has nothing earlier and never
  will, and `comments.thread`, which is a live read on every other network, is not live here at all.
  And **there are no impressions and no reach**: engagement is computed over followers, the only
  audience figure the Bot API publishes being the channel's member count.
- `catalog.social_limits` explains Telegram's **two numbers for the same field** — 4.096 characters
  while the publication is text only and 1.024 the moment it carries an image or a video, because
  then the text is a media caption. The counter switches when the file is attached, not when publish
  is pressed.
- `publications.remove` documents Telegram's **48-hour window** (error 966, with `published_date`
  and `max_hours` in `data`), which is a button to grey out rather than to offer and fail.
- `examples/connect.py` grows the third branch, and its `else` — the one that skips an authorization
  method this version does not know — is no longer hypothetical: `telegram_bot` was exactly that.

### Fixed

- The synchronous twin of `products.get` had been left behind by the previous release: its docstring
  still said the Node library documented that endpoint as broken. Regenerating `resources_sync`
  brings it back in line.

## [0.1.0] - 2026-08-28

The first release with code in it. Every documented endpoint of the PlanVortex API has a method -
**112 of the 112 operations** - in two clients that cannot drift apart, the types come from the same
OpenAPI document the API publishes, the three test layers are in place (the third against a real
PlanVortex) and the reference is published. It is a `0.x` on purpose: the shape of the client is
settled and pinned by tests, but nobody outside has used it yet, so a break before `1.0.0` is
possible and would arrive written down in `MIGRATION.md`.

The `0.0.1` already on PyPI carries no code. It was published on 2026-08-26 to reserve the name and
to prove the release pipeline before there was anything to lose.

### Added

- The **types**, generated from the OpenAPI document PlanVortex publishes and exposed with readable
  names in `planvortex.types`: `Publication`, `Account`, `Upload`, `Comment`, `Message`, `Contact`
  and the rest of the API's shapes, as `TypedDict`. The API's field names survive untranslated, so
  it is `publication["_id"]` and not `publication.id`.
- The value lists, at the package root and at runtime: `SOCIAL_NETWORKS`, `PUBLICATION_STATES`,
  `PUBLICATION_TYPES`, `COMMENT_NETWORKS`, `CONTACT_CHANNELS`, `MESSAGE_TYPES`,
  `INTEGRATION_PROVIDERS` and `AI_PLAN_STATES`. Each one is derived from the same `Literal` the type
  checker reads, so the two cannot disagree. **The lists grow**: a value you do not recognise is one
  this release had not heard of, not an error.
- Helpers for the fields the API returns in two shapes: `account_id()`, `account()`,
  `publication_id()`, `publication()`, `message_direction()`, `message_contact_id()`,
  `message_contact()`, `message_files()` and `message_file_ids()`. `id_account` arrives resolved in
  some operations and as a string in others, and these cover it without an `isinstance` in every
  call site.
- The asynchronous and synchronous cores: HTTP with timeouts, backoff and retry rules, the
  `client_credentials` token with its cache and its lock, the error hierarchy, and the query encoder
  with the camelCase map.
- **The two clients**, `PlanVortex` and `AsyncPlanVortex`, with **fourteen resources covering the
  whole public API**: `catalog`, `clients`, `organizations`, `accounts`, `uploads`, `publications`,
  `comments`, `messages`, `contacts`, `products`, `integrations`, `ai_plans`, `dashboard` and
  `apps` — **112 of the 112 operations** the specification documents, everything except the 19
  routes of roles and invitations, which are out of scope. The synchronous client is generated from
  the asynchronous one, so they cannot drift apart, and `scripts/route_coverage.py` walks the
  OpenAPI bundle on every test run so that "no route is missing" keeps being true.
- Three things that **used to be documented as broken and work now**, fixed in the server on
  2026-08-24 and exposed here for the first time: filtering contacts by `social_network`, asking for
  one product by `product_id` (`products.get()`, which also tolerates the single-object shape the
  network answers with), and `in_response_external_id` in `messages.send()`, which is what makes
  `comment_message` and `publication_message` reachable from the public API.
- `contacts.merge()`, which reads the contact before updating it so that its `extra_data` is not
  wiped: it is the one field the server overwrites with whatever the body carries.
- `organizations.users()`, the one read of the roles section the library covers, because a custom
  panel needs to paint the team.
- `Page(data, total)` for every listing, with the API's envelope already opened, plus `iterate()` /
  `aiterate()` to chain pages — with a page cap so that a server ignoring the `offset` fails instead
  of hanging the process.
- Uploading from a path, `bytes`, an open binary file or an iterable of `bytes`. A path is the one
  that neither goes through memory nor asks you to close anything. A body that cannot be rewound
  forbids the retry outright, because a second attempt over a spent stream uploads zero bytes.
- `publish_date` accepts a `datetime` and is serialized with its offset. A naive one raises instead
  of guessing: assuming UTC publishes at the wrong time for whoever is in Madrid, and assuming the
  process's zone does it for whoever is in Docker.
- `as_temporal_token()`, for the account-connection flow: an app cannot connect an account, so it
  issues a temporal token and hands it to the person who can.
- `is_publishable_network()`, a `TypeGuard` narrowing a network down to the **nine** that accept
  publications, and `PUBLISHABLE_NETWORKS` beside it. An account's `social_network` is one of ten
  and a publication's is one of nine — `google_business` receives reviews, not posts — so handing
  one to the other was a type error with no way out that did not throw away a real guarantee.
- **Five runnable examples**, each with a test of its own: `publish.py` (credentials to a scheduled
  publication), `schedule.py` (the calendar, moving a post, rescuing a failed one), `comments.py`
  (inbox, actions matrix, live thread and replying — read-only unless `PLANVORTEX_ALLOW_REPLY=1`),
  `webhooks.py` (a receiver with no dependencies, and a `--self-test` that signs a delivery to
  itself) and `connect.py` (the connection flow, and what the browser has to do).
- **The published reference**, generated with `pdoc` from the docstrings and deployed to GitHub
  Pages on every push to `main`: <https://taliasoftworks.github.io/PlanVortexPython/>.
- **`planvortex.webhooks`**, in a module of its own because whoever receives deliveries is rarely
  the process that publishes: `verify_webhook_signature()` over the **raw** body with a constant-time
  comparison, `parse_webhook_body()` (the body is an **array** of changes), and
  `handle_webhook_request()`, which does both and finds the signature header whatever your framework
  calls it. No framework middleware is shipped: the README carries the Flask, FastAPI and Django
  recipes, each with the one line that gives you the raw body.
- The webhook event types, split by `field` so they can be narrowed — `AccountStateChange`,
  `MessageChange`, `CommentChange` and `IntegrationErrorChange` — with the predicates
  `is_comment_change()` and friends, and `UnknownWebhookChange` for the events a future server sends
  and this release has never heard of. `WebhookSignatureError` and `WebhookBodyError` are
  `PlanVortexError` of family `webhook`.

- **The live test suite** (`tests/live/`), which talks to a real PlanVortex and is the only layer
  that can notice the *server* changing under the library: a renamed list envelope, an error code
  that moved, a tenth social network. It ships in the sdist like the rest of the tests. It is not in
  `uv run pytest` — it carries the `live` marker and is asked for with `uv run pytest -m live` — it
  skips itself whole without `.env.live`, and everything that writes is behind `LIVE_ALLOW_PUBLISH`,
  `LIVE_ALLOW_SOCIAL_PUBLISH` and `LIVE_ALLOW_PRODUCTION`. See `.env.live.example`.

### Changed

- `PublicationInput["publish_date"]` now **accepts a `datetime` in the type**, not only at runtime.
  The generated type said `str`, so the usage the library documents did not type-check. It is the
  one shape written by hand on top of the generated one, and it has a parity test against the
  specification that allows exactly that one difference.
- `examples/` is inside mypy's scope. It was the only code in the repository nobody checked, and
  the two failures it turned up were holes in the library, not in the examples.
- `typing-extensions` is now a dependency on **Python 3.10 only** (`python_version < "3.11"`), where
  `NotRequired` is not yet in `typing`. Nothing is installed from 3.11 upwards.
- The coverage floor is now enforced (`fail_under = 97`), measured over layers 1 and 2 — the ones
  CI runs.

## [0.0.1] - 2026-08-26

Placeholder release. It reserves the `planvortex` name on PyPI and proves the trusted-publishing
pipeline end to end before there is anything to lose. It contains no client.

[0.1.0]: https://github.com/taliasoftworks/PlanVortexPython/compare/v0.0.1...v0.1.0
[0.0.1]: https://github.com/taliasoftworks/PlanVortexPython/releases/tag/v0.0.1
