# planvortex

[![PyPI](https://img.shields.io/pypi/v/planvortex.svg?color=2036d8&label=pypi)](https://pypi.org/project/planvortex/)
[![python](https://img.shields.io/pypi/pyversions/planvortex.svg?color=2036d8)](https://pypi.org/project/planvortex/)
[![CI](https://github.com/taliasoftworks/PlanVortexPython/actions/workflows/ci.yml/badge.svg)](https://github.com/taliasoftworks/PlanVortexPython/actions/workflows/ci.yml)
[![license](https://img.shields.io/pypi/l/planvortex.svg?color=2036d8)](./LICENSE)

The official Python client for the [PlanVortex](https://planvortex.com) API — connect social
accounts, schedule and publish posts, read comments and messages, and pull stats, from Python.

```bash
pip install planvortex
```

- **Synchronous and asynchronous**, same surface: `PlanVortex` and `AsyncPlanVortex`.
- **Typed**, from the same OpenAPI specification the API publishes at
  <https://planvortex.com/openapi.json>. Returned shapes are `TypedDict`, so `_id` stays `_id`.
- **One runtime dependency**, `httpx2` — a different package from `httpx` classic, so it will not
  collide with whatever your project already uses.
- **Server-side.** The `client_credentials` flow needs your `client_secret`, which must never reach
  a browser. Connecting an account from one is what the [temporal connect token](#connecting-an-account)
  is for.
- Python 3.10 and newer.

**Reference:** <https://taliasoftworks.github.io/PlanVortexPython/> · **Guides and every endpoint of
the API:** [planvortex.com/en/docs](https://planvortex.com/en/docs)

## Authentication

Your credentials are a **client app**'s: you create one in the PlanVortex panel and it gives you a
`client_id` and a `client_secret`. They are read from the environment, so nothing is hardcoded:

```bash
export PLANVORTEX_CLIENT_ID=...
export PLANVORTEX_CLIENT_SECRET=...
# Only if you are not talking to production:
export PLANVORTEX_BASE_URL=http://localhost:3000/v1.0.0
```

```python
from planvortex import PlanVortex

pv = PlanVortex()  # from the environment
pv = PlanVortex(client_id="...", client_secret="...")  # or explicitly
```

The token is fetched on the first call, cached, and renewed before it expires — you never touch
`/oauth/token`. Use the client as a context manager (`with PlanVortex() as pv:`) so the connection
pool closes, and **keep one instance**: a new one per request throws away the cache and the pool.

An app sees **its own client** and that client's organizations, and nothing else.

## Publishing

```python
from datetime import datetime, timedelta, timezone

from planvortex import PlanVortex

pv = PlanVortex()

upload = pv.uploads.create(org_id, "./sourdough.jpg")
publication = pv.publications.create(
    org_id,
    account_id,
    {
        "social_network": "instagram",
        "text": "New oven, new loaves",
        "files": [upload["_id"]],
        "publish_date": datetime.now(timezone.utc) + timedelta(hours=1),
    },
)

# A publication that could not be built is NOT an exception: it comes back saved, in `withErrors`,
# with the reason inside. The content is validated against the network, and that is not a failure
# of your request.
if publication["state"] == "withErrors":
    for failure in publication["publication_errors"]:
        print(failure["code"], failure["message"])
```

`publish_date` takes a `datetime` as well as an ISO-8601 string, and **it has to carry a timezone**:
a naive one raises rather than being guessed at, because assuming UTC publishes at the wrong time
for whoever is in Madrid and assuming the process's zone does it for whoever is in Docker. With no
`publish_date` at all it goes out in that same request, and the answer already says whether it did.

A file can be a path, an open file, `bytes`, or a `(name, bytes)` pair. Per-network limits —
characters, images, video length, file size — come from `pv.catalog.social_limits()`, which is the
server's own copy: whoever enforces a limit is who gets to announce it.

Listing gives you a page, and there is a chaining iterator for when you want them all:

```python
page = pv.accounts.list(org_id, limit=50)
page.data, page.total

for publication in pv.publications.iterate(org_id, state=["ready"]):
    ...
```

The same code in async changes three things and no more — the class, an `await`, and `aiterate`:

```python
from planvortex import AsyncPlanVortex

async with AsyncPlanVortex() as pv:
    page = await pv.accounts.list(org_id, limit=50)
    async for publication in pv.publications.aiterate(org_id, state=["ready"]):
        ...
```

## The file library

Files do not stay forever. One that nobody uses is deleted 30, 60 or 90 days after its last use,
depending on the plan, and `cleanup_date` says when. Files in a scheduled publication have no date,
because they are kept until it goes out. So upload close to when you publish: an `_id` stored for
months may point to a file that is gone. A draft does not keep its files alive, and a publication
that lost one is not sent: it ends in `withErrors` with `2509`, and what it lost is in
`expired_files`.

```python
# What will be deleted in the next 7 days if nobody uses it
expiring = pv.uploads.list(org_id, expires_within=7, sort="cleanup_date")

# What the files take up, what is about to expire and what has been uploaded today
summary = pv.uploads.summary(org_id)
print(summary["pool"], summary["expiring_soon"], summary["daily_upload"])
```

The filters of `list` also choose what `bulk_delete` deletes. Deleted files cannot be recovered, so
run it with `dry_run` first: the answer is the same and nothing is deleted.

```python
from planvortex.types import UploadsFilter

# Videos uploaded more than 90 days ago that no pending publication uses
unused_videos: UploadsFilter = {"file_type": "video", "older_than": 90, "unused": True}

preview = pv.uploads.bulk_delete(org_id, {"filter": unused_videos, "dry_run": True})
print(len(preview["deleted"]), "videos,", preview["freed_bytes"], "bytes")

# One call deletes up to 500 files and says how many are left
while True:
    result = pv.uploads.bulk_delete(org_id, {"filter": unused_videos})
    if not result["remaining"] or not result["deleted"]:
        break
```

A file that a pending publication uses is never deleted in bulk: it comes back in `skipped` with
code `808`. To delete it anyway, `pv.uploads.remove(org_id, upload_id, force=True)` takes it out of
those publications too. And a filter whose value is `None` or empty, like
`{"file_type": "video", "older_than": days}` with `days` at `None`, raises a `TypeError` that names it,
and no request leaves.

No plan limits how much space your files take up. What has a limit is how much a client uploads in a
day: 1 GB for each account of its plan (1 GB in total on the free plan), shared by all its
organizations. Past it, an upload is a `FileError` with code `815` and `error.retry_after` says how many
seconds are left until it resets at midnight. Deleting files does not give it back.

## Connecting an account

Connecting is the one flow the library **cannot finish on its own**: it ends with a person pressing
"allow" on Instagram's page. What the library does is hand you a URL to send them to.

```python
connection = pv.organizations.create_connect_token(org_id, redirect_uri="https://your-app.example/done")
# connection["url"] is where the person goes: PlanVortex asks which network, runs the OAuth and
# shows them which accounts to enable. Never send them your client_secret.
```

Four things about that token, and each one bites separately: it lasts **fifteen minutes**, it is
**single-use**, it is tied to **one** organization, and it **cannot issue another one**. Saving it
for "next time" fails four different ways — issue a fresh one per connection, they are free.

**To show your own network buttons**, mint one token per button with `social_network=` and send the
person to its `url`. `accounts.connect_links()` tells you which networks can be connected right now,
but do not send the person to those links: the network returns them to PlanVortex, and that return
only finds the token when they came in through the token's `url`. When you list them, branch on
`link["authorization"]["type"]`, never on the `link`: WhatsApp's is the empty string, because its
sign-up is Meta's *Embedded Signup* popup and not an OAuth redirect.

Accounts come back **disabled** and take no plan slot until they are enabled, and one authorization
can leave several — a Facebook user with four pages is four of them.

### Your own account picker

With `account_selection="integrator"` the screen where the person picks which accounts to enable is
yours. The `url` is the network's own authorization page, and when the person finishes they land on
your `redirect_uri` with `?connect_session=…&social_network=…`, without seeing anything of
PlanVortex on the way:

```python
connection = pv.organizations.create_connect_token(
    org_id,
    social_network="facebook",  # required in this mode
    redirect_uri="https://your-app.example/pick",
    account_selection="integrator",
)
# Keep connection["connect_session"] with your user's session and send them to connection["url"].

# Later, on https://your-app.example/pick?connect_session=…&social_network=facebook
session = pv.accounts.get_connect_session(org_id, connect_session)
# Show session["accounts"]. accounts_limit - accounts_used more fit in the plan, and
# already_enabled marks a reconnection that takes no slot.
enabled = pv.accounts.confirm_connect_session(org_id, session["_id"], chosen_ids)
```

- **Compare the `connect_session` that comes back** with the one you kept, so a session somebody
  else started cannot land in your user's browser.
- **If an `error` comes back with it**, the connection did not finish: `access_denied` when the
  person cancelled, `no_accounts` when the network returned none, `connect_failed` with
  `error_code`. The session is still open and the same link can be tried again.
- **Confirming is all or nothing**: error 706 with `{limit, used, requested}` and none enabled.
- **Only the app that minted the token can read the session**, and it lives thirty minutes once the
  person is back (551 after that).
- **Telegram cannot use this mode** (error 550). On WhatsApp the `url` is still a PlanVortex page
  with one button, because Meta's popup only opens on our domain.

## Comments and messages

Both work on every plan. On the free one X stays out and replies have a monthly limit, comments and
messages together: `replies` in `pv.organizations.use(org_id)` says how many are left, and past it a
reply raises error 515 with `used`, `limit` and `resets_at` in `data`. A message there can only answer
someone who wrote to that account first, and templates need a paid plan.

```python
# The comments inbox comes out of PlanVortex's database: free, fast, and a photograph of the last
# time the network was read. The thread asks the network right then, and on X that costs credits.
for comment in pv.comments.iterate(org_id, unread=True, rating=[1, 2]):
    print(comment["rating"], comment["text"])

thread = pv.comments.thread(org_id, publication_id)
thread["credits_consumed"]  # real money on X, 0 everywhere else

# Before painting a button, ask what the network allows: they are not all the same.
if (pv.comments.actions_for("linkedin") or {}).get("hide"):
    ...
```

TikTok comments are turned on **per account, in the PlanVortex dashboard**: it is a second
authorization of the account (personal or Business) that TikTok sends back to the dashboard, so
the API cannot do it. Until then that account raises error 2600, and
`account["extra_data"]["tiktok_business"]["comments"]` says whether they are on.

A private message can carry a photo, a video or a PDF, and a reply to a comment an image or a video,
on the networks that take them: today Messenger, Instagram and WhatsApp in private, and Facebook,
Threads, LinkedIn, Bluesky, Discord, Telegram and X in replies. The file comes from the library, by its
id, or straight from disk, and then **it is not stored**: it goes to the network and is gone, although
it counts toward the day's upload limit (815). A PDF can only go that way, because the library does not
keep PDFs.

```python
# from disk, not stored
sent = pv.messages.send_file(org_id, account_id, contact_id, "./quote.pdf", text="Here is your quote")
sent["messages"]  # two on Messenger and Instagram: the text goes first, as a message of its own

# from the library
pv.comments.reply_with_file(org_id, comment_id, id_upload=upload_id, text="Here it is in blue")
```

What each network takes, by type and by weight, is in `pv.catalog.social_reply_attachments()`, under
`messages` and `comments`, and the server checks the file against it before anything is sent or
spent: a format or a weight that does not fit raises error 1518 with `data["reason"]`. On WhatsApp the
text is the caption; in a reply to a comment it is the caption too and can be left out everywhere but
LinkedIn (`text_required`).

A photo, a voice note or a document in a private message, and a photo or a sticker in a comment,
**are not stored by PlanVortex**: they stay on the network, and `files_urls` says where each one is.
When an entry has a `url`, load it directly. When it has none (every WhatsApp and Telegram file, a
LinkedIn image, a Bluesky video) or the `url` stopped loading, ask PlanVortex for it:

```python
file = pv.messages.download_file(org_id, account_id, message["_id"], 0)
# or: pv.comments.download_file(org_id, comment["_id"], 0)
print(file.content_type, file.file_name, len(file.data))
```

WhatsApp lets go of a file 7 days after it arrived; from then on the answer is error 1515. A
`disposition` of `"attachment"` is a document somebody outside the business sent: don't render it
inside your own pages.

Reading a conversation with `pv.messages.list()` marks it read **in PlanVortex only**: the contact
still sees their messages as unread. When a person has actually seen the conversation, tell the
network too, and the contact gets the blue ticks on WhatsApp or "Seen" on Messenger and Instagram.
Replying with `pv.messages.send()` does it on its own.

```python
result = pv.messages.mark_conversation_read(org_id, account_id, contact_id)
result["network_read"]  # False: no read receipts on that network, it refused, or it is too old
```

## AI plans, and what they are generated from

A plan is a **week** of drafts written by a model: you queue it, a job generates it, and what comes
out are ordinary publications in `draft` that you edit and validate. `template` says what the
content is generated FROM, and it is the only thing that changes between one plan and another —
publish days, language, tone and images stay cross-cutting options, and each template declares which
of them it accepts.

```python
# The list, the prices and the fields of the source step. Cached, like the rest of the catalogue.
templates = pv.catalog.planner_templates()

# A week written from the customer's own photos, in the order that tells the story.
queued = pv.ai_plans.create(
    client_id,
    org_id,
    {
        "prompt": "Our autumn menu",
        "accounts": [account_id],
        "template": "from_images",
        "source": {
            "images": [
                {"id_upload": first, "description": "Dough resting on the bench"},
                {"id_upload": second, "description": "The loaf coming out of the oven"},
            ]
        },
    },
)
queued["estimate"]["images_target"]  # 0 — the pictures come from the source
```

Four things worth knowing before you build the screen:

- **The template that does not generate images does not spend image credits, and images are 94 % of
  a plan.** The same week — 7 publications with a picture on each, one account — costs 519 credits
  as `standard` and **48** as `from_images`. Say it before the plan is created, not after it is
  charged.
- **`regenerate(..., "image")` is per template**, not just per plan: the one that did not generate
  the picture cannot regenerate it. Read `regenerate["image"]` from the catalogue before you draw
  the button — on `from_images` it would charge 70 credits to replace the user's own photo with an
  invented one.
- **The source is validated when the plan is CREATED**, not when it is generated: the article is
  downloaded, the catalogue is read live and the product pictures are copied inside that call. So a
  broken source fails while your user is still there — errors 2111 to 2116, all of them
  `AiPlanError` — and what gets stored is a snapshot: a `retry` three days later does not depend on
  the article still being online.
- **A plan is weekly and the source does not extend it.** Twelve photos with six slots left publish
  six, and the plan carries warning **2117** in `ai_plan["warnings"]` — a notice on a plan that
  generated fine, not an error. The slots are your publish days times your accounts, so you can say
  it in advance.

Do not hardcode the list, the costs or the field limits: `GET /planner_templates` publishes them
because the server is what charges them.

## Errors

Errors are classified by `code`, **never by the HTTP status** — every domain error in this API
travels with a 400. Each range has its own exception class, so you can catch a family without
memorising numbers:

| Codes | Family | Exception |
|---|---|---|
| 500-557 | `auth` | `AuthError` |
| 601-612 | `user` | `UserError` |
| 700-718, 2700-2799 | `account` | `AccountError` |
| 800-815 | `file` | `FileError` |
| 900-996, 2500-2599, 2600-2699, 2800-2899 | `publication` | `PublicationError` |
| 1000-1003 | `general` | `PlanVortexError` |
| 1100-1111 | `organization` | `OrganizationError` |
| 1200-1207 | `role` | `PlanVortexError` |
| 1300-1311, 1400-1408 | `plan_limit` | `PlanLimitError` |
| 1500-1518 | `messaging` | `MessagingError` |
| 1600-1601 | `contact` | `ContactError` |
| 1900-1906 | `payment` | `PlanVortexError` |
| 2000-2099 | `product` | `ProductError` |
| 2100-2199 | `ai_plan` | `AiPlanError` |
| 2200-2299 | `integration` | `IntegrationError` |

```python
from planvortex import PlanLimitError, PlanVortexError

try:
    ...
except PlanLimitError as error:
    ...  # not fixed by retrying: fixed by changing plan
except PlanVortexError as error:
    error.code, error.family, error.message, error.data, error.status
```

The runtime list is `PLANVORTEX_ERROR_RANGES`. Two more that are not the API's answer:
`PlanVortexConnectionError` (it never got there — retried already, on the methods where retrying is
safe) and `PlanVortexConfigError` (something is wrong on this side, like a missing `client_secret`).

## Webhooks

PlanVortex `POST`s to your app when something happens: an account changed state, a message or a
comment came in, an integration stopped working. Two things trip up everybody, so they go first.

**The body is an array of changes**, not an object. And **the signature is computed over the raw
body** — if your framework already parsed the JSON and you serialise it again, the bytes are not the
same ones and the signature never matches. The line that gives you the raw body is the only line of
the recipe that changes:

```python
# Flask
import os

from flask import request

from planvortex.webhooks import handle_webhook_request, is_comment_change


@app.post("/webhooks/planvortex")
def planvortex_webhook():
    changes = handle_webhook_request(
        body=request.get_data(),  # raw! never request.json
        headers=request.headers,
        secret=os.environ["PLANVORTEX_CLIENT_SECRET"],
    )
    for change in changes:
        if is_comment_change(change):
            moderate(change.get("commentObj"))
    return "", 200
```

```python
# FastAPI
@app.post("/webhooks/planvortex")
async def planvortex_webhook(request: Request):
    changes = handle_webhook_request(
        body=await request.body(),  # raw! never the parsed model
        headers=request.headers,
        secret=os.environ["PLANVORTEX_CLIENT_SECRET"],
    )
    ...
```

```python
# Django
@csrf_exempt
def planvortex_webhook(request):
    changes = handle_webhook_request(
        body=request.body,  # raw! never request.POST
        headers=request.headers,
        secret=os.environ["PLANVORTEX_CLIENT_SECRET"],
    )
    ...
```

`handle_webhook_request` raises `WebhookSignatureError` if the signature is missing or does not
match (answer 401) and `WebhookBodyError` if the body is not what it has to be (answer 400). If you
would rather do it in two steps, `verify_webhook_signature(payload, signature, secret)` returns a
plain `True`/`False` and `parse_webhook_body(payload)` gives you the changes.

Narrow with the predicates — `is_account_state_change`, `is_message_change`, `is_comment_change`,
`is_integration_error_change`, `is_ai_plan_change` — and let anything else fall through: **the event list grows**, and a
`field` this release has never heard of is not an error.

**A publication tells you when it is done, too.** `publication_published` and `publication_failed`
arrive when a publication goes out or fails (on the spot, scheduled or retried); narrow them with
`is_publication_change`. A test sent from «Test webhook» in the dashboard carries `test: True`:
`is_test_change` tells it from a real event.

**PlanVortex does not retry a failed delivery.** A 500 of yours loses the event, so if your work is
slow, queue it and answer — and use `pv.comments.list` / `pv.messages.list` to catch up on anything
you missed.

**An AI plan tells you when it is done.** `ai_plan_generated` and `ai_plan_failed` arrive when a plan
finishes, so you do not have to poll `pv.ai_plans.get` every few seconds: read the plan once when
one of them comes in. They carry ids and numbers only (`id_ai_plan`, `state`, how many `warnings`,
and `error` on a failure), never the prompt or the generated text. If your endpoint was down,
`pv.ai_plans.get` still tells you how the plan ended.

## The whole API, in fourteen resources

`pv.catalog` · `pv.clients` · `pv.organizations` · `pv.accounts` · `pv.uploads` · `pv.publications`
· `pv.comments` · `pv.messages` · `pv.contacts` · `pv.products` · `pv.integrations` · `pv.ai_plans`
· `pv.dashboard` · `pv.apps`

That is **117 of the 117 operations** the specification documents — everything except the 19 routes
of roles and invitations, which are out of scope. A script walks the OpenAPI bundle on every test
run and fails if a route is left without a method, so the sentence above stays true.

## Examples

Five runnable scripts, each one the whole of its path and with a test of its own:

| | |
|---|---|
| [`examples/publish.py`](https://github.com/taliasoftworks/PlanVortexPython/blob/main/examples/publish.py) | Credentials, quota, account, network limits, upload, scheduled publication. |
| [`examples/schedule.py`](https://github.com/taliasoftworks/PlanVortexPython/blob/main/examples/schedule.py) | The calendar: what is queued, moving it, and rescuing what failed. |
| [`examples/comments.py`](https://github.com/taliasoftworks/PlanVortexPython/blob/main/examples/comments.py) | The inbox, the actions matrix, the live thread, and replying. |
| [`examples/webhooks.py`](https://github.com/taliasoftworks/PlanVortexPython/blob/main/examples/webhooks.py) | A receiver with no dependencies. `--self-test` signs a delivery to itself. |
| [`examples/connect.py`](https://github.com/taliasoftworks/PlanVortexPython/blob/main/examples/connect.py) | The connection flow, and what the browser has to do. |

`comments.py` only reads unless you set `PLANVORTEX_ALLOW_REPLY=1`: replying is public, immediate,
and reaches a person.

## Guides

Longer write-ups on planvortex.com:

- [Publishing to social media from Python without building one integration per network](https://planvortex.com/en/resources/publish-social-media-python)
- [Meta access token expired? Why it lasts 60 days and how to refresh it](https://planvortex.com/en/resources/meta-access-token-expiry)
- [Character limits across social APIs: .length lies, and it lies both ways](https://planvortex.com/en/resources/social-media-character-limits)
- [How much does it cost to post on X with the API in 2026](https://planvortex.com/en/resources/x-api-pricing-2026)
- [Is the LinkedIn API free? Pricing and posting access in 2026](https://planvortex.com/en/resources/linkedin-api-pricing-access)
- [All articles](https://planvortex.com/en/resources)

## Links

- [Reference](https://taliasoftworks.github.io/PlanVortexPython/)
- [API documentation](https://planvortex.com/en/docs)
- [Developers](https://planvortex.com/en/developers)
- [Node client](https://github.com/taliasoftworks/PlanVortexNode)
- [Contributing](https://github.com/taliasoftworks/PlanVortexPython/blob/main/CONTRIBUTING.md) · [Security](https://github.com/taliasoftworks/PlanVortexPython/blob/main/SECURITY.md) · [Changelog](https://github.com/taliasoftworks/PlanVortexPython/blob/main/CHANGELOG.md)

MIT © Talia Softworks
