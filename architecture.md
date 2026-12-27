# Photo Story Planner: architecture

What the product does is in [spec.md](spec.md). This file says how it is built, and why.

## 1. Components

```mermaid
flowchart LR
    Client[Client's phone] --> Album[Layer 1: UI<br/>album page]
    Owner[Owner's computer] --> Desk[Layer 1: UI<br/>studio page]
    Album --> API[Layer 2: backend<br/>rules, limits, background jobs]
    Desk --> API
    Clock[Schedule<br/>every day at 07:30] --> Summary[Layer 2: summary job<br/>starts, writes, stops]
    Summary --> DB
    API --> DB[(Layer 3: database<br/>albums, photos, plans)]
    API --> Files[(Layer 3: private files<br/>photos)]
    API --> Planner[Layer 4: AI step<br/>plan one pair]
    Planner --> Model[External: Claude API]
```

| Part | Its job |
| --- | --- |
| Album page | The client adds, orders and sends photos |
| Studio page | The owner sees albums and asks for a plan |
| Backend | Checks every rule. The pages only show things |
| Summary job | Runs once a day, writes the morning message and stops |
| Database | Albums, photo order, plans and what each plan cost |
| Private files | The photos. No public address |
| AI step | Gets two photo cards, returns one movement in a fixed form |

The model is the only outside service. Everything else is hosted together (section 5).

## 2. Flows

**Send an album**

1. The client presses Send.
2. The backend checks the number of photos and that the album is still open.
3. One database update locks the album. A second press finds it locked and changes nothing.

**Plan the movements**

1. The owner presses Plan. The backend checks the daily limits and answers "planning".
2. Every pair is saved as "waiting". In the background, up to 5 pairs at a time go to the model. After a restart, the pairs that are still waiting continue.
3. The backend checks the answer: a known style, and all the fields. A bad answer is not saved.
4. The plan and its cost are saved, and the page shows them.

**Morning summary**

1. The schedule starts the summary job at 07:30.
2. The job reads the database, saves one message for the studio page and stops. It does not use the model.

## 3. Storage

| Table | Key | Main fields |
| --- | --- | --- |
| `albums` | id | client name, email, status, photo limit, sent at, completed at |
| `photos` | id | album id, position, file key, card |
| `plans` | first photo id + second photo id | status, style, movement, reason, cost, created at |
| `daily_use` | date in Israel + album id | number of plans, dollars. Bad answers are counted here too |

The number of a photo is worked out from its position and is not stored, so it can never be missing or used twice. A plan belongs to two photos and not to a place in the album, so moving other photos does not throw it away.

## 4. Model

| Setting | Choice | Why |
| --- | --- | --- |
| Model | Claude Haiku 5.5 | A small choice from a short list. A bigger model is used only if the evals say that it is needed |
| Answer | A fixed form (JSON) | Code can check it before it is saved |
| One request | One pair of photos | One failure does not spoil the whole album |
| Styles | cut, push in, pull back, pan, turn, walk, match | A short list that code can check. The meaning of each one is in [planner.py](photo_story/planner.py) |
| Effort | Low | A small choice. The model thinks less, so it is faster and cheaper |
| A bad answer | Not saved, but its cost is counted | It was paid for, so the daily limit has to see it |

The model name is a setting and not a part of the code.

## 5. Place: where each part runs

### Homes

| Part | Home | Why there |
| --- | --- | --- |
| Album page and studio page | Served by the backend | Two small pages do not need a home of their own |
| Backend | A Railway service, built from the GitHub repo | A public address, logs and a restart after a crash |
| Summary job | A second small Railway service with a schedule | It works for a few seconds a day and then stops |
| Database | Postgres on Railway | Next to the backend, one login and one bill |
| Photos | A private Railway bucket | Large files do not belong in a database. The backend checks who is asking before it shows a photo |
| AI model | Claude API | Paid by use |
| Secrets | Railway variables | Never in the code |

### Size

The backend mostly waits: for uploads, for the database and for the model. So it needs little power.

| What | Start with | Raise it when |
| --- | --- | --- |
| Backend | 0.5 vCPU, 512 MB | The logs show that memory runs out |
| Database | 1 GB | It is 70% full |
| Photos | 20 GB at most (10 albums x 40 photos x 50 MB) | More than 10 albums are open |
| Requests to the model at the same time | 5 | A full album takes more than 2 minutes |

### Limits

| Who is protected | Limit | What happens |
| --- | --- | --- |
| The product, from its users | 40 photos in an album, 50 MB for a photo, 10 wrong passwords, 3 plans a day for an album | A clear message that says what to do |
| The product, from the limits of the model provider | 5 requests at the same time | On a "too many requests" answer (429): wait and try again, up to 3 times. Then the pair is marked "try again" |
| The wallet | $1 a day for the model | The highest possible cost is put aside before each request, and the real cost replaces it after the answer. At the limit, planning stops until midnight in Israel |

### Expected cost

Prices were checked on 2026-12-27. The amounts of tokens are estimates, and are checked again after the first real week.

| Item | Calculation | Cost |
| --- | --- | --- |
| One pair | about 1,500 tokens in ($0.10 for a million) and 200 out ($0.50 for a million) | $0.00025 |
| One full album | 39 pairs | about $0.01 |
| The busiest day that the limits allow | 10 albums x 3 plans x 39 pairs | about $0.30 |
| Hosting | Railway Hobby plan, $5 a month that includes $5 of use | about $5 to $10 a month |

Because the model is so cheap here, a normal day never reaches $1. The daily limit is there for mistakes, such as code that repeats a request without end.

### Secrets

The names are in [.env.example](.env.example), without values.

| Name | Where it lives on a computer | Where it lives online |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | `.env` | Railway variables, only for the backend |
| `DATABASE_URL` | `.env` | Railway variables, filled in from Postgres. The summary job gets only this one |
| `SESSION_SECRET`, `OWNER_PASSWORD_HASH` | `.env` | Railway variables, only for the backend |
| `BUCKET_ACCESS_KEY_ID`, `BUCKET_SECRET_ACCESS_KEY` | `.env` | Railway variables, only for the backend |

`.env` is in `.gitignore`, so it never enters Git. A key that leaked is replaced first, and only then do we look for the reason.

### Easy to miss

- **The clock of Railway runs on UTC.** 07:30 in Israel is 05:30 UTC in winter and 04:30 UTC in summer. The job is started at both times (`30 4,5 * * *`), and stops at once when it is not 7 in the morning in Israel.
- **Database backups are not on by default** on the Hobby plan. The daily backup has to be turned on by hand.
- **The bucket has no automatic backup.** The client still has the original photos, so this is accepted for version 1.

Sources: Railway documentation ([plans](https://docs.railway.com/pricing/plans), [schedules](https://docs.railway.com/cron-jobs), [backups](https://docs.railway.com/volumes/backups), [buckets](https://docs.railway.com/storage-buckets)) and [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing).

## 6. Decisions

| Date | Choice | Reason | What would change it |
| --- | --- | --- | --- |
| 2026-12-27 | An application with one AI step, not an agent that runs everything | The steps are always the same. An agent would cost more and be harder to predict | The steps start to be different for every album |
| 2026-12-27 | Planning is a background job | A full album has up to 39 pairs, and the owner does not need to wait | Albums become very small |
| 2026-12-27 | Separate pages for clients and for the owner | A mistake on the client side cannot open the owner's side | Clients get real accounts |
| 2026-12-27 | Rules are checked in the backend, not in the page | A page can be old, open twice or changed by someone | Nothing. This stays |
| 2026-12-27 | Photo cards in text instead of real photos | No private photos in a public project, and cheap evals | The evals pass and the owner wants to try real photos |
| 2026-12-27 | A "cut" is a good answer | A bad movement costs money and is thrown away | Making a movement becomes almost free |
| 2026-12-27 | Everything that we host is in one Railway project | One login, one bill, and the backend, database, files and schedule are already connected | The monthly bill passes $20, or a client asks for their data in another place |
| 2026-12-27 | The summary is its own small job, not an open address in the backend | Nobody from outside can start it, and it costs almost nothing | More daily jobs are added |
