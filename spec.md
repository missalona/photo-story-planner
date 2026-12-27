# Photo Story Planner: spec

A client puts the photos of a life story in order. The owner of a small video studio then gets a suggested movement between every two photos, before any money is spent on making the video.

This is a small course version of a real product that already runs for a real studio. All names, photos and data here are made up.

## 1. Users

| Who | How many | From where | How often |
| --- | --- | --- | --- |
| The studio owner | 1 | Office computer and phone | Every day |
| Clients | Up to 10 with an open album at the same time | Mostly a phone | Once or twice for each album |

Clients are not technical. Many of them are older.

## 2. Jobs

1. **Send an album.** A client adds photos, puts them in order and sends them. After sending, the album is locked.
2. **Plan the movements.** The owner presses one button and gets one suggested movement for every two neighbouring photos.
3. **Morning summary.** The owner gets one message that lists the albums that are waiting for her or for a client.

## 3. Not in version 1

- Making or editing the video itself
- Repairing old photos. In the full product this happens before the planning
- Payments, client accounts, a phone app
- More than one studio
- Looking at real photos. In this version the planner reads a short written card about each photo, so no private photo is needed to build or test it.

## 4. Speed

| Job | Speed | How |
| --- | --- | --- |
| Send an album | Instant, under 1 second | A normal request. The client is watching. |
| Plan the movements | Up to 2 minutes for a full album | A background job. The page says "planning" and the owner can leave. |
| Morning summary | Once a day, at 07:30 Israel time | A schedule. Nobody waits for it. |

Nothing here needs streaming, because nobody reads a long answer while it is being written.

## 5. Data

| What | How long | Sensitive |
| --- | --- | --- |
| Client name and email | 30 days after the album is completed | Yes |
| Photos and their order | 30 days after the album is completed | Yes, private family photos |
| Photo cards (short text) | Same as the photos | Yes |
| Planned movements and their cost | Same as the photos | No |

## 6. Limits

| Limit | Number |
| --- | --- |
| Photos in one album | 2 to 40 |
| Size of one photo | 50 MB |
| Wrong passwords before a link is locked | 10, then a wait of 15 minutes |
| Plans for one album in one day | 3 |
| Money for the AI model in one day | $1, then the planner stops until tomorrow |

## 7. Done

Twelve checks that a stranger can run:

1. With three photos in the album, their numbers are 01, 02 and 03.
2. Moving the last photo to the first place changes the numbers of the others, and no number is missing or used twice.
3. An album for 30 photos refuses photo number 31 and says why.
4. A PDF file that was renamed to `.jpg` is refused.
5. Pressing Send twice sends the album once.
6. After sending, the client can look at the album but cannot change it.
7. An album of 5 photos gives exactly 4 planned movements.
8. Every movement is one of the styles in the list, and never an invented one.
9. When two photos cannot be joined well, the planner says "cut" and does not force a movement.
10. A person who is sitting, holding a baby or asleep is never asked to walk.
11. When the daily limit is reached, no more requests go to the model, and the owner sees a clear message.
12. When the model does not answer, the album stays as it was and the owner can try again.

Checks 1 to 7, 11 and 12 become tests. Checks 8 to 10 are about the judgment of the model, so they become evals.
