# Photo Story Planner: how we work

Every change goes through the same steps, by a person or by Claude Code.

## Where things are

| Place | What it holds |
| --- | --- |
| This repo | The code and all the documents |
| GitHub Issues | One issue for each ticket or bug |
| GitHub Project | A board with three columns: To do, In progress, Done |
| Milestones | `v1 rules`, `v2 planner`, `v3 website` |

## On every ticket

1. **Read** the issue and say it again in one line. Stop if it is not in [spec.md](spec.md).
2. **Plan** in 3 to 5 lines and name the files. Wait for the owner's approval.
3. **Branch** from `main`, with the number of the issue: `4-send-album-once`. Move the card to In progress.
4. **Build** the smallest change that passes "Done when".
5. **Test.** Add a test for each line of "Done when" and run all the tests. If the prompt, the model or the form of the answer changed, run the evals too and write down the score.
6. **Update the documents.** If a decision changed, change [architecture.md](architecture.md) in the same branch.
7. **Commit** with the number of the issue: `Send an album only once (#4)`.
8. **Open a pull request** with the results of the tests. The owner reads the change and merges it only when everything is green. Then the card moves to Done.

## Bugs

A bug that is found on the way gets its own issue with the label `bug`. It is not fixed quietly inside another ticket.

## Never

- Push straight to `main`
- Put a key, a password, a real name or a real photo in the repo
- Call the paid model from a test
- Run the evals without saying the expected price first
- Skip or delete a test to make it pass
